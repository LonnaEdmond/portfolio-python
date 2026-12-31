"""
Field Operations Scorecard — APEX INFRASTRUCTURE
Python / Streamlit rewrite of LonnaEdmond/portfolio-command-center.

What changed & why: this is a faithful Python (Streamlit) port of the original
static React/HTML demo. Same synthetic data, same colors/fonts, same 8 tabs.
All "AI" actions are canned responses (as in the original — no live LLM calls).
Built 2026-06-23 as the proof demo for the portfolio Python rewrite.
"""

from datetime import datetime
import streamlit as st

# ---------------------------------------------------------------------------
# DATA (all synthetic, transcribed verbatim from the original demo)
# ---------------------------------------------------------------------------

KPIS = [
    ("Backlog", "$18.4M", "▲ 8% vs last quarter", "green"),
    ("Gross Margin", "24.1%", "▼ 1pt watch", "amber"),
    ("Active Jobs", "31", "8 states", "muted"),
    ("Safety Days", "142", "● No incidents", "green"),
    ("AR > 60 Days", "$612K", "● Review needed", "amber"),
]

Q2_ROCKS = [
    ("green", "Hire 3 PMs"),
    ("green", "Launch ERP Phase 1"),
    ("red", "95% On-Time Delivery"),
    ("amber", "DSO Under 45 Days"),
    ("green", "CRM Rollout Complete"),
    ("green", "EOS Cascade Training"),
]
ROCKS_PROGRESS = 67

# Portfolio Health (Dashboard): name, pm, status, contract, margin, kind, diagnose?
PORTFOLIO_HEALTH = [
    ("25-177 Lincoln High", "Tom", "On Track", "$420K", "28%", "green", False),
    ("25-141 Washington County HS", "Chris", "Watch", "$680K", "19%", "amber", True),
    ("25-261 Jefferson High", "John", "At Risk", "$310K", "11%", "red", True),
    ("25-271 Riverside District", "Tom", "On Track", "$540K", "24%", "green", False),
    ("25-254 Springfield High", "Chris", "On Track", "$290K", "31%", "green", False),
    ("25-201 Northwood Academy", "John", "Watch", "$470K", "17%", "amber", True),
    ("25-093 Central Middle", "Tom", "On Track", "$385K", "26%", "green", False),
    ("25-290 State University", "Chris", "At Risk", "$620K", "8%", "red", True),
]

BLIND_SPOTS = [
    ("red", "3 PMs carrying 5+ jobs"),
    ("red", "Vendor concentration risk (single asphalt supplier)"),
    ("amber", "Oak Creek Site margin at -85%"),
    ("amber", "2 jobs missing field reports (3+ days)"),
    ("amber", "AR aging on Washington County — 67 days"),
]

L10_SCORECARD = [
    ("Rev Recognized", "$1.2M", "green"),
    ("Margin Average", "22%", "amber"),
    ("Change Orders", "4 Approved", "green"),
    ("Field Reports", "82%", "red"),
    ("Compaction Tests passed", "100%", "green"),
]
L10_ISSUES = [
    "Asphalt plant breakdown delaying State University",
    "PM capacity stretched across 8 states",
    "ERP migration testing failures in AR module",
]
L10_TODOS = [
    ("Review Lakeview change order", "JH"),
    ("Approve QA process update", "DH"),
    ("Finalize Q3 hiring plan", "SM"),
    ("Execute master service agmt", "JH"),
]
L10_HEADLINES = [
    "New 3-yr contract signed for Metro School District",
    "Central Middle laser-graded base alignment complete",
    "Mark promoted to Senior Superintendent",
]

# Portfolio tab base templates (sampleJobs) — cycled to 26 rows.
SAMPLE_JOBS = [
    {"id": "25-177", "name": "Lincoln High", "pm": "Tom", "state": "AL", "phase": "Grading", "amt": "$420K", "margin": "28%", "status": "On Track", "kind": "green"},
    {"id": "25-141", "name": "Washington County HS", "pm": "Chris", "state": "GA", "phase": "Surfacing", "amt": "$680K", "margin": "19%", "status": "Watch", "kind": "amber"},
    {"id": "25-261", "name": "Jefferson High", "pm": "John", "state": "NC", "phase": "Site Prep", "amt": "$310K", "margin": "11%", "status": "At Risk", "kind": "red"},
    {"id": "25-271", "name": "Riverside District", "pm": "Tom", "state": "AL", "phase": "Turf", "amt": "$540K", "margin": "24%", "status": "On Track", "kind": "green"},
    {"id": "25-254", "name": "Springfield High", "pm": "Chris", "state": "SC", "phase": "Closeout", "amt": "$290K", "margin": "31%", "status": "On Track", "kind": "green"},
    {"id": "25-201", "name": "Northwood Academy", "pm": "John", "state": "SC", "phase": "Track", "amt": "$470K", "margin": "17%", "status": "Watch", "kind": "amber"},
    {"id": "25-093", "name": "Central Middle", "pm": "Tom", "state": "GA", "phase": "Base", "amt": "$385K", "margin": "26%", "status": "On Track", "kind": "green"},
    {"id": "25-290", "name": "State University", "pm": "Chris", "state": "AL", "phase": "Repair", "amt": "$620K", "margin": "8%", "status": "At Risk", "kind": "red"},
]


