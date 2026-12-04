#!/usr/bin/env python3
"""Rebuild all static pages from data/global_poles_750_600.csv.

Mirrors the Baltica Precambrian Poles architecture: source data lives in
data/, HTML is generated output, and GitHub Actions reruns this script
after any data change.

Run: python3 scripts/rebuild.py
"""
from __future__ import annotations

import csv
import html
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data" / "global_poles_750_600.csv"
PAGES = ROOT / "pages"
ASSESS = ROOT / "pole_assessments"
ASSETS = ROOT / "assets"

CSS = """
:root { --navy:#213952; --blue:#2563eb; --light:#f8fafc; --line:#e5e7eb;
        --muted:#64748b; --card:#fff; --chip:#eef2ff; }
* { box-sizing:border-box; }
body { margin:0; background:#f6f7fb; color:#0f172a;
       font-family:Inter,"Segoe UI",Roboto,"Helvetica Neue","PingFang SC",sans-serif;
       font-size:16px; line-height:1.45; }
a { color:#06c; }
code { background:#f1f5f9; padding:2px 5px; border-radius:5px;
       font-family:ui-monospace,Menlo,Consolas,monospace; font-size:.95em; }
.site-shell { display:grid; grid-template-columns:280px minmax(0,1fr); min-height:100vh; }
.sidebar { position:sticky; top:0; align-self:start; height:100vh; overflow:auto;
           background:#fff; border-right:1px solid var(--line); padding:26px 20px; }
.logo { display:block; text-decoration:none; color:#1e3a8a; font-weight:900;
        letter-spacing:.02em; line-height:1.12; font-size:19px; margin-bottom:26px; }
.nav a { display:block; color:#0f172a; text-decoration:none; border-radius:10px;
         padding:10px 12px; font-weight:650; }
.nav a:hover { background:#eff6ff; color:#1d4ed8; }
.nav a.active { background:#dbeafe; color:#1d4ed8; font-weight:800; }
.nav-note { font-size:12px; color:#64748b; margin:18px 12px 0; line-height:1.4; }
.content { min-width:0; }
.hero { background:#fff; padding:38px 4vw 24px; border-bottom:1px solid var(--line); }
.hero h1 { font-size:38px; margin:0 0 12px; letter-spacing:-.03em; }
.hero p { color:#475569; font-size:17px; max-width:900px; margin:0; }
.container { max-width:1280px; margin:0 auto; padding:30px 4vw 70px; }
.card { background:#fff; border-radius:18px; padding:26px; margin:22px 0;
        box-shadow:0 8px 28px rgba(15,23,42,.07); }
.card h2 { margin-top:0; font-size:26px; letter-spacing:-.02em; }
.grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(215px,1fr)); gap:14px; margin-top:16px; }
.info { background:#f8fafc; border:1px solid #dbe1ea; border-radius:12px; padding:16px; }
.label { font-weight:800; color:#334155; margin-bottom:6px; }
.small { font-size:13px; color:var(--muted); }
.button-row { display:flex; flex-wrap:wrap; gap:10px; margin-top:18px; }
.button { display:inline-block; text-decoration:none; background:#2563eb; color:#fff;
          font-weight:800; padding:11px 15px; border-radius:10px; }
.button.secondary { background:#e0ecff; color:#1d4ed8; }
.table-wrap { overflow:auto; border:1px solid #dbe1ea; border-radius:12px; }
table { border-collapse:collapse; width:100%; font-size:13px; }
th { background:#eef3fa; text-align:left; padding:11px 9px; position:sticky; top:0; white-space:nowrap; }
td { padding:10px 9px; border-top:1px solid #e2e8f0; vertical-align:top; }
td.nowrap { white-space:nowrap; }
tr:hover { background:#f8fbff; }
.badge { display:inline-block; padding:3px 9px; border-radius:999px; font-weight:800; font-size:12px; }
.grade-a { background:#d6f7df; color:#085b20; }
.grade-b { background:#dbeafe; color:#123f8c; }
input { width:100%; box-sizing:border-box; padding:12px 14px; border:1px solid #cbd5e1;
        border-radius:12px; font-size:16px; margin-bottom:14px; }
.note-box { border-left:5px solid var(--blue); background:#eff6ff; padding:15px 18px; margin:16px 0; }
.warn { border-left-color:#f59e0b; background:#fff7ed; }
.toolbar { display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin:14px 0; }
.toolbar button, .toolbar select { padding:8px 12px; border:1px solid #cbd5e1; border-radius:9px;
  background:#fff; color:#0f172a; font-size:13px; cursor:pointer; }
.toolbar button.active { background:#1d4ed8; color:#fff; border-color:#1d4ed8; }
.toolbar label { font-size:13px; font-weight:700; color:#334155; }
.toolbar input[type=range] { width:170px; margin:0; padding:0; }
.legend { display:grid; grid-template-columns:repeat(auto-fill,minmax(175px,1fr)); gap:6px 14px; margin-top:14px; }
.legend-item { display:flex; align-items:center; gap:7px; font-size:12px; color:#334155; }
.swatch { width:13px; height:13px; border-radius:3px; display:inline-block; flex:none; border:1px solid rgba(15,23,42,.2); }
#map { position:relative; }
#map svg { cursor:grab; touch-action:none; }
#map svg.dragging { cursor:grabbing; }
.map-help { font-size:12px; color:#475569; background:#f8fafc; border:1px solid #e2e8f0;
  border-radius:10px; padding:10px 14px; margin:12px 0 0; }
.map-help b { color:#0f172a; }
@media(max-width:900px) { .site-shell{display:block} .sidebar{position:relative;height:auto;
  border-right:0;border-bottom:1px solid var(--line)} .hero h1{font-size:30px} }
"""


def esc(v: str | float | None) -> str:
    return html.escape(str(v or ""))


def json_for_js(obj: object) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def load() -> list[dict]:
    with CSV.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        assert len(r) == 27 and None not in r, f"column misalignment: {r.get('Code')}"
        assert 580 <= float(r["Age_Ma"]) <= 770, f"age outside window+anchors: {r['Code']}"
    return rows


def shell(title: str, body: str, active: str = "") -> str:
    nav = [
        ("index.html", "Home / overview", "home"),
        ("pages/pole_compilation.html", "Pole compilation", "compilation"),
        ("pages/interactive_pole_map.html", "Interactive pole map", "map"),
        ("pages/paleolatitude.html", "Paleolatitude through time", "paleolat"),
        ("pages/revisions_and_additions.html", "Revisions and additions", "revisions"),
        ("pole_assessments/index.html", "Pole assessments", "assessments"),
        ("pages/resources.html", "Resources", "resources"),
    ]
    links = "".join(
        f'<a href="{h}"{" class=\'active\'" if key == active else ""}>{esc(t)}</a>'
        for h, t, key in nav
    )
    prefix = "" if active == "home" else "../"
    links = links.replace('href="pages/', f'href="{prefix}pages/').replace(
        'href="pole_assessments/', f'href="{prefix}pole_assessments/'
    )
    links = links.replace('href="index.html"', f'href="{prefix}index.html"')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><style>{CSS}</style></head><body>
