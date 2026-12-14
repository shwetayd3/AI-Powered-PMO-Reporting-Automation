"""Self-contained HTML governance dashboard (no external assets)."""
from html import escape
import pandas as pd

CSS = """
:root{--bg:#fff;--fg:#1a1d21;--mut:#5b6470;--card:#f5f6f8;--bd:#dfe3e8;--bar:#2f6f4f;--plan:#b8c0cc;
--g:#2e7d32;--a:#e08a00;--r:#c62828}
@media(prefers-color-scheme:dark){:root{--bg:#14171a;--fg:#e8eaed;--mut:#9aa3ad;--card:#1e2328;--bd:#2d343b;--bar:#58b085;--plan:#4a5460}}
*{box-sizing:border-box}body{margin:0;padding:24px;background:var(--bg);color:var(--fg);font:14px/1.5 system-ui,sans-serif;max-width:1100px;margin-inline:auto}
h1{font-size:22px;margin:0}h2{font-size:15px;margin:28px 0 10px}.sub{color:var(--mut);margin:2px 0 18px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.kpi{background:var(--card);border:1px solid var(--bd);border-radius:8px;padding:12px}.kpi b{font-size:24px;display:block}
.sum{background:var(--card);border-left:4px solid var(--bar);padding:12px 14px;border-radius:4px}
.wrap{overflow-x:auto}table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:7px 9px;border-bottom:1px solid var(--bd);vertical-align:top}
th{color:var(--mut);font-weight:600;font-size:12px}
.pill{color:#fff;border-radius:10px;padding:1px 9px;font-size:12px}.Green{background:var(--g)}.Amber{background:var(--a)}.Red{background:var(--r)}
.bar{position:relative;height:10px;background:var(--plan);border-radius:5px;min-width:120px}.bar i{position:absolute;left:0;top:0;bottom:0;background:var(--bar);border-radius:5px}
.heat{display:grid;grid-template-columns:auto repeat(5,56px);gap:3px;align-items:center;width:max-content}
.heat div{height:40px;display:flex;align-items:center;justify-content:center;border-radius:4px;font-weight:600;color:#fff}
.heat .l{background:none;color:var(--mut);font-weight:400;height:auto;font-size:12px}.heat .z{opacity:.25}
.hi{background:var(--r)}.me{background:var(--a)}.lo{background:var(--g)}
"""


def _tbl(df, cols):
    if df is None or len(df) == 0:
        return "<p class='sub'>None</p>"
    h = "".join(f"<th>{escape(x)}</th>" for x in cols)
    rows = []
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            v = v.strftime("%Y-%m-%d") if isinstance(v, pd.Timestamp) else v
            cells.append(f"<td>{escape(str(v))}</td>")
        rows.append("<tr>" + "".join(cells) + "</tr>")
    return f"<div class='wrap'><table><tr>{h}</tr>{''.join(rows)}</table></div>"


def _heatmap(risks):
    cells = ["<div class='l'></div>"] + [f"<div class='l'>Impact {i}</div>" for i in range(1, 6)]
    for prob in range(5, 0, -1):
        cells.append(f"<div class='l'>Prob {prob}</div>")
        for imp in range(1, 6):
            n = int(((risks["probability"] == prob) & (risks["impact"] == imp)).sum())
            band = "hi" if prob * imp >= 15 else "me" if prob * imp >= 8 else "lo"
            cells.append(f"<div class='{band}{'' if n else ' z'}'>{n or ''}</div>")
    return f"<div class='heat'>{''.join(cells)}</div>"


def build_dashboard(a, summary, source):
    p = a.projects
    kpi = [("Projects", len(p)), ("Red / Amber / Green",
           f"{(p.rag=='Red').sum()} / {(p.rag=='Amber').sum()} / {(p.rag=='Green').sum()}"),
           ("Overdue tasks", len(a.overdue)), ("Dependency issues", len(a.dependencies)),
           ("High risks", int((a.risks["rating"] == "High").sum()))]
    kpis = "".join(f"<div class='kpi'><b>{v}</b>{escape(k)}</div>" for k, v in kpi)
    rows = "".join(
        f"<tr><td>{escape(r.project)}</td><td><span class='pill {r.rag}'>{r.rag}</span></td>"
        f"<td><div class='bar' title='planned {r.planned_pct}%'><i style='width:{r.actual_pct}%'></i></div>"
        f"<small>{r.actual_pct}% actual vs {r.planned_pct}% planned</small></td>"
        f"<td>{r.spi}</td><td>{r.overdue_tasks}</td><td>{r.blocked}</td><td>{r.high_risks}</td></tr>"
        for r in p.itertuples())
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>PMO Governance Dashboard</title>
<style>{CSS}</style></head><body>
<h1>PMO Governance Dashboard</h1><p class="sub">As of {a.as_of:%d %b %Y} · summary: {escape(source)}</p>
<div class="kpis">{kpis}</div>
<h2>Executive summary</h2><div class="sum">{escape(summary)}</div>
<h2>Project health</h2><div class="wrap"><table><tr><th>Project</th><th>RAG</th><th>Progress</th><th>SPI</th>
<th>Overdue</th><th>Blocked</th><th>High risks</th></tr>{rows}</table></div>
<h2>Overdue tasks</h2>{_tbl(a.overdue, ["project","task","owner","due_date","days_overdue","status"])}
<h2>Dependency issues</h2>{_tbl(a.dependencies, ["project","task","severity","issue"])}
<h2>Risk heatmap (open risks)</h2>{_heatmap(a.risks)}
<h2>Top risks</h2>{_tbl(a.risks.head(8), ["project","description","score","rating","owner","mitigation"])}
<h2>Milestones due in 14 days</h2>{_tbl(a.upcoming_milestones, ["project","task","owner","due_date","status"])}
</body></html>"""
