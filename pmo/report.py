"""Weekly status report in Markdown."""
import pandas as pd

ICON = {"Green": "🟢", "Amber": "🟠", "Red": "🔴"}


def _table(df, cols):
    if df is None or len(df) == 0:
        return "_None_\n"
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        cells = [r[c].strftime("%Y-%m-%d") if isinstance(r[c], pd.Timestamp) else str(r[c]) for c in cols]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def build_report(a, summary, source):
    p = a.projects.copy()
    p["status"] = p["rag"].map(lambda x: f"{ICON[x]} {x}")
    out = [f"# Weekly PMO Status Report — {a.as_of:%d %b %Y}", "",
           f"## Executive summary ({source})", "", summary, "",
           "## Portfolio health", "",
           _table(p, ["project", "status", "actual_pct", "planned_pct", "spi", "overdue_tasks", "blocked", "high_risks"]),
           "## Overdue tasks", "",
           _table(a.overdue, ["project", "task_id", "task", "owner", "due_date", "days_overdue", "status"]),
           "## Dependency issues", "",
           _table(a.dependencies, ["project", "task_id", "task", "severity", "issue"]),
           "## Top risks (open)", "",
           _table(a.risks.head(8), ["project", "description", "score", "rating", "owner", "status", "mitigation"]),
           "## Milestones due in the next 14 days", "",
           _table(a.upcoming_milestones, ["project", "task", "owner", "due_date", "status"]),
           "_SPI = actual progress ÷ planned progress. Risk score = probability × impact (High ≥ 15)._", ""]
    return "\n".join(out)
