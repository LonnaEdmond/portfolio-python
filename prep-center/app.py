"""
Project Prep Center — job-readiness operations board (demo) for MERIDIAN CIVIL.
Python / Streamlit rebuild matching the LIVE project-prep-center app layout.

What changed & why: rebuilt to mirror the REAL two-screen app (Dashboard of WIP
jobs -> Job workspace with material setup, a working truck calculator, weather,
blockers and final-review sign-off). Per Lonna: LIGHT mode, plain industrial font
(DM Sans + Barlow Condensed, no serif), a steel-BLUE "blueprint" scheme instead of
green, a fictional company (Meridian Civil), and invented non-Sunbelt jobs/vendors.
The truck calculator and the readiness verdict are real Python computation; the
"Draft" / "Find haulers" actions are canned (no live AI/sends). Built 2026-06-23.
"""

import math
import streamlit as st

COMPANY = "MERIDIAN CIVIL"

# ---------------------------------------------------------------------------
# DATA — fictional WIP jobs (NN-NNN format, invented places/vendors)
# ---------------------------------------------------------------------------

def material(kind, required, vendor=None, phone=None, loc=None, dist=None, qty=None, source=None):
    return {"kind": kind, "required": required, "vendor": vendor, "phone": phone,
            "loc": loc, "dist": dist, "qty": qty, "source": source}


