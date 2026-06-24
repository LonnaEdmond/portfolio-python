# Field Operations Scorecard — Python (Streamlit)

A Python rewrite of the `portfolio-command-center` demo. An operations dashboard
that scores every active job on health so the worst problems surface first —
answered at a glance instead of in a meeting.

Originally a static React/HTML demo; this version runs entirely on **Python +
Streamlit** while keeping the same content, layout, colors, and (canned) AI
diagnostics. The demo uses synthetic data; the production version of this
architecture runs against a live operational data layer and is private.

## Run it

```bash
# from the portfolio-python folder (shared virtual environment)
../.venv/bin/streamlit run app.py
```

Then open the URL it prints (default http://localhost:8501).

## Notes

- All numbers are synthetic demo data.
- The "🪄 Diagnose / Solve / Resolve" actions and the AI Copilot return fixed,
  pre-written responses — exactly as in the original demo. No live LLM calls.
