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
