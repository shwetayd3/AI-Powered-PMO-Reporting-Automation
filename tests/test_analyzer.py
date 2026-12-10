import pandas as pd

from pmo.analyzer import find_dependency_issues, find_overdue, rag_status, score_risks

AS_OF = pd.Timestamp("2026-12-08")

def make_tasks(rows):
    cols = ["task_id", "project", "task", "start_date", "due_date", "status", "percent_complete", "depends_on", "milestone"]
    df = pd.DataFrame(rows, columns=cols)
    df["start_date"] = pd.to_datetime(df["start_date"])
    df["due_date"] = pd.to_datetime(df["due_date"])
    return df

def test_overdue_excludes_done_and_future():
    t = make_tasks([
        ("A", "P", "late", "2026-11-01", "2026-12-01", "In Progress", 50, "", False),
        ("B", "P", "done", "2026-11-01", "2026-12-01", "Done", 100, "", False),
        ("C", "P", "future", "2026-12-01", "2026-12-30", "In Progress", 20, "", False)])
    od = find_overdue(t, AS_OF)
    assert list(od["task_id"]) == ["A"] and od.iloc[0]["days_overdue"] == 7

def test_blocked_predecessor_flags_high():
    t = make_tasks([
        ("A", "P", "a", "2026-11-01", "2026-12-20", "Blocked", 30, "", False),
        ("B", "P", "b", "2026-12-21", "2027-01-05", "Not Started", 0, "A", False)])
    d = find_dependency_issues(t, AS_OF)
    assert len(d) == 1 and d.iloc[0]["severity"] == "High"

def test_unknown_dependency_is_reported():
    t = make_tasks([("B", "P", "b", "2026-12-01", "2026-12-30", "In Progress", 10, "ZZ", False)])
    assert "unknown" in find_dependency_issues(t, AS_OF).iloc[0]["issue"].lower()

def test_risk_scoring_and_closed_excluded():
    r = pd.DataFrame({"risk_id": ["1", "2", "3"], "project": ["P"] * 3, "probability": [5, 2, 4],
                      "impact": [4, 2, 4], "status": ["Open", "Open", "Closed"]})
    s = score_risks(r)
    assert list(s["rating"]) == ["High", "Low"] and len(s) == 

def test_rag_rules():
    assert rag_status(1, 1.0, 0, 0, 1) == "Red"
    assert rag_status(0, 0.85, 0, 0, 0) == "Amber"
    assert rag_status(0, 1.0, 0, 0, 0) == "Green"