JOBS = [
    {
        "number": "26-118", "name": "Maplewood HS Track",
        "address": "1200 Maple Ave, Maplewood, OH 44056",
        "urgency": "Today", "status": "Not Ready",
        "schedule": "Tue, Jun 24 · in 3 days", "crew": "Crew A", "scope": "Pave · binder course",
        "hits": [("Tue, Jun 24", "Crew A", "Pave", "Binder course"),
                 ("Wed, Jun 25", "Crew A", "Pave", "Topping course")],
        "materials": [
            material("Asphalt", True, "Brookfield Asphalt - Plant 3", "555-0142",
                     "Brookfield, OH", "9 mi", "420 tons", "cost sheet"),
            material("Stone / Base", True, "Granite Peak Aggregates - South Pit", "555-0177",
                     "Granite Peak, OH", "14 mi", "620 tons", "cost sheet"),
        ],
        "trucking": {"required": True, "hauler": "Tri-State Hauling Co.", "phone": "555-0190",
                     "production": 420.0, "payload": 20.0, "turnaround": 2.5, "workday": 11.0, "rate": 9.50},
        "weather": [("Tue", "Jun 24", "Partly Cloudy", 20, "OK"),
                    ("Wed", "Jun 25", "Scattered Storms", 60, "High"),
                    ("Thu", "Jun 26", "Sunny", 5, "OK")],
        "warnings": ["Weather risk on Jun 25 needs review"],
    },
    {
        "number": "26-042", "name": "Riverside Sportsplex",
        "address": "88 Riverside Dr, Cedar Falls, IA 50613",
        "urgency": "This week", "status": "Review",
        "schedule": "Thu, Jun 26 · in 5 days", "crew": "Crew B", "scope": "Base · GAB",
        "hits": [("Thu, Jun 26", "Crew B", "Base", "GAB placement")],
        "materials": [
            material("Stone / Base", True, "Cedar Valley Quarry", "555-0121",
                     "Cedar Falls, IA", "6 mi", "510 tons", "cost sheet"),
            material("Concrete", True, "Riverbend Ready-Mix", "555-0166",
                     "Waterloo, IA", "11 mi", "18 CY", "work order"),
        ],
        "trucking": {"required": True, "hauler": None, "phone": None,
                     "production": 510.0, "payload": 20.0, "turnaround": 2.0, "workday": 10.0, "rate": None},
        "weather": [("Thu", "Jun 26", "Clear", 10, "OK"),
                    ("Fri", "Jun 27", "Cloudy", 30, "Watch")],
        "warnings": ["Hauling rate not entered"],
    },
    {
        "number": "26-091", "name": "Cedar Grove MS Field",
        "address": "415 Grove St, Cedar Grove, TN 38321",
        "urgency": "Soon", "status": "Ready",
        "schedule": "Mon, Jun 30 · in 9 days", "crew": "Crew A", "scope": "Pave · overlay",
        "hits": [("Mon, Jun 30", "Crew A", "Pave", "Mill & overlay")],
        "materials": [
            material("Asphalt", True, "Southland Paving Materials", "555-0133",
                     "Jackson, TN", "8 mi", "290 tons", "cost sheet"),
        ],
        "trucking": {"required": True, "hauler": "Volunteer Trucking LLC", "phone": "555-0155",
                     "production": 290.0, "payload": 20.0, "turnaround": 2.0, "workday": 10.0, "rate": 8.75},
        "weather": [("Mon", "Jun 30", "Sunny", 0, "OK")],
        "warnings": [],
    },
    {
        "number": "26-007", "name": "Lakeside Athletic Complex",
        "address": "9 Lakeshore Blvd, Lakeside, MI 49116",
        "urgency": "Behind", "status": "Not Ready",
        "schedule": "Behind · last work Jun 6 (17d ago)", "crew": "Crew C", "scope": "Concrete · curb",
        "hits": [("Fri, Jun 6", "Crew C", "Concrete", "Curb & gutter (last)")],
        "materials": [
            material("Concrete", True, None, None, None, None, None, None),
            material("Stone / Base", True, "Northshore Aggregate", "555-0188",
                     "Lakeside, MI", "Distance pending", None, "work order"),
        ],
        "trucking": {"required": False},
        "weather": [("Mon", "Jun 23", "Rain", 70, "High")],
        "warnings": ["Contract evidence not attached"],
    },
    {
        "number": "26-130", "name": "Northpoint HS Stadium",
        "address": "700 Northpoint Pkwy, Northpoint, GA 30097",
        "urgency": "On track", "status": "In Progress",
        "schedule": "In progress · Crew B on site", "crew": "Crew B", "scope": "Pave · topping",
        "hits": [("Today", "Crew B", "Pave", "Topping course")],
        "materials": [
            material("Asphalt", True, "Peachtree Asphalt Co.", "555-0144",
                     "Northpoint, GA", "5 mi", "360 tons", "cost sheet"),
        ],
        "trucking": {"required": True, "hauler": "Peachtree Hauling", "phone": "555-0199",
                     "production": 360.0, "payload": 20.0, "turnaround": 1.5, "workday": 11.0, "rate": 9.00},
        "weather": [("Today", "Jun 23", "Sunny", 5, "OK")],
        "warnings": [],
    },
    {
        "number": "26-020", "name": "Summit Valley Sportsplex",
        "address": "55 Summit Rd, Summit Valley, CO 80424",
        "urgency": "Complete", "status": "Complete",
        "schedule": "Complete · closed Jun 12", "crew": "Crew A", "scope": "Pave · full build",
        "hits": [("Thu, Jun 12", "Crew A", "Pave", "Final lift (closed)")],
        "materials": [
            material("Asphalt", True, "Rocky Mountain Materials", "555-0111",
                     "Summit Valley, CO", "7 mi", "480 tons", "cost sheet"),
        ],
        "trucking": {"required": True, "hauler": "Summit Haulers", "phone": "555-0122",
                     "production": 480.0, "payload": 20.0, "turnaround": 2.5, "workday": 10.0, "rate": 9.25},
        "weather": [("Thu", "Jun 12", "Sunny", 0, "OK")],
        "warnings": [],
        "complete": True,
    },
]

JOBS_BY_NUM = {j["number"]: j for j in JOBS}

# urgency tiers for sorting + chip colors
URGENCY_ORDER = {"Today": 0, "This week": 1, "Behind": 2, "Soon": 3, "On track": 4,
                 "Rained out": 5, "Unscheduled": 6, "Complete": 7}
URGENCY_CHIP = {"Today": "red", "This week": "red", "Behind": "purple", "Soon": "amber",
                "On track": "green", "Rained out": "blue", "Unscheduled": "grey", "Complete": "grey"}
STATUS_KIND = {"Ready": "green", "Review": "amber", "Not Ready": "red",
               "In Progress": "blue", "Complete": "grey", "Ready With Exception": "blue"}

DAY_BEFORE_CHECKLIST = [
    "Contract evidence attached", "Vendors and alternates confirmed", "Truck request confirmed",
    "COI / W-9 / rates collected", "Weather go/no-go reviewed", "Crew has packet and source links",
]

