"""
Field View — foreman's mobile job board (demo) for TRAILHEAD SURFACING.
Python / Streamlit rebuild matching the live "Field View" mobile app layout.

What changed & why: synthetic copy of the real field app (a read-only mobile view
a foreman opens to see each job's status, material left, logistics, nearest
hospital, and the day's toolbox-talk safety brief). Per Lonna: LIGHT mode, plain
industrial font (Inter + Archivo, no serif), a TEAL accent (5th distinct color),
a fictional company (Trailhead Surfacing), and fully invented jobs/vendors/
hospitals — none of it is real company data. EN/ES toggle kept. Built 2026-06-24.
"""

import streamlit as st

COMPANY = "TRAILHEAD SURFACING"

# ---------------------------------------------------------------------------
# DATA (synthetic — fictional jobs, vendors, hospitals)
# ---------------------------------------------------------------------------

TOOLBOX = {
    "lift": {"title": ("Safe Lifting & Stretch", "Levantar con seguridad"),
             "bullets": [("Stretch before the shift — cold muscles pull easy.", "Estírate antes del turno."),
                         ("Lift with your legs, load close, no twisting.", "Levanta con las piernas, carga cerca."),
                         ("Get a hand or a machine for anything over 50 lbs.", "Pide ayuda para más de 50 lb.")]},
    "heat": {"title": ("Heat Awareness", "Cuidado con el calor"),
             "bullets": [("Drink water before you're thirsty — small sips, often.", "Toma agua antes de tener sed."),
                         ("Take shade breaks; watch for cramps and dizziness.", "Toma descansos a la sombra."),
                         ("Check on the newer crew through the afternoon.", "Cuida a los nuevos en la tarde.")]},
    "hotmix": {"title": ("Hot Mix Safety", "Seguridad con mezcla caliente"),
               "bullets": [("Long sleeves and gloves near the paver and screed.", "Mangas largas y guantes."),
                           ("Never reach into moving equipment — lock it out.", "No metas la mano en la máquina."),
                           ("Mind your footing around the truck and hopper.", "Cuida tus pasos cerca del camión.")]},
    "backing": {"title": ("Backing & Spotters", "Reversa y guías"),
                "bullets": [("Use a spotter for every backing move.", "Usa un guía al dar reversa."),
                            ("Make eye contact before the truck rolls.", "Haz contacto visual con el conductor."),
                            ("Walk the path first — soft spots and people.", "Camina la ruta primero.")]},
}

# job: num, name, status, materials [{name, vendor, used, planned, unit}], hospital, toolbox key
JOBS = [
    {"num": "TH-118", "name": "Maple Ridge HS Track", "status": "ON TRACK",
     "materials": [{"name": "Asphalt", "unit": "tons", "vendor": "Brookfield Asphalt", "used": 0, "planned": 420}],
     "hospital": {"name": "Maple Ridge Regional Medical Center", "dist": "11 mi", "addr": "400 Health Pkwy, Maple Ridge, OH 44056"},
     "toolbox": "lift"},
    {"num": "TH-130", "name": "Lincoln Sports Complex", "status": "ON TRACK",
     "materials": [{"name": "Asphalt", "unit": "tons", "vendor": "Summit Asphalt Co.", "used": 468, "planned": 600},
                   {"name": "Stone / Base", "unit": "tons", "vendor": "Granite Peak Materials", "used": 410, "planned": 620}],
     "hospital": {"name": "Lincoln County General", "dist": "6 mi", "addr": "915 Center St, Lincoln, NE 68508"},
     "toolbox": "hotmix"},
    {"num": "TH-141", "name": "Westgate High School", "status": "WATCH",
     "materials": [{"name": "Asphalt", "unit": "tons", "vendor": "Cedar Valley Plant", "used": 540, "planned": 540}],
     "hospital": {"name": "Westgate Memorial Hospital", "dist": "9 mi", "addr": "120 Memorial Blvd, Westgate, GA 30097"},
     "toolbox": "backing"},
    {"num": "TH-155", "name": "Northfield Academy", "status": "AT RISK",
     "materials": [{"name": "Asphalt", "unit": "tons", "vendor": "Palmetto Materials", "used": 994, "planned": 680}],
     "hospital": {"name": "Northfield Health Center", "dist": "14 mi", "addr": "1315 Roberts St, Northfield, SC 29020"},
     "toolbox": "lift"},
    {"num": "TH-171", "name": "Pinecrest Prep Sportsplex", "status": "ON TRACK",
     "materials": [], "no_reports": True,
     "hospital": {"name": "Pinecrest Community Hospital", "dist": "10 mi", "addr": "300 Pine St, Pinecrest, NC 28374"},
     "toolbox": "hotmix"},
]
JOBS_BY_NUM = {j["num"]: j for j in JOBS}

