"""
1099 Clock-In & Invoicing (demo) for CEDARLINE CONTRACTING.
Python / Streamlit rebuild matching the LIVE sunbelt-1099-clock-in-app layout.

What changed & why: rebuilt to mirror the REAL app — a contractor Field Portal
(clock in/out) + an Admin side (dashboard, contractors, jobs, time review, and a
weekly invoice run with real overtime/per-diem math). Per Lonna: LIGHT mode, plain
industrial fonts (Barlow Condensed + DM Sans), a VIOLET accent (distinct from the
green #1 and blue #2 demos), a fictional company (Cedarline Contracting), and the
repo's own synthetic dataset (no real Sunbelt data / Google Sheet). The clock math,
invoice generation and dashboard stats are real Python. Built 2026-06-23.
"""

from datetime import datetime
import streamlit as st

COMPANY = "CEDARLINE CONTRACTING"
PER_DIEM_RATE = 50
OT_THRESHOLD = 40
OT_MULT = 1.5
WEEK_ENDING = "2026-05-08"          # Saturday; pay date = +7 -> 2026-05-15 -> "051526"
PAY_DATE_CODE = "051526"

# ---------------------------------------------------------------------------
# SEED DATA (synthetic — straight from the repo's portfolio build guide)
# ---------------------------------------------------------------------------

CONTRACTORS = [
    {"key": "alex", "name": "Alex Rivera", "id": "D-SUB-001", "pay": "Hourly", "rate": 24.00,
     "salary": 0, "prefix": "AR", "status": "Active", "claim": "Approved", "email": "alex.rivera@example.com"},
    {"key": "morgan", "name": "Morgan Lee", "id": "D-SUB-002", "pay": "Hourly", "rate": 26.50,
     "salary": 0, "prefix": "ML", "status": "Active", "claim": "Approved", "email": "morgan.lee@example.com"},
    {"key": "taylor", "name": "Taylor Brooks", "id": "D-SUB-003", "pay": "Salaried", "rate": 0,
     "salary": 1850.00, "prefix": "TB", "status": "Active", "claim": "Approved", "email": "taylor.brooks@example.com"},
    {"key": "casey", "name": "Casey Nguyen", "id": "D-SUB-004", "pay": "Hourly", "rate": 25.25,
     "salary": 0, "prefix": "CN", "status": "Active", "claim": "Pending", "email": "casey.nguyen@example.com"},
    {"key": "jordan", "name": "Jordan Pierce", "id": "D-SUB-005", "pay": "Hourly", "rate": 28.00,
     "salary": 0, "prefix": "JP", "status": "Active", "claim": "Approved", "email": "jordan.pierce@example.com"},
    {"key": "priya", "name": "Priya Shah", "id": "D-SUB-006", "pay": "Hourly", "rate": 30.00,
     "salary": 0, "prefix": "PS", "status": "Active", "claim": "Pending", "email": "priya.shah@example.com"},
]
C_BY_NAME = {c["name"]: c for c in CONTRACTORS}

JOBS = [
    {"id": "D-100", "name": "Civic Park Athletic Complex", "status": "Active"},
    {"id": "D-140", "name": "North Ridge Tennis Courts", "status": "Active"},
    {"id": "D-175", "name": "Westside School Track", "status": "Active"},
    {"id": "D-210", "name": "Riverbend Field House", "status": "Completed"},
]
J_BY_ID = {j["id"]: j for j in JOBS}

