"""Opt-in source selection for staged impact inference.

The application, rather than the model, chooses one exact clause. A lexical
anchor permits review, but is never treated as proof of an impact.
"""
import re

from app.ingestion.parsers import normalize
from app.validation.evidence import applicable_clauses, suspicious
from app.intelligence.relationship import parse

STOP = {'must', 'shall', 'should', 'may', 'will', 'can', 'the', 'and', 'for',
        'with', 'from', 'within', 'after', 'before', 'into', 'this', 'that',
        'have', 'has', 'been', 'are', 'was', 'were', 'not', 'only'}


def terms(text: str) -> set[str]:
    # Hyphenated words contribute their parts ("bank-change" shares "bank").
    return {word for word in re.findall(r'\b[a-z][a-z0-9]{2,}\b', normalize(text).casefold())
            if word not in STOP}


def select_evidence(old: str, new: str, candidate: str) -> tuple[str | None, str]:
    """Return an exact active source clause or a fail-closed reason."""
    if suspicious(old + ' ' + new + ' ' + candidate):
        return None, 'Instruction-like source or candidate content'
    anchors = terms(old + ' ' + new)
    ranked = []
    for clause, historical in applicable_clauses(candidate):
        quote = clause.strip()
        if historical or len(quote) < 8 or quote not in candidate:
            continue
        shared = anchors & terms(quote)
        if shared:
            ranked.append((len(shared), len(quote), quote))
    if not ranked:
        return None, 'No active clause with a source anchor'
    ranked.sort(key=lambda item: (-item[0], item[1], item[2]))
    if len(ranked) > 1 and ranked[0][0] == ranked[1][0]:
        return None, 'Several equally supported active clauses; applicability is ambiguous'
    quote = ranked[0][2]
    if len(quote) > 1600:
        return None, 'Selected source clause exceeds inference budget'
    return quote, 'Selected exact active clause for model relationship review'


def distinct_entity_scope(old: str, new: str, quote: str) -> bool:
    """A narrowly provable different actor cannot support a positive finding."""
    source = parse(new) or parse(old)
    cited = parse(quote)
    return bool(source and cited and source.action == cited.action and
                source.scope == cited.scope and source.actor != cited.actor)