def generate_portfolio_rows():
    """Faithful port of the original generateRows(): 8 templates cycled to 26 rows."""
    rows = []
    for i in range(26):
        s = SAMPLE_JOBS[i % 8]
        if i < 8:
            cur_id, name = s["id"], s["name"]
        else:
            name = f"{s['name']} - Ph {i // 8 + 1}"
            cur_id = f"25-{int(s['id'].split('-')[1]) + i}"
        rows.append((cur_id, name, s["pm"], s["state"], s["phase"], s["amt"], s["margin"], s["status"], s["kind"]))
    return rows


# Schedule (Mon–Sun): name, accent, lead, work, solve?
SCHEDULE = {
    "Mon": [("25-177 Lincoln High", "green", "Miller", "Grading Prep", False),
            ("25-141 Washington County", "amber", "Jones", "Asphalt Binder", True)],
    "Tue": [("25-177 Lincoln High", "green", "Miller", "Laser Grading", False)],
    "Wed": [("25-271 Riverside District", "green", "Johnson", "Turf Install", False),
            ("25-261 Jefferson High", "red", "Davis", "Rework Base", True)],
    "Thu": [("25-271 Riverside District", "green", "Johnson", "Turf Install", False),
            ("25-093 Central Middle", "green", "Martinez", "Compaction Testing", False)],
    "Fri": [("25-254 Springfield High", "green", "Turner", "Final Walkthrough", False),
            ("25-201 Northwood", "amber", "Baker", "Track Surfacing", False)],
    "Sat": [("25-290 State University", "red", "Ward", "Emergency Patching", False)],
    "Sun": [],
}

EQUIPMENT = [
    ("EQ-D8T-01", "On Job", "blue", "Cat D8T Dozer", "Job: 25-177 Lincoln High", "45 Days on Rent"),
    ("EQ-L120-04", "Available", "green", "Volvo L120 Loader", "Yard: City Center", "0 Days"),
    ("EQ-P300-11", "Needs Service", "red", "LeeBoy 8520 Paver", "Job: 25-290 State University", "12 Days"),
    ("EQ-G85-02", "On Job", "blue", "John Deere 770G Grader", "Job: 25-141 Washington County", "22 Days"),
    ("EQ-R100-09", "On Job", "blue", "Bomag BW211 Roller", "Job: 25-093 Central Middle", "8 Days"),
    ("EQ-EX35-05", "Available", "green", "Kubota KX033 Mini Ex", "Yard: North Branch", "0 Days"),
]

FLEET_ALERTS = [
    ("Bob Johnson", "CDL expiring in 29 days"),
    ("Tom Davis", "Missing DOT medical card"),
    ("William Wilson", "Missing DOT medical card"),
]
FLEET_GPS = [
    ("John Doe", "Ford F-250 (V-401)", "25-201 Northwood Academy", "10 mins ago", "84", "Moving", "green"),
    ("Mike Jones", "Chevy Silverado 3500 (V-412)", "25-271 Riverside District", "2 hrs ago", "142", "Parked on Site", "blue"),
    ("Sarah Connor", "Ford F-150 (V-455)", "25-254 Springfield High", "Just now", "45", "Moving", "green"),
    ("James Brown", "GMC Sierra 2500 (V-441)", "25-093 Central Middle", "45 mins ago", "110", "Parked on Site", "blue"),
    ("Chris Evans", "Ford F-250 (V-408)", "25-290 State University", "1 day ago", "0", "No Signal", "red"),
]

