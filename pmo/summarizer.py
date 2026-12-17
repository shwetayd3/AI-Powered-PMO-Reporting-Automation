"""Executive summary: AI-written if an API key is set, otherwise deterministic."""
import json
import logging
import os

log = logging.getLogger("pmo.summarizer")

PROMPT = """You are a PMO analyst writing the weekly executive summary for a portfolio of projects.
Using ONLY the JSON facts below, write at most 170 words in three short parts:
1) Overall health, 2) Top issues needing attention (name owners and projects), 3) Recommended actions for next week.
Do not invent numbers or events. SPI = actual progress / planned progress (below 1 means behind).

FACTS:
{facts}"""

def rule_based(facts):
    projects = facts["projects"]
    reds = [p["project"] for p in projects if p["rag"] == "Red"]
    ambers = [p["project"] for p in projects if p["rag"] == "Amber"]
    greens = [p["project"] for p in projects if p["rag"] == "Green"]
    parts = [f"As of {facts['as_of']}: {len(greens)} project(s) Green, {len(ambers)} Amber, {len(reds)} Red."]
    if reds:
        worst = min((p for p in projects if p["rag"] == "Red"), key=lambda p: p["spi"])
        parts.append(f"{worst['project']} is the main concern (SPI {worst['spi']}, "
                     f"{worst['overdue_tasks']} overdue task(s), {worst['blocked']} blocked).")
    if facts["overdue"]:
        o = facts["overdue"][0]
        parts.append(f"Most overdue item: {o['task']} in {o['project']} ({o['days_overdue']}d, owner {o['owner']}).")
    high_deps = [d for d in facts["dependency_issues"] if d["severity"] == "High"]
    if high_deps:
        parts.append(f"{len(high_deps)} high-severity dependency issue(s), e.g. {high_deps[0]['issue']}.")
    if facts["top_risks"]:
        r = facts["top_risks"][0]
        parts.append(f"Top risk: {r['description']} ({r['project']}, score {r['score']}); mitigation: {r['mitigation']}.")
    if facts["upcoming_milestones"]:
        nxt = facts["upcoming_milestones"][0]
        parts.append(f"Next milestone: {nxt['task']} ({nxt['project']}) due {nxt['due']}.")
    actions = []
    if reds:
        actions.append("hold a recovery review for Red projects")
    if high_deps:
        actions.append("unblock predecessor tasks before starting dependents")
    actions.append("confirm owners for every overdue item")
    parts.append("Recommended actions: " + "; ".join(actions) + ".")
    return " ".join(parts)

def summarize(facts, use_ai=True):
    """Returns (summary_text, source) where source is 'ai' or 'rule-based'."""
    if use_ai and os.getenv("ANTHROPIC_API_KEY"):
        try:
            import anthropic
            client = anthropic.Anthropic()
            msg = client.messages.create(
                model=os.getenv("PMO_MODEL", "claude-sonnet-5-5"),
                max_tokens=600,
                messages=[{"role": "user", "content": PROMPT.format(facts=json.dumps(facts, default=str))}],
            )
            return msg.content[0].text.strip(), "ai"
        except Exception as exc:  # network, auth, missing package...
            log.warning("AI summary failed (%s); using rule-based summary.", exc)
    return rule_based(facts), "rule-based"