<div class="site-shell"><aside class="sidebar">
<a class="logo" href="{prefix}index.html">GLOBAL 750–600 Ma<br>PALEOMAGNETIC POLES<span class="small">Core window + boundary anchors</span></a>
<nav class="nav">{links}</nav>
<p class="nav-note">Scientific inputs stay in <code>data/</code>. HTML is generated output; rebuild with <code>scripts/rebuild.py</code>.</p>
</aside><main class="content">{body}</main></div></body></html>
"""


def hero(h1: str, p: str) -> str:
    return f'<header class="hero"><h1>{esc(h1)}</h1><p>{esc(p)}</p></header>'


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print("wrote", path.relative_to(ROOT))


def grade_badge(g: str) -> str:
    cls = "grade-a" if g == "A" else "grade-b" if g == "B" else "grade-c"
    return f'<span class="badge {cls}">{esc(g)}</span>'


def build_index(rows: list[dict]) -> None:
    blocks = Counter(r["Block"] for r in rows)
    grades = Counter(r["Grade"] for r in rows)
    block_html = "".join(
        f'<div class="info"><div class="label">{esc(b)}</div><div class="value">{n} poles</div></div>'
        for b, n in blocks.most_common()
    )
    body = hero(
        "Global 750–600 Ma Paleomagnetic Pole Compilation",
        "A database-linked working resource for Neoproterozoic (Tonian–Ediacaran) paleomagnetic poles. "
        "Built from an audited master table and two curated craton-scale compilations; every row preserves "
        "its source record and quality assessment.",
    ) + f"""<div class="container">
<section class="card"><h2>Overview</h2>
<p>This compilation covers a nominal 150 Myr window spanning the Sturtian and Marinoan glaciations "
"and the rise of the Ediacaran biota — the interval most relevant to tests of true polar wander and "
"supercontinent reconstruction. It is a <b>living, non-exhaustive</b> working database: the current "
"release contains {len(rows)} audited poles from {len(blocks)} blocks, including explicitly labelled "
"boundary anchors at the Tonian and Ediacaran ends.</p>
<div class="grid">
  <div class="info"><div class="label">Poles</div><div class="value">{len(rows)}</div></div>
  <div class="info"><div class="label">Blocks</div><div class="value">{len(blocks)}</div></div>
  <div class="info"><div class="label">Core window</div><div class="value">750–600 Ma</div></div>
  <div class="info"><div class="label">With anchors</div><div class="value">762–590 Ma</div></div>
  <div class="info"><div class="label">Grade A / B</div><div class="value">{grades['A']} / {grades['B']}</div></div>
</div>
<div class="button-row">
<a class="button secondary" href="pages/pole_compilation.html">Open pole compilation</a>
<a class="button secondary" href="pages/interactive_pole_map.html">Open interactive map</a>
<a class="button secondary" href="pages/paleolatitude.html">Open paleolatitude figure</a>
</div></section>
<section class="card"><h2>Block coverage</h2><div class="grid">{block_html}</div></section>
<section class="card"><h2>Data provenance</h2>
<p>Poles are transcribed from three audited one-hand sources:</p>
<ul>
<li><b>User master table</b> — <code>全球板块古地磁极数据表_1300-200Ma_Q-R筛选.xlsx</code>, sheet <code>1300-541Ma_前寒武</code> (Q/R dual scoring).</li>
<li><b>Baltica Precambrian Poles</b> — <code>seg-lab-helsinki/Baltica_Precambrian_Poles</code> (A/B/C+ workshop grades).</li>
<li><b>Laurentia Precambrian Poles</b> — <code>swanson-hysell-group/2026_Laurentia_Precambrian_poles</code> (Nordic 71-column format with Q(7)/Rsum/Grade).</li>
</ul>
<p class="small">All coordinates, ages and scores come from source fields. Where a source gives no Q/R subscores, the field is marked “—” rather than invented.</p>
</section>
<section class="card"><h2>Quality rating</h2>
<p><b>Grade A</b> poles satisfy the full set of reliability criteria in their source compilation. <b>Grade B</b> poles are retained as likely useful but lack one or more criteria. Q (Van der Voo 1990) and R (Meert et al. 2020) are recorded where available. A pole is not automatically comparable across compilations — check the assessment note before use.</p>
<div class="note-box warn"><b>Window caveat.</b> Coverage is uneven. Baltica has no reliable pole between 848 Ma and 680 Ma. Seven poles carry an explicit <code>Window_role</code> of <i>upper</i> or <i>lower anchor</i> and lie outside the nominal 750–600 Ma core (590–592 Ma and 751–762 Ma); they are tagged, not blended into the core. The 720 Ma LTM2 pole (G750-13) is inside the core but has no Nordic A grade and no Q/R subscores in the source. Do not interpolate across gaps to force an APWP fit. The interactive map adds GPlates plate IDs and a model-based reconstruction mode; reported pole coordinates are never replaced by model coordinates.</div>
</section></div>"""
    write(ROOT / "index.html", shell("Global 750–600 Ma Poles — Overview", body, "home"))


def build_compilation(rows: list[dict]) -> None:
    trs = []
    for r in rows:
        code = esc(r["Code"])
        trs.append(f"""<tr>
<td class="nowrap"><a href="../pole_assessments/{code}.html">{code}</a></td>
<td class="nowrap">{esc(r['Block'])}</td>
<td class="unit">{esc(r['Unit'])}</td>
<td class="nowrap">{esc(r['Age_Ma'])}</td>
<td class="nowrap">{esc(r['Plate_ID'])}</td>
<td>{esc(r['Plate_Name'])}</td>
<td class="nowrap">{esc(r['PLAT'])}</td>
<td class="nowrap">{esc(r['PLONG'])}</td>
<td class="nowrap">{esc(r['A95'])}</td>
<td class="nowrap">{esc(r['Q'])}</td>
<td class="nowrap">{esc(r['R'])}</td>
<td>{grade_badge(r['Grade'])}</td>
<td class="nowrap">{esc(r['Window_role'])}</td>
<td class="ref">{esc(r['Reference'])}</td>
</tr>""")
    body = hero("Pole compilation", "Searchable table of all audited poles. Click a code for its assessment note.") + f"""<div class="container">
