# Five business systems demos in Python

[Project portfolio](https://www.lonnaedmond.com/work.html) · [Résumé](https://www.lonnaedmond.com/resume.html) · [Lonna Edmond, PMP](https://www.lonnaedmond.com/)

I rebuilt five everyday workflows in Python and Streamlit so you can try the decisions behind each one. The apps use fictional companies and synthetic records. Their calculations run against the sample inputs.

I built this with AI-assisted coding.

| App | Try it | Project background |
| --- | --- | --- |
| [Operations dashboard](command-center/) | Compare job health, schedules and fleet activity across eight views. | [Replacing a daily status meeting](https://www.lonnaedmond.com/work/operations-dashboard) |
| [Project Prep Center](prep-center/) | Select a job, check what blocks dispatch and run the truck calculator. | [Readiness across 25 active jobs](https://www.lonnaedmond.com/work/project-prep-center) |
| [Field View](field-view/) | Choose a job and check recent reports and remaining materials. | [Giving crews access from a phone](https://www.lonnaedmond.com/work/field-app) |
| [Contractor time and invoicing](clock-in-app/) | Review hours, calculate overtime and per diem, then export a weekly invoice file. | [Why I chose QuickBooks Time](https://www.lonnaedmond.com/work/contractor-clock-in) |
| [Reporting gallery](newsletter/) | Preview four scheduled reports for different audiences. | [Automating email delivery](https://www.lonnaedmond.com/work/newsletters) |

## Run a demo locally

From the repository root on macOS or Linux, run the following commands.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r command-center/requirements.txt
.venv/bin/streamlit run command-center/app.py
```

To try another demo, replace `command-center` in both commands with its folder name. Each app has its own README and requirements file.
