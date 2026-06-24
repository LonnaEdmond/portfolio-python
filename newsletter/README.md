# Automated Reporting Engine — Email Gallery (Python / Streamlit)

A Python rewrite of the automated reporting / newsletter engine. The real engine
is Google Apps Script that pulls operational data, builds HTML email reports, and
self-sends them on a schedule. This rebuild renders the **four reports** it
produces as email previews in a gallery you can click through:

1. **Daily Site Report** — fast morning field briefing
2. **Weekly Project Summary** — managerial readout (with a leadership meeting brief)
3. **Weekly Business Review** — analytical readout (margins, collections, bids)
4. **Monthly Operations Overview** — executive recap with project-health cards and a narrative

Runs entirely on **Python + Streamlit**. Redesigned with an **amber "publication"**
look in light mode with plain industrial fonts (Archivo + Inter, no serif) —
distinct from the green (#1), blue (#2), and violet (#3) demos. Branded for a
fictional company (**Stonepath Surfacing**) with fully synthetic data.

## Run it

```bash
cd portfolio-python/newsletter
../.venv/bin/streamlit run app.py
```

Then open the URL it prints (default http://localhost:8504).

## Notes

- All jobs, crews, numbers, and narrative are synthetic.
- **Preview only** — this demo never sends email. The AI-assisted meeting sections
  are represented with canned content (the production engine pulls them from
  meeting notes).