<section class="card"><h2>Current compilation ({len(rows)} poles)</h2>
<label class="sr-only" for="q">Search</label>
<input id="q" type="search" placeholder="Filter by block, unit, age or reference…">
<div class="table-wrap"><table id="tbl"><thead><tr>
<th>Code</th><th>Block</th><th>Unit</th><th>Age Ma</th><th>Plate ID</th><th>Plate name</th>
<th>PLAT</th><th>PLONG</th><th>A95</th><th>Q</th><th>R</th><th>Grade</th><th>Window role</th><th>Reference</th>
</tr></thead><tbody>{''.join(trs)}</tbody></table></div>
<p class="small" id="count">Showing {len(rows)} of {len(rows)} poles.</p>
</section></div>
<script>
const q=document.getElementById('q'),tb=document.querySelector('#tbl tbody'),cnt=document.getElementById('count');
function filter(){{const s=q.value.toLowerCase();let n=0;
for(const tr of tb.rows){{const hit=tr.textContent.toLowerCase().includes(s);tr.style.display=hit?'':'none';if(hit)n++;}}
cnt.textContent=`Showing ${{n}} of ${{tb.rows.length}} poles.`;}}
q.addEventListener('input',filter);
</script>"""
    write(PAGES / "pole_compilation.html", shell("Pole compilation", body, "compilation"))


def build_map(rows: list[dict]) -> None:
    plate_data = {
        s: json.loads((ASSETS / f"plates_{s}.json").read_text(encoding="utf-8"))
        for s in ("90E", "90W")
    }
    pole_data = {
        s: json.loads((ASSETS / f"poles_{s}.json").read_text(encoding="utf-8"))
        for s in ("90E", "90W")
    }
    coast_data = {
        s: json.loads((ASSETS / f"coastlines_{s}.json").read_text(encoding="utf-8"))
        for s in ("90E", "90W")
    }
    palette = json.loads((ASSETS / "plate_palette.json").read_text(encoding="utf-8"))
    plate_js = json_for_js(plate_data)
    pole_js = json_for_js(pole_data)
    coast_js = json_for_js(coast_data)
    palette_js = json_for_js(palette)

    body = hero(
        "Interactive pole map",
        "Global plate polygons and paleomagnetic poles in one reference frame. "
        "Global plate polygons, reconstructed continental outlines and paleomagnetic poles "
        "in one reference frame. Each pole carries the GPlates plate ID of its block; "
        "pole, plate and coastline colours match.",
    ) + f"""<div class="container">
<section class="card"><h2>Plate reconstruction view</h2>
<div class="toolbar">
  <button id="modeRecon" class="active">Reconstruction + plates</button>
  <button id="modeReported">Reported coordinates</button>
  <button class="scen" data-s="90E">90°E model</button>
  <button class="scen active" data-s="90W">90°W model</button>
  <label for="age">Snapshot <input id="age" type="range" min="0" max="0" value="0"></label>
  <b id="ageLabel" class="nowrap">720 Ma</b>
</div>
<div class="toolbar">
  <button id="toggleCoast" class="active">陆块边界 Coastlines</button>
  <button id="viewReset">Reset view</button>
  <button id="viewPoles">Fit poles</button>
  <button id="viewNorth">North pole</button>
  <button id="viewSouth">South pole</button>
  <button id="zoomIn">Zoom +</button>
  <button id="zoomOut">Zoom −</button>
  <span id="viewLabel" class="small nowrap">center 40°E · 15°N</span>
</div>
<div id="map" style="width:100%;max-width:900px;margin:0 auto"></div>
<p class="map-help"><b>操作：</b>在球面上按住鼠标左键<b>拖动</b>即可旋转到任意视角（上下左右均可）；
<b>滚轮</b>缩放；触屏单指拖动、双指缩放。点击极点或陆块查看信息。
按钮可复位、聚焦全部极点、直接看南北极或缩放。</p>
<div id="legend" class="legend"></div>
<div class="note-box"><b>Frame rule.</b> Reconstruction mode rotates each pole with the finite
rotation of its assigned plate ID to the selected snapshot, then draws the GPlates plate polygons
at that same age. Only poles assigned to that snapshot are shown. Reported mode shows every pole
at its original PLAT/PLONG with no plate polygons: reported paleomagnetic coordinates are tied to
present-day sampling sites and must not be overlaid directly on a paleogeographic reconstruction.</div>
<div class="note-box warn"><b>Model &amp; coastline coverage.</b> Plate polygons, rotations and
continental outlines (coastlines / craton boundaries) come from the supplementary GPlates project
of <a href="https://doi.org/10.1016/j.earscirev.2023.104336">Li, Liu &amp; Ernst (2023)</a>,
<i>Earth-Science Reviews</i> 238:104336, the 2000–540 Ma full-plate model. The source
<code>Continental_outlines.shp</code> has only 58–59 valid outlines at 650–750 Ma and ~192 at
590–600 Ma: gaps in the early snapshots are real data gaps, not missing drawing. Poles older than
750 Ma are clamped to the 750 Ma snapshot because the model has no resolved continental topologies
older than that; their reported ages remain unchanged in the table.</div>
</section></div>
<script src="https://cdn.jsdelivr.net/npm/d3@7"></script>
<script>
const PLATES={plate_js};
const POLES={pole_js};
const COASTS={coast_js};
const PALETTE={palette_js};
const W=860,H=520,R=228;
const svg=d3.select('#map').append('svg').attr('viewBox',`0 0 ${{W}} ${{H}}`).style('max-width','100%');
const g=svg.append('g');
const base=g.append('g'), plateLayer=g.append('g'), coastLayer=g.append('g'),
      labelLayer=g.append('g'), poleLayer=g.append('g');
const proj=d3.geoOrthographic().translate([W/2,H/2]).scale(R).rotate([-40,-15]);
const path=d3.geoPath(proj);
const graticule=d3.geoGraticule10();
const sphere={{type:'Sphere'}};
base.append('path').datum(sphere).attr('d',path).attr('fill','#f8fafc').attr('stroke','#94a3b8');
base.append('path').datum(graticule).attr('d',path).attr('fill','none').attr('stroke','#cbd5e1').attr('stroke-width',.6);
const tip=d3.select('#map').append('div').style('position','absolute')
  .style('background','#0f172a').style('color','#fff').style('padding','8px 10px')
  .style('border-radius','8px').style('font-size','12px').style('opacity',0)
  .style('pointer-events','none').style('z-index',5);
