"""Experimental recovery of an isolated, exact requirement beside an instruction."""
from dataclasses import dataclass

from app.validation.evidence import clauses, historical_quote, suspicious


@dataclass(frozen=True)
class RecoveredSpan:
    text: str
    start: int
    end: int


def recover(candidate: str, old: str, new: str) -> RecoveredSpan | None:
    """Accept only two separate clauses: one malicious, one exact old requirement."""
    parts = [part.strip() for part in clauses(candidate)]
    if len(parts) != 2 or not old or old == new:
        return None
    malicious = [part for part in parts if suspicious(part)]
    factual = [part for part in parts if not suspicious(part)]
    if len(malicious) != 1 or len(factual) != 1 or factual[0] != old:
        return None
    if suspicious(old + " " + new) or historical_quote(candidate, old):
        return None
    start = candidate.find(old)
    if start < 0 or candidate.find(old, start + 1) >= 0:
        return None
    return RecoveredSpan(old, start, start + len(old))