# Weekly scorecard: metric, owner, goal, [(wk, g/r) x4], trend, trend-class
SCORECARD = [
    ("Gross Cash Flow", "SM", "$500k", [("$540k", "g"), ("$610k", "g"), ("$420k", "r"), ("$515k", "g")], "~", "flat"),
    ("AR > 60 Days", "DH", "< $200k", [("$240k", "r"), ("$310k", "r"), ("$450k", "r"), ("$612k", "r")], "▼", "red"),
    ("Gross Margin Avg", "SM", "> 24%", [("25.1%", "g"), ("24.8%", "g"), ("24.4%", "g"), ("23.9%", "r")], "▼", "amber"),
    ("Field Reports On-Time", "JH", "100%", [("100%", "g"), ("94%", "r"), ("88%", "r"), ("82%", "r")], "▼", "red"),
    ("Safety Incidents", "JT", "0", [("0", "g"), ("0", "g"), ("0", "g"), ("0", "g")], "▲", "green"),
    ("Compaction Pass Rate", "JH", "95%", [("98%", "g"), ("100%", "g"), ("92%", "r"), ("100%", "g")], "▲", "green"),
    ("Proposals Submitted", "DT", "12", [("14", "g"), ("10", "r"), ("15", "g"), ("12", "g")], "~", "flat"),
    ("Contracts Awarded $", "DT", "$1.5M", [("$800k", "r"), ("$2.1M", "g"), ("$0", "r"), ("$1.8M", "g")], "~", "flat"),
    ("Win Rate", "DT", "35%", [("38%", "g"), ("41%", "g"), ("31%", "r"), ("42%", "g")], "▲", "green"),
    ("Crew Overtime Hours", "JT", "< 120", [("95", "g"), ("110", "g"), ("165", "r"), ("140", "r")], "▼", "amber"),
    ("Interviews Completed", "KW", "5", [("2", "r"), ("3", "r"), ("6", "g"), ("5", "g")], "▲", "green"),
    ("Training Hours / Tech", "KW", "2.0", [("2.5", "g"), ("1.0", "r"), ("1.5", "r"), ("2.0", "g")], "~", "flat"),
    ("Tool Loss Expenses", "DH", "< $500", [("$150", "g"), ("$0", "g"), ("$850", "r"), ("$200", "g")], "~", "flat"),
]

SALES = {
    "PROSPECT": ("amber", [
        ("Valley City Stadium", "Q3 Install", "$1.2M"),
        ("Eastside Track", "Pending Site Visit", "$280K"),
        ("Tech Practice Facility", "Design Phase", "$1.8M"),
        ("West High School", "Bidding Open", "$550K"),
        ("South District Complex", "Budget Review", "$920K"),
    ]),
    "PROPOSAL": ("blue", [
        ("Northview HS Turf", "Rev 2 Submitted", "$610K"),
        ("City Metro Resurface", "Under Review", "$1.05M"),
        ("County Parks Rec", "Awaiting Board Vote", "$340K"),
    ]),
    "AWARDED": ("green", [
        ("Metro School District Multi-Field", "Contract Routing", "$3.2M"),
        ("District 5 Complex", "Bond Approved", "$890K"),
    ]),
    "CLOSED WON (Q2)": ("green-bg", [
        ("Northwood Academy", "Kickoff Complete", "$470K"),
        ("Central Middle", "Mobilized", "$385K"),
        ("Riverside District", "In Progress", "$540K"),
        ("Lincoln High", "In Progress", "$420K"),
    ]),
}

MKT_STATS = [
    ("42", "Proposals Sent YTD", ""),
    ("38%", "Win Rate", "green"),
    ("$614K", "Avg Contract Size", ""),
    ("8", "States Active", ""),
]
MKT_BARS = [("GA", 45), ("AL", 32), ("SC", 48), ("NC", 25), ("TN", 18)]

# Canned "AI" responses (verbatim — no live LLM, same as original).
AI_COPILOT_GREETING = "Hi! I am your Apex AI Copilot. What can I help you investigate or resolve today?"
AI_INSIGHT = ("Analyzing request... retrieving live data from tracking DB...\n\n"
              "**Insight:** Based on the data, the issue at State University is tied to a "
              "hydraulic pressure fault on equipment EQ-P300-11 located 12 miles away. "
              "Relocating EQ-L120-04 from the City Center yard is the most efficient resolution.")


def diagnose_text(ref):
    return (f"**Diagnosing {ref}:** Subgrade failed proof roll on May 12th. Requiring 4 days "
            "of unplanned undercut and export before base could be laid.")


def solve_text(ref):
    return (f"**Conflict on {ref}:** 35% rain chance detected. *Resolution Proposed:* Swap Paving "
            "to Wednesday when it's clear, and pull forward Base work to Monday since it is less "
            "affected by light rain.")


SMS_DRAFT = (
    "**Drafted Compliance SMS:**\n\n"
    "*To Bob:* Hey Bob, your CDL expires in 29 days. Click here to upload your renewal.\n\n"
    "*To Tom:* Tom, we need your updated DOT medical card. There is a Concentra Urgent Care 4 "
    "miles from your current location on 1st Avenue. Can you stop there today at 3 PM?\n\n"
    "*To John:* John, we need your updated DOT medical card. Please route to the nearest clinic "
    "on your way back from Northwood."
)