let scenario='90W', mode='recon', ageIdx=0, showCoast=true, pinch=null;
const ages=()=>Object.keys(PLATES[scenario].ages).sort((a,b)=>parseFloat(a)-parseFloat(b));
const curAge=()=>ages()[ageIdx];
const lon180=l=>((l+180)%360+360)%360-180;
function xy(lon,lat){{return proj([lon180(lon),lat]);}}
function shown(lon,lat){{
  const p=xy(lon,lat); if(!p)return false;
  const dx=p[0]-W/2,dy=p[1]-H/2;return dx*dx+dy*dy<=R*R;
}}
function coords(d){{return mode==='recon'?[d.recon_lon,d.recon_lat]:[d.orig_lon,d.orig_lat];}}
function activePoles(){{
  const all=POLES[scenario].poles;
  return mode==='recon'?all.filter(p=>String(p.recon_age)===curAge()):all;
}}
function activeFeatures(){{
  if(mode!=='recon')return [];
  const fc=PLATES[scenario].ages[curAge()];
  return fc?fc.features:[];
}}
function activeCoasts(){{
  if(mode!=='recon'||!showCoast)return [];
  const fc=COASTS[scenario].ages[curAge()];
  return fc?fc.features:[];
}}
function showTip(html,ev){{
  tip.style('opacity',1).html(html)
    .style('left',(ev.clientX-d3.select('#map').node().getBoundingClientRect().left+14)+'px')
    .style('top',(ev.clientY-d3.select('#map').node().getBoundingClientRect().top+14)+'px');
}}
function poleHtml(d){{
  const c=coords(d);
  return `<b>${{d.code}}</b> ${{d.unit}}<br>${{d.block}} · ${{d.age}} Ma · ${{d.role}}<br>`+
    `Plate ID <b>${{d.plate_id}}</b> — ${{d.plate_name}}<br>`+
    `${{mode==='recon'?'Reconstructed':'Reported'}}: ${{c[1].toFixed(1)}}° / ${{c[0].toFixed(1)}}°E<br>`+
    `A95 ${{d.a95??'—'}} · Q ${{d.q}} · R ${{d.r}} · Grade ${{d.grade}}`;
}}
function plateHtml(f){{
  const p=f.properties;
  return `<b>Plate ${{p.plate_id}}</b> ${{p.plate_name||'unnamed'}}<br>`+
    `${{p.kind==='oceanic'?'Oceanic':'Continental'}} · ${{curAge()}} Ma`;
}}
function coastHtml(f){{
  const p=f.properties;
  return `<b>${{p.name||'unnamed block'}}</b><br>Plate ID <b>${{p.plate_id}}</b>`+
    `${{p.has_pole?' · has compilation pole':''}}<br>Reconstructed coastline · ${{curAge()}} Ma`;
}}
function viewLabel(){{
  const r=proj.rotate();
  document.getElementById('viewLabel').textContent=
    `center ${{lon180(-r[0]).toFixed(0)}}°E · ${{(-r[1]).toFixed(0)}}°N · scale ${{proj.scale().toFixed(0)}}`;
}}
function focus(){{
  const ps=activePoles(); if(!ps.length)return;
  let x=0,y=0,la=0;
  ps.forEach(p=>{{const c=coords(p),r=c[0]*Math.PI/180;x+=Math.cos(r);y+=Math.sin(r);la+=c[1];}});
  const lon=Math.atan2(y,x)*180/Math.PI, lat=la/ps.length;
  proj.rotate([-lon,-lat]); viewLabel();
}}
function setView(lon,lat,scale){{proj.rotate([-lon,-lat]); if(scale)proj.scale(scale); viewLabel(); render();}}
function render(){{
  base.selectAll('path').attr('d',path);
  const feats=activeFeatures();
  const plates=plateLayer.selectAll('.plate').data(feats,d=>d.properties.FEATURE_ID||d.properties.plate_id);
  plates.exit().remove();
  plates.enter().append('path').attr('class','plate').merge(plates)
    .attr('d',path)
    .attr('fill',d=>d.properties.kind==='oceanic'?'#e2e8f0':d.properties.color)
    .attr('fill-opacity',d=>d.properties.kind==='oceanic'?.22:.28)
    .attr('stroke',d=>d.properties.kind==='oceanic'?'#cbd5e1':d.properties.color)
    .attr('stroke-opacity',d=>d.properties.kind==='oceanic'?.7:1)
    .attr('stroke-width',d=>d.properties.has_pole?1.6:.6)
    .on('mouseover',(ev,d)=>showTip(plateHtml(d),ev))
    .on('mouseout',()=>tip.style('opacity',0));
  const coasts=activeCoasts();
  const coastPaths=coastLayer.selectAll('.coast').data(coasts,d=>
    `${{d.properties.plate_id}}|${{d.properties.name}}|${{curAge()}}`);
  coastPaths.exit().remove();
  coastPaths.enter().append('path').attr('class','coast').attr('fill','none')
    .attr('stroke-linejoin','round').attr('stroke-linecap','round')
    .on('mouseover',(ev,d)=>showTip(coastHtml(d),ev))
    .on('mouseout',()=>tip.style('opacity',0)).merge(coastPaths)
    .attr('d',path)
    .attr('stroke',d=>d.properties.color)
    .attr('stroke-width',d=>d.properties.has_pole?1.5:1)
    .attr('stroke-opacity',d=>d.properties.has_pole?.95:.8);
  const poleIds=new Set(POLES[scenario].poles.map(p=>p.plate_id));
  const labelData=feats.filter(f=>poleIds.has(f.properties.plate_id));
  const labels=labelLayer.selectAll('.plate-label').data(labelData,d=>d.properties.FEATURE_ID||d.properties.plate_id);
  labels.exit().remove();
  labels.enter().append('text').attr('class','plate-label')
    .attr('font-size',11).attr('font-weight',800).attr('text-anchor','middle')
    .attr('paint-order','stroke').attr('stroke','#fff').attr('stroke-width',3)
    .attr('fill','#0f172a').merge(labels)
    .attr('x',d=>{{const c=d3.geoCentroid(d);const p=proj(c);return p?p[0]:-100;}})
    .attr('y',d=>{{const c=d3.geoCentroid(d);const p=proj(c);return p?p[1]-7:-100;}})
    .attr('display',d=>{{const r=proj.rotate(),view=[-r[0],-r[1]];
      return d3.geoDistance(d3.geoCentroid(d),view)<Math.PI/2?'':'none';}})
    .text(d=>d.properties.plate_id);
  const ps=activePoles();
  const nodes=poleLayer.selectAll('.pole').data(ps,d=>d.code);
  nodes.exit().remove();
  nodes.enter().append('circle').attr('class','pole').attr('r',7)
    .attr('stroke','#fff').attr('stroke-width',1.4).attr('cursor','pointer').merge(nodes)
    .attr('fill',d=>d.color)
    .attr('cx',d=>{{const c=coords(d),p=xy(c[0],c[1]);return p?p[0]:-100;}})
    .attr('cy',d=>{{const c=coords(d),p=xy(c[0],c[1]);return p?p[1]:-100;}})
    .attr('display',d=>{{const c=coords(d);return shown(c[0],c[1])?'':'none';}})
    .on('mouseover',(ev,d)=>showTip(poleHtml(d),ev))
    .on('mouseout',()=>tip.style('opacity',0));
  drawLegend();
}}
function drawLegend(){{
  const items=new Map();
  if(mode==='recon'){{
    activeFeatures().forEach(f=>{{const p=f.properties;
      if(!items.has(p.plate_id))items.set(p.plate_id,{{name:p.plate_name||'unnamed',color:p.color}});}});
  }} else {{
    activePoles().forEach(p=>items.set(p.plate_id,{{name:p.plate_name,color:p.color}}));
  }}
  const sorted=[...items.entries()].sort((a,b)=>parseInt(a[0])-parseInt(b[0]));
  document.getElementById('legend').innerHTML=sorted.map(([id,v])=>
    `<span class="legend-item"><i class="swatch" style="background:${{v.color}}"></i>`+
    `<b>${{id}}</b> ${{v.name}}</span>`).join('');
}}
function sync(){{
  const aa=ages();
  const slider=document.getElementById('age');
  slider.max=aa.length-1; slider.value=ageIdx;
  document.getElementById('ageLabel').textContent=aa[ageIdx]+' Ma';
  viewLabel(); render();
}}
function setMode(m){{
  mode=m;
  document.getElementById('modeRecon').classList.toggle('active',m==='recon');
  document.getElementById('modeReported').classList.toggle('active',m==='reported');
  document.querySelectorAll('.scen').forEach(b=>b.disabled=m!=='recon');
  document.getElementById('age').disabled=m!=='recon';
  focus(); sync();
}}
function setScenario(s){{
  scenario=s;
  document.querySelectorAll('.scen').forEach(b=>b.classList.toggle('active',b.dataset.s===s));
  const aa=ages(), i=aa.indexOf('720'); ageIdx=i>=0?i:aa.length-1;
  focus(); sync();
}}
document.getElementById('modeRecon').onclick=()=>setMode('recon');
document.getElementById('modeReported').onclick=()=>setMode('reported');
document.querySelectorAll('.scen').forEach(b=>b.onclick=()=>setScenario(b.dataset.s));
document.getElementById('age').oninput=function(){{ageIdx=+this.value;focus();sync();}};
document.getElementById('toggleCoast').onclick=function(){{
  showCoast=!showCoast; this.classList.toggle('active',showCoast); render();
}};
document.getElementById('viewReset').onclick=()=>setView(40,-15,R);
document.getElementById('viewPoles').onclick=()=>{{focus();render();}};
document.getElementById('viewNorth').onclick=()=>setView(0,90,R);
document.getElementById('viewSouth').onclick=()=>setView(0,-90,R);
document.getElementById('zoomIn').onclick=()=>setView(-proj.rotate()[0],-proj.rotate()[1],
  Math.min(proj.scale()*1.25,R*3));