# ---------------------------------------------------------------------------
# LOGIC — truck calculator + readiness verdict (real Python)
# ---------------------------------------------------------------------------

def truck_calc(production, payload, turnaround, workday, rate):
    """Returns computed fleet plan, or None for any missing/zero input."""
    if not all([production, payload, turnaround, workday]):
        return None
    trips = workday / turnaround
    tons_per_truck = trips * payload
    trucks = math.ceil(production / tons_per_truck) if tons_per_truck else 0
    out = {"trucks": trucks, "trips": round(trips, 1), "tons_per_truck": round(tons_per_truck)}
    if rate:
        daily_budget = production * rate
        out["daily_budget"] = daily_budget
        out["pay_per_truck"] = daily_budget / trucks if trucks else 0
        out["hourly_per_truck"] = (daily_budget / trucks / workday) if trucks else 0
    return out


def compute_readiness(job, checks):
    """In-component readiness model ported to Python. checks = dict of bools."""
    blockers, warnings = [], []
    for i, m in enumerate(job["materials"]):
        if not m["required"]:
            continue
        label = m["kind"]
        if not m["vendor"]:
            blockers.append(f"{label}: vendor not found")
        if not m["qty"]:
            blockers.append(f"{label}: quantity needed is missing")
        if not checks.get(f"credit_{i}"):
            blockers.append(f"{label}: credit account not checked")
        if not checks.get(f"setup_{i}"):
            blockers.append(f"{label}: job setup not checked")
        if not checks.get(f"section_{i}"):
            blockers.append(f"{label}: section not marked complete")
    t = job["trucking"]
    if t.get("required"):
        if not checks.get("rate_present"):
            blockers.append("Trucking: hauling rate / budget missing")
        if not checks.get("truck_checked"):
            blockers.append("Trucking: not checked")
        if not checks.get("truck_calc"):
            blockers.append("Trucking: calculator not complete")
        if not checks.get("truck_section"):
            blockers.append("Trucking: section not marked complete")
    for w in job.get("weather", []):
        if w[4] in ("Watch", "High"):
            warnings.append(f"Weather risk ({w[2]}, {w[3]}% rain) needs review")
            break
    if job.get("complete"):
        return "Ready", [], []
    if blockers:
        return "Not Ready", blockers, warnings
    if warnings and checks.get("approve_exception"):
        return "Ready With Exception", [], warnings
    if warnings:
        return "Review", [], warnings
    if checks.get("final_review"):
        return "Ready", [], []
    return "Review", [], ["Final human review required"]


def read_checks(j):
    """Read current widget state from session_state so the header verdict can be
    computed at the TOP of the page (Streamlit reruns top-to-bottom on each toggle)."""
    num = j["number"]
    c = {}
    for i, m in enumerate(j["materials"]):
        if not m["required"]:
            continue
        c[f"credit_{i}"] = st.session_state.get(f"{num}_credit_{i}", False)
        c[f"setup_{i}"] = st.session_state.get(f"{num}_setup_{i}", False)
        c[f"section_{i}"] = st.session_state.get(f"{num}_section_{i}", False)
    c["truck_calc"] = st.session_state.get(f"{num}_tcalc", False)
    c["truck_checked"] = st.session_state.get(f"{num}_tchk", False)
    c["truck_section"] = st.session_state.get(f"{num}_tsec", False)
    c["final_review"] = st.session_state.get(f"{num}_final", False)
    c["approve_exception"] = st.session_state.get(f"{num}_exc", False)
    rate_default = j["trucking"].get("rate") or 0
    c["rate_present"] = (st.session_state.get(f"{num}_rate", rate_default) or 0) > 0
    return c

# ---------------------------------------------------------------------------
# STYLES — LIGHT "blueprint" theme, plain industrial fonts (DM Sans + Barlow Condensed)
# ---------------------------------------------------------------------------

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700;800&family=Barlow+Condensed:wght@600;700;800&display=swap');

