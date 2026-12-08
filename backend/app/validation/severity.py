"""Narrow advisory rubric; lexical support is not calibrated risk or entailment."""
import re

HIGH = re.compile(r"\b(?:can|could|may|will) (?:cause|result in) (?:death|serious injury|critical service outage|material financial loss)\b|\b(?:prevents?|blocks?) (?:unauthori[sz]ed access|credential disclosure|account compromise)\b", re.I)
LOW = re.compile(r"\bonly (?:minor administrative inconvenience|minor administrative delay)\b", re.I)
QUALIFIER = re.compile(r"\b(?:not|never|no|without|archived?|historical|superseded|hypothetical|example|unless|except)\b",re.I)


def assess_severity(requested, classification, quote, direct):
    if classification in {'NO_IMPACT','INSUFFICIENT_EVIDENCE'}:
        return 'NOT_APPLICABLE','No positive impact finding',None
    clauses=re.split(r'(?<=[.!?])\s+|[;\n]',quote)
    high=next((c for c in clauses if HIGH.search(c) and not QUALIFIER.search(c)),None)
    low=next((c for c in clauses if LOW.search(c) and not QUALIFIER.search(c)),None)
    if requested=='HIGH' and high and not low:
        return 'HIGH','Explicit serious consequence/control statement in cited evidence; advisory and requires review',high
    if requested=='LOW' and low and not high:
        return 'LOW','Explicitly limited administrative consequence in cited evidence; requires review',low
    if requested=='HIGH' and not direct:
        return None,'Unsupported HIGH severity and no mechanically established discrepancy',None
    return 'MEDIUM','Provisional: supported discrepancy or possible relationship; serious or limited consequences not established',None
