# Project Prep Center — Python (Streamlit)

A Python rewrite that mirrors the **live Project Prep Center** layout: a
job-readiness operations board. A coordinator opens the dashboard of all WIP
jobs, clicks one, and instantly sees *"is this job ready to run, and if not,
what's blocking it."*

Two screens, same as the live app:
- **Dashboard** — every WIP job as a card (or list), sorted by urgency, with a
  status pill (Ready / Review / Not Ready / In Progress / Complete) and a
  blocker summary.
- **Job workspace** — required material setup (vendor, quantity, credit/setup
  checkboxes), a **working truck calculator** (real Python math), schedule +
  weather, blockers/warnings, and a final-review sign-off. The readiness verdict
  recomputes live as you check things off.

Runs entirely on **Python + Streamlit**. Redesigned to a **light "blueprint"
blue** scheme with plain industrial fonts (DM Sans + Barlow Condensed — no
serif, no dark mode). Branded for a fictional company (**Meridian Civil**) with
invented jobs/vendors — none of it is real company data.

## Run it

```bash
cd portfolio-python/prep-center
../.venv/bin/streamlit run app.py
```

Then open the URL it prints (default http://localhost:8502).

## Notes

- All jobs, vendors, and numbers are synthetic.
- The truck calculator and the readiness verdict are real computation. The
  "Draft request" and "Find haulers" actions return canned demo content — no
  live AI and nothing is ever sent.
