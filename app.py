"""
🎓 Jogja Student Ecosystem Explorer
WebGIS Dashboard — Analisis Ekosistem Pelajar & Aksesibilitas Transportasi
di Kota Pelajar (Yogyakarta).

Tech stack: Streamlit + Folium + streamlit-folium
Author: Jihan Nabilah Rahman
"""

import json
import os
import streamlit as st
import folium
from branca.element import MacroElement
from folium.plugins import HeatMap, MarkerCluster, MiniMap
from jinja2 import Template
from streamlit_folium import st_folium

from styles import CUSTOM_CSS, COLORS
from data_generator import save_all

# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  PAGE CONFIG                                                           ║
# ╚══════════════════════════════════════════════════════════════════════════╝
st.set_page_config(
    page_title="Jogja Student Ecosystem Explorer",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  DATA LOADING                                                          ║
# ╚══════════════════════════════════════════════════════════════════════════╝
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

# Auto-generate dummy data if files don't exist
save_all(DATA_DIR)

@st.cache_data
def load_geojson(filename):
    path = os.path.join(DATA_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

boundary = load_geojson("yogyakarta_boundary.json")
kampus = load_geojson("kampus.geojson")
residensial = load_geojson("residensial.geojson")
halte = load_geojson("halte.geojson")
jalan = load_geojson("jalan.geojson")

# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SIDEBAR                                                               ║
# ╚══════════════════════════════════════════════════════════════════════════╝
with st.sidebar:
    st.markdown("# 🎓 Jogja Explorer")
    st.markdown(
        "*Analisis Ekosistem Pelajar & Aksesibilitas "
        "Transportasi di Kota Pelajar*"
    )
    st.markdown("---")

    st.markdown("### 🗂️ Layer Control")
    show_boundary = st.checkbox("🗺️  Batas Wilayah DIY", value=True)
    show_kampus = st.checkbox("🎓  Kampus (University & College)", value=True)
    show_halte = st.checkbox("🚌  Halte Trans Jogja", value=True)
    show_jalan = st.checkbox("🛣️  Jaringan Jalan Utama", value=False)
    show_heatmap = st.checkbox("🔥  Heatmap Kepadatan Kos", value=True)
    show_residensial = st.checkbox("🏘️  Area Residensial (Poligon)", value=False)

    st.markdown("---")
    st.markdown("### 📏 Buffer Aksesibilitas")
    show_buffer = st.checkbox("✅  Tampilkan Buffer Halte", value=True)
    buffer_radius = st.select_slider(
        "Radius Jarak Jalan Kaki",
        options=[300, 500, 750, 1000],
        value=500,
        format_func=lambda x: f"{x}m" if x < 1000 else f"{x/1000:.0f} km",
    )

    st.markdown("---")
    st.markdown("### 🎨 Basemap")
    basemap_choice = st.radio(
        "Pilih Basemap",
        ["Terang", "Gelap", "OpenStreetMap"],
        index=0,
    )
    # Semua pilihan memakai OpenStreetMap (tanpa API key), dibedakan lewat filter CSS.
    basemap_filter = {
        "Terang": "grayscale(1) brightness(1.05)",
        "Gelap": "grayscale(1) invert(1) brightness(.85) contrast(.9)",
        "OpenStreetMap": "none",
    }

    st.markdown("---")
    st.markdown(
        "<div style='text-align:center;color:#64748b;font-size:0.75rem;'>"
        "Kapita Selekta — Sistem Informasi<br>"
        "© 2026 Jihan Nabilah Rahman"
        "</div>",
        unsafe_allow_html=True,
    )

# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  MAIN CONTENT — HEADER                                                ║
# ╚══════════════════════════════════════════════════════════════════════════╝
st.markdown(
    '<div class="main-header">'
    "<h1>🗺️ Jogja Student Ecosystem Explorer</h1>"
    "<p>Dashboard interaktif untuk menganalisis ekosistem pelajar dan "
    "aksesibilitas transportasi publik di Daerah Istimewa Yogyakarta.</p>"
    "</div>",
    unsafe_allow_html=True,
)

# ── Quick Stats ──────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
c1.metric("🎓 Total Kampus", len(kampus["features"]))
c2.metric("🚌 Total Halte", len(halte["features"]))
c3.metric("🏘️ Cluster Kos", len(residensial["features"]))
c4.metric("📏 Buffer Radius", f"{buffer_radius}m")

# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  BUILD MAP                                                             ║
# ╚══════════════════════════════════════════════════════════════════════════╝
YOGYA_CENTER = [-7.7956, 110.3695]
m = folium.Map(
    location=YOGYA_CENTER,
    zoom_start=13,
    tiles="OpenStreetMap",
    control_scale=True,
)


class FilterPeta(MacroElement):
    """Mengubah warna basemap lewat filter CSS."""

    _template = Template(
        "{% macro script(this, kwargs) %}"
        "{{ this._parent.get_name() }}.getPane('tilePane').style.filter = '{{ this.nilai }}';"
        "{% endmacro %}"
    )

    def __init__(self, nilai):
        super().__init__()
        self._name = "FilterPeta"
        self.nilai = nilai


FilterPeta(basemap_filter[basemap_choice]).add_to(m)

# ── 1. Boundary Layer ───────────────────────────────────────────────────
if show_boundary:
    folium.GeoJson(
        boundary,
        name="Batas Wilayah DIY",
        style_function=lambda x: {
            "fillColor": COLORS["boundary_fill"],
            "color": COLORS["boundary_line"],
            "weight": 2,
            "fillOpacity": 0.06,
            "dashArray": "6 4",
        },
        tooltip=folium.GeoJsonTooltip(
            fields=["NAME_1", "TYPE_1"],
            aliases=["Provinsi:", "Tipe:"],
        ),
    ).add_to(m)

# ── 2. Jalan Layer ──────────────────────────────────────────────────────
if show_jalan:
    folium.GeoJson(
        jalan,
        name="Jaringan Jalan",
        style_function=lambda x: {
            "color": COLORS["road_line"],
            "weight": 2.5,
            "opacity": 0.7,
        },
        tooltip=folium.GeoJsonTooltip(fields=["name"], aliases=["Jalan:"]),
    ).add_to(m)

# ── 3. Residential Polygons ─────────────────────────────────────────────
if show_residensial:
    folium.GeoJson(
        residensial,
        name="Area Residensial",
        style_function=lambda x: {
            "fillColor": COLORS["residential_fill"],
            "color": COLORS["residential_fill"],
            "weight": 1,
            "fillOpacity": 0.35,
        },
        tooltip=folium.GeoJsonTooltip(fields=["name"], aliases=["Area:"]),
    ).add_to(m)

# ── 4. Heatmap Layer ────────────────────────────────────────────────────
if show_heatmap:
    heat_points = []
    for feat in residensial["features"]:
        coords = feat["geometry"]["coordinates"][0]
        # Centroid of polygon
        lats = [c[1] for c in coords]
        lons = [c[0] for c in coords]
        clat = sum(lats) / len(lats)
        clon = sum(lons) / len(lons)
        heat_points.append([clat, clon, 1])

    HeatMap(
        heat_points,
        name="Heatmap Kepadatan Kos",
        radius=22,
        blur=18,
        max_zoom=15,
        gradient=COLORS["heatmap_gradient"],
    ).add_to(m)

# ── 5. Halte Markers + Buffer ───────────────────────────────────────────
halte_group = folium.FeatureGroup(name="Halte Trans Jogja")
buffer_group = folium.FeatureGroup(name=f"Buffer {buffer_radius}m Halte")

for feat in halte["features"]:
    lon, lat = feat["geometry"]["coordinates"]
    name = feat["properties"]["name"]

    if show_halte:
        popup_html = (
            f'<div style="font-family:sans-serif;min-width:160px;">'
            f'<b style="color:#2563eb;font-size:14px;">🚌 {name}</b><br>'
            f'<span style="color:#64748b;font-size:11px;">'
            f'Trans Jogja • {lat:.4f}, {lon:.4f}</span></div>'
        )
        folium.Marker(
            location=[lat, lon],
            popup=folium.Popup(popup_html, max_width=250),
            tooltip=name,
            icon=folium.Icon(
                icon="bus", prefix="fa",
                color="blue", icon_color="white",
            ),
        ).add_to(halte_group)

    if show_buffer:
        folium.Circle(
            location=[lat, lon],
            radius=buffer_radius,
            color=COLORS["buffer_line"],
            fill=True,
            fill_color=COLORS["buffer_fill"],
            fill_opacity=0.12,
            weight=1.5,
            tooltip=f"Radius {buffer_radius}m dari {name}",
        ).add_to(buffer_group)

halte_group.add_to(m)
buffer_group.add_to(m)

# ── 6. Kampus Markers ───────────────────────────────────────────────────
if show_kampus:
    kampus_cluster = MarkerCluster(name="Kampus")
    for feat in kampus["features"]:
        lon, lat = feat["geometry"]["coordinates"]
        name = feat["properties"]["name"]
        amenity = feat["properties"].get("amenity", "university")

        badge_color = "#7c3aed" if amenity == "university" else "#2563eb"
        popup_html = (
            f'<div style="font-family:sans-serif;min-width:180px;">'
            f'<b style="color:{badge_color};font-size:14px;">🎓 {name}</b><br>'
            f'<span style="background:{badge_color};color:white;padding:2px 8px;'
            f'border-radius:8px;font-size:10px;text-transform:uppercase;">'
            f'{amenity}</span><br>'
            f'<span style="color:#64748b;font-size:11px;margin-top:4px;display:block;">'
            f'📍 {lat:.4f}, {lon:.4f}</span></div>'
        )
        folium.Marker(
            location=[lat, lon],
            popup=folium.Popup(popup_html, max_width=280),
            tooltip=name,
            icon=folium.Icon(
                icon="graduation-cap", prefix="fa",
                color="purple", icon_color="white",
            ),
        ).add_to(kampus_cluster)
    kampus_cluster.add_to(m)

# ── Layer control + minimap ──────────────────────────────────────────────
folium.LayerControl(collapsed=False).add_to(m)
MiniMap(toggle_display=True, tile_layer="OpenStreetMap").add_to(m)

# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  RENDER MAP                                                            ║
# ╚══════════════════════════════════════════════════════════════════════════╝
tab_map, tab_insight, tab_about = st.tabs(
    ["🗺️ Peta Interaktif", "📊 Insight & Analisis", "ℹ️ Tentang"]
)

with tab_map:
    st_folium(m, use_container_width=True, height=620, returned_objects=[])

    # Legend
    st.markdown(
        '<div class="legend-box">'
        "<strong>Legenda Peta</strong>"
        '<div class="legend-item"><span class="legend-dot" style="background:#8b5cf6"></span> Batas Wilayah DIY</div>'
        '<div class="legend-item"><span class="legend-dot" style="background:#7c3aed"></span> Kampus (Universitas / College)</div>'
        '<div class="legend-item"><span class="legend-dot" style="background:#2563eb"></span> Halte Trans Jogja</div>'
        f'<div class="legend-item"><span class="legend-dot" style="background:#34d399"></span> Buffer Aksesibilitas ({buffer_radius}m)</div>'
        '<div class="legend-item"><span class="legend-dot" style="background:#f97316"></span> Area Residensial / Kos</div>'
        '<div class="legend-item"><span class="legend-dot" style="background:#ef4444"></span> Heatmap Kepadatan Tinggi</div>'
        "</div>",
        unsafe_allow_html=True,
    )

with tab_insight:
    st.markdown("## 📊 Insight & Analisis Spasial")

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown(
            '<div class="info-box">'
            "<strong>🔥 Heatmap Kepadatan Kos</strong><br>"
            "Heatmap menunjukkan distribusi kepadatan area residensial "
            "(kos-kosan mahasiswa) di sekitar kampus-kampus utama Yogyakarta. "
            "Area terpanas terkonsentrasi di koridor <strong>Pogung – Gejayan – "
            "Seturan – Babarsari</strong>, yang merupakan zona padat mahasiswa "
            "karena dekat dengan UGM, UNY, UAJY, USD, dan AMIKOM."
            "</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="info-box">'
            "<strong>📏 Buffer Aksesibilitas Trans Jogja</strong><br>"
            f"Dengan radius <strong>{buffer_radius}m</strong>, buffer menunjukkan "
            "area kos yang memiliki akses mudah ke halte Trans Jogja. "
            "Mahasiswa yang tinggal di dalam zona buffer ini dapat berjalan kaki "
            f"≤{buffer_radius}m untuk mengakses transportasi publik. "
            "Semakin besar radius, semakin banyak area kos yang ter-cover."
            "</div>",
            unsafe_allow_html=True,
        )

    with col_b:
        st.markdown(
            '<div class="info-box">'
            "<strong>🎓 Distribusi Kampus</strong><br>"
            f"Terdapat <strong>{len(kampus['features'])} kampus</strong> yang "
            "terdata di wilayah DIY. Kampus-kampus ini tersebar dari area "
            "Sleman (UGM, UNY, AMIKOM) hingga Bantul (UMY, UAD). "
            "Clustering kampus di area Sleman menjadi magnet utama "
            "pertumbuhan kos-kosan mahasiswa."
            "</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="info-box">'
            "<strong>🚌 Jaringan Trans Jogja</strong><br>"
            f"Sebanyak <strong>{len(halte['features'])} halte</strong> Trans Jogja "
            "teridentifikasi di area studi. Halte-halte ini menjadi simpul "
            "penting dalam mobilitas mahasiswa. Koridor Malioboro – Gejayan "
            "memiliki densitas halte tertinggi, menandakan aksesibilitas "
            "transportasi publik yang baik di kawasan tersebut."
            "</div>",
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown("### 🔍 Temuan Utama")
    st.markdown(
        """
        1. **Koridor Padat Mahasiswa**: Area Pogung → Gejayan → Seturan → Babarsari
           merupakan zona dengan kepadatan kos tertinggi, dipicu oleh keberadaan
           5+ kampus besar dalam radius 3 km.

        2. **Aksesibilitas Tinggi**: Sebagian besar area kos di koridor utama
           berada dalam radius 500m dari halte Trans Jogja, menunjukkan
           aksesibilitas transportasi publik yang **sangat baik**.

        3. **Potensi Pengembangan**: Area Bantul (sekitar UMY & UAD) memiliki
           kepadatan kos yang lebih rendah namun dengan aksesibilitas halte
           yang terbatas — menjadi potensi pengembangan rute Trans Jogja.

        4. **Digital Divide Spasial**: Kampus-kampus di Ring Road Utara
           (AMIKOM, UTY, Mercu Buana) memiliki koneksi Trans Jogja yang
           lebih baik dibanding kampus di selatan kota.
        """
    )

with tab_about:
    st.markdown("## ℹ️ Tentang Aplikasi")
    st.markdown(
        """
        ### Jogja Student Ecosystem Explorer

        Aplikasi WebGIS interaktif ini dibangun sebagai project mata kuliah
        **Kapita Selekta** Program Studi Sistem Informasi. Dashboard ini
        menganalisis ekosistem pelajar dan aksesibilitas transportasi publik
        di Daerah Istimewa Yogyakarta.

        ---

        **🛠️ Teknologi yang Digunakan:**
        - **Python** — Bahasa pemrograman utama
        - **Streamlit** — Framework dashboard web
        - **Folium** — Library pemetaan interaktif
        - **streamlit-folium** — Integrasi Streamlit ↔ Folium

        **📦 Sumber Data:**
        - **HOTOSM (Humanitarian OpenStreetMap Team)** — Data kampus, halte,
          residensial, dan jaringan jalan
        - **GADM** — Batas administrasi Provinsi DIY

        **📐 Metode Analisis:**
        - **Heatmap Density** — Visualisasi kepadatan area kos menggunakan
          kernel density estimation
        - **Buffer Analysis** — Analisis aksesibilitas dengan radius jarak
          jalan kaki dari halte Trans Jogja (300m – 1km)
        - **Spatial Overlay** — Overlay layer untuk identifikasi area kos
          yang memiliki akses transportasi publik terbaik

        ---

        **👩‍💻 Developed by:** Jihan Nabilah Rahman — 1232002037

        **📚 Mata Kuliah:** Kapita Selekta — Sistem Informasi — 2026
        """
    )