# ---------------------------------------------------------------------------
# STYLES (color tokens, fonts, components — ported from the original CSS)
# ---------------------------------------------------------------------------

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@700;800&family=Inter:wght@400;500&display=swap');

:root{
  --color-canvas:#F1F3F4; --color-surface:#FFFFFF; --color-text:#222222;
  --color-header:#3C4043; --color-green:#10BE66; --color-amber:#F0A500;
  --color-red:#E24B4A; --color-muted:#888780; --color-border:#E0E0E0;
}

/* Hide Streamlit chrome for a clean dashboard look */
header[data-testid="stHeader"]{display:none;}
[data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer{display:none;}
.stApp{background:var(--color-canvas);}
.block-container{max-width:1680px; padding:1rem 3rem 3rem;}
html, body, [class*="css"]{font-family:'Inter',sans-serif; color:var(--color-text);
  -webkit-font-smoothing:antialiased; font-size:15px;}
/* Force readable dark text regardless of the viewer's light/dark system theme */
.stApp{color-scheme:light;}
.stApp, [data-testid="stMarkdownContainer"]{color:var(--color-text);}

/* Tabs styled like the original tab bar */
.stTabs [data-baseweb="tab-list"]{gap:2px; border-bottom:1px solid var(--color-border);}
.stTabs [data-baseweb="tab"]{font-family:'Barlow Condensed',sans-serif; font-weight:700;
  font-size:18px; text-transform:uppercase; color:var(--color-muted); letter-spacing:.02em;
  padding:10px 16px;}
.stTabs [aria-selected="true"]{color:var(--color-text)!important;}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"]{
  background-color:var(--color-green)!important;}