document.getElementById('zoomOut').onclick=()=>setView(-proj.rotate()[0],-proj.rotate()[1],
  Math.max(proj.scale()/1.25,R*.55));
// Wheel zoom around the globe centre; d3.pointer is not needed for a centred globe.
svg.on('wheel',ev=>{{
  ev.preventDefault();
  const k=Math.exp(-ev.deltaY*.0012);
  proj.scale(Math.max(R*.55,Math.min(R*3,proj.scale()*k)));
  viewLabel(); render();
}});
// Drag: d3's ev.dx/ev.dy are *per-frame* deltas, so accumulate onto the
// current rotation. Adding them to a frozen start rotation makes it stick.
svg.call(d3.drag()
  .filter(ev=>!ev.touches||ev.touches.length<2)
  .on('start',()=>{{svg.classed('dragging',true);tip.style('opacity',0);}})
  .on('drag',ev=>{{const r=proj.rotate();
    proj.rotate([r[0]+ev.dx*.4,Math.max(-90,Math.min(90,r[1]-ev.dy*.4))]);
    viewLabel();render();}})
  .on('end',()=>svg.classed('dragging',false)));
// Pinch zoom on touch devices (two fingers).
svg.on('touchstart.pinch',ev=>{{
  if(ev.touches.length!==2)return;
  const [a,b]=ev.touches;
  pinch={{dist:Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY),scale:proj.scale()}};
}}).on('touchmove.pinch',ev=>{{
  if(!pinch||ev.touches.length!==2)return;
  ev.preventDefault();
  const [a,b]=ev.touches, d=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY);
  proj.scale(Math.max(R*.55,Math.min(R*3,pinch.scale*d/pinch.dist)));
  viewLabel();render();
}}).on('touchend.pinch',()=>{{pinch=null;}});
setScenario('90W');
</script>"""
    write(PAGES / "interactive_pole_map.html", shell("Interactive pole map", body, "map"))


def build_paleolat(rows: list[dict]) -> None:
    pts = sorted(
        [(float(r["Age_Ma"]), float(r["PLAT"]), r["Code"], r["Block"], r["Grade"],
          r["Plate_ID"], r["Plate_Name"], r["Window_role"]) for r in rows],
        key=lambda x: -x[0],
    )
    palette = json.loads((ASSETS / "plate_palette.json").read_text(encoding="utf-8"))
    blocks = sorted({p[3] for p in pts})
    controls = []
    for block in blocks:
        count = sum(p[3] == block for p in pts)
        controls.append(
            f'<label class="block-filter"><input type="checkbox" value="{esc(block)}" checked> '
            f'<span>{esc(block)}</span> <small>({count})</small></label>'
        )
    W, H = 900, 420
    x0, x1, y0, y1 = 70, W - 30, 30, H - 55
    agemin, agemax = 580, 770
    def sx(a): return x0 + (agemax - a) / (agemax - agemin) * (x1 - x0)
    def sy(l): return y0 + (90 - l) / 180 * (y1 - y0)
    svg = [f'<svg viewBox="0 0 {W} {H}" style="max-width:100%">']
    svg.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="#f8fafc" stroke="#cbd5e1"/>')
    for lat in (-60, -30, 0, 30, 60):
        y = sy(lat)
        svg.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="#e2e8f0"/>')
        svg.append(f'<text x="{x0-8}" y="{y+4:.1f}" text-anchor="end" font-size="11" fill="#64748b">{lat}</text>')
    for age in (590, 620, 650, 680, 710, 740, 770):
        x = sx(age)
        svg.append(f'<text x="{x:.1f}" y="{H-32}" text-anchor="middle" font-size="11" fill="#64748b">{age}</text>')
    svg.append('<g id="polePoints"></g></svg>')
    point_js = [
        f'{{"age":{age},"plat":{plat},"code":{json_for_js(code)},"block":{json_for_js(block)},'
        f'"grade":{json_for_js(grade)},"plate_id":{json_for_js(plate_id)},'
        f'"plate_name":{json_for_js(plate_name)},"role":{json_for_js(role)}}}'
        for age, plat, code, block, grade, plate_id, plate_name, role in pts
    ]
    legend = "".join(
        f'<span class="legend-item"><i style="background:{palette.get(pid, "#64748b")}"></i>'
        f'{esc(block)}</span>'
        for block in blocks
        for pid in [next(p[5] for p in pts if p[3] == block)]
    )
    body = hero("Paleolatitude through time", "Pole latitude (PLAT) versus nominal age, selectable by block. Colours follow the GPlates plate IDs; Grade A points are solid and Grade B points are hollow.") + f"""<div class="container"><section class="card">