SEED_LOGS = [
    {"id": "TL-001", "name": "Alex Rivera", "jobId": "D-100", "start": "2026-05-04 07:02",
     "end": "2026-05-04 16:05", "hours": 9.00, "perDiem": True, "status": "Closed", "ref": ""},
    {"id": "TL-002", "name": "Morgan Lee", "jobId": "D-140", "start": "2026-05-05 06:58",
     "end": "2026-05-05 16:01", "hours": 9.00, "perDiem": False, "status": "Closed", "ref": ""},
    {"id": "TL-003", "name": "Alex Rivera", "jobId": "D-100", "start": "2026-05-05 07:00",
     "end": "2026-05-05 17:30", "hours": 10.50, "perDiem": False, "status": "Closed", "ref": ""},
    {"id": "TL-004", "name": "Taylor Brooks", "jobId": "D-175", "start": "2026-05-06 07:10",
     "end": "2026-05-06 15:40", "hours": 8.50, "perDiem": True, "status": "Closed", "ref": ""},
    {"id": "TL-005", "name": "Morgan Lee", "jobId": "D-140", "start": "2026-05-06 06:55",
     "end": None, "hours": None, "perDiem": False, "status": "Open", "ref": ""},
    # Jordan Pierce — a full week (47 hrs) that crosses 40, so invoicing shows the overtime split
    {"id": "TL-006", "name": "Jordan Pierce", "jobId": "D-100", "start": "2026-05-04 06:50",
     "end": "2026-05-04 16:35", "hours": 9.50, "perDiem": False, "status": "Closed", "ref": ""},
    {"id": "TL-007", "name": "Jordan Pierce", "jobId": "D-175", "start": "2026-05-05 06:45",
     "end": "2026-05-05 17:00", "hours": 10.00, "perDiem": True, "status": "Closed", "ref": ""},
    {"id": "TL-008", "name": "Jordan Pierce", "jobId": "D-100", "start": "2026-05-06 07:00",
     "end": "2026-05-06 16:05", "hours": 9.00, "perDiem": False, "status": "Closed", "ref": ""},
    {"id": "TL-009", "name": "Jordan Pierce", "jobId": "D-140", "start": "2026-05-07 06:55",
     "end": "2026-05-07 16:40", "hours": 9.50, "perDiem": False, "status": "Closed", "ref": ""},
    {"id": "TL-010", "name": "Jordan Pierce", "jobId": "D-100", "start": "2026-05-08 07:05",
     "end": "2026-05-08 16:10", "hours": 9.00, "perDiem": False, "status": "Closed", "ref": ""},
]
SEED_INVOICES = []   # start clean; the weekly billing run is the source of invoices

T = {  # EN / ES strings for the field portal
    "ready": ("Ready to Work", "Listo para trabajar"), "active": ("Job Active", "Trabajo activo"),
    "select": ("Select Job", "Seleccionar trabajo"), "start": ("Start Job", "Empezar Trabajo"),
    "end": ("End Job", "Terminar Trabajo"), "confirm": ("Confirm End", "Confirmar fin"),
    "cancel": ("Cancel", "Cancelar"), "perdiem": ("Claim $50 per diem for today", "Reclamar $50 de viáticos por hoy"),
    "running": ("Paid time is running from Start Job until End Job.",
                "El tiempo pagado corre desde Empezar hasta Terminar Trabajo."),
    "week": ("This Week's Hours", "Horas de esta semana"), "notes": ("Notes", "Notas"),
}

# ---------------------------------------------------------------------------
# LOGIC — clock math, invoice generation, stats (ported from apps-script/Code.js)
# ---------------------------------------------------------------------------

def hours_between(start_iso, end_iso):
    s = datetime.strptime(start_iso, "%Y-%m-%d %H:%M")
    e = datetime.strptime(end_iso, "%Y-%m-%d %H:%M")
    minutes = max(0, round((e - s).total_seconds() / 60))
    return round(minutes / 60 * 100) / 100


def generate_invoices(week_ending):
    """Build invoices for closed+uninvoiced logs: 40-hr OT split + per diem, per contractor."""
    logs = st.session_state.logs
    new_invoices = []
    by_contractor = {}
    for lg in logs:
        if lg["status"] == "Closed":
            by_contractor.setdefault(lg["name"], []).append(lg)
    for name, clogs in by_contractor.items():
        c = C_BY_NAME[name]
        lines, subtotal = [], 0.0
        if c["pay"] == "Salaried":
            subtotal = c["salary"]
            lines.append(("Weekly Salary", c["salary"]))
        else:
            regular_remaining = OT_THRESHOLD
            for lg in sorted(clogs, key=lambda x: x["start"]):
                h = lg["hours"] or 0
                reg = min(h, max(0, regular_remaining))
                ot = max(0, h - reg)
                regular_remaining -= reg
                reg_amt = round(reg * c["rate"], 2)
                ot_amt = round(ot * c["rate"] * OT_MULT, 2)
                subtotal += reg_amt + ot_amt
                if reg_amt:
                    lines.append(("Regular Hours", reg_amt))
                if ot_amt:
                    lines.append(("Overtime Hours", ot_amt))
            pd_days = sum(1 for lg in clogs if lg["perDiem"])
            if pd_days:
                pd_amt = round(pd_days * PER_DIEM_RATE, 2)
                subtotal += pd_amt
                lines.append(("Per Diem", pd_amt))
        total = round(subtotal, 2)
        num = f'{c["prefix"]}-{PAY_DATE_CODE}'
        new_invoices.append({"num": num, "name": name, "week": week_ending, "amount": total,
                             "status": "Generated", "export": "Pending", "lines": lines})
        for lg in clogs:
            lg["status"] = "Invoiced"
            lg["ref"] = num
    return new_invoices


