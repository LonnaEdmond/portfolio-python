# Field View — Python (Streamlit)

A Python rewrite of the live "Field View" mobile app — the read-only view a
foreman opens in the field. Pick a job and see, at a glance:

- **Status & job rundown** — plain-English summary from the latest field reports.
- **Material left** — each material with its vendor and used / planned, with a
  usage bar (over-on-material flags red).
- **Logistics** — directions to the jobsite and quick "find nearby" searches
  (hardware store, equipment rental, dump site, fuel).
- **Nearest hospital** — name, distance, address, call / directions.
- **Toolbox talk** — the day's safety brief.

Runs entirely on **Python + Streamlit**, mobile-framed, in a light **teal** scheme
with plain fonts (Inter + Archivo — no serif, no dark mode). Branded for a
fictional company (**Trailhead Surfacing**) with fully synthetic jobs, vendors,
and hospitals. EN/ES toggle included.

## Run it

```bash
cd portfolio-python/field-view
../.venv/bin/streamlit run app.py
```

Then open the URL it prints (default http://localhost:8505).

## Notes

- All jobs, vendors, hospitals, and numbers are synthetic — no real company data.
- Material usage and the status rundown are computed in Python.