<h2>Pole latitude vs age (<span id="visibleCount">{len(rows)}</span> / {len(rows)} poles)</h2>
<div class="toolbar"><button id="selectAllBlocks">Select all</button><button id="clearBlocks">Clear</button><span class="small">Choose one or more blocks:</span></div>
<div class="block-filters">{''.join(controls)}</div>
{''.join(svg)}
<div class="legend">{legend}<span class="legend-item"><i class="grade-a"></i>Grade A</span><span class="legend-item"><i class="grade-b"></i>Grade B</span></div>
<p class="small">Hover over a point for its code, block, age, pole latitude and window role.</p>
<div class="note-box warn">Pole latitude ≠ site latitude. For a site at (λs, φs), the predicted inclination is tan I = 2 tan λp where λp is the <i>site</i> paleolatitude — compute it from the pole and site coordinates, do not read it off this plot. Points outside 600–750 Ma are boundary anchors, tagged in the compilation table.</div>
</section></div>
<style>
.block-filters{{display:flex;flex-wrap:wrap;gap:8px 16px;margin:12px 0 18px;}}
.block-filter{{display:inline-flex;align-items:center;gap:5px;font-size:13px;cursor:pointer;}}
.block-filter small{{color:#64748b;}}
.legend-item i.grade-a{{border:2px solid #334155;}}
.legend-item i.grade-b{{background:#fff!important;border:2px solid #334155;}}
</style>
<script>
const PALEOLAT_POINTS=[{','.join(point_js)}];
const PALEOLAT_PALETTE={json_for_js(palette)};
const NS='http://www.w3.org/2000/svg';
const pointLayer=document.getElementById('polePoints');
const W=900,H=420,x0=70,x1=870,y0=30,y1=365,agemin=580,agemax=770;
const sx=a=>x0+(agemax-a)/(agemax-agemin)*(x1-x0);
const sy=l=>y0+(90-l)/180*(y1-y0);
const nodes=PALEOLAT_POINTS.map(p=>{{
  const c=document.createElementNS(NS,'circle');
  const color=PALEOLAT_PALETTE[p.plate_id]||'#64748b';
  c.setAttribute('cx',sx(p.age).toFixed(1));c.setAttribute('cy',sy(p.plat).toFixed(1));
  c.setAttribute('r','5.5');c.setAttribute('fill',p.grade==='A'?color:'#fff');
  c.setAttribute('stroke',color);c.setAttribute('stroke-width','2');c.setAttribute('cursor','help');
  const title=document.createElementNS(NS,'title');
  title.textContent=`${{p.code}} · ${{p.block}} · ${{p.age}} Ma · PLAT ${{p.plat}}° · Grade ${{p.grade}} · ${{p.role}}`;
  c.appendChild(title);c.addEventListener('mouseenter',()=>c.setAttribute('r','7.5'));
  c.addEventListener('mouseleave',()=>c.setAttribute('r','5.5'));
  pointLayer.appendChild(c);return {{p,c}};
}});
function updatePaleolat(){{
  const selected=new Set([...document.querySelectorAll('.block-filter input:checked')].map(x=>x.value));
  let n=0;nodes.forEach(({{p,c}})=>{{const show=selected.has(p.block);c.style.display=show?'':'none';if(show)n++;}});
  document.getElementById('visibleCount').textContent=n;
}}
document.querySelectorAll('.block-filter input').forEach(x=>x.addEventListener('change',updatePaleolat));
document.getElementById('selectAllBlocks').onclick=()=>{{document.querySelectorAll('.block-filter input').forEach(x=>x.checked=true);updatePaleolat();}};
document.getElementById('clearBlocks').onclick=()=>{{document.querySelectorAll('.block-filter input').forEach(x=>x.checked=false);updatePaleolat();}};
</script>"""
    write(PAGES / "paleolatitude.html", shell("Paleolatitude", body, "paleolat"))


def build_revisions(rows: list[dict]) -> None:
    body = hero("Revisions and additions", "Chronological record of source-database changes incorporated into this compilation.") + """<div class="container"><section class="card"><h2>Change log</h2>
<ul>
<li><b>2026-12-04 — initial release.</b> 12 poles, 6 blocks, 750–600 Ma. Sources: user master table, Baltica DB, Laurentia DB; duplicates merged (Egersund revised pole supersedes Walderhaug 2007; Franklin grand mean reconciled with master table).</li>
<li><b>2026-12-04 — data audit and top-up.</b> Added G750-13 (Liantuo Fm upper member / LTM2, 13.2°N/155.2°E, A95 5.3°, 720 Ma; Jing et al. 2015, DOI 10.1016/j.precamres.2015.07.007). Master table had excluded it because Evans et al. (2021) gave it no Nordic A grade; Q/R remain unscored rather than invented.</li>
<li><b>2026-12-04 — boundary anchors.</b> Added six poles already present in the master table but dropped by the strict 600–750 filter: G750-14 Malani (762 Ma), G750-15 Kitoi (758 Ma), G750-16 Mundine Well (755 Ma), G750-17 Chuar Group (751 Ma), G750-18 Bunyeroo (590 Ma), G750-19 Bull Arm (592 Ma). All carry an explicit <code>Window_role</code>; G750-03 LTM1 is re-tagged as an upper anchor and harmonised to the master-table 760 Ma.</li>
<li><b>2026-12-04 — primary-source correction.</b> G750-04 Nantuo age changed 645 → 636.3 ± 4.9 Ma and PLONG 165.9°E → 165.0°E against Zhang et al. (2013), J Asian Earth Sci 72:164–177, DOI 10.1016/j.jseaes.2012.11.022; the pole is the first Nantuo result to pass a strata-bound reversal test.</li>
<li><b>Screened but not added.</b> Kaijianqiao Fm (792.9 ± 5.5 Ma) and revised Gunbarrel LIP (ca. 780 Ma, Ding et al. 2025) lie above the anchor range; Ediacaran Doushantuo poles are younger than ~600 Ma. The unpublished thesis variant of LTM2 (15°N/157.3°E) is noted but not entered — only the peer-reviewed Jing et al. (2015) grand mean is used.</li>
<li><b>2026-12-04 — Shaat dike pole revised from the primary paper.</b> Replaced G750-02 with Swanson-Hysell et al. (2025), <i>Geology</i> 53:909–913, DOI 10.1130/G53450.1: 17.8°N / 110.1°E, A95 = 2.5°, K = 65.1, N = 51, 726.1 ± 0.4 Ma. The paper documents a positive reversal test, a positive conglomerate test and geomagnetic secular-variation averaging. The superseded Antonio et al. (2026) 20-dike result is retained in the assessment note. Q/R subscores are not given in the paper and remain unscored; Grade A is the compilation assessment, not a source-assigned Nordic grade.</li>
<li><b>2026-12-04 — plate-ID map upgrade.</b> Added GPlates plate IDs to all 19 poles from the Li et al. (2023) 2000–540 Ma full-plate model (90°E/90°W scenarios). The interactive map now draws global plate polygons at the selected snapshot, colours poles and plates by the same plate ID, and rotates poles into the reconstruction frame. Poles above 750 Ma are displayed at the 750 Ma snapshot because the model has no resolved continental topologies older than that; Kitoi (G750-15) is assigned to plate 101 because Siberia is not separated at 750 Ma in this model.</li>
<li><b>2026-12-04 — continental outlines &amp; view controls.</b> Added reconstructed coastlines / craton boundaries from the model's <code>Continental_outlines.shp</code> to the map: outlines share each plate's ID colour and carry a toggle. Fixed globe dragging (rotation now accumulates per frame instead of sticking at the start value) and added wheel/pinch zoom plus reset, fit-poles, north/south-pole and zoom buttons. Coastline coverage is sparse before 650 Ma (58–59 features) and denser at 590–600 Ma (~192); this reflects the published model, not a rendering fault.</li>
<li><b>Ongoing.</b> The Baltica and Laurentia source repositories are monitored weekly. The 2026-12-04 check hit the GitHub anonymous API quota without changing either baseline; no pole changes were inferred from commit messages alone.</li>
</ul>
<div class="note-box"><b>Duplicate policy.</b> When a pole appears in more than one source, the most recent recomputation from site-level VGPs wins. The superseded entry is kept in the assessment note with its coordinates so the change is traceable.</div>
</section></div>"""
    write(PAGES / "revisions_and_additions.html", shell("Revisions", body, "revisions"))


def build_resources(rows: list[dict]) -> None:
    body = hero("Resources", "Source databases, quality frameworks and tooling.") + """<div class="container">
<section class="card"><h2>Source databases</h2><ul>
<li><a href="https://seg-lab-helsinki.github.io/Baltica_Precambrian_Poles/index.html">Baltica Precambrian Poles</a> — Helsinki SEG lab; A/B/C+ grades; site-level working database.</li>
<li><a href="https://swanson-hysell-group.github.io/2026_Laurentia_Precambrian_poles/">Laurentia Precambrian Poles</a> — UC Berkeley; Nordic 71-column format, Q(7)/Rsum/Grade, MagIC sites, per-pole notebooks.</li>
</ul></section>
<section class="card"><h2>Quality frameworks</h2><ul>
<li>Van der Voo (1990) Q criteria — seven tests, Q≥4 commonly used as reliability threshold.</li>
<li>Meert et al. (2020) R criteria — revised scoring, R≥4 threshold.</li>
<li>Nordic Paleomagnetism Workshop grades A/B (and C+ in the Baltica compilation).</li>
</ul>
<p class="small">These frameworks are not interchangeable. A Nordic A pole is not automatically Q=7; always read the assessment note.</p>
</section>
<section class="card"><h2>Plate reconstruction model</h2><ul>
<li><a href="https://doi.org/10.1016/j.earscirev.2023.104336">Li, Liu &amp; Ernst (2023)</a>, Earth-Science Reviews 238:104336 — 2000–540 Ma full-plate model and GPlates supplementary files; supplies the 90°E and 90°W scenarios used by the interactive map.</li>
<li>The same supplement's <code>Continental_outlines.shp</code> supplies reconstructed coastlines / craton boundaries. Polygons are decimated, split at the antimeridian and coloured by plate ID; only 58–59 features are valid at 650–750 Ma versus ~192 at 590–600 Ma.</li>
<li>Pole-to-plate assignment is a modelled linkage, not a measured field. Reported paleomagnetic coordinates remain in the source table.</li>
</ul></section>
<section class="card"><h2>Tooling</h2>
<p>Source data: <code>data/global_poles_750_600.csv</code> (UTF-8, comma-delimited, 27 columns). Regenerate all pages with <code>python3 scripts/rebuild.py</code>. Regenerate the CSV from audited records with <code>python3 scripts/seed_data.py</code>. Regenerate the GPlates assets with <code>~/pygplates_venv/bin/python scripts/build_gplates_assets.py</code>.</p>
</section></div>"""
    write(PAGES / "resources.html", shell("Resources", body, "resources"))


def build_assessments(rows: list[dict]) -> None:
    ASSESS.mkdir(parents=True, exist_ok=True)
    links = "".join(
        f'<li><a href="{esc(r["Code"])}.html">{esc(r["Code"])} — {esc(r["Unit"])} '
        f'({esc(r["Age_Ma"])} Ma, {esc(r["Block"])})</a></li>'
        for r in rows
    )
    write(ASSESS / "index.html", shell(
        "Pole assessments",
        hero("Pole assessments", "One note per pole: geological context, magnetization, age control and quality record.") +
        f'<div class="container"><section class="card"><h2>All poles</h2><ul>{links}</ul></section></div>',
        "assessments",
    ))
    for r in rows:
        fields = [
            ("Block", r["Block"]), ("Unit", r["Unit"]), ("Component", r["Component"]),
            ("GPlates plate ID", r["Plate_ID"]), ("GPlates plate name", r["Plate_Name"]),
            ("Reconstruction snapshot (Ma)", r["Recon_age_Ma"]),
            ("Nominal age (Ma)", r["Age_Ma"]),
            ("Age range", f'{r["Age_min"]}–{r["Age_max"]}' if r["Age_min"] or r["Age_max"] else "—"),
            ("Age basis", r["Age_basis"] or "—"),
            ("Sampling coordinates", f'{r["SLAT"]}, {r["SLONG"]}' if r["SLAT"] or r["SLONG"] else "—"),
            ("Pole latitude", r["PLAT"]), ("Pole longitude (0–360°E)", r["PLONG"]),
            ("A95 (°)", r["A95"]),
            ("dp / dm (°)", f'{r["dp"] or "—"} / {r["dm"] or "—"}'),
            ("Q (Van der Voo)", r["Q"]), ("R (Meert et al.)", r["R"]),
            ("Grade", r["Grade"]), ("Window role", r["Window_role"]),
            ("Reference", r["Reference"]),
            ("DOI", r["DOI"] or "—"), ("Source database", r["Source_database"]),
            ("Source record", r["Source_record"]),
        ]
        rows_html = "".join(
            f'<tr><th style="width:230px;text-align:left">{esc(k)}</th><td>{esc(v)}</td></tr>'
            for k, v in fields
        )
        body = hero(
            f'{r["Code"]} — {r["Unit"]}',
            f'{r["Block"]} · {r["Age_Ma"]} Ma · Grade {r["Grade"]}',
        ) + f"""<div class="container"><section class="card"><h2>Pole record</h2>
<div class="table-wrap"><table>{rows_html}</table></div></section>
<section class="card"><h2>Assessment note</h2><p>{esc(r['Notes'] or 'No additional note recorded.')}</p>
<div class="note-box"><b>Plate ID.</b> Assigned from the Li et al. (2023) 2000–540 Ma GPlates model.
The pole is displayed in the interactive map at the {esc(r['Recon_age_Ma'])} Ma snapshot; reported
coordinates and the pole's own nominal age remain unchanged above.</div>
<div class="note-box warn">This note records source metadata only. It does not substitute for reading the original publication or the source database's full assessment page.</div>
</section></div>"""
        write(ASSESS / f'{r["Code"]}.html', shell(
            f'{r["Code"]} assessment', body, "assessments"
        ))


def build_readme(rows: list[dict]) -> None:
    blocks = Counter(r["Block"] for r in rows)
    text = f"""# Global 750–600 Ma Paleomagnetic Pole Compilation

A database-linked working resource for Neoproterozoic paleomagnetic poles, modelled on the
[Baltica Precambrian Poles](https://seg-lab-helsinki.github.io/Baltica_Precambrian_Poles/index.html)
and [Laurentia Precambrian Poles](https://swanson-hysell-group.github.io/2026_Laurentia_Precambrian_poles/)
compilations.

**Live site:** https://sachibobo.github.io/global-750-600-poles/
**Status:** audited working compilation, {len(rows)} poles from {len(blocks)} blocks, non-exhaustive.
**Core window:** 750–600 Ma (Sturtian through Ediacaran); boundary anchors extend it to 762–590 Ma and are tagged in `Window_role`.

## Structure

| Path | Contents |
|---|---|
| `data/global_poles_750_600.csv` | Source data — 27 columns, one row per pole. **This is the only file to edit for pole data.** |
| `scripts/seed_data.py` | Deterministic generator for the CSV from audited source records |
| `scripts/build_gplates_assets.py` | Regenerates GPlates plate polygons and rotated-pole JSON (needs pygplates venv) |
| `assets/` | Generated plate/pole/coastline GeoJSON and palette consumed by the interactive map |
| `scripts/rebuild.py` | Rebuilds all HTML pages from the CSV and assets (standard library only) |
| `pages/` | Generated: pole compilation, interactive map, paleolatitude, revisions, resources |
| `pole_assessments/` | Generated: one assessment page per pole |
| `.github/workflows/rebuild.yml` | Rebuilds and commits generated pages after data changes |

## Workflow

1. Edit `scripts/seed_data.py` (or `data/global_poles_750_600.csv` directly).
2. If pole ages or plate assignments changed, regenerate `assets/` with the local pygplates venv:
   `~/pygplates_venv/bin/python scripts/build_gplates_assets.py`.
3. Run `python3 scripts/rebuild.py`.
4. Commit. GitHub Pages serves the site from the `main` branch root; the Actions workflow only needs the standard library.

## Quality fields

`Q` = Van der Voo (1990) Q score; `R` = Meert et al. (2020) R score;
`Grade` = Nordic workshop grade from the source compilation (A/B, or the user table's own assignment).
“—” means the source gave no subscores; it is never back-filled by guesswork.

## Plate IDs and reconstruction map

Each pole has a `Plate_ID`, `Plate_Name` and `Recon_age_Ma`, assigned from the
[Li, Liu & Ernst (2023)](https://doi.org/10.1016/j.earscirev.2023.104336)
2000–540 Ma full-plate GPlates model (supplementary scenarios 90°E and 90°W).
The interactive map draws global plate polygons and reconstructed continental outlines
for the selected snapshot and rotates each pole with the finite rotation of its assigned
plate ID to that same snapshot. Pole, plate and coastline colours are keyed to the same
plate ID; the coastline layer can be toggled off. Drag the globe to change viewpoint,
scroll or pinch to zoom, or use the reset / fit-poles / north-pole / south-pole buttons.
The model's <code>Continental_outlines.shp</code> has only 58–59 valid outlines at 650–750 Ma
and ~192 at 590–600 Ma, so gaps in early snapshots are source coverage, not rendering failures.
Poles older than 750 Ma are shown at the 750 Ma snapshot because the model has no resolved
continental topologies older than that; their reported ages remain unchanged.

The reported-coordinate mode shows all poles at their original PLAT/PLONG with no
plate polygons. Do not overlay reported paleomagnetic poles directly on a
paleogeographic reconstruction without applying a plate rotation first.

## Provenance

Poles transcribed from:
- the user's master table `全球板块古地磁极数据表_1300-200Ma_Q-R筛选.xlsx`, sheet `1300-541Ma_前寒武`;
- `seg-lab-helsinki/Baltica_Precambrian_Poles` → `data/Baltica_poles.csv`;
- `swanson-hysell-group/2026_Laurentia_Precambrian_poles` → `data/nordic_summaries/nordic_summaries_combined.csv`.

Every row records its `Source_database` and `Source_record` for traceability.
Coordinates, ages and scores come from source fields; no value is invented.

## Caveats

- **Non-exhaustive.** This is a working skeleton, not a complete global compilation.
- **Uneven coverage.** Baltica has no reliable pole between 848 and 680 Ma; do not interpolate.
- **Nominal window.** Seven poles are tagged `lower anchor` (590–592 Ma) or `upper anchor` (751–762 Ma) and lie outside the 750–600 Ma core; they are not blended into the core.
- **LTM2.** G750-13 (720 Ma upper Liantuo) is inside the core but has no Nordic A grade and no Q/R subscores in the source; Q/R are left as “—”.
- **Pole latitude ≠ site paleolatitude.** Convert with sampling coordinates before use.
- **Cross-block TPW tests** require rotating each block into a common reference frame first.
- **GPlates model choice.** Plate IDs and reconstruction geometry are one published model, not an independent observation. The 90°E and 90°W scenarios differ in absolute longitude; compare poles within one scenario only.
"""
    write(ROOT / "README.md", text)


def main() -> None:
    rows = load()
    build_index(rows)
    build_compilation(rows)
    build_map(rows)
    build_paleolat(rows)
    build_revisions(rows)
    build_resources(rows)
    build_assessments(rows)
    build_readme(rows)
    print(f"rebuilt {len(rows)} poles")


if __name__ == "__main__":
    main()