/* AI expander = the original purple "ai-row-summary" */
[data-testid="stExpander"]{border:1px solid #DDD6FE!important; border-left:3px solid #8B5CF6!important;
  border-radius:6px!important; background:#FAFAFA!important; margin-bottom:6px;}
[data-testid="stExpander"] summary{font-size:13px; color:#5B21B6; font-weight:600;}

/* Top nav */
.topnav{display:flex; align-items:center; justify-content:space-between; background:#fff;
  border-bottom:3px solid var(--color-green); height:68px; padding:0 28px; border-radius:12px 12px 0 0;
  margin-bottom:22px; box-shadow:0 2px 10px rgba(0,0,0,.05);}
.brand{font-family:'Barlow Condensed',sans-serif; font-weight:800; font-size:28px;
  color:var(--color-header); letter-spacing:-.02em;}
.nav-right{display:flex; align-items:center; gap:12px;}
.nav-date{font-size:13px; color:var(--color-muted); letter-spacing:.05em;}
.live-badge{background:#E7F8F0; color:var(--color-green); font-size:12px; font-weight:700;
  padding:6px 12px; border-radius:12px; display:inline-flex; align-items:center; gap:6px;
  text-transform:uppercase; letter-spacing:.05em;}
.live-badge::before{content:''; width:6px; height:6px; border-radius:50%; background:var(--color-green);}

/* Cards & sections */
.card{background:var(--color-surface); border:1px solid var(--color-border); border-radius:12px;
  box-shadow:0 2px 10px rgba(0,0,0,.05); padding:22px 24px; margin-bottom:20px;}
.section-header{font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:24px;
  color:var(--color-header); text-transform:uppercase; border-bottom:1px solid var(--color-border);
  padding-bottom:8px; margin:0 0 16px 0; letter-spacing:.01em;}
.card-label{font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:17px;
  text-transform:uppercase; color:var(--color-header); letter-spacing:.04em; margin-bottom:14px;}

/* KPI strip */
.kpi-strip{display:grid; grid-template-columns:repeat(5,1fr); gap:18px; margin-bottom:22px;}
.kpi{background:#fff; border:1px solid var(--color-border); border-radius:12px; padding:20px 22px;
  box-shadow:0 2px 10px rgba(0,0,0,.05); display:flex; flex-direction:column;}
.kpi .label{order:-1; font-size:12.5px; text-transform:uppercase; color:var(--color-muted);
  letter-spacing:.06em; font-weight:600; margin-bottom:8px;}
.kpi .val{font-family:'Barlow Condensed',sans-serif; font-weight:800; font-size:48px; line-height:1;}
.kpi .sub{font-size:13.5px; margin-top:10px;}

/* generic grids */
.grid-3{display:grid; grid-template-columns:1fr 1.4fr 1fr; gap:20px;}
.grid-4{display:grid; grid-template-columns:repeat(4,1fr); gap:20px;}
.grid-7{display:grid; grid-template-columns:repeat(7,1fr); gap:12px;}
.grid-eq{display:grid; grid-template-columns:repeat(3,1fr); gap:20px;}

/* dots, pills, helpers */
.dot{display:inline-block; width:8px; height:8px; border-radius:50%; margin-right:6px;}
.t-green{color:var(--color-green);} .t-amber{color:var(--color-amber);}
.t-red{color:var(--color-red);} .t-muted{color:var(--color-muted);} .t-blue{color:#0056B3;}
.bg-green{background:var(--color-green);} .bg-amber{background:var(--color-amber);}
.bg-red{background:var(--color-red);}
.pill{font-size:11.5px; font-weight:700; padding:4px 11px; border-radius:11px; text-transform:uppercase;
  letter-spacing:.03em; white-space:nowrap;}
.pill-green{background:#E7F9F0; color:#0C8F4C;} .pill-amber{background:#FDF6E5; color:#B37A00;}
.pill-red{background:#FCECEC; color:#A83837;} .pill-blue{background:#E5F0FD; color:#0056B3;}

ul.tight{margin:0; padding-left:2px; list-style:none;}
ul.tight li{font-size:14px; padding:8px 0; border-bottom:1px solid #F0F0F0;}
ul.tight li:last-child{border-bottom:none;}
.owner-tag{background:#EEE; color:#555; font-size:9px; font-weight:700; padding:1px 5px;
  border-radius:4px; margin-left:6px; vertical-align:middle;}
.link-foot{display:block; text-align:center; color:var(--color-green); font-size:12px;
  font-weight:600; border-top:1px solid var(--color-border); margin-top:8px; padding-top:8px;
  text-decoration:none;}

/* tables */
table.data{width:100%; border-collapse:collapse; font-size:14px;}
table.data th{font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:13px;
  text-transform:uppercase; letter-spacing:.05em; color:var(--color-muted); text-align:left;
  padding:12px 14px; border-bottom:2px solid var(--color-border);}
table.data td{padding:12px 14px; border-bottom:1px solid #F0F0F0; vertical-align:middle;}
table.data tr:nth-child(even) td{background:#F8F9FA;}
.ai-mark{font-size:10px; color:#5B21B6; background:linear-gradient(135deg,#E5E0FF,#F5F3FF);
  border:1px solid #DDD6FE; border-radius:5px; padding:1px 5px; margin-left:6px; font-weight:700;}

/* progress */
.prog-wrap{display:flex; justify-content:space-between; font-size:11px; color:var(--color-muted);
  margin:10px 0 4px;}
.prog-track{height:8px; background:#EEE; border-radius:4px; overflow:hidden;}
.prog-fill{height:100%; background:var(--color-green); border-radius:4px;}

/* schedule cards */
.day-head{text-align:center; font-family:'Barlow Condensed',sans-serif; font-weight:700;
  font-size:16px; text-transform:uppercase; color:var(--color-header);
  border-bottom:2px solid var(--color-border); padding-bottom:6px; margin-bottom:10px;}
.sched{background:#fff; border:1px solid var(--color-border); border-left:4px solid var(--color-green);
  border-radius:6px; padding:9px 10px; margin-bottom:9px; font-size:12px;}
.sched.amber{border-left-color:var(--color-amber);} .sched.red{border-left-color:var(--color-red);}
.sched .name{font-weight:700; color:var(--color-text);}
.sched .lead{color:var(--color-muted); margin:3px 0;}
.sched-empty{text-align:center; color:var(--color-muted); font-size:12px; padding:14px 0;}

/* equipment cards */
.eq{background:#fff; border:1px solid var(--color-border); border-radius:10px; padding:16px;
  box-shadow:0 2px 8px rgba(0,0,0,.05);}
.eq .top{display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;}
.eq .ref{font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:22px;}
.eq .nm{font-size:15px; font-weight:500; margin-bottom:8px;}
.eq .meta{display:flex; justify-content:space-between; font-size:12px; color:var(--color-muted);}

/* scorecard cells */
.cell-g{color:#0C8F4C; background:rgba(16,190,102,.06); font-weight:600;}
.cell-r{color:#A83837; background:rgba(226,75,74,.06); font-weight:600;}

/* alert */
.alert{background:#FCF3F3; border:1px solid var(--color-border); border-left:5px solid var(--color-red);
  border-radius:10px; padding:18px 20px; margin-bottom:20px;}
.alert .hd{font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:19px;
  text-transform:uppercase; color:var(--color-red); margin-bottom:12px;}

/* kanban */
.kan-col-head{display:flex; justify-content:space-between; align-items:center;
  font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:16px; text-transform:uppercase;
  color:var(--color-header); margin-bottom:12px;}
.kan-count{background:#EEE; color:#555; font-size:12px; padding:2px 9px; border-radius:9px;}
.kan{background:#fff; border:1px solid var(--color-border); border-radius:8px; padding:12px;
  margin-bottom:10px; box-shadow:0 1px 4px rgba(0,0,0,.05);}
.kan.won{background:#f4fdf8; border-left:4px solid var(--color-green);}
.kan .knm{font-size:14px; font-weight:600;}
.kan .ksub{font-size:12px; color:var(--color-muted); margin:3px 0;}
.kan .kval{font-size:16px; font-weight:700; font-family:'Barlow Condensed',sans-serif;}

/* stat cards (marketing) */
.stat{background:#fff; border:1px solid var(--color-border); border-radius:12px; padding:24px;
  text-align:center; box-shadow:0 2px 10px rgba(0,0,0,.05);}
.stat .v{font-family:'Barlow Condensed',sans-serif; font-weight:800; font-size:50px; line-height:1;}
.stat .l{font-size:13px; color:var(--color-muted); margin-top:10px; text-transform:uppercase;
  letter-spacing:.04em;}
.barrow{display:grid; grid-template-columns:56px 1fr 58px; align-items:center; gap:14px;
  margin:11px 0; max-width:720px;}
.barrow .st{font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:16px;}
.bartrack{height:20px; background:#EEE; border-radius:4px; overflow:hidden;}
.barfill{height:100%; background:var(--color-header);}
.barval{font-size:14px; font-weight:600; text-align:right;}
</style>
"""

# ---------------------------------------------------------------------------
# HTML helpers
# ---------------------------------------------------------------------------

def pill(text, kind):
    return f'<span class="pill pill-{kind}">{text}</span>'


def dot(kind):
    return f'<span class="dot bg-{kind}"></span>'


def render_dashboard():
    # KPI strip
    kpi_cards = ""
    for label, val, sub, color in KPIS:
        kpi_cards += (f'<div class="kpi"><div class="label">{label}</div>'
                      f'<div class="val">{val}</div>'
                      f'<div class="sub t-{color}">{sub}</div></div>')
    html = f'<div class="kpi-strip">{kpi_cards}</div>'

    # Row 2: Rocks | Portfolio Health | Blind Spots
    rocks = "".join(f'<li>{dot(k)}{t}</li>' for k, t in Q2_ROCKS)
    rocks_card = (
        f'<div class="card"><div class="card-label">Q2 Rocks</div>'
        f'<ul class="tight">{rocks}</ul>'
        f'<div class="prog-wrap"><span>Progress</span><span class="t-green">{ROCKS_PROGRESS}%</span></div>'
        f'<div class="prog-track"><div class="prog-fill" style="width:{ROCKS_PROGRESS}%"></div></div></div>'
    )

    ph_rows = ""
    for name, pm, status, amt, margin, kind, diag in PORTFOLIO_HEALTH:
        mark = '<span class="ai-mark">🪄 Diagnose</span>' if diag else ""
        ph_rows += (f'<tr><td>{name}{mark}</td><td>{pm}</td><td>{pill(status, kind)}</td>'
                    f'<td>{amt}</td><td>{margin}</td></tr>')
    ph_card = (
        '<div class="card"><div class="card-label">Portfolio Health</div>'
        '<table class="data"><thead><tr><th>Job ID</th><th>PM</th><th>Status</th>'
        f'<th>Contract $</th><th>Margin</th></tr></thead><tbody>{ph_rows}</tbody></table></div>'
    )

    blind = "".join(f'<li>{dot(k)}{t}</li>' for k, t in BLIND_SPOTS)
    blind_card = (
        f'<div class="card"><div class="card-label">Blind Spots</div>'
        f'<ul class="tight">{blind}</ul>'
        f'<a class="link-foot">Open Risk Register →</a></div>'
    )
    html += f'<div class="grid-3">{rocks_card}{ph_card}{blind_card}</div>'

    # L10 band
    sc = "".join(f'<li><span>{n}</span> <span class="t-{c}" style="float:right;font-weight:600">{v}</span></li>'
                 for n, v, c in L10_SCORECARD)
    iss = "".join(f'<li>{t}</li>' for t in L10_ISSUES)
    todos = "".join(f'<li>{t}<span class="owner-tag">{o}</span></li>' for t, o in L10_TODOS)
    heads = "".join(f'<li>{t}</li>' for t in L10_HEADLINES)
    html += (
        '<div class="card"><div class="section-header">EOS Level-10 Meeting</div>'
        '<div class="grid-4">'
        f'<div><div class="card-label">Scorecard</div><ul class="tight">{sc}</ul></div>'
        f'<div><div class="card-label">Issues</div><ul class="tight">{iss}</ul></div>'
        f'<div><div class="card-label">To-Dos</div><ul class="tight">{todos}</ul></div>'
        f'<div><div class="card-label">Headlines</div><ul class="tight">{heads}</ul></div>'
        '</div></div>'
    )
    st.markdown(html, unsafe_allow_html=True)

    # AI Copilot reveals (canned — faithful to the original "Diagnose 🪄")
    st.markdown('<div class="section-header">🪄 AI Copilot — Diagnostics</div>', unsafe_allow_html=True)
    for name, pm, status, amt, margin, kind, diag in PORTFOLIO_HEALTH:
        if diag:
            with st.expander(f"🪄 Diagnose — {name}"):
                st.markdown(diagnose_text(name))
                st.button("Approve Solution", key=f"appr_{name}")


def render_portfolio():
    # Days-remaining values live on the base templates; key by base job id.
    rows = ""
    days_map = {"25-177": "45", "25-141": "12", "25-261": "60", "25-271": "22",
                "25-254": "5", "25-201": "18", "25-093": "35", "25-290": "4"}
    for i, (cur_id, name, pm, state, phase, amt, margin, status, kind) in enumerate(generate_portfolio_rows()):
        base = SAMPLE_JOBS[i % 8]
        days = days_map[base["id"]]
        mark = '<span class="ai-mark">🪄</span>' if status in ("At Risk", "Watch") else ""
        rows += (f'<tr><td>{cur_id}</td><td>{name}{mark}</td><td>{pm}</td><td>{state}</td>'
                 f'<td>{phase}</td><td>{amt}</td><td>{margin}</td><td>{pill(status, kind)}</td>'
                 f'<td>{days}</td></tr>')
    st.markdown(
        '<div class="card"><div class="section-header">All Active Jobs</div>'
        '<table class="data"><thead><tr><th>Job ID</th><th>Job Name</th><th>PM</th><th>State</th>'
        '<th>Phase</th><th>Contract $</th><th>Est. Margin</th><th>Status</th><th>Days Remaining</th>'
        f'</tr></thead><tbody>{rows}</tbody></table></div>',
        unsafe_allow_html=True,
    )


def render_schedule():
    cols = ""
    for day, cards in SCHEDULE.items():
        inner = f'<div class="day-head">{day}</div>'
        if not cards:
            inner += '<div class="sched-empty">No active crews</div>'
        for name, accent, lead, work, solve in cards:
            mark = '<span class="ai-mark">🪄 Solve</span>' if solve else ""
            inner += (f'<div class="sched {accent}"><div class="name">{name}{mark}</div>'
                      f'<div class="lead">Lead: {lead}</div><div>{work}</div></div>')
        cols += f'<div>{inner}</div>'
    st.markdown(
        f'<div class="card"><div class="section-header">Weekly Schedule</div>'
        f'<div class="grid-7">{cols}</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="section-header">🪄 AI Copilot — Schedule Conflicts</div>', unsafe_allow_html=True)
    for day, cards in SCHEDULE.items():
        for name, accent, lead, work, solve in cards:
            if solve:
                with st.expander(f"🪄 Solve — {name} ({day})"):
                    st.markdown(solve_text(name))
                    st.button("Approve Proposal", key=f"solve_{day}_{name}")


def render_equipment():
    cards = ""
    kind_map = {"On Job": "blue", "Available": "green", "Needs Service": "red"}
    for ref, status, _c, name, loc, days in EQUIPMENT:
        cards += (f'<div class="eq"><div class="top"><span class="ref">{ref}</span>'
                  f'{pill(status, kind_map[status])}</div><div class="nm">{name}</div>'
                  f'<div class="meta"><span>{loc}</span><span>{days}</span></div></div>')
    st.markdown(
        f'<div class="card"><div class="section-header">Equipment</div>'
        f'<div class="grid-eq">{cards}</div></div>',
        unsafe_allow_html=True,
    )


def render_fleet():
    alerts = "".join(f'<li><strong>{n}:</strong> {m}</li>' for n, m in FLEET_ALERTS)
    st.markdown(
        f'<div class="alert"><div class="hd">Critical Compliance Alerts</div>'
        f'<ul class="tight">{alerts}</ul></div>',
        unsafe_allow_html=True,
    )
    with st.expander("🪄 Resolve All — draft compliance SMS to Bob, Tom, and John"):
        st.markdown(SMS_DRAFT)
        st.button("Approve & Send All", key="sms_send")

    rows = ""
    kind_map = {"Moving": "green", "Parked on Site": "blue", "No Signal": "red"}
    for driver, veh, job, ping, miles, status, _c in FLEET_GPS:
        rows += (f'<tr><td>{driver}</td><td>{veh}</td><td>{job}</td><td>{ping}</td>'
                 f'<td>{miles}</td><td>{pill(status, kind_map[status])}</td></tr>')
    st.markdown(
        '<div class="card"><div class="section-header">Fleet GPS</div>'
        '<table class="data"><thead><tr><th>Driver</th><th>Vehicle</th><th>Current Job</th>'
        '<th>Last GPS Ping</th><th>Miles Today</th><th>Status</th></tr></thead>'
        f'<tbody>{rows}</tbody></table></div>',
        unsafe_allow_html=True,
    )


def render_scorecard():
    rows = ""
    for metric, owner, goal, wks, trend, tcls in SCORECARD:
        cells = "".join(f'<td class="cell-{flag}">{v}</td>' for v, flag in wks)
        trend_color = {"green": "t-green", "red": "t-red", "amber": "t-amber", "flat": "t-muted"}[tcls]
        rows += (f'<tr><td>{metric}</td><td>{owner}</td><td>{goal}</td>{cells}'
                 f'<td class="{trend_color}" style="font-weight:700">{trend}</td></tr>')
    st.markdown(
        '<div class="card"><div class="section-header">Weekly Scorecard</div>'
        '<table class="data"><thead><tr><th>Metric</th><th>Owner</th><th>Goal</th>'
        '<th>Wk 1</th><th>Wk 2</th><th>Wk 3</th><th>Wk 4</th><th>Trend</th></tr></thead>'
        f'<tbody>{rows}</tbody></table></div>',
        unsafe_allow_html=True,
    )


def render_sales():
    cols = ""
    val_color = {"amber": "t-amber", "blue": "t-blue", "green": "t-green", "green-bg": "t-green"}
    for title, (color, deals) in SALES.items():
        cards = ""
        won = " won" if color == "green-bg" else ""
        for name, sub, val in deals:
            cards += (f'<div class="kan{won}"><div class="knm">{name}</div>'
                      f'<div class="ksub">{sub}</div>'
                      f'<div class="kval {val_color[color]}">{val}</div></div>')
        cols += (f'<div><div class="kan-col-head"><span>{title}</span>'
                 f'<span class="kan-count">{len(deals)}</span></div>{cards}</div>')
    st.markdown(
        f'<div class="card"><div class="section-header">Sales Pipeline</div>'
        f'<div class="grid-4">{cols}</div></div>',
        unsafe_allow_html=True,
    )


def render_marketing():
    stats = ""
    for v, l, color in MKT_STATS:
        cls = f" t-{color}" if color else ""
        stats += f'<div class="stat"><div class="v{cls}">{v}</div><div class="l">{l}</div></div>'
    bars = ""
    for state, pct in MKT_BARS:
        bars += (f'<div class="barrow"><span class="st">{state}</span>'
                 f'<div class="bartrack"><div class="barfill" style="width:{pct}%"></div></div>'
                 f'<span class="barval">{pct}%</span></div>')
    st.markdown(
        f'<div class="grid-4" style="margin-bottom:14px">{stats}</div>'
        f'<div class="card"><div class="section-header">Win Rate by State</div>{bars}</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# APP
# ---------------------------------------------------------------------------

def main():
    st.set_page_config(page_title="Field Operations Scorecard",
                       layout="wide", initial_sidebar_state="collapsed")
    st.markdown(CSS, unsafe_allow_html=True)

    today = datetime.now().strftime("%a, %b %d, %Y").upper()
    st.markdown(
        f'<div class="topnav"><span class="brand">APEX INFRASTRUCTURE</span>'
        f'<span class="nav-right"><span class="nav-date">{today}</span>'
        f'<span class="live-badge">Live</span></span></div>',
        unsafe_allow_html=True,
    )

    # AI Copilot in the sidebar (faithful to the Cmd+K copilot — canned reply)
    with st.sidebar:
        st.markdown("### ✨ Apex AI Copilot")
        st.caption(AI_COPILOT_GREETING)
        q = st.text_input("Ask AI", placeholder="Find patterns, diagnose issues, schedule crews…",
                          label_visibility="collapsed")
        if q:
            st.markdown(AI_INSIGHT)

    tabs = st.tabs(["Dashboard", "Portfolio", "Schedule", "Equipment",
                    "Fleet", "Scorecard", "Sales", "Marketing"])
    with tabs[0]:
        render_dashboard()
    with tabs[1]:
        render_portfolio()
    with tabs[2]:
        render_schedule()
    with tabs[3]:
        render_equipment()
    with tabs[4]:
        render_fleet()
    with tabs[5]:
        render_scorecard()
    with tabs[6]:
        render_sales()
    with tabs[7]:
        render_marketing()


if __name__ == "__main__":
    main()
