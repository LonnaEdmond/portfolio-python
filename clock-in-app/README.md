# 1099 Clock-In & Invoicing — Python (Streamlit)

This Streamlit demo preserves the workflow of a contractor app I retired after the team adopted QuickBooks Time. [Read the implementation decision](https://www.lonnaedmond.com/work/contractor-clock-in).

## Two views of the workflow

- **Field Portal** — a contractor picks a job, clocks in, and clocks out (with an
  optional $50/day per-diem claim). The week's hours total live.
- **Admin** — a dashboard of KPIs, the contractor registry, jobs, contractor
  claims to approve, a time-review audit, and a **weekly invoice run** that bills
  closed time logs with real overtime (40-hr/week, 1.5×) and per-diem math, then
  exports a CSV.

Runs entirely on **Python + Streamlit**. Redesigned with a **violet** accent in a
light "industrial" card style (no serif, no dark mode) — distinct from the green
(#1) and blue (#2) demos. Branded for a fictional company (**Cedarline
Contracting**) using the project's own synthetic dataset — no real company data,
no Google Sheet, no AI.

## Run it

```bash
cd portfolio-python/clock-in-app
../.venv/bin/streamlit run app.py
```

Then open the URL it prints (default http://localhost:8503).

## Notes

- All contractors, jobs, hours, and dollars are synthetic.
- Clock math, overtime/per-diem invoicing, the dashboard stats, and the CSV
  export are real Python computation.