def compute_stats():
    logs = st.session_state.logs
    invoices = st.session_state.invoices
    hourly_liab = 0.0
    for lg in logs:
        if lg["hours"]:
            c = C_BY_NAME.get(lg["name"])
            if c and c["pay"] == "Hourly":
                hourly_liab += lg["hours"] * c["rate"]
            if lg["perDiem"]:
                hourly_liab += PER_DIEM_RATE
    return {
        "Active Contractors": sum(1 for c in CONTRACTORS if c["status"] == "Active"),
        "Approved Mappings": sum(1 for c in CONTRACTORS if c["claim"] == "Approved"),
        "Pending Claims": sum(1 for c in CONTRACTORS if c["claim"] == "Pending"),
        "All Jobs": len(JOBS),
        "Clocked In": sum(1 for lg in logs if lg["status"] == "Open"),
        "Uninvoiced Logs": sum(1 for lg in logs if lg["status"] == "Closed"),
        "Weekly Hours": round(sum(lg["hours"] or 0 for lg in logs), 2),
        "Estimated Liability": round(hourly_liab, 2),
        "Per Diem Claims": sum(1 for lg in logs if lg["perDiem"]),
        "Invoices Generated": len(invoices),
        "Exported Invoices": sum(1 for iv in invoices if iv["export"] == "Exported"),
        "Pending Mappings": sum(1 for c in CONTRACTORS if c["claim"] == "Pending"),
    }

# ---------------------------------------------------------------------------
# STYLES — LIGHT "industrial" theme, violet accent, hard-edged cards
# ---------------------------------------------------------------------------

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Archivo:wght@600;700;800&display=swap');

