/**
 * ═══════════════════════════════════════════════════════════════════
 *  app.js — Jogja Student & Mobility Explorer
 *  Leaflet.js WebGIS Engine | Kapita Selekta 2026
 *  Author: Jihan Nabilah Rahman
 * ═══════════════════════════════════════════════════════════════════
 */

// ── Config ──────────────────────────────────────────────────────────
const YOGYA  = [-7.7956, 110.3695];
const Z_INIT = 12;
const Z_FINAL= 13;
let boundaryBounds = null;
const BUFFER = 500; // meters

const C = {
    boundary: '#06b6d4',
    kampus:   '#fbbf24',
    halte:    '#22c55e',
    buffer:   '#22c55e',
    road:     '#64748b',
    kosLow:   '#fb923c',
    kosHigh:  '#ef4444',
};

const FILES = {
    boundary: 'data/yogyakarta_boundary.json',
    kampus:   'data/kampus.geojson',
    resident: 'data/residensial.geojson',
    jalhalte: 'data/jalan_dan_halte.geojson',
};

// ── Layer definitions (drives sidebar buttons) ──────────────────────
const LAYER_DEFS = [
    { id:'boundary',    label:'Batas Wilayah DIY',  color:'#06b6d4', on:true  },
    { id:'kampus',      label:'Kampus',             color:'#fbbf24', on:true  },
    { id:'halte',       label:'Halte Trans Jogja',  color:'#22c55e', on:true  },
    { id:'buffer',      label:'Buffer 500m Halte',  color:'#34d399', on:true  },
    { id:'residensial', label:'Kepadatan Kos',      color:'#f43f5e', on:true  },
    { id:'heatmap',     label:'Heatmap Densitas',   color:'#f97316', on:true  },
    { id:'jalan',       label:'Jaringan Jalan',     color:'#64748b', on:false },
];

// ── Map init ────────────────────────────────────────────────────────
const map = L.map('map', {
    center: YOGYA, zoom: Z_INIT,
    zoomControl: true, attributionControl: true,
});

L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19, className: 'peta-gelap',
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
}).addTo(map);

// ── Layer groups ────────────────────────────────────────────────────
const layers = {};
LAYER_DEFS.forEach(d => {
    layers[d.id] = L.layerGroup();
    if (d.on) layers[d.id].addTo(map);
});

