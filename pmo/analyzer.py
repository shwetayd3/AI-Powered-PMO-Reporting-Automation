"""Core PMO analytics: overdue work, dependency issues, risk scoring, RAG status."""
from dataclasses import dataclass

import pandas as pd

@dataclass
class Analysis:
    as_of: pd.Timestamp
    projects: pd.DataFrame
    overdue: pd.DataFrame
    dependencies: pd.DataFrame
    risks: pd.DataFrame
    upcoming_milestones: pd.DataFrame


def planned_pct(tasks, as_of):
    """Percent of each task that *should* be complete by `as_of` (linear plan)."""
    span = (tasks["due_date"] - tasks["start_date"]).dt.days.clip(lower=1)
    elapsed = (as_of - tasks["start_date"]).dt.days
    return (elapsed / span).clip(0, 1) * 100


def find_overdue(tasks, as_of):
    out = tasks[(tasks["due_date"] < as_of) & (tasks["status"] != "Done")].copy()
    out["days_overdue"] = (as_of - out["due_date"]).dt.days
    return out.sort_values("days_overdue", ascending=False)


def find_dependency_issues(tasks, as_of):
    """Flag open tasks whose predecessors are blocked, late, or lagging."""
    by_id = tasks.set_index("task_id")
    rows = []
    for _, t in tasks[tasks["status"] != "Done"].iterrows():
        for dep in [d.strip() for d in t["depends_on"].split(";") if d.strip()]:
            if dep not in by_id.index:
                rows.append((t["project"], t["task_id"], t["task"], dep, "High",
                             f"Depends on unknown task '{dep}' (data error)"))
                continue
            d = by_id.loc[dep]
            if d["status"] == "Done":
                continue
            if d["status"] == "Blocked":
                sev, why = "High", f"Predecessor {dep} ({d['task']}) is blocked"
            elif d["due_date"] < as_of:
                days = (as_of - d["due_date"]).days
                sev, why = "High", f"Predecessor {dep} ({d['task']}) is {days}d overdue"
            elif t["start_date"] <= as_of and d["percent_complete"] < 50:
                sev, why = "Medium", f"Started while predecessor {dep} is only {d['percent_complete']:.0f}% done"
            else:
                continue
            rows.append((t["project"], t["task_id"], t["task"], dep, sev, why))
    cols = ["project", "task_id", "task", "depends_on", "severity", "issue"]
    return pd.DataFrame(rows, columns=cols)


def score_risks(risks):
    """Score = probability x impact (1-25). Closed risks are excluded."""
    r = risks[risks["status"] != "Closed"].copy()
    r["score"] = (r["probability"] * r["impact"]).astype(int)
    r["rating"] = pd.cut(r["score"], [0, 7, 14, 25], labels=["Low", "Medium", "High"]).astype(str)
    return r.sort_values("score", ascending=False)


def upcoming_milestones(tasks, as_of, days=14):
    m = tasks[tasks["milestone"] & (tasks["status"] != "Done")
              & (tasks["due_date"] >= as_of) & (tasks["due_date"] <= as_of + pd.Timedelta(days=days))]
    return m.sort_values("due_date")


def rag_status(overdue_milestones, spi, blocked, high_risks, overdue_tasks):
    if overdue_milestones > 0 or spi < 0.75 or (blocked > 0 and high_risks > 0):
        return "Red"
    if overdue_tasks > 0 or blocked > 0 or high_risks > 0 or spi < 0.9:
        return "Amber"
    return "Green"


def summarize_projects(tasks, risks_scored, overdue, deps, as_of):
    t = tasks.copy()
    t["planned"] = planned_pct(t, as_of)
    rows = []
    for project, g in t.groupby("project", sort=False):
        od = overdue[overdue["project"] == project]
        planned, actual = g["planned"].mean(), g["percent_complete"].mean()
        spi = actual / planned if planned > 0 else 1.0
        blocked = int((g["status"] == "Blocked").sum())
        high = int(((risks_scored["project"] == project) & (risks_scored["rating"] == "High")).sum())
        rows.append({
            "project": project,
            "tasks": len(g),
            "done": int((g["status"] == "Done").sum()),
            "planned_pct": round(planned, 1),
            "actual_pct": round(actual, 1),
            "spi": round(spi, 2),
            "overdue_tasks": len(od),
            "overdue_milestones": int(od["milestone"].sum()),
            "blocked": blocked,
            "dependency_issues": int((deps["project"] == project).sum()) if len(deps) else 0,
            "high_risks": high,
            "rag": rag_status(int(od["milestone"].sum()), spi, blocked, high, len(od)),
        })
    return pd.DataFrame(rows)

def analyze(tasks, risks, as_of):
    as_of = pd.Timestamp(as_of)
    overdue = find_overdue(tasks, as_of)
    deps = find_dependency_issues(tasks, as_of)
    scored = score_risks(risks)
    projects = summarize_projects(tasks, scored, overdue, deps, as_of)
    return Analysis(as_of, projects, overdue, deps, scored, upcoming_milestones(tasks, as_of))


def to_facts(a):
    """Compact, factual snapshot passed to the summarizer (AI or rule-based)."""
    return {
        "as_of": a.as_of.strftime("%Y-%m-%d"),
        "projects": a.projects.to_dict("records"),
        "overdue": a.overdue[["project", "task_id", "task", "owner", "days_overdue", "milestone"]].to_dict("records"),
        "dependency_issues": a.dependencies.to_dict("records"),
        "top_risks": a.risks.head(5)[["project", "description", "score", "rating", "owner", "mitigation"]].to_dict("records"),
        "upcoming_milestones": [
            {"project": r.project, "task": r.task, "due": r.due_date.strftime("%Y-%m-%d")}
            for r in a.upcoming_milestones.itertuples()],
    }
