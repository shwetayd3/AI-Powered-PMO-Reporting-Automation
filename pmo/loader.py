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


def load_tasks(path):
    df = _read(path)
    _require(df, TASK_COLS, "tasks file")
    for col in ("start_date", "due_date"):
        df[col] = pd.to_datetime(df[col], errors="raise")
    df["status"] = df["status"].astype(str).str.strip().str.title()
    bad = set(df["status"]) - VALID_STATUS
    if bad:
        raise ValueError(f"Unknown task status values: {sorted(bad)}")
    df["percent_complete"] = pd.to_numeric(df["percent_complete"], errors="coerce").fillna(0).clip(0, 100)
    df.loc[df["status"] == "Done", "percent_complete"] = 100
    df["depends_on"] = df["depends_on"].fillna("").astype(str)
    df["milestone"] = df["milestone"].astype(str).str.strip().str.upper().eq("Y")
    if df["task_id"].duplicated().any():
        raise ValueError("Duplicate task_id values found")
    return df


def load_risks(path):
    df = _read(path)
    _require(df, RISK_COLS, "risks file")
    df["probability"] = pd.to_numeric(df["probability"]).clip(1, 5)
    df["impact"] = pd.to_numeric(df["impact"]).clip(1, 5)
    df["status"] = df["status"].astype(str).str.strip().str.title()
    return df