// ── Popup helper ────────────────────────────────────────────────────
function popup(icon, title, sub, badge) {
    return `<div style="min-width:170px;padding:2px 0">
        <div style="font-size:14px;font-weight:700;color:#f1f5f9;margin-bottom:3px">${icon} ${title}</div>
        ${sub ? `<div style="font-size:10.5px;color:#94a3b8;margin-bottom:5px">${sub}</div>` : ''}
        ${badge ? `<span style="display:inline-block;font-size:9px;padding:2px 7px;border-radius:6px;
            background:rgba(6,182,212,.12);color:#67e8f9;border:1px solid rgba(6,182,212,.2);
            text-transform:uppercase;letter-spacing:.06em;font-weight:700">${badge}</span>` : ''}
    </div>`;
}

function ll(layer) {
    const p = layer.getLatLng ? layer.getLatLng() : layer.getBounds().getCenter();
    return `${p.lat.toFixed(4)}, ${p.lng.toFixed(4)}`;
}

// ── 1. Boundary ─────────────────────────────────────────────────────
async function loadBoundary() {
    const d = await (await fetch(FILES.boundary)).json();
    const gj = L.geoJSON(d, {
        style: () => ({ color:C.boundary, weight:2, opacity:.8, fillOpacity:0, dashArray:'8 4' }),
        onEachFeature: (f, ly) => {
            const p = f.properties;
            ly.bindPopup(popup('🗺️', p.NAME_1||'DIY', p.TYPE_1, p.ENGTYPE_1));
        },
    }).addTo(layers.boundary);
    boundaryBounds = gj.getBounds();
}

// ── 2. Kampus ───────────────────────────────────────────────────────
async function loadKampus() {
    const d = await (await fetch(FILES.kampus)).json();
    document.getElementById('stat-kampus').textContent = d.features.length;

    L.geoJSON(d, {
        pointToLayer: (f, latlng) => L.circleMarker(latlng, {
            radius:7, fillColor:C.kampus, color:C.kampus,
            weight:2, opacity:.9, fillOpacity:.85,
        }),
        onEachFeature: (f, ly) => {
            const p = f.properties;
            const t = (p.amenity||'university');
            ly.bindPopup(popup('🎓', p.name||'Kampus', `📍 ${ll(ly)}`, t));
            ly.on('mouseover', function(){ this.setStyle({radius:10,weight:3,fillOpacity:1}); });
            ly.on('mouseout',  function(){ this.setStyle({radius:7,weight:2,fillOpacity:.85}); });
        },
    }).addTo(layers.kampus);
}

// ── 3. Residensial + Heatmap ────────────────────────────────────────
async function loadResidensial() {
    const d = await (await fetch(FILES.resident)).json();
    document.getElementById('stat-residensial').textContent = d.features.length;

    const heatPts = [];

    L.geoJSON(d, {
        style: (f) => {
            const h = (f.properties.name||'').length;
            const clr = (h % 5) > 2 ? C.kosHigh : C.kosLow;
            return { fillColor:clr, color:clr, weight:.5, opacity:.6, fillOpacity:.45 };
        },
        onEachFeature: (f, ly) => {
            ly.bindPopup(popup('🏘️', f.properties.name||'Area Kos', f.properties.cluster||'', 'Residensial'));
            const c = ly.getBounds().getCenter();
            heatPts.push([c.lat, c.lng, .6]);
        },
    }).addTo(layers.residensial);

    if (heatPts.length && L.heatLayer) {
        L.heatLayer(heatPts, {
            radius:25, blur:20, maxZoom:16, max:1,
            gradient:{ .2:'#3b82f6', .4:'#8b5cf6', .6:'#ec4899', .8:'#f97316', 1:'#ef4444' },
        }).addTo(layers.heatmap);
    }
}

// ── 4. Jalan & Halte ────────────────────────────────────────────────
async function loadJalanHalte() {
    const d = await (await fetch(FILES.jalhalte)).json();
    let nH=0, nJ=0;

    d.features.forEach(f => {
        const p = f.properties, g = f.geometry.type;

        if (g==='Point' && (p.amenity==='bus_stop' || (p.name||'').toLowerCase().includes('halte'))) {
            nH++;
            const [lng,lat] = f.geometry.coordinates;

            L.circleMarker([lat,lng], {
                radius:5, fillColor:C.halte, color:'#16a34a',
                weight:2, opacity:.9, fillOpacity:.9,
            }).bindPopup(popup('🚌', p.name||'Halte', `Trans Jogja · ${lat.toFixed(4)}, ${lng.toFixed(4)}`, 'Bus Stop'))
              .on('mouseover', function(){ this.setStyle({radius:8,weight:3,fillOpacity:1}); })
              .on('mouseout',  function(){ this.setStyle({radius:5,weight:2,fillOpacity:.9}); })
              .addTo(layers.halte);

            L.circle([lat,lng], {
                radius:BUFFER, color:C.buffer, weight:1, opacity:.25,
                fillColor:C.buffer, fillOpacity:.06, dashArray:'4 3',
            }).addTo(layers.buffer);

        } else if (g==='LineString'||g==='MultiLineString') {
            nJ++;
            L.geoJSON(f, {
                style:()=>({ color:C.road, weight:1.5, opacity:.45 }),
                onEachFeature:(feat,ly)=> ly.bindPopup(popup('🛣️', feat.properties.name||'Jalan','','Road')),
            }).addTo(layers.jalan);
        }
    });

    document.getElementById('stat-halte').textContent = nH;
    document.getElementById('stat-jalan').textContent = nJ;
}

// ── Sidebar layer buttons (generated from LAYER_DEFS) ───────────────
function buildLayerButtons() {
    const list = document.getElementById('layer-list');

    LAYER_DEFS.forEach(d => {
        const btn = document.createElement('button');
        btn.dataset.layer = d.id;
        btn.dataset.active = d.on ? 'true' : 'false';
        btn.className = 'layer-btn w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-[12.5px] font-semibold cursor-pointer select-none';
        setButtonStyle(btn, d.on, d.color);

        btn.innerHTML = `
            <span class="dot w-2.5 h-2.5 rounded-full flex-shrink-0" style="background:${d.on?d.color:'#334155'};box-shadow:${d.on?`0 0 8px ${d.color}40`:'none'}"></span>
            <span class="flex-1 text-left">${d.label}</span>
            <svg class="chk w-3.5 h-3.5 ${d.on?'opacity-50':'opacity-0'}" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5"><path d="M5 13l4 4L19 7"/></svg>
        `;

        btn.addEventListener('click', () => toggleLayer(btn, d));
        list.appendChild(btn);
    });
}

function toggleLayer(btn, def) {
    const on = btn.dataset.active === 'true';
    if (on) { map.removeLayer(layers[def.id]); btn.dataset.active='false'; }
    else    { map.addLayer(layers[def.id]);    btn.dataset.active='true'; }
    setButtonStyle(btn, !on, def.color);
}

function setButtonStyle(btn, on, clr) {
    if (on) {
        btn.style.background = hexToRgba(clr, .12);
        btn.style.border = `1px solid ${hexToRgba(clr, .2)}`;
        btn.style.color = clr;
    } else {
        btn.style.background = 'rgba(255,255,255,.02)';
        btn.style.border = '1px solid rgba(255,255,255,.05)';
        btn.style.color = '#475569';
    }
    const dot = btn.querySelector('.dot');
    if (dot) { dot.style.background = on ? clr : '#334155'; dot.style.boxShadow = on ? `0 0 8px ${clr}40` : 'none'; }
    const chk = btn.querySelector('.chk');
    if (chk) { chk.style.opacity = on ? '.5' : '0'; }
}

function hexToRgba(hex, a) {
    const r=parseInt(hex.slice(1,3),16), g=parseInt(hex.slice(3,5),16), b=parseInt(hex.slice(5,7),16);
    return `rgba(${r},${g},${b},${a})`;
}

// ── Mobile toggle ───────────────────────────────────────────────────
function setupMobile() {
    const sb = document.getElementById('sidebar');
    const tg = document.getElementById('sidebar-toggle');
    if (!tg||!sb) return;
    if (window.innerWidth < 768) sb.classList.add('hidden');
    tg.addEventListener('click', () => sb.classList.toggle('hidden'));
}

// ── Loader ──────────────────────────────────────────────────────────
function hideLoader() {
    const el = document.getElementById('loader');
    if (el) { el.style.opacity='0'; setTimeout(()=>el.remove(), 700); }
}

// ── Init ────────────────────────────────────────────────────────────
async function init() {
    buildLayerButtons();
    try { await Promise.all([loadBoundary(), loadKampus(), loadResidensial(), loadJalanHalte()]); }
    catch(e) { console.error('Load error:', e); }

    setupMobile();
    hideLoader();

    // Fit map to boundary, then smooth fly-to center
    if (boundaryBounds) {
        map.fitBounds(boundaryBounds, { padding:[20,20], maxZoom:12 });
        setTimeout(() => map.flyTo(YOGYA, Z_FINAL, { duration:2, easeLinearity:.25 }), 800);
    } else {
        map.flyTo(YOGYA, Z_FINAL, { duration:2, easeLinearity:.25 });
    }
}

init();
