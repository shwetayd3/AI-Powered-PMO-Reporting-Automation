# AI-Powered PMO Reporting Automation

A Python workflow that turns raw project data into a weekly status report and a governance dashboard.
It imports tasks and risks, flags overdue work and dependency problems, scores risks, assigns RAG status per project, and writes an executive summary (AI-generated when an API key is set, rule-based otherwise).

> Sample data is synthetic and for illustration only.

## Quick start

```bash
pip install -r requirements.txt
python main.py --as-of 2026-12-08 --out output --no-ai   # offline, deterministic
export ANTHROPIC_API_KEY=...                              # optional: AI-written summary
python main.py --out output
pytest
```

Outputs (see `sample_output/`):
- `weekly_status_report.md` — portfolio health, overdue tasks, dependency issues, top risks, milestones due in 14 days
- `governance_dashboard.html` — self-contained dashboard (RAG, progress vs plan, risk heatmap); open it in any browser
