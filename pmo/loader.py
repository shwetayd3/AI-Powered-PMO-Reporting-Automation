"""Load and validate project data (CSV or Excel)."""
from pathlib import Path
import pandas as pd

TASK_COLS = ["task_id", "project", "workstream", "task", "owner", "start_date",
             "due_date", "status", "percent_complete", "depends_on", "milestone"]
RISK_COLS = ["risk_id", "project", "description", "probability", "impact",
             "owner", "mitigation", "status"]
VALID_STATUS = {"Not Started", "In Progress", "Blocked", "Done"}


def _read(path):
    path = Path(path)
    if path.suffix.lower() in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    return pd.read_csv(path)


def _require(df, cols, name):
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(f"{name} is missing required columns: {missing}")


