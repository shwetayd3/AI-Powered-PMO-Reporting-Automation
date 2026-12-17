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

