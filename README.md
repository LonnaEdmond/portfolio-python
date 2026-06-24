# Portfolio — Python (Streamlit)

Python rewrites of four operations-software demos, each a self-contained
[Streamlit](https://streamlit.io) app. All data is synthetic and all company
names are fictional — these mirror the *shape* of real field-operations tools
without any real data.

Each app runs entirely on Python. The business logic — readiness scoring, the
truck/fleet calculator, payroll with overtime and per-diem, the report
generation — is real computation, not hard-coded output.

| App | What it is |
|-----|-----------|
| [`command-center/`](command-center) | **Field Operations Scorecard** — an 8-tab operations dashboard (KPIs, portfolio health, schedule, fleet, weekly scorecard, sales pipeline). |
| [`prep-center/`](prep-center) | **Project Prep Center** — a job-readiness board: every job is scored as Ready / Not Ready, with a working truck calculator and a live readiness verdict. |
| [`clock-in-app/`](clock-in-app) | **1099 Clock-In & Invoicing** — a contractor field portal (clock in/out) plus an admin side with a weekly invoice run (real overtime + per-diem math). |
| [`newsletter/`](newsletter) | **Automated Reporting Engine** — a gallery of four scheduled email reports (daily, weekly, business review, monthly), rendered as previews. |

## Run any app locally

```bash
python3.12 -m venv .venv          # or: uv venv --python 3.12 .venv
.venv/bin/pip install streamlit   # or: uv pip install --python .venv/bin/python streamlit
.venv/bin/streamlit run command-center/app.py   # swap in any app folder
```

Each app also has its own `requirements.txt` and `README.md`.

## Design

Each demo has its own color identity (green / blue / violet / amber), a light,
professional, full-width UI, and a fictional company. Built as Python ports of
the original TypeScript/React and Google Apps Script versions.