:root{
  --paper:#FFFFFF; --mist:#F3F6FA; --line:#DCE3EC; --ink:#1B2733; --iron:#5A6675;
  --accent:#2563EB; --accent-dark:#1D4FB8; --accent-soft:#E7EFFD;
  --g-bg:#DFF4E6; --g-tx:#0C6B32; --a-bg:#FFF1D2; --a-tx:#805200;
  --r-bg:#FFE1E4; --r-tx:#B31524; --b-bg:#EFF8FF; --b-tx:#175CD3;
  --c-bg:#F1F3F4; --c-tx:#4B5563; --purple:#7C3AED;
}
header[data-testid="stHeader"]{display:none;}
[data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer{display:none;}
.stApp{background:linear-gradient(180deg,#FFFFFF, #F3F6FA);}
.block-container{max-width:1180px; padding-top:0.7rem; padding-bottom:2.5rem;}
html, body, [class*="css"]{font-family:'DM Sans',sans-serif; color:var(--ink);
  -webkit-font-smoothing:antialiased;}
.disp{font-family:'Barlow Condensed',sans-serif;}
.t-accent{color:var(--accent);} .t-iron{color:var(--iron);}

/* header */
.pp-head{display:flex; align-items:center; justify-content:space-between; gap:16px;
  padding:6px 0 16px; border-bottom:1px solid var(--line); margin-bottom:18px;}
.brand{display:flex; align-items:center; gap:12px;}
.logo{font-family:'Barlow Condensed',sans-serif; font-weight:800; font-size:22px; letter-spacing:.02em;
  color:#fff; background:var(--accent); padding:5px 12px; border-radius:7px;}
.brand .co{font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:14px;
  color:var(--iron); letter-spacing:.14em; text-transform:uppercase;}
.h-title{font-family:'Barlow Condensed',sans-serif; font-weight:800; font-size:30px; line-height:1;
  text-transform:uppercase; letter-spacing:-.01em; margin:0;}
.h-sub{font-size:12.5px; color:var(--iron); margin-top:3px;}
.kicker{font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:12px; letter-spacing:.14em;
  text-transform:uppercase; color:var(--accent);}

/* pills + chips */
.pill{display:inline-block; font-size:11px; font-weight:800; padding:4px 11px; border-radius:999px;
  text-transform:uppercase; letter-spacing:.03em; font-family:'Barlow Condensed',sans-serif;}
.pill.green{background:var(--g-bg); color:var(--g-tx);} .pill.amber{background:var(--a-bg); color:var(--a-tx);}
.pill.red{background:var(--r-bg); color:var(--r-tx);} .pill.blue{background:var(--b-bg); color:var(--b-tx);}
.pill.grey{background:var(--c-bg); color:var(--c-tx);}
.chip{display:inline-block; font-size:10px; font-weight:700; padding:2px 9px; border-radius:999px;
  font-family:'Barlow Condensed',sans-serif; letter-spacing:.04em; text-transform:uppercase;}
.chip.red{background:var(--r-bg); color:var(--r-tx);} .chip.amber{background:var(--a-bg); color:var(--a-tx);}
.chip.green{background:var(--g-bg); color:var(--g-tx);} .chip.blue{background:var(--b-bg); color:var(--b-tx);}
.chip.purple{background:#EFE6FE; color:var(--purple);} .chip.grey{background:var(--c-bg); color:var(--c-tx);}

/* job card */
.jcard{position:relative; background:var(--paper); border:1px solid var(--line); border-radius:14px;
  padding:16px 16px 14px; box-shadow:0 10px 26px rgba(32,38,41,.06); overflow:hidden; height:100%;}
.jcard::before{content:''; position:absolute; top:0; left:0; right:0; height:5px; background:var(--accent);}
.jcard.s-red::before{background:#DC2626;} .jcard.s-amber::before{background:#D97706;}
.jcard.s-green::before{background:#18A957;} .jcard.s-blue::before{background:#2563EB;}
.jcard.s-grey{opacity:.62;} .jcard.s-grey::before{background:#9AA4AF;}
.jcard .top{display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:6px;}
.jcard .num{font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:12px; letter-spacing:.1em;
  color:var(--iron); text-transform:uppercase;}
.jcard h2{font-family:'Barlow Condensed',sans-serif; font-weight:800; font-size:21px; margin:2px 0 6px;
  text-transform:uppercase; line-height:1.02;}
.jcard .addr{font-size:11.5px; color:var(--iron); margin-bottom:8px;}
.jcard .sched{font-size:12px; font-weight:600; margin-bottom:2px;}
.jcard .scope{font-size:11px; color:var(--iron); margin-bottom:10px;}
.jcard .blk{background:#FFF4F4; border:1px solid #F6D6D8; border-radius:8px; padding:7px 9px; margin-top:8px;}
.jcard .blk li{font-size:11px; color:#8a2b2b; margin-left:14px;}

/* generic panel/card */
.panel{background:var(--paper); border:1px solid var(--line); border-radius:14px; padding:14px;
  box-shadow:0 8px 22px rgba(32,38,41,.05); margin-bottom:14px;}
.panel-h{font-family:'Barlow Condensed',sans-serif; font-weight:800; font-size:16px; text-transform:uppercase;
  letter-spacing:.04em; margin:0 0 10px; padding-bottom:7px; border-bottom:1px solid var(--line);}
.panel-h.red{color:var(--r-tx);} .panel-h.amber{color:var(--a-tx);}
.mcard{border:1px solid var(--line); border-radius:11px; padding:12px; margin-bottom:11px; background:#FCFDFF;}
.mcard .mh{display:flex; justify-content:space-between; align-items:center; margin-bottom:7px;}
.mcard .mt{font-family:'Barlow Condensed',sans-serif; font-weight:800; font-size:16px; text-transform:uppercase;}
.vpills{display:flex; flex-wrap:wrap; gap:6px; margin:6px 0;}
.vpill{font-size:11px; background:var(--mist); border:1px solid var(--line); border-radius:999px;
  padding:3px 9px; color:var(--ink);}
.kv{font-size:12px; padding:3px 0;} .kv .k{color:var(--iron);}
.muted{color:var(--iron);} .small{font-size:11px;}
.prov{font-size:10.5px; color:var(--iron); font-style:italic; margin-top:4px;}
.qty-miss{color:var(--r-tx); font-weight:700;}

/* truck calc result grid */
.tgrid{display:grid; grid-template-columns:repeat(3,1fr); gap:10px; margin-top:10px;}
.tcell{background:var(--mist); border:1px solid var(--line); border-radius:9px; padding:9px; text-align:center;}
.tcell .v{font-family:'Barlow Condensed',sans-serif; font-weight:800; font-size:24px; color:var(--ink);}
.tcell.primary .v{color:var(--accent); font-size:30px;}
.tcell .l{font-size:9.5px; text-transform:uppercase; letter-spacing:.05em; color:var(--iron); margin-top:2px;}

/* weather */
.wcard{display:flex; justify-content:space-between; align-items:center; border-left:4px solid #18A957;
  background:#FCFDFF; border:1px solid var(--line); border-radius:9px; padding:8px 10px; margin-bottom:7px;}
.wcard.watch{border-left-color:#D97706;} .wcard.high{border-left-color:#DC2626;}
.wcard .wd{font-weight:700; font-size:12px;} .wcard .wc{font-size:11px; color:var(--iron);}
.wcard .wr{font-family:'Barlow Condensed',sans-serif; font-weight:800; font-size:12px; text-transform:uppercase;}

ul.tl{margin:0; padding-left:16px;} ul.tl li{font-size:12px; padding:3px 0;}
.statusbox{text-align:right;}
.statusbox .sub{font-size:11.5px; color:var(--iron); margin-top:5px;}

@media (max-width:1000px){ .tgrid{grid-template-columns:repeat(2,1fr);} }
</style>
"""

# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

def header(title, sub, right_html=""):
    st.markdown(
        f'<div class="pp-head"><div class="brand"><span class="logo">MC</span>'
        f'<span><span class="co">{COMPANY}</span></span></div>'
        f'<div style="flex:1"><div class="kicker">Project Prep Center</div>'
        f'<h1 class="h-title">{title}</h1><div class="h-sub">{sub}</div></div>'
        f'<div class="statusbox">{right_html}</div></div>',
        unsafe_allow_html=True,
    )


def job_card_html(j):
    skind = STATUS_KIND[j["status"]]
    uchip = URGENCY_CHIP[j["urgency"]]
    blk = ""
    if j["status"] in ("Not Ready", "Review") and j.get("warnings") is not None:
        items = j.get("blockers") or j.get("warnings") or []
        if items:
            lis = "".join(f"<li>{b}</li>" for b in items[:2])
            extra = f"<li>+{len(items) - 2} more — open job</li>" if len(items) > 2 else ""
            blk = f'<div class="blk"><ul style="margin:0;padding:0;list-style:none">{lis}{extra}</ul></div>'
    return (
        f'<div class="jcard s-{skind}"><div class="top"><span class="num">{j["number"]}</span>'
        f'<span class="chip {uchip}">{j["urgency"]}</span></div>'
        f'<h2>{j["name"]}</h2><div class="addr">{j["address"]}</div>'
        f'<div class="sched">{j["schedule"]}</div><div class="scope">{j["crew"]} · {j["scope"]}</div>'
        f'<span class="pill {skind}">{j["status"]}</span>{blk}</div>'
    )


def render_dashboard():
    header("Project Prep Dashboard",
           "Shows all WIP jobs in schedule order. Next scheduled job is always first.")
    view = st.radio("View", ["Cards", "List"], horizontal=True, label_visibility="collapsed")
    jobs = sorted(JOBS, key=lambda j: (URGENCY_ORDER.get(j["urgency"], 9), j["number"]))

    if view == "Cards":
        cols = st.columns(3)
        for i, j in enumerate(jobs):
            with cols[i % 3]:
                st.markdown(job_card_html(j), unsafe_allow_html=True)
                if st.button("Open job →", key=f"open_{j['number']}", use_container_width=True):
                    st.session_state.view = j["number"]
                    st.rerun()
    else:
        rows = ""
        for j in jobs:
            skind = STATUS_KIND[j["status"]]
            rows += (f'<tr><td><b>{j["number"]}</b> · {j["name"]}</td><td>{j["schedule"]}</td>'
                     f'<td>{j["crew"]} · {j["scope"]}</td><td class="muted">{j["address"]}</td>'
                     f'<td><span class="pill {skind}">{j["status"]}</span></td></tr>')
        st.markdown(
            '<div class="panel"><table class="data" style="width:100%;border-collapse:collapse;font-size:12px">'
            '<thead><tr style="text-align:left;color:#5A6675;font-family:Barlow Condensed">'
            '<th style="padding:6px">Job</th><th>Scheduled</th><th>Scope</th><th>Address</th><th>Status</th>'
            f'</tr></thead><tbody>{rows}</tbody></table></div>', unsafe_allow_html=True)
        pick = st.selectbox("Open a job", [j["number"] + " · " + j["name"] for j in jobs])
        if st.button("Open job →"):
            st.session_state.view = pick.split(" · ")[0]
            st.rerun()

    st.caption("Loads fresh on open and auto-refreshes every hour. Demo data is synthetic.")


def render_material_card(j, i, m):
    badge = ("red", "Vendor Not Found") if not m["vendor"] else ("grey", "Required")
    if m["vendor"]:
        pills = f'<span class="vpill">📞 {m["phone"]}</span><span class="vpill">📍 {m["loc"]}</span>'
        if m["dist"]:
            pills += f'<span class="vpill">{m["dist"]}</span>'
        qty = m["qty"] if m["qty"] else '<span class="qty-miss">Missing</span>'
        body = (f'<div class="kv"><span class="k">Primary Vendor:</span> <b>{m["vendor"]}</b></div>'
                f'<div class="vpills">{pills}</div>'
                f'<div class="kv"><span class="k">Quantity Needed:</span> {qty}</div>'
                f'<div class="prov">Pulled from {m["source"]}</div>')
    else:
        body = '<div class="kv qty-miss">No vendor on file — link an existing PO or assign one.</div>'
    st.markdown(f'<div class="mcard"><div class="mh"><span class="mt">{m["kind"]} Setup</span>'
                f'<span class="pill {badge[0]}">{badge[1]}</span></div>{body}</div>',
                unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.checkbox("Credit account checked", key=f"{j['number']}_credit_{i}")
    c2.checkbox("Job setup checked", key=f"{j['number']}_setup_{i}")
    c3.checkbox("Mark section complete", key=f"{j['number']}_section_{i}")
    if st.button(f"✎ Draft {m['kind']} Request", key=f"{j['number']}_draft_{i}"):
        st.session_state[f"draft_{j['number']}_{i}"] = True
    if st.session_state.get(f"draft_{j['number']}_{i}"):
        st.text_area("Draft (copy/paste into email or text)", height=150, key=f"dt_{j['number']}_{i}",
                     value=(f"Hi {m['vendor'] or '[vendor]'},\n\n"
                            f"Job: {j['name']}\nAddress: {j['address']}\n\n"
                            f"Material / Quantity Needed: {m['kind']} — {m['qty'] or '[qty]'}\n"
                            f"Potential Scheduled Dates: {j['schedule']}\n\n"
                            f"Could you confirm price/ton, availability, and any local haulers?\n\n"
                            f"Thank you.\n{COMPANY}"))


def render_trucking(j):
    t = j["trucking"]
    if not t.get("required"):
        st.markdown('<div class="panel-h">Trucking</div>'
                    '<div class="muted small">Trucking not required by current scope.</div>',
                    unsafe_allow_html=True)
        return
    hauler = (f'<div class="kv"><span class="k">Hauler:</span> <b>{t["hauler"]}</b> '
              f'<span class="vpill">📞 {t["phone"]}</span></div>') if t.get("hauler") \
        else '<div class="kv qty-miss">No hauler assigned yet.</div>'
    st.markdown(f'<div class="panel-h">Trucking</div>{hauler}'
                '<div class="small muted" style="margin-top:6px"><b>Truck Calculator</b></div>',
                unsafe_allow_html=True)
    a, b, c = st.columns(3)
    prod = a.number_input("Production goal (tons/day)", value=float(t["production"]), step=10.0,
                          key=f"{j['number']}_prod")
    pay = b.number_input("Truck payload (tons)", value=float(t["payload"]), step=1.0, key=f"{j['number']}_pay")
    turn = c.number_input("Turnaround (hrs)", value=float(t["turnaround"]), step=0.5, key=f"{j['number']}_turn")
    d, e = st.columns(2)
    work = d.number_input("Workday (hrs)", value=float(t["workday"]), step=0.5, key=f"{j['number']}_work")
    rate = e.number_input("Hauling rate ($/ton)", value=float(t["rate"]) if t["rate"] else 0.0,
                          step=0.25, key=f"{j['number']}_rate")
    res = truck_calc(prod, pay, turn, work, rate or None)
    if res:
        cells = (f'<div class="tcell primary"><div class="v">{res["trucks"]}</div><div class="l">Trucks Required</div></div>'
                 f'<div class="tcell"><div class="v">{res["trips"]}</div><div class="l">Trips / Truck</div></div>'
                 f'<div class="tcell"><div class="v">{res["tons_per_truck"]}</div><div class="l">Tons / Truck</div></div>')
        if "daily_budget" in res:
            cells += (f'<div class="tcell"><div class="v">${res["daily_budget"]:,.0f}</div><div class="l">Total Daily Budget</div></div>'
                      f'<div class="tcell"><div class="v">${res["pay_per_truck"]:,.0f}</div><div class="l">Target Pay / Truck</div></div>'
                      f'<div class="tcell"><div class="v">${res["hourly_per_truck"]:,.0f}</div><div class="l">Target Hourly / Truck</div></div>')
        st.markdown(f'<div class="tgrid">{cells}</div>', unsafe_allow_html=True)
    else:
        st.info("Enter production goal, payload, turnaround and workday to compute the fleet.")
    if not rate:
        st.markdown('<div class="qty-miss small" style="margin-top:6px">Hauling rate needed for budget.</div>',
                    unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    c1.checkbox("Calculator complete", key=f"{j['number']}_tcalc")
    c2.checkbox("Trucking checked", key=f"{j['number']}_tchk")
    c3.checkbox("Mark section complete", key=f"{j['number']}_tsec")
    if st.button("🚛 Find for-hire haulers", key=f"{j['number']}_find"):
        st.session_state[f"haul_{j['number']}"] = True
    if st.session_state.get(f"haul_{j['number']}"):
        st.markdown('<div class="small muted">Tri-axle haulers within 30 mi (cached · demo):</div>'
                    '<ul class="tl"><li><b>Tri-State Hauling Co.</b> — 555-0190 · 9 mi · 12 trucks · tri-axle</li>'
                    '<li><b>Valley Bulk Transport</b> — 555-0204 · 16 mi · 7 trucks · tri-axle</li>'
                    '<li><b>Ridgeline Aggregate Hauling</b> — 555-0231 · 22 mi · 20 trucks · tri-axle</li></ul>',
                    unsafe_allow_html=True)


def render_job_detail(num):
    j = JOBS_BY_NUM[num]
    if st.button("← Back to dashboard"):
        st.session_state.view = "dashboard"
        st.rerun()

    # Verdict is computed from current widget state read out of session_state, so it
    # can sit in the header at the TOP (Streamlit reruns top-to-bottom on each toggle).
    checks = read_checks(j)
    status, blockers, warnings = compute_readiness(j, checks)
    skind = STATUS_KIND[status]
    if blockers:
        sub = "Blocked by: " + "; ".join(blockers[:2])
    elif warnings:
        sub = "Resolve: " + "; ".join(warnings[:2])
    else:
        sub = "Cleared for mobilization"
    header(f"{num} — {j['name']}", j["address"],
           right_html=f'<span class="pill {skind}">{status}</span><div class="sub">{sub}</div>')

    hits = "".join(f'<div class="kv"><b>{d}</b> — {crew} · {scope} <span class="muted small">({raw})</span></div>'
                   for d, crew, scope, raw in j["hits"]) or '<div class="muted">Not scheduled</div>'
    st.markdown(f'<div class="panel"><div class="panel-h">Upcoming Scheduled Dates</div>{hits}</div>',
                unsafe_allow_html=True)

    left, right = st.columns([2, 1])
    with left:
        st.markdown('<div class="panel-h">Required Material Setup</div>', unsafe_allow_html=True)
        for i, m in enumerate(j["materials"]):
            render_material_card(j, i, m)
        render_trucking(j)

    with right:
        wc = '<div class="panel"><div class="panel-h">Schedule + Weather</div>'
        wcolor = {"OK": "#0C6B32", "Watch": "#805200", "High": "#B31524"}
        for day, date, cond, rain, risk in j.get("weather", []):
            cls = {"OK": "", "Watch": "watch", "High": "high"}[risk]
            wc += (f'<div class="wcard {cls}"><div><div class="wd">{day} {date}</div>'
                   f'<div class="wc">{cond} · Rain {rain}%</div></div>'
                   f'<div class="wr" style="color:{wcolor[risk]}">{risk}</div></div>')
        wc += '</div>'
        st.markdown(wc, unsafe_allow_html=True)

        st.markdown('<div class="panel-h">Final Review</div>', unsafe_allow_html=True)
        if j.get("complete"):
            st.success("Job marked complete.")
        else:
            st.checkbox("Final review complete", key=f"{num}_final")
            st.checkbox("Approve with exception", key=f"{num}_exc")
            st.button("Mark Job Complete", key=f"{num}_mark")

    bl = "".join(f"<li>{b}</li>" for b in blockers) or '<li class="muted">No blockers</li>'
    wn = "".join(f"<li>{w}</li>" for w in warnings) or '<li class="muted">No warnings</li>'
    cb, cw = st.columns(2)
    cb.markdown(f'<div class="panel"><div class="panel-h red">Blockers</div><ul class="tl">{bl}</ul></div>',
                unsafe_allow_html=True)
    cw.markdown(f'<div class="panel"><div class="panel-h amber">Warnings</div><ul class="tl">{wn}</ul></div>',
                unsafe_allow_html=True)


def main():
    st.set_page_config(page_title=f"Project Prep Center — {COMPANY}", layout="wide",
                       initial_sidebar_state="collapsed")
    st.markdown(CSS, unsafe_allow_html=True)
    if "view" not in st.session_state:
        st.session_state.view = "dashboard"
    if st.session_state.view == "dashboard":
        render_dashboard()
    else:
        render_job_detail(st.session_state.view)


if __name__ == "__main__":
    main()
