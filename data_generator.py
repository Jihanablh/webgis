"""
data_generator.py
Generates realistic dummy GeoJSON data for Yogyakarta WebGIS project.
Includes: kampus, residensial, halte, and jalan data.
"""
import json, random, math, os

random.seed(42)

# ── Kampus (Universities & Colleges in Yogyakarta) ──────────────────────────
KAMPUS_DATA = [
    {"name": "Universitas Gadjah Mada (UGM)", "lat": -7.7713, "lon": 110.3775, "type": "University"},
    {"name": "Universitas Negeri Yogyakarta (UNY)", "lat": -7.7740, "lon": 110.3863, "type": "University"},
    {"name": "Universitas Islam Indonesia (UII)", "lat": -7.6892, "lon": 110.4215, "type": "University"},
    {"name": "Universitas Muhammadiyah Yogyakarta (UMY)", "lat": -7.8114, "lon": 110.3241, "type": "University"},
    {"name": "Universitas Ahmad Dahlan (UAD)", "lat": -7.8345, "lon": 110.3830, "type": "University"},
    {"name": "Universitas Atma Jaya Yogyakarta (UAJY)", "lat": -7.7793, "lon": 110.4152, "type": "University"},
    {"name": "Universitas Sanata Dharma (USD)", "lat": -7.7769, "lon": 110.4163, "type": "University"},
    {"name": "Universitas Pembangunan Nasional Veteran (UPNVY)", "lat": -7.7497, "lon": 110.4095, "type": "University"},
    {"name": "Institut Seni Indonesia Yogyakarta (ISI)", "lat": -7.8124, "lon": 110.3912, "type": "College"},
    {"name": "Universitas Teknologi Yogyakarta (UTY)", "lat": -7.7476, "lon": 110.3555, "type": "University"},
    {"name": "STIE YKPN Yogyakarta", "lat": -7.7825, "lon": 110.3950, "type": "College"},
    {"name": "Politeknik ATMI Yogyakarta", "lat": -7.7630, "lon": 110.4080, "type": "College"},
    {"name": "Universitas Mercu Buana Yogyakarta", "lat": -7.7546, "lon": 110.3486, "type": "University"},
    {"name": "AMIKOM Yogyakarta", "lat": -7.7536, "lon": 110.3548, "type": "College"},
    {"name": "Universitas Widya Mataram", "lat": -7.7975, "lon": 110.3770, "type": "University"},
    {"name": "STMM MMTC Yogyakarta", "lat": -7.7478, "lon": 110.3775, "type": "College"},
    {"name": "Akademi Teknologi Kulit Yogyakarta", "lat": -7.8100, "lon": 110.3800, "type": "College"},
    {"name": "Universitas Sarjanawiyata Tamansiswa", "lat": -7.8011, "lon": 110.3699, "type": "University"},
]

# ── Halte Trans Jogja ───────────────────────────────────────────────────────
HALTE_DATA = [
    {"name": "Halte Malioboro 1", "lat": -7.7925, "lon": 110.3660},
    {"name": "Halte Malioboro 2", "lat": -7.7971, "lon": 110.3653},
    {"name": "Halte UGM", "lat": -7.7746, "lon": 110.3790},
    {"name": "Halte Gejayan", "lat": -7.7790, "lon": 110.3923},
    {"name": "Halte Colombo", "lat": -7.7817, "lon": 110.3898},
    {"name": "Halte Kusumanegara", "lat": -7.8035, "lon": 110.3903},
    {"name": "Halte Terminal Condongcatur", "lat": -7.7540, "lon": 110.3940},
    {"name": "Halte Janti", "lat": -7.7830, "lon": 110.4070},
    {"name": "Halte Amplaz", "lat": -7.7830, "lon": 110.4010},
    {"name": "Halte Sudirman", "lat": -7.7870, "lon": 110.3750},
    {"name": "Halte Mangkubumi", "lat": -7.7830, "lon": 110.3650},
    {"name": "Halte Ahmad Dahlan", "lat": -7.7980, "lon": 110.3580},
    {"name": "Halte Tugu Jogja", "lat": -7.7830, "lon": 110.3670},
    {"name": "Halte Kridosono", "lat": -7.7825, "lon": 110.3790},
    {"name": "Halte Gondomanan", "lat": -7.8005, "lon": 110.3683},
    {"name": "Halte Ngabean", "lat": -7.8050, "lon": 110.3560},
    {"name": "Halte Ring Road Utara (Monjali)", "lat": -7.7550, "lon": 110.3650},
    {"name": "Halte Babarsari", "lat": -7.7590, "lon": 110.4100},
    {"name": "Halte Seturan", "lat": -7.7560, "lon": 110.4050},
    {"name": "Halte Kentungan", "lat": -7.7630, "lon": 110.3960},
    {"name": "Halte Kopma UGM", "lat": -7.7710, "lon": 110.3830},
    {"name": "Halte Mirota Kampus", "lat": -7.7800, "lon": 110.3870},
    {"name": "Halte Demangan", "lat": -7.7780, "lon": 110.3900},
    {"name": "Halte Saphir Square", "lat": -7.7820, "lon": 110.3960},
    {"name": "Halte Senopati", "lat": -7.8040, "lon": 110.3630},
]

