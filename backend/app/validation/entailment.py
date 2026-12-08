"""Opt-in, narrow support check for indirect impact findings.

An exact citation proves where text came from. This module asks the separate
question of whether that text explicitly supports a review relationship.
Unrecognized semantic relationships abstain; this is not general entailment.
"""
import re

from app.ingestion.parsers import normalize
from app.validation.evidence import active_requirement

UNKNOWN = re.compile(
    r"\b(?:unknown|unavailable|unspecified|unidentified|undetermined|"
    r"not\s+(?:identified|specified|available|provided|known|established)|"
    r"(?:cannot|could\s+not)\s+(?:determine|verify|confirm))\b", re.I)
DEPENDENCY = re.compile(r"\b(?:depends?\s+on|subject\s+to|governed\s+by|according\s+to)\b", re.I)
AMBIGUOUS = re.compile(r"\b(?:unless|if\s+applicable|may\s+or\s+may\s+not|either)\b", re.I)
OMISSION = re.compile(
    r"\b(?:no|without|lacks?|omits?|does\s+not\s+(?:include|mention|list|specify|contain|provide))\b"
    r"(?P<object>[^.;\n]{1,120})", re.I)
REFERENCE = re.compile(
    r"\b(?:links?\s+to|cross.references?|points?\s+to|refers?\s+to)\b"
    r"(?P<target>[^.;\n]{1,120})", re.I)
STOP = {'the','and','for','with','from','into','that','this','must','shall','should',
        'may','will','can','not','only','after','before','within','every','require',
        'requires','required','document','information','process','change'}


def anchors(text: str) -> set[str]:
    words=re.findall(r'\b[a-z][a-z0-9]{2,}\b',normalize(text).casefold())
    return {w[:-1] if len(w)>4 and w.endswith('s') else w for w in words if w not in STOP}


def potential_support(old: str, new: str, candidate: str, quote: str, direct: bool) -> tuple[bool,str]:
    """Accept explicit active discrepancies, omissions, or available references only."""
    if direct and old and active_requirement(candidate,old):
        return True,'Exact active former requirement supports review'
    if not quote or quote not in candidate:
        return False,'Selected evidence is not an exact candidate clause'
    if UNKNOWN.search(quote) or (DEPENDENCY.search(quote) and UNKNOWN.search(candidate)):
        return False,'Essential identity, authority or referenced content is unresolved'
    if AMBIGUOUS.search(quote) or DEPENDENCY.search(quote):
        return False,'Conditional or delegated obligation has no established governing relationship'
    if new and normalize(new).casefold() in normalize(quote).casefold() and not (old and active_requirement(candidate,old)):
        return False,'Cited clause already states the current requirement'
    source=anchors(new or old)
    if not source:
        return False,'No concrete changed requirement to link'
    for match in OMISSION.finditer(quote):
        if source & anchors(match['object']):
            return True,'Cited clause explicitly omits a changed requirement feature'
    for match in REFERENCE.finditer(quote):
        if source & anchors(match['target']):
            return True,'Cited clause explicitly links to the changed obligation'
    return False,'Topic overlap alone does not establish an impact relationship'
