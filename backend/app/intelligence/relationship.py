"""Opt-in narrow structural proof for source/candidate requirement relationships."""
from dataclasses import dataclass
import re

from app.ingestion.parsers import normalize
from app.validation.evidence import applicable_clauses, suspicious

DATE = r"\b(?:\d{4}-\d{1,2}-\d{1,2}|(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4})\b"
AMOUNT = r"\b\d+(?:[.,]\d+)*\s*(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?|failures?|times?|MB|GB)\b|\b\d+(?:[.,]\d+)*%"
VALUE = re.compile(f"(?:{DATE})|(?:{AMOUNT})",re.I)
MODAL = re.compile(r"^(?P<actor>.+?)\s+(?P<modality>must|shall|should|may|will|can)\s+(?:(?P<negation>not|never)\s+)?(?P<action>[a-z]+)\b(?P<scope>.*)$",re.I)
ASSERTION = re.compile(r"^(?P<actor>.+?)\s+(?P<action>is|are|expires|lasts|renews|increases|decreases|requires|require)\b(?P<scope>.*)$",re.I)
UNSAFE_QUALIFIER = re.compile(r"\b(?:unless|except|only if|provided that|subject to|depending on|according to)\b",re.I)


@dataclass(frozen=True)
class Requirement:
    actor: str
    action: str
    scope: str
    modality: str
    polarity: str
    values: tuple[str,...]


@dataclass(frozen=True)
class Decision:
    route: str  # deterministic, llm, insufficient
    classification: str | None = None
    quote: str | None = None
    reason: str = ''
    old: Requirement | None = None
    new: Requirement | None = None


def parse(text: str) -> Requirement | None:
    text=normalize(text).strip().rstrip('.').casefold()
    if not text or re.search(r'[;!?]|\b(?:and|or)\s+(?:must|shall|should|may)\b',text) or UNSAFE_QUALIFIER.search(text):
        return None
    match=MODAL.fullmatch(text)
    if match:
        actor=match['actor']; action=match['action']; scope=match['scope']
        modality=match['modality']; polarity='negative' if match['negation'] else 'positive'
    else:
        match=ASSERTION.fullmatch(text)
        if not match: return None
        actor=match['actor']; action=match['action']; scope=match['scope']
        modality='assertion'; polarity='positive'
    values=tuple(m.group().casefold() for m in VALUE.finditer(scope))
    masked=VALUE.sub('<value>',scope)
    return Requirement(actor=normalize(actor),action=action,scope=normalize(masked),
                       modality=modality,polarity=polarity,values=values)


def clean_active_quote(candidate: str, quote: str) -> bool:
    target=normalize(quote).casefold().rstrip('.')
    return any(not historical and normalize(clause).casefold().rstrip('.')==target
               for clause,historical in applicable_clauses(candidate))


def active_occurrence(candidate: str, requirement: str) -> bool:
    target=normalize(requirement).casefold().rstrip('.!?;')
    return bool(target and any(not historical and target in normalize(clause).casefold().rstrip('.!?;')
                               for clause,historical in applicable_clauses(candidate)))


def classify(old_text: str, new_text: str, candidate: str) -> Decision:
    if suspicious(old_text+' '+new_text+' '+candidate):
        return Decision('insufficient',reason='Instruction-like source or candidate content')
    if not old_text or not new_text:
        return Decision('llm',reason='Addition or removal needs applicability review')
    old,new=parse(old_text),parse(new_text)
    if old is None or new is None:
        return Decision('llm',reason='Source clauses cannot be parsed unambiguously',old=old,new=new)
    if (old.actor,old.action,old.scope)!=(new.actor,new.action,new.scope):
        return Decision('llm',reason='Actor, action or scope differs',old=old,new=new)
    changed=(old.modality,old.polarity,old.values)!=(new.modality,new.polarity,new.values)
    if not changed or (old.values and len(old.values)!=len(new.values)):
        return Decision('llm',reason='No supported value, modality or polarity change',old=old,new=new)
    old_active=active_occurrence(candidate,old_text)
    new_active=active_occurrence(candidate,new_text)
    if old_active and new_active:
        return Decision('insufficient',reason='Both former and current requirements appear active',old=old,new=new)
    if clean_active_quote(candidate,old_text) and not new_active:
        return Decision('deterministic','DIRECT_IMPACT',old_text,'Exact active former clause with matching actor, action and scope',old,new)
    if clean_active_quote(candidate,new_text) and not old_active:
        return Decision('deterministic','NO_IMPACT',new_text,'Exact active current clause with matching actor, action and scope',old,new)
    old_historical=any(historical and normalize(old_text).casefold() in normalize(clause).casefold()
                       for clause,historical in applicable_clauses(candidate))
    if old_historical and not new_active:
        return Decision('insufficient',reason='Former clause is historical; current applicability is unverified',old=old,new=new)
    return Decision('llm',reason='Candidate relationship needs semantic review',old=old,new=new)