def _make_residential_poly(lat, lon, size=0.002):
    """Create a small polygon around a point."""
    offsets = [(-1,-1),(-1,1),(1,1),(1,-1),(-1,-1)]
    return [[[lon + dx*size*random.uniform(0.5,1.2), lat + dy*size*random.uniform(0.5,1.2)] for dx,dy in offsets]]

# ── Residential clusters near kampus areas ──────────────────────────────────
RESIDENTIAL_CENTERS = [
    (-7.7700, 110.3800, "Kost Area Pogung / Sekitar UGM"),
    (-7.7650, 110.3850, "Kost Area Mrican"),
    (-7.7750, 110.3900, "Kost Area Gejayan / Demangan"),
    (-7.7600, 110.3950, "Kost Area Seturan"),
    (-7.7550, 110.4050, "Kost Area Babarsari / UAJY"),
    (-7.7850, 110.3650, "Kost Area Kota (Malioboro)"),
    (-7.7800, 110.3750, "Kost Area Terban / Simanjuntak"),
    (-7.7950, 110.3600, "Kost Area Wirobrajan"),
    (-7.8100, 110.3800, "Kost Area Umbulharjo"),
    (-7.8000, 110.3900, "Kost Area Kusumanegara"),
    (-7.7500, 110.3600, "Kost Area Monjali"),
    (-7.7680, 110.4100, "Kost Area Condongcatur"),
    (-7.7720, 110.3700, "Kost Area Karangmalang / UNY"),
    (-7.7850, 110.3550, "Kost Area Jetis"),
    (-7.7780, 110.3650, "Kost Area Kotabaru"),
    (-7.7900, 110.3850, "Kost Area Baciro"),
]

def generate_kampus_geojson():
    features = []
    for k in KAMPUS_DATA:
        features.append({
            "type": "Feature",
            "properties": {"name": k["name"], "amenity": k["type"].lower()},
            "geometry": {"type": "Point", "coordinates": [k["lon"], k["lat"]]}
        })
    return {"type": "FeatureCollection", "features": features}

def generate_halte_geojson():
    features = []
    for h in HALTE_DATA:
        features.append({
            "type": "Feature",
            "properties": {"name": h["name"], "amenity": "bus_stop", "network": "Trans Jogja"},
            "geometry": {"type": "Point", "coordinates": [h["lon"], h["lat"]]}
        })
    return {"type": "FeatureCollection", "features": features}

def generate_residensial_geojson():
    features = []
    for clat, clon, name in RESIDENTIAL_CENTERS:
        # Generate 8-15 small residential polygons around each center
        n = random.randint(8, 15)
        for i in range(n):
            lat = clat + random.uniform(-0.008, 0.008)
            lon = clon + random.uniform(-0.008, 0.008)
            sz = random.uniform(0.0008, 0.0025)
            features.append({
                "type": "Feature",
                "properties": {
                    "name": f"{name} - Blok {i+1}",
                    "building": "residential",
                    "cluster": name,
                },
                "geometry": {"type": "Polygon", "coordinates": _make_residential_poly(lat, lon, sz)}
            })
    return {"type": "FeatureCollection", "features": features}

def generate_jalan_geojson():
    """Generate some road/footpath line segments."""
    features = []
    road_segments = [
        ("Jl. Kaliurang", [(-7.7550,110.3830),(-7.7650,110.3840),(-7.7750,110.3850),(-7.7850,110.3860)]),
        ("Jl. Gejayan / Affandi", [(-7.7700,110.3920),(-7.7780,110.3910),(-7.7850,110.3900)]),
        ("Jl. Colombo", [(-7.7750,110.3870),(-7.7820,110.3880),(-7.7900,110.3890)]),
        ("Jl. Malioboro", [(-7.7830,110.3665),(-7.7900,110.3660),(-7.7970,110.3655),(-7.8050,110.3650)]),
        ("Jl. Solo", [(-7.7830,110.3800),(-7.7830,110.3900),(-7.7830,110.4000),(-7.7830,110.4100)]),
        ("Jl. Babarsari", [(-7.7560,110.3950),(-7.7560,110.4020),(-7.7560,110.4100)]),
        ("Jl. Ring Road Utara", [(-7.7530,110.3550),(-7.7530,110.3700),(-7.7530,110.3850),(-7.7530,110.4000),(-7.7530,110.4150)]),
    ]
    for name, coords in road_segments:
        features.append({
            "type": "Feature",
            "properties": {"name": name, "highway": "secondary"},
            "geometry": {"type": "LineString", "coordinates": [[lon,lat] for lat,lon in coords]}
        })
    return {"type": "FeatureCollection", "features": features}

def save_all(data_dir="data"):
    os.makedirs(data_dir, exist_ok=True)
    datasets = {
        "kampus.geojson": generate_kampus_geojson(),
        "residensial.geojson": generate_residensial_geojson(),
        "halte.geojson": generate_halte_geojson(),
        "jalan.geojson": generate_jalan_geojson(),
    }
    for fname, data in datasets.items():
        path = os.path.join(data_dir, fname)
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
            print(f"  [OK] Generated {path}")
        else:
            print(f"  [SKIP] {path} (already exists)")

if __name__ == "__main__":
    save_all()
