"""CLI: python main.py --tasks data/tasks.csv --risks data/risks.csv --as-of-today"""
import argparse
from datetime import date
from pathlib import Path

from pmo.analyzer import analyze, to_facts
from pmo.dashboard import build_dashboard
from pmo.loader import load_risks, load_tasks
from pmo.report import build_report
from pmo.summarizer import summarize


def main():
    ap = argparse.ArgumentParser(description="Generate weekly PMO status report and dashboard.")
    ap.add_argument("--tasks", default="data/tasks.csv")
    ap.add_argument("--risks", default="data/risks.csv")
    ap.add_argument("--as-of", default=date.today().isoformat(), help="Reporting date (YYYY-MM-DD)")
    ap.add_argument("--out", default="output")
    ap.add_argument("--no-ai", action="store_true", help="Force the rule-based summary")
    args = ap.parse_args()

    analysis = analyze(load_tasks(args.tasks), load_risks(args.risks), args.as_of)
    summary, source = summarize(to_facts(analysis), use_ai=not args.no_ai)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "weekly_status_report.md").write_text(build_report(analysis, summary, source), encoding="utf-8")
    (out / "governance_dashboard.html").write_text(build_dashboard(analysis, summary, source), encoding="utf-8")
    print(f"Done ({source} summary). Files written to {out}/")


if __name__ == "__main__":
    main()