:root{
  --violet:#7C3AED; --violet-2:#6D28D9; --violet-soft:#F3EEFE; --violet-line:#E4D8FB;
  --bg:#F6F7F9; --panel:#FFFFFF; --line:#E8EAEE; --line-2:#EFF1F4;
  --ink:#14161B; --muted:#6B7280;
  --g-bg:#DCFCE7; --g-tx:#15803D; --r-bg:#FEE2E2; --r-tx:#B91C1C;
  --a-bg:#FEF3C7; --a-tx:#B45309; --b-bg:#DBEAFE; --b-tx:#1D4ED8; --grey-bg:#EEF0F3; --grey-tx:#5A6270;
}
header[data-testid="stHeader"]{display:none;}
[data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer{display:none;}
.stApp{background:var(--bg);}
.block-container{max-width:1500px; padding:1.4rem 2.6rem 3rem;}
html, body, [class*="css"]{font-family:'Inter',sans-serif; color:var(--ink); font-size:15px;
  -webkit-font-smoothing:antialiased;}
[data-testid="stSidebar"]{background:#fff; border-right:1px solid var(--line);}
.disp{font-family:'Archivo',sans-serif;}

/* headings */
.eyebrow{font-size:11.5px; font-weight:700; text-transform:uppercase; letter-spacing:.1em; color:var(--violet);}
.h1{font-family:'Archivo',sans-serif; font-weight:800; font-size:34px; line-height:1.05;
  letter-spacing:-.02em; margin:4px 0 0; color:var(--ink);}
.h2{font-family:'Archivo',sans-serif; font-weight:700; font-size:19px; margin:0;}

/* card */
.bcard{background:var(--panel); border:1px solid var(--line); border-radius:16px;
  box-shadow:0 1px 2px rgba(20,22,27,.04), 0 8px 24px rgba(20,22,27,.04); padding:22px 24px; margin-bottom:20px;}
.bhead{display:flex; align-items:center; gap:10px; font-family:'Archivo',sans-serif; font-weight:700;
  font-size:16px; color:var(--ink); margin:0 0 16px; padding-bottom:14px; border-bottom:1px solid var(--line-2);}
.bhead .ic{display:inline-flex; align-items:center; justify-content:center; width:28px; height:28px;
  border-radius:9px; background:var(--violet-soft); color:var(--violet); font-size:13px;}

/* sidebar brand */
.sb-co{font-size:10.5px; font-weight:700; letter-spacing:.14em; color:var(--muted); text-transform:uppercase;}
.sb-brand{display:flex; align-items:center; gap:11px; font-family:'Archivo',sans-serif; font-weight:800;
  font-size:21px; line-height:1; margin-top:6px; color:var(--ink);}
.sb-brand::before{content:'⏱'; display:inline-flex; align-items:center; justify-content:center; width:36px;
  height:36px; border-radius:11px; background:var(--violet); color:#fff; font-size:18px;}
.demo-banner{background:var(--violet-soft); border:1px solid var(--violet-line); color:var(--violet-2);
  border-radius:10px; padding:8px 11px; font-size:11px; font-weight:600; letter-spacing:.02em;
  text-align:center; margin:16px 0 6px;}

/* pills */
.pill{display:inline-block; font-size:11px; font-weight:600; padding:3px 10px; border-radius:999px; letter-spacing:.01em;}
.pill.green{background:var(--g-bg); color:var(--g-tx);} .pill.red{background:var(--r-bg); color:var(--r-tx);}
.pill.amber{background:var(--a-bg); color:var(--a-tx);} .pill.blue{background:var(--b-bg); color:var(--b-tx);}
.pill.grey{background:var(--grey-bg); color:var(--grey-tx);}

/* KPI tiles */
.kpis{display:grid; grid-template-columns:repeat(4,1fr); gap:16px;}
.kpi{position:relative; background:var(--panel); border:1px solid var(--line); border-radius:14px;
  box-shadow:0 1px 2px rgba(20,22,27,.04); padding:16px 18px; overflow:hidden;}
.kpi::before{content:''; position:absolute; left:0; top:0; bottom:0; width:3px; background:transparent;}
.kpi.accent::before{background:var(--violet);} .kpi.danger::before{background:var(--r-tx);}
.kpi .l{font-size:11.5px; font-weight:600; text-transform:uppercase; letter-spacing:.04em; color:var(--muted);}
.kpi .v{font-family:'Archivo',sans-serif; font-weight:800; font-size:32px; line-height:1; margin-top:8px; color:var(--ink);}
.kpi.accent .v{color:var(--violet);} .kpi.danger .v{color:var(--r-tx);}

/* status card (field) */
.statuscard{text-align:center; border:1px solid var(--line); border-radius:18px;
  box-shadow:0 1px 2px rgba(20,22,27,.04), 0 10px 30px rgba(20,22,27,.05);
  background:linear-gradient(180deg,#fff,#FBFAFF); padding:30px 22px;}
.statuscard .ring{width:84px; height:84px; border-radius:50%; margin:0 auto 14px;
  display:flex; align-items:center; justify-content:center; font-size:34px; background:var(--violet-soft);
  color:var(--violet); box-shadow:0 0 0 8px rgba(124,58,237,.06);}
.statuscard.active .ring{background:var(--g-bg); color:var(--g-tx); box-shadow:0 0 0 8px rgba(21,128,61,.07);}
.statuscard .eb{font-size:12px; font-weight:700; text-transform:uppercase; letter-spacing:.1em; color:var(--muted);}
.statuscard .big{font-family:'Archivo',sans-serif; font-weight:800; font-size:30px; margin-top:6px; color:var(--ink);}
.statuscard .started{font-size:13px; color:var(--muted); margin-top:6px;}

/* tables */
table.t{width:100%; border-collapse:collapse; font-size:14px;}
table.t th{font-size:11.5px; font-weight:600; text-transform:uppercase; letter-spacing:.04em;
  color:var(--muted); text-align:left; padding:11px 12px; border-bottom:1px solid var(--line);}
table.t td{padding:12px 12px; border-bottom:1px solid var(--line-2); vertical-align:middle;}
table.t tr:hover td{background:#FBFAFE;}
table.t td.r, table.t th.r{text-align:right;}
table.t tfoot td{font-weight:700; border-top:1px solid var(--line); border-bottom:none; background:#FBFAFE;}
.sub2{font-size:12px; color:var(--muted);}
.muted{color:var(--muted);} .b{font-weight:600;}
.empty{color:var(--muted); font-size:13px; padding:14px 2px;}
@media (max-width:1100px){ .kpis{grid-template-columns:repeat(2,1fr);} }
</style>
"""

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def pill(text, kind):
    return f'<span class="pill {kind}">{text}</span>'


def page_title(eyebrow, title, extra=""):
    st.markdown(f'<div class="eyebrow">{eyebrow}</div><div class="h1 disp">{title}</div>{extra}',
                unsafe_allow_html=True)


def ensure_state():
    if "logs" not in st.session_state:
        st.session_state.logs = [dict(x) for x in SEED_LOGS]
    if "invoices" not in st.session_state:
        st.session_state.invoices = [dict(x) for x in SEED_INVOICES]
    if "clock" not in st.session_state:
        st.session_state.clock = {}      # contractor -> {"job","start","ending"}
    if "lang" not in st.session_state:
        st.session_state.lang = 0        # 0 EN, 1 ES

# ---------------------------------------------------------------------------
# FIELD PORTAL
# ---------------------------------------------------------------------------

def render_field(contractor_name):
    L = st.session_state.lang
    c = C_BY_NAME[contractor_name]
    clock = st.session_state.clock.get(contractor_name)

    cols = st.columns([3, 1])
    with cols[0]:
        st.markdown(f'<div class="eyebrow">Field Portal · {COMPANY}</div>'
                    f'<div class="h1 disp">{contractor_name}</div>', unsafe_allow_html=True)
    with cols[1]:
        if st.button("EN / ES", use_container_width=True):
            st.session_state.lang = 1 - L
            st.rerun()

    if c["claim"] == "Pending":
        st.warning(f"Pending admin approval — office approval is required before clock-in. "
                   f"(An admin approves {contractor_name.split()[0]} under **Admin → Claims**.)")
        return

    active = clock is not None
    ring = "🕒" if active else "📍"
    eb = T["active"][L] if active else T["ready"][L]
    big = J_BY_ID[clock["job"]]["name"] if active else T["select"][L]
    started = f'<div class="started">Started: {clock["start"][-5:]}</div>' if active else ""
    st.markdown(f'<div class="statuscard {"active" if active else ""}"><div class="ring">{ring}</div>'
                f'<div class="eb">{eb}</div><div class="big disp">{big}</div>{started}</div>',
                unsafe_allow_html=True)
    st.write("")

    # Work card (clock widget) ------------------------------------------------
    st.markdown('<div class="bhead disp"><span class="ic">●</span> Clock</div>', unsafe_allow_html=True)
    if not active:
        opts = [f'{j["id"]} - {j["name"]}' + ("" if j["status"] == "Active" else f' ({j["status"]})')
                for j in JOBS]
        pick = st.selectbox(T["select"][L], opts, index=None, placeholder=T["select"][L])
        st.text_area(T["notes"][L], key="field_notes_in")
        if st.button(f'▶ {T["start"][L]}', type="primary", disabled=pick is None, use_container_width=True):
            jid = pick.split(" - ")[0]
            st.session_state.clock[contractor_name] = {
                "job": jid, "start": datetime.now().strftime("%Y-%m-%d %H:%M"), "ending": False}
            st.rerun()
    elif not clock.get("ending"):
        st.info(f'**Job active.** {T["running"][L]}')
        if st.button(f'■ {T["end"][L]}', type="primary", use_container_width=True):
            st.session_state.clock[contractor_name]["ending"] = True
            st.rerun()
    else:
        pd = st.checkbox(T["perdiem"][L], key="field_pd")
        st.text_area(T["notes"][L], key="field_notes_out")
        a, b = st.columns(2)
        if a.button(T["cancel"][L], use_container_width=True):
            st.session_state.clock[contractor_name]["ending"] = False
            st.rerun()
        if b.button(f'✓ {T["confirm"][L]}', type="primary", use_container_width=True):
            start = clock["start"]
            end = datetime.now().strftime("%Y-%m-%d %H:%M")
            hrs = hours_between(start, end)
            jid = clock["job"]
            st.session_state.logs.append({
                "id": f"TL-{len(st.session_state.logs) + 1:03d}", "name": contractor_name, "jobId": jid,
                "start": start, "end": end, "hours": hrs, "perDiem": pd, "status": "Closed", "ref": ""})
            del st.session_state.clock[contractor_name]
            st.rerun()

    # This week's hours -------------------------------------------------------
    st.write("")
    rows, total = "", 0.0
    for lg in [x for x in st.session_state.logs if x["name"] == contractor_name]:
        pd_tag = ' <em class="sub2">Per diem</em>' if lg["perDiem"] else ""
        hrs = f'{lg["hours"]:.2f}' if lg["hours"] is not None else "—"
        total += lg["hours"] or 0
        rows += (f'<tr><td>{lg["start"][5:10].replace("-", "/")}</td>'
                 f'<td><span class="b">{lg["jobId"]}</span><div class="sub2">{J_BY_ID[lg["jobId"]]["name"]}{pd_tag}</div></td>'
                 f'<td class="r">{hrs}</td></tr>')
    body = rows or '<tr><td colspan="3" class="empty">No time logged this week.</td></tr>'
    st.markdown(f'<div class="bcard"><div class="bhead disp"><span class="ic">▦</span> {T["week"][L]}</div>'
                f'<table class="t"><thead><tr><th>Date</th><th>Job</th><th class="r">Hours</th></tr></thead>'
                f'<tbody>{body}</tbody><tfoot><tr><td colspan="2">Total</td><td class="r">{total:.2f}</td></tr>'
                f'</tfoot></table></div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# ADMIN PAGES
# ---------------------------------------------------------------------------

def admin_dashboard():
    page_title("Live data", "Admin Portal")
    st.write("")
    stats = compute_stats()
    accent = {"Clocked In", "Weekly Hours", "Estimated Liability"}
    danger = {"Pending Claims"}
    tiles = ""
    for label, val in stats.items():
        if label == "Pending Mappings":
            continue
        cls = "accent" if label in accent else ("danger" if (label in danger and val) else "")
        disp = f"${val:,.2f}" if label == "Estimated Liability" else (
            f"{val:.2f}" if label == "Weekly Hours" else val)
        tiles += f'<div class="kpi {cls}"><div class="l">{label}</div><div class="v">{disp}</div></div>'
    st.markdown(f'<div class="kpis">{tiles}</div>', unsafe_allow_html=True)

    st.write("")
    open_logs = [lg for lg in st.session_state.logs if lg["status"] == "Open"]
    rows = "".join(
        f'<tr><td class="b">{lg["name"]}</td><td>{lg["jobId"]} · {J_BY_ID[lg["jobId"]]["name"]}</td>'
        f'<td>{lg["start"][-5:]}</td><td>{pill("Open", "green")}</td></tr>' for lg in open_logs)
    body = rows or '<tr><td colspan="4" class="empty">No open clock-ins.</td></tr>'
    st.markdown('<div class="bcard"><div class="bhead disp"><span class="ic">●</span> Currently Clocked In</div>'
                '<table class="t"><thead><tr><th>Contractor</th><th>Job</th><th>Clock In</th><th>Status</th></tr>'
                f'</thead><tbody>{body}</tbody></table></div>', unsafe_allow_html=True)


def admin_contractors():
    page_title("Contractor Registry", "Contractors")
    st.write("")
    rows = ""
    for c in CONTRACTORS:
        rate = (f'${c["salary"]:,.2f} / week' if c["pay"] == "Salaried" else f'${c["rate"]:.2f} / hr')
        mapping = pill(c["claim"], "green" if c["claim"] == "Approved" else "amber")
        status = pill(c["status"], "green" if c["status"] == "Active" else "red")
        rows += (f'<tr><td><span class="b">{c["name"]}</span><div class="sub2">{c["id"]}</div></td>'
                 f'<td>{c["email"]}</td><td>{mapping}</td><td>{c["pay"]}</td><td>{rate}</td><td>{status}</td></tr>')
    st.markdown('<div class="bcard"><div class="bhead disp"><span class="ic">▦</span> Registry</div>'
                '<table class="t"><thead><tr><th>Name</th><th>Email</th><th>Mapping</th><th>Pay Type</th>'
                f'<th>Rate / Salary</th><th>Status</th></tr></thead><tbody>{rows}</tbody></table></div>',
                unsafe_allow_html=True)


def admin_jobs():
    page_title("All job sources", "Jobs")
    st.write("")
    rows = ""
    for j in sorted(JOBS, key=lambda x: x["id"]):
        status = pill(j["status"], "green" if j["status"] == "Active" else "red")
        rows += (f'<tr><td class="b">{j["id"]}</td><td>{j["name"]}</td><td>{status}</td>'
                 f'<td class="muted">MASTER JOB INDEX</td></tr>')
    st.markdown('<div class="bcard"><div class="bhead disp"><span class="ic">▦</span> Jobs</div>'
                '<table class="t"><thead><tr><th>Job ID</th><th>Job Name</th><th>Status</th><th>Source</th></tr>'
                f'</thead><tbody>{rows}</tbody></table></div>', unsafe_allow_html=True)


def admin_claims():
    page_title("Google profile mapping", "Contractor Claims")
    st.write("")
    pending = [c for c in CONTRACTORS if c["claim"] == "Pending"]
    if not pending:
        st.success("No pending contractor claims.")
    for c in pending:
        cols = st.columns([3, 1, 1])
        cols[0].markdown(f'**{c["name"]}** · {c["email"]} {pill("Pending", "amber")}', unsafe_allow_html=True)
        if cols[1].button("✓ Approve", key=f"appr_{c['key']}", type="primary"):
            c["claim"] = "Approved"
            st.rerun()
        if cols[2].button("✗ Reject", key=f"rej_{c['key']}"):
            c["claim"] = "Rejected"
            st.rerun()
    rows = ""
    for c in CONTRACTORS:
        kind = {"Approved": "green", "Rejected": "red", "Pending": "amber"}.get(c["claim"], "blue")
        rows += (f'<tr><td>{c["email"]}</td><td class="b">{c["name"]}</td><td>{pill(c["claim"], kind)}</td></tr>')
    st.markdown('<div class="bcard"><div class="bhead disp"><span class="ic">▦</span> All Claims</div>'
                '<table class="t"><thead><tr><th>Google Account</th><th>Contractor</th><th>Status</th></tr>'
                f'</thead><tbody>{rows}</tbody></table></div>', unsafe_allow_html=True)


def admin_time():
    page_title("Admin correction audit", "Time Review",
               f'<div class="sub2" style="margin-top:6px">Week ending Saturday {WEEK_ENDING}</div>')
    st.write("")
    f1, f2, f3 = st.columns(3)
    who = f1.selectbox("Contractor", ["All contractors"] + [c["name"] for c in CONTRACTORS])
    job = f2.selectbox("Job", ["All jobs"] + [j["id"] for j in JOBS])
    stat = f3.selectbox("Status", ["All", "Open", "Closed", "Invoiced", "Per diem claimed"])
    rows = ""
    for lg in st.session_state.logs:
        if who != "All contractors" and lg["name"] != who:
            continue
        if job != "All jobs" and lg["jobId"] != job:
            continue
        if stat == "Per diem claimed" and not lg["perDiem"]:
            continue
        if stat in ("Open", "Closed", "Invoiced") and lg["status"] != stat:
            continue
        kind = {"Invoiced": "blue", "Closed": "green", "Open": "amber"}.get(lg["status"], "blue")
        hrs = f'{lg["hours"]:.2f}' if lg["hours"] is not None else "—"
        rows += (f'<tr><td class="b">{lg["name"]}</td><td>{lg["jobId"]}</td><td>{lg["start"][5:]}</td>'
                 f'<td>{lg["end"][5:] if lg["end"] else "—"}</td><td class="r">{hrs}</td>'
                 f'<td>{"Yes" if lg["perDiem"] else "No"}</td><td>{pill(lg["status"], kind)}</td></tr>')
    body = rows or '<tr><td colspan="7" class="empty">No logs match selected filters.</td></tr>'
    st.markdown('<div class="bcard"><div class="bhead disp"><span class="ic">▦</span> Time Logs</div>'
                '<table class="t"><thead><tr><th>Contractor</th><th>Job</th><th>Start</th><th>End</th>'
                '<th class="r">Hours</th><th>Per Diem</th><th>Status</th></tr></thead>'
                f'<tbody>{body}</tbody></table></div>', unsafe_allow_html=True)


def admin_invoices():
    closed = sum(1 for lg in st.session_state.logs if lg["status"] == "Closed")
    page_title("Weekly billing run", "Invoices",
               f'<div class="sub2" style="margin-top:6px">Sunday–Saturday week ending {WEEK_ENDING}. '
               f'Closed uninvoiced logs: {closed}.</div>')
    st.write("")
    a, b = st.columns([1, 1])
    if a.button(f"▶ Run Weekly Invoices ({closed})", type="primary", disabled=closed == 0,
                use_container_width=True):
        new = generate_invoices(WEEK_ENDING)
        st.session_state.invoices.extend(new)
        st.success(f"Generated {len(new)} invoice(s) billing {closed} closed log(s).")
        st.rerun()

    csv = "Invoice Number,Contractor,Week Ending,Amount,Status\n" + "\n".join(
        f'{iv["num"]},{iv["name"]},{iv["week"]},{iv["amount"]:.2f},{iv["status"]}'
        for iv in st.session_state.invoices)
    b.download_button("⬇ Export CSV", csv, file_name=f"invoices_{WEEK_ENDING}.csv",
                      mime="text/csv", use_container_width=True,
                      disabled=len(st.session_state.invoices) == 0)

    rows = ""
    for iv in st.session_state.invoices:
        rows += (f'<tr><td class="b">{iv["num"]}</td><td>{iv["name"]}</td><td>{iv["week"]}</td>'
                 f'<td class="r">${iv["amount"]:,.2f}</td><td>{pill(iv["status"], "blue")}</td>'
                 f'<td>{iv["export"]}</td></tr>')
    body = rows or f'<tr><td colspan="6" class="empty">No invoices generated for week ending {WEEK_ENDING}.</td></tr>'
    st.markdown('<div class="bcard"><div class="bhead disp"><span class="ic">▦</span> Invoices</div>'
                '<table class="t"><thead><tr><th>Invoice #</th><th>Contractor</th><th>Week Ending</th>'
                '<th class="r">Amount</th><th>Status</th><th>Export</th></tr></thead>'
                f'<tbody>{body}</tbody></table></div>', unsafe_allow_html=True)


ADMIN_PAGES = {
    "Admin Portal": admin_dashboard, "Claims": admin_claims, "Contractors": admin_contractors,
    "Jobs": admin_jobs, "Time Review": admin_time, "Invoices": admin_invoices,
}

# ---------------------------------------------------------------------------
# APP
# ---------------------------------------------------------------------------

def main():
    st.set_page_config(page_title=f"1099 Clock-In — {COMPANY}", layout="wide",
                       initial_sidebar_state="expanded")
    st.markdown(CSS, unsafe_allow_html=True)
    ensure_state()

    with st.sidebar:
        st.markdown(f'<div class="sb-co">{COMPANY}</div><div class="sb-brand disp">1099 Control</div>'
                    '<div class="demo-banner">Demo Mode · Synthetic Data Only</div>', unsafe_allow_html=True)
        role = st.radio("View", ["Field Portal", "Admin"], horizontal=True)
        if role == "Field Portal":
            who = st.selectbox("Demo contractor", [c["name"] for c in CONTRACTORS], index=0)
        else:
            st.markdown("**Admin Portal**")
            page = st.radio("Page", list(ADMIN_PAGES.keys()), label_visibility="collapsed")

    if role == "Field Portal":
        render_field(who)
    else:
        ADMIN_PAGES[page]()


if __name__ == "__main__":
    main()