NEARBY = [("Hardware Store", "🔩"), ("Equipment Rental", "🚜"), ("Dump Site", "🗑️"), ("Fuel / Gas", "⛽")]

T = {  # EN / ES UI labels
    "active": ("ACTIVE JOBS", "TRABAJOS ACTIVOS"), "live": ("active jobs · updated live", "trabajos activos · en vivo"),
    "refresh": ("Refresh", "Actualizar"), "rundown": ("JOB RUNDOWN", "RESUMEN DEL TRABAJO"),
    "from": ("From the latest field reports", "De los últimos reportes"),
    "material": ("MATERIAL LEFT", "MATERIAL RESTANTE"), "vendor": ("Vendor", "Proveedor"),
    "left": ("left", "restante"), "usedplan": ("Used / Planned", "Usado / Planeado"),
    "logistics": ("LOGISTICS", "LOGÍSTICA"), "gojob": ("Go to Jobsite", "Ir a la obra"),
    "nearby": ("FIND NEARBY", "BUSCAR CERCA"), "hospital": ("NEAREST HOSPITAL", "HOSPITAL MÁS CERCANO"),
    "call": ("Call", "Llamar"), "dir": ("Directions", "Cómo llegar"), "toolbox": ("TOOLBOX TALK", "CHARLA DE SEGURIDAD"),
    "today": ("TODAY", "HOY"), "updated": ("Updated", "Actualizado"), "back": ("All jobs", "Todos los trabajos"),
}

# ---------------------------------------------------------------------------
# Logic
# ---------------------------------------------------------------------------

def pct(m):
    return round(m["used"] / m["planned"] * 100) if m["planned"] else 0


def job_note(j, L=0):
    if j.get("no_reports"):
        return ("No field reports yet", "Sin reportes aún")[L]
    if not j["materials"]:
        return ("Material looks good", "Material en orden")[L]
    p = max(pct(m) for m in j["materials"])
    if p > 110:
        return (f"Over on material ({p}% used)", f"Material excedido ({p}%)")[L]
    if p >= 100:
        return ("Material running low (100% used)", "Material casi agotado (100%)")[L]
    return (f"Material looks good ({p}% used)", f"Material en orden ({p}%)")[L]


def rundown(j, L=0):
    if j.get("no_reports"):
        return [("No field reports in yet — check with the crew lead at first break.",
                 "Aún no hay reportes — consulta con el líder en el primer descanso.")[L]]
    lines = []
    for m in j["materials"]:
        p = pct(m)
        left = m["planned"] - m["used"]
        if p >= 100:
            lines.append((f"{m['name']}: {max(left,0):g} {m['unit']} left ({p}% used). Order more soon so you don't run out.",
                          f"{m['name']}: {max(left,0):g} {m['unit']} ({p}%). Pide más pronto.")[L])
        else:
            lines.append((f"{m['name']}: {left:g} {m['unit']} left ({p}% used). Looking good.",
                          f"{m['name']}: {left:g} {m['unit']} ({p}%). En orden.")[L])
    if j["status"] == "AT RISK":
        lines.append(("Action needed: quick huddle before the next pour and double-check material orders against what you really need.",
                      "Acción: reúnanse antes de la próxima colada y revisen los pedidos.")[L])
    elif j["status"] == "WATCH":
        lines.append(("Heads up: material is at plan — confirm the next delivery before you keep going.",
                      "Atención: material al límite — confirma la próxima entrega.")[L])
    return lines


