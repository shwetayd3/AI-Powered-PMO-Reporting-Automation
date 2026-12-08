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


## How it works

| Module | Responsibility |
|---|---|
| `pmo/loader.py` | Reads CSV/Excel, validates columns, statuses and duplicate IDs |
| `pmo/analyzer.py` | Overdue tasks, dependency issues, risk scoring, SPI and RAG status |
| `pmo/summarizer.py` | Executive summary via Claude API, with a rule-based fallback |
| `pmo/report.py` / `pmo/dashboard.py` | Markdown report and HTML dashboard |

## Governance rules (all in `analyzer.py`, easy to change)

- **Overdue:** due date before the reporting date and status not Done.
- **Dependency issue:** an open task whose predecessor is blocked or overdue (High), or that started while the predecessor is under 50% done (Medium). Unknown task IDs are flagged as data errors.
- **Risk score:** probability × impact (1–25). Low ≤ 7, Medium 8–14, High ≥ 15. Closed risks are excluded.
- **SPI:** actual progress ÷ planned progress, where planned progress is linear between start and due dates.
- **RAG:** Red if a milestone is overdue, SPI < 0.75, or a blocked task coexists with a High risk. Amber if anything is overdue or blocked, a High risk is open, or SPI < 0.9. Otherwise Green.

## Using your own data

Replace `data/tasks.csv` and `data/risks.csv` (or pass `.xlsx` files via `--tasks` / `--risks`) keeping the same column names. Dependencies are semicolon-separated task IDs, e.g. `E5;E6`.

## Design notes

- The AI summarizer only receives computed facts and is told not to invent numbers, so the figures in the report always come from the deterministic code.
- If the API call fails, the pipeline falls back to the rule-based summary instead of failing.

## Ideas to extend (future)

Week-over-week trend tracking, a Jira/Asana connector, email or Slack delivery of the report, a scheduled run via cron or GitHub Actions.
