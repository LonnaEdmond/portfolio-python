"""
Automated Reporting Engine — Email Gallery (demo) for STONEPATH SURFACING.
Python / Streamlit rebuild of the newsletter-portfolio / Apps Script reporting engine.

What changed & why: the real engine is Google Apps Script that builds HTML email
reports and self-sends on a schedule. This rebuilds the four reports it produces
(Daily Site Report, Weekly Project Summary, Weekly Business Review, Monthly
Operations Overview) as rendered email previews in a Streamlit gallery. Per Lonna:
LIGHT mode, plain industrial font (Archivo + Inter, no serif), an AMBER accent
(distinct from green #1 / blue #2 / violet #3), a fictional company (Stonepath
Surfacing), and fully synthetic data. Preview-only — nothing is ever sent; AI
meeting sections are canned. Built 2026-06-23.
"""

import streamlit as st

COMPANY = "Stonepath Surfacing"
SENDER = "Stonepath Operations"

# ---------------------------------------------------------------------------
# STYLES — light "publication" email look, amber accent, plain fonts
# ---------------------------------------------------------------------------

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo:wght@600;700;800&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@500;700&display=swap');

:root{
  --amber:#D97706; --amber-soft:#FCEFD9; --charcoal:#2F3437; --page:#F4F2EC;
  --card:#FFFFFF; --line:#DDE2E5; --muted:#6D7478; --fill:#FAFBF9;
  --g:#0C8F4C; --g-bg:#E7F6EE; --w:#B0700E; --w-bg:#FBF0DD;
  --r:#C0322F; --r-bg:#FBE9E9; --grey:#5b6168; --grey-bg:#EEF0F2;
}
header[data-testid="stHeader"]{display:none;}
[data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer{display:none;}
.stApp{background:var(--page);}
.block-container{max-width:900px; padding-top:0.7rem; padding-bottom:2.5rem;}
html, body, [class*="css"]{font-family:'Inter',sans-serif; color:var(--charcoal); -webkit-font-smoothing:antialiased;}
[data-testid="stSidebar"]{background:#fff; border-right:1px solid var(--line);}
.disp{font-family:'Archivo',sans-serif;}

/* sidebar */
.sb-co{font-size:10px; font-weight:800; letter-spacing:.16em; color:var(--amber); text-transform:uppercase;}
.sb-brand{font-family:'Archivo',sans-serif; font-weight:800; font-size:22px; text-transform:uppercase; line-height:1;}
.sb-sub{font-family:'JetBrains Mono',monospace; font-size:10px; color:var(--muted); letter-spacing:.05em; margin-top:2px;}
.demo-banner{background:var(--amber-soft); border:1px solid var(--amber); color:#8a4d05; border-radius:6px;
  padding:6px 9px; font-size:10px; font-weight:700; text-transform:uppercase; letter-spacing:.05em;
  text-align:center; margin:10px 0 12px;}

/* "email client" frame */
.mailbar{display:flex; justify-content:space-between; align-items:center; font-size:11.5px; color:var(--muted);
  border:1px solid var(--line); border-bottom:none; background:#fff; border-radius:8px 8px 0 0; padding:8px 14px;}
.mailbar .subj{font-weight:700; color:var(--charcoal);}
.mailbar .from{font-family:'JetBrains Mono',monospace;}

/* email card */
.email{background:var(--card); border:2px solid var(--charcoal); border-radius:0 0 8px 8px; padding:24px;
  box-shadow:0 14px 30px rgba(32,38,41,.08);}
.etitle{font-family:'Archivo',sans-serif; font-weight:800; font-size:28px; text-transform:uppercase; line-height:1;}
.esub{font-size:13px; color:#5F666A; margin-top:5px;}
.erule{height:5px; background:var(--amber); margin:16px 0 6px;}

/* sections */
.sec{margin-top:18px;}
.sech{font-family:'Archivo',sans-serif; font-weight:800; font-size:16px; text-transform:uppercase;
  border-bottom:2px solid var(--charcoal); padding-bottom:5px; margin-bottom:11px; letter-spacing:.02em;}

/* KPI grid */
.kpis{display:grid; grid-template-columns:repeat(auto-fit,minmax(120px,1fr)); gap:9px;}
.kpi{border:1px solid var(--line); background:var(--fill); border-radius:5px; padding:9px 10px;}
.kpi .kl{font-size:9.5px; font-weight:700; text-transform:uppercase; letter-spacing:.05em; color:var(--muted);}
.kpi .kv{font-family:'Archivo',sans-serif; font-weight:800; font-size:23px; line-height:1; margin-top:4px;}

/* report tables */
table.rt{width:100%; border-collapse:collapse; font-size:12px; margin-top:2px;}
table.rt th{background:var(--charcoal); color:#fff; font-size:10px; font-weight:700; text-transform:uppercase;
  letter-spacing:.04em; text-align:left; padding:7px 9px;}
table.rt td{border:1px solid var(--line); padding:6px 9px;}
table.rt th.r, table.rt td.r{text-align:right;}
table.rt tr:nth-child(even) td{background:var(--fill);}

/* bullets */
ul.bl{list-style:none; margin:0; padding:0;}
ul.bl li{font-size:12.5px; padding:5px 0; border-bottom:1px solid #F0F0EC; display:flex; gap:8px; align-items:flex-start;}
ul.bl li:last-child{border-bottom:none;}
.dot{width:7px; height:7px; border-radius:50%; margin-top:5px; flex:none;}
.dot.amber{background:var(--w);} .dot.red{background:var(--r);} .dot.green{background:var(--g);}

/* status pill */
.tag{font-size:9.5px; font-weight:800; padding:2px 8px; border-radius:999px; text-transform:uppercase; letter-spacing:.03em;}
.tag.green{background:var(--g-bg); color:var(--g);} .tag.amber{background:var(--w-bg); color:var(--w);}
.tag.red{background:var(--r-bg); color:var(--r);} .tag.grey{background:var(--grey-bg); color:var(--grey);}

/* meeting brief */
.mb-source{font-family:'JetBrains Mono',monospace; font-size:11px; color:var(--muted); margin-bottom:6px;}
.mb-lead{font-size:13px; line-height:1.55; margin-bottom:12px;}
.mb-cols{display:grid; grid-template-columns:1fr 1fr; gap:16px;}
.mb-h{font-size:11px; font-weight:800; text-transform:uppercase; letter-spacing:.04em; color:var(--muted); margin-bottom:6px;}
.bar-row{margin:6px 0;}
.bar-row .bl2{font-size:11px; display:flex; justify-content:space-between; margin-bottom:2px;}
.bar-track{height:12px; background:#EEF0F2; border-radius:3px; overflow:hidden;}
.bar-fill{height:100%;}
.mb-todos{margin-top:14px;}

/* cards (bids / health) */
.bidcard{border:1px solid var(--line); border-left:3px solid var(--amber); border-radius:6px; padding:10px 12px;
  margin-bottom:8px; display:flex; justify-content:space-between; align-items:center;}
.bidcard .bn{font-weight:700; font-size:13px;} .bidcard .bw{font-size:10.5px; color:var(--muted); margin-top:1px;}
.bidcard .ba{font-family:'Archivo',sans-serif; font-weight:800; font-size:17px;}
.totband{background:var(--charcoal); color:#fff; border-radius:6px; padding:9px 12px; font-family:'Archivo',sans-serif;
  font-weight:700; text-transform:uppercase; font-size:13px; text-align:center; margin-top:4px;}
.health{border:1px solid var(--line); border-radius:6px; padding:10px 12px; margin-bottom:8px;}
.health .hh{display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;}
.health .hn{font-weight:700; font-size:13px;} .health .hb{font-size:12px; color:#444; line-height:1.45;}

.metricval td:last-child{font-family:'JetBrains Mono',monospace; text-align:right; font-weight:700;}
.efoot{font-size:11px; color:var(--muted); border-top:1px solid var(--line); margin-top:20px; padding-top:12px;}
</style>
"""

# ---------------------------------------------------------------------------
# HTML helpers
# ---------------------------------------------------------------------------

def kpi_grid(cells):
    inner = "".join(f'<div class="kpi"><div class="kl">{l}</div><div class="kv">{v}</div></div>' for l, v in cells)
    return f'<div class="kpis">{inner}</div>'


def sec(title, inner):
    return f'<div class="sec"><div class="sech">{title}</div>{inner}</div>'


def table(cols, rows, right=()):
    th = "".join(f'<th class="{"r" if i in right else ""}">{c}</th>' for i, c in enumerate(cols))
    trs = ""
    for row in rows:
        tds = "".join(f'<td class="{"r" if i in right else ""}">{c}</td>' for i, c in enumerate(row))
        trs += f"<tr>{tds}</tr>"
    return f'<table class="rt"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'


def metric_table(rows):
    trs = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in rows)
    return f'<table class="rt metricval"><tbody>{trs}</tbody></table>'


def bullets(items):
    lis = "".join(f'<li><span class="dot {k}"></span><span>{t}</span></li>' for k, t in items)
    return f'<ul class="bl">{lis}</ul>'


def tag(text):
    kind = {"OVER": "red", "ON TRACK": "green", "WATCH": "amber", "ACTIVE": "grey"}.get(text, "grey")
    return f'<span class="tag {kind}">{text}</span>'


def bid_cards(items, total=None):
    html = ""
    for name, amt, week in items:
        wk = f'<div class="bw">{week}</div>' if week else ""
        html += (f'<div class="bidcard"><div><div class="bn">{name}</div>{wk}</div>'
                 f'<div class="ba">{amt}</div></div>')
    if total:
        html += f'<div class="totband">{total}</div>'
    return html


def action_chart(open_n, done_n, new_n):
    mx = max(open_n, done_n, new_n, 1)
    bars = [("Open to-dos", open_n, "var(--amber)"), ("Completed", done_n, "var(--g)"),
            ("New actions", new_n, "var(--charcoal)")]
    out = ""
    for label, n, color in bars:
        out += (f'<div class="bar-row"><div class="bl2"><span>{label}</span><span>{n}</span></div>'
                f'<div class="bar-track"><div class="bar-fill" style="width:{n / mx * 100:.0f}%;background:{color}"></div></div></div>')
    return out


def meeting_brief():
    highlights = ["Northgate HS Track surfacing completed two days early",
                  "Delta crew onboarding finished ahead of schedule",
                  "Quarterly safety audit passed with zero findings"]
    achievements = ["Zero recordable incidents — 142 days", "Civic Park mobilized under budget"]
    todos = [("Open", "K. Ward", "Resolve Lakeside margin overrun", "Vendor credit under review"),
             ("Done", "M. Lee", "Schedule Westside paver service", "Service booked 06/24"),
             ("Open", "T. Brooks", "Collect Riverside 91+ A/R", "Call scheduled with Parks Dept"),
             ("New", "R. Alvarez", "Stage materials for Summit phase 1", "Pending quarry confirmation")]
    left = ('<div class="mb-h">Meeting Highlights</div>'
            + bullets([("amber", h) for h in highlights])
            + '<div class="mb-h" style="margin-top:10px">Achievements</div>'
            + bullets([("green", a) for a in achievements]))
    right = '<div class="mb-h">Action Status</div>' + action_chart(7, 12, 4)
    todo_tbl = table(["Status", "Owner", "Action", "Update"], todos)
    inner = ('<div class="mb-source">Source: meeting notes 2026-06-18 + Level 10 tracker 6/18/26</div>'
             '<div class="mb-lead">The team closed the week ahead on paving production and flagged two margin '
             'risks for follow-up. Collections on aged accounts remains the top action item.</div>'
             f'<div class="mb-cols"><div>{left}</div><div>{right}</div></div>'
             f'<div class="mb-todos"><div class="mb-h">To-Do Status Updates</div>{todo_tbl}</div>')
    return sec("Leadership Meeting Brief", inner)


def email_shell(title, period, body):
    foot = ('Preview only — generated from synthetic source data. The reporting engine is separate from any '
            'dashboard app and, in production, self-sends on a schedule. Nothing is sent from this demo.')
    return (f'<div class="email"><div class="etitle disp">{title}</div>'
            f'<div class="esub">{COMPANY}, Inc. &nbsp;|&nbsp; {period}</div>'
            f'<div class="erule"></div>{body}'
            f'<div class="efoot">{foot}</div></div>')


def mailbar(subject):
    return (f'<div class="mailbar"><span class="subj">{subject}</span>'
            f'<span class="from">From: {SENDER}</span></div>')

# ---------------------------------------------------------------------------
# REPORTS
# ---------------------------------------------------------------------------

def report_daily():
    period = "2026-06-22"
    kpis = kpi_grid([("Field reports", "9"), ("Jobs reported", "6"),
                     ("Man hours", "412"), ("Asphalt tons", "1,180")])
    prod = table(["Job", "PM", "Man Hours", "Base Tons", "Asphalt Tons", "Foreman"], [
        ("DEMO-114 · Northgate HS Track", "R. Alvarez", "96", "0", "420", "Alpha"),
        ("DEMO-088 · Riverside Tennis Complex", "T. Brooks", "74", "180", "0", "Bravo"),
        ("DEMO-140 · Westside School Track", "M. Lee", "88", "0", "360", "Delta"),
        ("DEMO-201 · Civic Park Athletic", "J. Okafor", "64", "240", "0", "Echo"),
        ("DEMO-175 · Summit Sportsplex", "K. Ward", "90", "0", "400", "Alpha"),
    ], right=(2, 3, 4))
    follow = bullets([
        ("amber", "Missing field report — Foreman Bravo (DEMO-088 Riverside) for 06/22"),
        ("red", "Equipment — paver hydraulic warning logged at DEMO-140 Westside"),
        ("amber", "Quality — compaction retest scheduled at DEMO-201 Civic Park"),
    ])
    sched = table(["Job", "Start", "Finish", "% Complete", "Status"], [
        ("DEMO-114 Northgate HS Track", "Jun 16", "Jun 27", "68%", "On Track"),
        ("DEMO-140 Westside School Track", "Jun 18", "Jul 02", "41%", "Watch"),
        ("DEMO-201 Civic Park Athletic", "Jun 09", "Jun 24", "88%", "On Track"),
        ("DEMO-175 Summit Sportsplex", "Jun 22", "Jul 10", "12%", "Active"),
    ], right=(3,))
    body = (kpis + sec("Production By Job", prod) + sec("Office Follow-Up", follow)
            + sec("Schedule Watch", sched))
    return "Daily Site Report — " + period, email_shell("Daily Site Report", period, body)


def report_weekly_project():
    period = "Week of 2026-06-15"
    kpis = kpi_grid([("Jobs worked", "11"), ("Field reports", "38"), ("Man hours", "2,140"),
                     ("Base tons", "1,420"), ("Asphalt tons", "3,960"), ("Open follow-ups", "5")])
    prod = table(["Job", "PM", "Man Hours", "Asphalt Tons", "Foreman"], [
        ("DEMO-114 · Northgate HS Track", "R. Alvarez", "412", "1,860", "Alpha"),
        ("DEMO-175 · Summit Sportsplex", "K. Ward", "388", "1,540", "Alpha"),
        ("DEMO-140 · Westside School Track", "M. Lee", "356", "560", "Delta"),
        ("DEMO-201 · Civic Park Athletic", "J. Okafor", "274", "0", "Echo"),
        ("DEMO-088 · Riverside Tennis Complex", "T. Brooks", "210", "0", "Bravo"),
    ], right=(2, 3))
    issues = bullets([
        ("amber", "2 missing field reports — Bravo crew, mid-week"),
        ("red", "Paver hydraulic fault at Westside — service scheduled"),
        ("amber", "Aggregate delivery delay risk at Summit phase 1"),
    ])
    next7 = table(["Job", "Start", "Finish", "% Complete", "Status"], [
        ("DEMO-114 Northgate HS Track", "Jun 16", "Jun 27", "68%", "On Track"),
        ("DEMO-175 Summit Sportsplex", "Jun 22", "Jul 10", "12%", "Active"),
        ("DEMO-140 Westside School Track", "Jun 18", "Jul 02", "41%", "Watch"),
        ("DEMO-066 Lakeside Courts", "Jun 23", "Jul 08", "0%", "Active"),
    ], right=(3,))
    body = (kpis + sec("Top Production Jobs", prod) + sec("Missing Reports And Field Issues", issues)
            + meeting_brief() + sec("Next 7 Days Schedule", next7))
    return "Weekly Project Summary — " + period, email_shell("Weekly Project Summary", period, body)


def report_business_review():
    period = "2026-06-19"
    kpis = kpi_grid([("Contract revenue", "$1.42M"), ("Actual cost", "$1.07M"), ("Avg margin", "24.6%"),
                     ("A/R 91+", "$295K"), ("Rework cost", "$18.2K"), ("Field issues", "6")])
    margin = table(["Job", "Revenue Basis", "Actual Cost", "Profit", "Margin"], [
        ("DEMO-066 · Lakeside Courts", "$182,400", "$201,900", "-$19,500", "-10.7%"),
        ("DEMO-129 · Eastgate Track", "$96,000", "$104,300", "-$8,300", "-8.6%"),
    ], right=(1, 2, 3, 4))
    collections = table(["Customer", "Job", "91+ Days", "Total A/R"], [
        ("Northgate ISD", "DEMO-114", "$128,000", "$176,500"),
        ("Riverside Parks Dept", "DEMO-088", "$84,500", "$112,000"),
        ("Summit County Schools", "DEMO-175", "$82,500", "$95,300"),
    ], right=(2, 3))
    pulse = metric_table([("Field reports", "38"), ("Jobs worked", "11"), ("Man hours", "2,140"),
                          ("Base tons", "1,420"), ("Asphalt tons", "3,960"), ("Concrete CY", "86"),
                          ("Rework cost", "$18,200"), ("Rework hours", "112")])
    bids = bid_cards([("Northgate ISD — Phase 2 Track", "$1.2M", None),
                      ("Eastgate Athletic Complex", "$890K", None),
                      ("Lakeside Courts Resurface", "$340K", None)])
    body = (kpis + sec("Margin Watch", margin) + sec("Collections Watch", collections)
            + meeting_brief() + sec("Production Pulse", pulse) + sec("Bid Commitments", bids))
    return "Weekly Business Review — " + period, email_shell("Weekly Business Review", period, body)


def report_monthly():
    period = "June 2026"
    kpis = kpi_grid([("Jobs worked", "24"), ("Reports filed", "142"), ("Man hours", "9,180"),
                     ("Asphalt tons", "16,400"), ("Scheduled projects", "31"), ("Rework cost", "$42K")])
    leaders = table(["Job", "PM", "Man Hours", "Asphalt Tons", "Margin"], [
        ("DEMO-114 · Northgate HS Track", "R. Alvarez", "1,640", "6,820", "27.1%"),
        ("DEMO-175 · Summit Sportsplex", "K. Ward", "1,420", "5,240", "23.8%"),
        ("DEMO-140 · Westside School Track", "M. Lee", "1,180", "2,310", "21.0%"),
        ("DEMO-201 · Civic Park Athletic", "J. Okafor", "980", "0", "25.4%"),
        ("DEMO-066 · Lakeside Courts", "K. Ward", "760", "0", "-10.7%"),
    ], right=(2, 3, 4))
    finance = metric_table([("Contract-backed revenue", "$5.84M"), ("Actual cost", "$4.41M"),
                            ("Computed profit", "$1.43M"), ("Average margin", "24.5%"),
                            ("Total A/R", "$612K"), ("A/R 91+ days", "$295K")])
    throughput = table(["Job", "Start", "Finish", "% Complete", "Status"], [
        ("DEMO-114 Northgate HS Track", "Jun 16", "Jun 27", "68%", "On Track"),
        ("DEMO-175 Summit Sportsplex", "Jun 22", "Jul 10", "12%", "Active"),
        ("DEMO-201 Civic Park Athletic", "Jun 09", "Jun 24", "88%", "On Track"),
        ("DEMO-066 Lakeside Courts", "Jun 23", "Jul 08", "5%", "Watch"),
    ], right=(3,))
    health_items = [
        ("DEMO-114 · Northgate HS Track", "ON TRACK", "120 hours left, 240 tons asphalt remaining. This period: 1,640 hrs, 6,820 tons placed."),
        ("DEMO-066 · Lakeside Courts", "OVER", "Cost overrun on base layer — margin -10.7%. Vendor credit review in progress."),
        ("DEMO-175 · Summit Sportsplex", "WATCH", "Behind on mobilization: 12% complete versus 25% target for the period."),
        ("DEMO-201 · Civic Park Athletic", "ACTIVE", "No remaining-quantity data reported this period."),
    ]
    health = "".join(f'<div class="health"><div class="hh"><span class="hn">{n}</span>{tag(t)}</div>'
                     f'<div class="hb">{b}</div></div>' for n, t, b in health_items)
    bids = bid_cards([("Northgate ISD — Phase 2 Track", "$1.2M", "Week of Jun 15"),
                      ("Eastgate Athletic Complex", "$890K", "Week of Jun 15"),
                      ("Lakeside Courts Resurface", "$340K", "Week of Jun 08")],
                     total="3 commitments — $2.43M total")
    narrative = (
        '<p style="font-size:13px;line-height:1.6;margin:0">'
        f'June brought meaningful progress across {COMPANY} operations. Highlights included the early '
        'completion of the Northgate HS Track surfacing and a clean quarterly safety audit. Additional '
        'activity continued across active job sites through the close of the month. On the company side: '
        'the Delta crew finished onboarding and Civic Park mobilized under budget. '
        f'{COMPANY} closed June at $5.84M in contract revenue with a 24.5% margin. '
        'Team shoutouts this month: M. Lee — booked the Westside paver service same-day. '
        'Celebrating this month: R. Alvarez, T. Brooks. Happy birthday from the entire Stonepath team!</p>')
    body = (kpis + sec("Monthly Production Leaders", leaders) + sec("Financial Position", finance)
            + sec("Schedule Throughput", throughput) + sec("Project Health", health)
            + sec("Bid Commitments", bids) + sec("Monthly Narrative", narrative))
    return "Monthly Operations Overview — " + period, email_shell("Monthly Operations Overview", period, body)


REPORTS = {
    "Daily Site Report": ("Fast morning field briefing · every day 06:30", report_daily),
    "Weekly Project Summary": ("Managerial readout · Monday 07:00", report_weekly_project),
    "Weekly Business Review": ("Analytical leadership readout · Friday 17:00", report_business_review),
    "Monthly Operations Overview": ("Executive recap · first Monday of the month", report_monthly),
}

# ---------------------------------------------------------------------------
# APP
# ---------------------------------------------------------------------------

def main():
    st.set_page_config(page_title=f"Reporting Engine — {COMPANY}", layout="wide",
                       initial_sidebar_state="expanded")
    st.markdown(CSS, unsafe_allow_html=True)

    with st.sidebar:
        st.markdown(f'<div class="sb-co">{COMPANY}</div><div class="sb-brand disp">Reporting Engine</div>'
                    '<div class="sb-sub">Email System Gallery</div>'
                    '<div class="demo-banner">Demo Mode · Synthetic Data · Preview Only</div>',
                    unsafe_allow_html=True)
        choice = st.radio("Report", list(REPORTS.keys()), label_visibility="collapsed")
        st.caption(REPORTS[choice][0])
        st.caption("Four self-sending report cadences, built like publications. "
                   "This gallery renders each one as an email preview — nothing is sent.")

    subject, html = REPORTS[choice][1]()
    st.markdown(mailbar(subject) + html, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