STATUS_KIND = {"ON TRACK": "green", "WATCH": "amber", "AT RISK": "red"}

# ---------------------------------------------------------------------------
# Styles — light, teal, phone-framed
# ---------------------------------------------------------------------------

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap');

:root{
  --teal:#0D9488; --teal-d:#0F766E; --teal-soft:#CCFBF1; --page:#EAEFEE; --card:#FFFFFF;
  --ink:#1A2421; --muted:#5B6763; --line:#E2E8E6;
  --g:#15803D; --g-bg:#DCFCE7; --a:#B45309; --a-bg:#FEF3C7; --r:#B91C1C; --r-bg:#FEE2E2;
}
header[data-testid="stHeader"]{display:none;}
[data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer{display:none;}
.stApp{background:linear-gradient(165deg,#D9E2E0 0%,#BFCECB 100%);}
html, body, [class*="css"]{font-family:'Inter',sans-serif; color:var(--ink); -webkit-font-smoothing:antialiased;}

/* ===== SMARTPHONE: body = fixed-size frame; the screen scrolls inside it ===== */
section[data-testid="stMain"]{
  width:392px; max-width:392px; height:812px; margin:26px auto; flex:0 0 auto;
  background:var(--card); border:13px solid #0c0d10; border-radius:52px;
  box-shadow:0 30px 64px -20px rgba(0,0,0,.55), inset 0 0 0 2px #2c2e33;
  overflow:hidden; position:relative;}
section[data-testid="stMain"]::before{  /* dynamic island */
  content:''; position:absolute; top:14px; left:50%; transform:translateX(-50%);
  width:112px; height:30px; background:#0c0d10; border-radius:16px; z-index:8; pointer-events:none;}
section[data-testid="stMain"]::after{   /* home indicator */
  content:''; position:absolute; bottom:11px; left:50%; transform:translateX(-50%);
  width:120px; height:5px; background:#0c0d10; border-radius:3px; opacity:.9; z-index:8; pointer-events:none;}
[data-testid="stMainBlockContainer"]{
  max-width:none !important; height:100% !important; overflow-y:auto !important;
  padding:50px 16px 28px !important; margin:0 !important;}
[data-testid="stMainBlockContainer"]::-webkit-scrollbar{width:5px;}
[data-testid="stMainBlockContainer"]::-webkit-scrollbar-thumb{background:#C7D2CF; border-radius:3px;}
.statusbar{display:flex; justify-content:space-between; align-items:center; font-weight:700;
  color:var(--ink); padding:0 6px; margin:-34px 0 14px; height:22px; position:relative; z-index:7;}
.statusbar span{font-size:12.5px;} .statusbar .r{display:flex; gap:6px; align-items:center;}
.disp{font-family:'Archivo',sans-serif;}

/* top app bar */
.appbar{display:flex; align-items:center; justify-content:space-between; margin-bottom:14px;}
.appbar .b{display:flex; align-items:center; gap:8px; font-family:'Archivo',sans-serif; font-weight:800;
  font-size:14px; letter-spacing:.06em; color:var(--ink);}
.appbar .dot{width:9px; height:9px; border-radius:50%; background:var(--teal); box-shadow:0 0 0 4px var(--teal-soft);}
.appbar .co{font-size:9.5px; color:var(--muted); letter-spacing:.14em; font-weight:700;}

/* section heads */
.sh{font-family:'Archivo',sans-serif; font-weight:800; font-size:12px; letter-spacing:.1em; color:var(--muted);
  text-transform:uppercase; margin:18px 2px 8px;}
.title-xl{font-family:'Archivo',sans-serif; font-weight:800; font-size:26px; line-height:1.05; text-transform:uppercase;}

/* summary counts */
.counts{display:grid; grid-template-columns:repeat(3,1fr); gap:9px; margin-bottom:6px;}
.ct{background:var(--card); border:1px solid var(--line); border-radius:14px; padding:11px; text-align:center;}
.ct .n{font-family:'Archivo',sans-serif; font-weight:800; font-size:26px; line-height:1;}
.ct .l{font-size:9.5px; font-weight:700; letter-spacing:.06em; color:var(--muted); margin-top:3px;}
.ct.green .n{color:var(--g);} .ct.amber .n{color:var(--a);} .ct.red .n{color:var(--r);}

/* job list buttons styled as cards */
div[data-testid="stButton"] > button{width:100%; text-align:left; background:var(--card); border:1px solid var(--line);
  border-radius:16px; padding:13px 15px; color:var(--ink); font-family:'Inter'; font-weight:500; font-size:13.5px;
  line-height:1.45; box-shadow:0 1px 2px rgba(20,40,33,.04); transition:transform .12s, box-shadow .12s;}
div[data-testid="stButton"] > button:hover{transform:translateY(-1px); box-shadow:0 8px 20px -10px rgba(20,40,33,.25);
  border-color:var(--teal);}
div[data-testid="stButton"] > button p{font-size:13.5px; margin:0;}

/* pills */
.pill{display:inline-block; font-size:10px; font-weight:800; padding:2px 9px; border-radius:999px;
  letter-spacing:.04em;}
.pill.green{background:var(--g-bg); color:var(--g);} .pill.amber{background:var(--a-bg); color:var(--a);}
.pill.red{background:var(--r-bg); color:var(--r);}

/* detail cards */
.card{background:var(--card); border:1px solid var(--line); border-radius:18px; padding:15px 16px; margin-bottom:12px;}
.card.alert{background:#FFF7F6; border-color:#F3C8C4;}
.jobhead .num{font-family:'Inter'; font-weight:700; font-size:13px; color:var(--muted); letter-spacing:.02em;}
.jobhead .nm{font-family:'Archivo',sans-serif; font-weight:800; font-size:22px; text-transform:uppercase; line-height:1.05; margin-top:3px;}
.rundown p{font-size:14px; line-height:1.55; margin:0 0 9px;} .rundown p:last-child{margin-bottom:0;}
.rundown .act{color:var(--r); font-weight:600;}

/* material */
.mat{border:1px solid var(--line); border-radius:14px; padding:12px 14px; margin-bottom:9px;}
.mat .top{display:flex; justify-content:space-between; align-items:baseline;}
.mat .nm{font-family:'Archivo'; font-weight:800; font-size:14px; letter-spacing:.04em;}
.mat .left{font-family:'Archivo'; font-weight:800; font-size:22px;}
.mat .vn{font-size:12px; color:var(--muted); margin-top:2px;}
.mat .bar{height:9px; background:#EEF2F1; border-radius:5px; overflow:hidden; margin:9px 0 5px;}
.mat .fill{height:100%; border-radius:5px;}
.mat .up{font-size:11.5px; color:var(--muted);}

/* chips */
.chips{display:flex; flex-wrap:wrap; gap:8px; margin-top:4px;}
.chip{background:var(--teal-soft); color:var(--teal-d); border:1px solid #99E6DC; border-radius:999px;
  padding:8px 13px; font-size:12.5px; font-weight:600; text-decoration:none; display:inline-flex; align-items:center; gap:6px;}
.chip.solid{background:var(--teal); color:#fff; border-color:var(--teal); width:100%; justify-content:center; padding:11px;
  font-size:14px;}

/* hospital */
.hosp .nm{font-family:'Archivo'; font-weight:800; font-size:15px;}
.hosp .row{display:flex; justify-content:space-between; align-items:center; margin-top:4px;}
.hosp .addr{font-size:12.5px; color:var(--muted); margin-top:3px;}
.hosp .dist{font-weight:800; color:var(--teal-d); font-size:13px;}
.hosp .acts{display:flex; gap:8px; margin-top:10px;}

/* toolbox */
.tb .top{display:flex; justify-content:space-between; align-items:center;}
.tb .today{font-size:10px; font-weight:800; letter-spacing:.08em; color:var(--teal-d); background:var(--teal-soft);
  padding:2px 8px; border-radius:999px;}
.tb .tt{font-family:'Archivo'; font-weight:800; font-size:16px; margin:6px 0 8px;}
.tb ul{margin:0; padding-left:18px;} .tb li{font-size:13.5px; line-height:1.5; margin-bottom:5px;}
.tb .up{font-size:11px; color:var(--muted); margin-top:8px;}
</style>
"""

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def pill(status):
    return f'<span class="pill {STATUS_KIND[status]}">{status}</span>'


def maps(query):
    import urllib.parse
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(query)


def appbar(L):
    st.markdown(
        '<div class="statusbar"><span>9:41</span>'
        '<span class="r">5G&nbsp;&nbsp;·&nbsp;&nbsp;🔋 84%</span></div>'
        f'<div class="appbar"><span class="b"><span class="dot"></span>FIELD VIEW · LIVE</span>'
        f'<span class="co">{COMPANY}</span></div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------

def list_view(L):
    appbar(L)
    c1, c2 = st.columns([3, 1])
    c1.markdown(f'<div class="sh" style="margin-top:2px">{T["active"][L]}</div>'
                f'<div style="font-size:12.5px;color:var(--muted);margin:-4px 2px 4px">'
                f'{len(JOBS)} {T["live"][L]}</div>', unsafe_allow_html=True)
    if c2.button("EN / ES", use_container_width=True):
        st.session_state.lang = 1 - L
        st.rerun()

    counts = {s: sum(1 for j in JOBS if j["status"] == s) for s in ("ON TRACK", "WATCH", "AT RISK")}
    st.markdown(
        f'<div class="counts">'
        f'<div class="ct green"><div class="n">{counts["ON TRACK"]}</div><div class="l">ON TRACK</div></div>'
        f'<div class="ct amber"><div class="n">{counts["WATCH"]}</div><div class="l">WATCH</div></div>'
        f'<div class="ct red"><div class="n">{counts["AT RISK"]}</div><div class="l">AT RISK</div></div></div>',
        unsafe_allow_html=True)
    st.write("")

    icon = {"ON TRACK": "🟢", "WATCH": "🟡", "AT RISK": "🔴"}
    for j in JOBS:
        label = f"{icon[j['status']]}  {j['num']} · {j['name']}\n\n{j['status']} · {job_note(j, L)}"
        if st.button(label, key=f"job_{j['num']}", use_container_width=True):
            st.session_state.selected = j["num"]
            st.rerun()


def detail_view(L, j):
    appbar(L)
    if st.button(f"← {T['back'][L]}"):
        st.session_state.selected = None
        st.rerun()

    # job header
    st.markdown(
        f'<div class="card jobhead"><div style="display:flex;justify-content:space-between;align-items:center">'
        f'<span class="num">{j["num"]}</span>{pill(j["status"])}</div>'
        f'<div class="nm">{j["name"]}</div></div>', unsafe_allow_html=True)

    # rundown
    runs = "".join(f'<p class="{"act" if "Action needed" in r or "Acción" in r else ""}">{r}</p>'
                   for r in rundown(j, L))
    alert = " alert" if j["status"] in ("AT RISK", "WATCH") else ""
    st.markdown(f'<div class="card{alert}"><div class="sh" style="margin-top:0">{T["rundown"][L]}</div>'
                f'<div style="font-size:11px;color:var(--muted);margin:-4px 0 9px">{T["from"][L]}</div>'
                f'<div class="rundown">{runs}</div></div>', unsafe_allow_html=True)

    # material left
    if j["materials"]:
        mats = ""
        for m in j["materials"]:
            p = pct(m)
            left = m["planned"] - m["used"]
            color = "var(--r)" if p > 110 else ("var(--a)" if p >= 100 else "var(--teal)")
            mats += (f'<div class="mat"><div class="top"><div><div class="nm">{m["name"].upper()} ({m["unit"].upper()})</div>'
                     f'<div class="vn">{T["vendor"][L]}: {m["vendor"]}</div></div>'
                     f'<div class="left" style="color:{color}">{max(left,0):g}<span style="font-size:12px;color:var(--muted)"> {T["left"][L]}</span></div></div>'
                     f'<div class="bar"><div class="fill" style="width:{min(p,100)}%;background:{color}"></div></div>'
                     f'<div class="up">{m["used"]:g} / {m["planned"]:g} {T["usedplan"][L]} · {p}%</div></div>')
        st.markdown(f'<div class="card"><div class="sh" style="margin-top:0">{T["material"][L]}</div>{mats}</div>',
                    unsafe_allow_html=True)

    # logistics
    q = f'{j["name"]} {j["hospital"]["addr"].split(",")[-2] if "," in j["hospital"]["addr"] else ""}'
    nearby = "".join(f'<a class="chip" href="{maps(n + " near " + j["hospital"]["addr"])}" target="_blank">{ic} {n}</a>'
                     for n, ic in NEARBY)
    st.markdown(
        f'<div class="card"><div class="sh" style="margin-top:0">{T["logistics"][L]}</div>'
        f'<a class="chip solid" href="{maps(j["hospital"]["addr"])}" target="_blank">📍 {T["gojob"][L]}</a>'
        f'<div class="sh">{T["nearby"][L]}</div><div class="chips">{nearby}</div></div>', unsafe_allow_html=True)

    # nearest hospital
    h = j["hospital"]
    st.markdown(
        f'<div class="card hosp"><div class="sh" style="margin-top:0">{T["hospital"][L]}</div>'
        f'<div class="row"><span class="nm">{h["name"]}</span><span class="dist">{h["dist"]}</span></div>'
        f'<div class="addr">{h["addr"]}</div>'
        f'<div class="acts"><a class="chip" href="tel:911">📞 {T["call"][L]}</a>'
        f'<a class="chip" href="{maps(h["name"] + " " + h["addr"])}" target="_blank">🧭 {T["dir"][L]}</a></div></div>',
        unsafe_allow_html=True)

    # toolbox talk
    tb = TOOLBOX[j["toolbox"]]
    bullets = "".join(f'<li>{b[L]}</li>' for b in tb["bullets"])
    st.markdown(
        f'<div class="card tb"><div class="top"><span class="sh" style="margin:0">{T["toolbox"][L]}</span>'
        f'<span class="today">{T["today"][L]}</span></div><div class="tt">{tb["title"][L]}</div>'
        f'<ul>{bullets}</ul><div class="up">{T["updated"][L]}: 08:38 AM</div></div>', unsafe_allow_html=True)


def main():
    st.set_page_config(page_title=f"Field View — {COMPANY}", layout="centered",
                       initial_sidebar_state="collapsed")
    st.markdown(CSS, unsafe_allow_html=True)
    if "lang" not in st.session_state:
        st.session_state.lang = 0
    if "selected" not in st.session_state:
        st.session_state.selected = None
    L = st.session_state.lang
    if st.session_state.selected and st.session_state.selected in JOBS_BY_NUM:
        detail_view(L, JOBS_BY_NUM[st.session_state.selected])
    else:
        list_view(L)


if __name__ == "__main__":
    main()
