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
