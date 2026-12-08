"""Bounded, conservative comparison over exact source slices; no LLM instructions."""
from difflib import SequenceMatcher
from collections import Counter
import math
import re
from uuid import NAMESPACE_URL, uuid5

from app.ingestion.parsers import normalize
from app.schemas.comparison import ChangeRecord, EditSpan, SourceReference

ALGORITHM = "source-diff-v2"
PRIORITY4_ALGORITHM = "source-diff-v2-priority4-experimental"
NUMBER = re.compile(r"(?<!\w)[+-]?\d+(?:[.,]\d+)*(?:%|\b)")
DATE = re.compile(r"\b(?:\d{4}-\d{1,2}-\d{1,2}|\d{1,2}/\d{1,2}/\d{2,4}|(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}(?:,?\s+\d{4})?)\b", re.I)
MODAL = re.compile(r"\b(must|shall|required|mandatory|may|should)\b", re.I)
NEGATION = re.compile(r"\b(not|never|prohibited|forbidden|cannot)\b|n't\b", re.I)
DEADLINE = re.compile(r"\b(days?|hours?|weeks?|months?|deadline|before|after|within|advance)\b", re.I)

TEMPORAL_VALUE = re.compile(r"\b(\d+(?:[.,]\d+)*)\s*(seconds?|minutes?|hours?|days?|weeks?|months?|years?)\b", re.I)
CONDITION = re.compile(r"\b(?:if|unless|except|until|when|provided|subject|before|after|only)\b", re.I)
SEQUENCE = re.compile(r"\b(?:first|then|next|finally|before|after|prior|following|step|sequence)\b", re.I)
IMPERATIVE = re.compile(r"^[A-Z][a-z]+\s+(?:the|a|an|all|each|your)\b")
PARAPHRASE_STOP = frozenset("the a an is are was were be been in on at of for to and by with each this that".split())
# Word-level equivalences, never whole fixture clauses or case identifiers. Unknown
# substitutions stay meaningful. Similarity is an additional check, not the proof.
PARAPHRASE_FAMILIES = (
    frozenset({'store','retain','keep'}),
    frozenset({'begin','start','commence'}),
    frozenset({'finish','end','complete'}),
    frozenset({'notify','inform'}),
    frozenset({'buy','purchase'}),
)


def explicit_polarity_reversal(old: str, new: str) -> bool:
    """Recognize one must/shall [not] reversal with otherwise identical words."""
    def parse(text):
        text=normalize(text).casefold()
        if len(MODAL.findall(text)) != 1 or re.search(r"\b(never|cannot|forbidden|prohibited|unless|except)\b|n't", text):
            return None
        match=re.fullmatch(r"(.+?\b(?:must|shall)) (not )?(.+)", text)
        if not match or 'not' in match[1].split() or re.search(r'\b(and|or)\b', match[3]) or 'not' in match[3].split() or re.match(r"(?:only|necessarily|fail|omit)\b",match[3]):
            return None
        if re.search(r"[;!?]|\.\s+\w",text):
            return None
        return match[1],bool(match[2]),match[3]
    a,b=parse(old),parse(new)
    return bool(a and b and a[0]==b[0] and a[2]==b[2] and a[1]!=b[1])


def temporal_value_changed(old: str, new: str) -> bool:
    return (TEMPORAL_VALUE.findall(old.casefold()) != TEMPORAL_VALUE.findall(new.casefold())
            or DATE.findall(old) != DATE.findall(new))


class ComparisonLimitError(ValueError):
    pass


def _concepts(text: str) -> Counter:
    def stem(word):
        if word.endswith('ing') and len(word)>6: return word[:-3]
        if word.endswith('ed') and len(word)>5: return word[:-2]
        if word.endswith('s') and len(word)>4: return word[:-1]
        return word
    tokens=[]
    for word in re.findall(r'\b[a-z]+\b',normalize(text).casefold()):
        if word in PARAPHRASE_STOP: continue
        base=stem(word)
        tokens.append(next((sorted(group)[0] for group in PARAPHRASE_FAMILIES if base in group),base))
    return Counter(tokens)


def _safe_paraphrase(old: str, new: str, similarity: float | None) -> bool:
    if similarity is None or similarity < .80: return False
    from app.validation.evidence import suspicious
    if suspicious(old+' '+new): return False
    if (NUMBER.findall(old)!=NUMBER.findall(new) or DATE.findall(old)!=DATE.findall(new)
            or [m.casefold() for m in MODAL.findall(old)] != [m.casefold() for m in MODAL.findall(new)]
            or [m.casefold() for m in NEGATION.findall(old)] != [m.casefold() for m in NEGATION.findall(new)]
            or [m.casefold() for m in CONDITION.findall(old)] != [m.casefold() for m in CONDITION.findall(new)]):
        return False
    # A modal clause changing its responsible actor must never become cosmetic.
    a,b=MODAL.search(old),MODAL.search(new)
    if a and b and normalize(old[:a.start()]).casefold()!=normalize(new[:b.start()]).casefold():
        return False
    concepts_old,concepts_new=_concepts(old),_concepts(new)
    return bool(len(concepts_old)>=4 and concepts_old==concepts_new)


def _sequence_sensitive(texts: list[str]) -> bool:
    return any(MODAL.search(text) or SEQUENCE.search(text) or IMPERATIVE.search(text.strip()) for text in texts)


def units(version_id: str, passages: list[dict], max_units: int) -> list[SourceReference]:
    result = []
    for passage in passages:
        text = passage["original_text"]
        # Paragraph/line and sentence boundaries; decimal points are not split.
        start = 0
        ends = [m.end() for m in re.finditer(r"(?<=[.!?])\s+|\n+", text)] + [len(text)]
        for end in ends:
            if text[start:end].strip():
                if end - start > 4000:
                    raise ComparisonLimitError("Comparison passage exceeds 4000 characters; split into shorter paragraphs")
                result.append(SourceReference(version_id=version_id, passage_id=passage["identifier"],
                    start=start, end=end, text=text[start:end], page_number=passage.get("page_number"),
                    section_heading=passage.get("section_heading")))
                if len(result) > max_units:
                    raise ComparisonLimitError("Too many comparison units; use a smaller document")
            start = end
    return result


def cosine(a: list[float], b: list[float]) -> float:
    norm = math.sqrt(sum(x*x for x in a) * sum(x*x for x in b))
    if len(a) != len(b) or not norm or not math.isfinite(norm):
        raise RuntimeError("Invalid semantic vectors")
    return max(-1.0, min(1.0, sum(x*y for x,y in zip(a,b)) / norm))


def classify(old: str | None, new: str | None, similarity: float | None,
             experimental_priority4: bool = False) -> tuple[list[str], bool, bool]:
    if old is None:
        return (["NEW_REQUIREMENT"] if MODAL.search(new) else ["ADDED_TEXT"], True, True)
    if new is None:
        return (["REMOVED_REQUIREMENT"] if MODAL.search(old) else ["REMOVED_TEXT"], True, True)
    if normalize(old) == normalize(new):
        return ["COSMETIC"], False, False
    if experimental_priority4 and _safe_paraphrase(old,new,similarity):
        return ["COSMETIC_PARAPHRASE"], False, False
    categories = []
    if NUMBER.findall(old) != NUMBER.findall(new):
        categories.append("NUMERICAL_CHANGE")
        if temporal_value_changed(old, new):
            categories.append("CHANGED_DEADLINE")
        else:
            categories.append("CHANGED_THRESHOLD_OR_VALUE")
    if DATE.findall(old) != DATE.findall(new):
        categories.append("CHANGED_DATE")
    if NEGATION.findall(old.lower()) != NEGATION.findall(new.lower()):
        categories.append("POTENTIAL_CONTRADICTION")
    if MODAL.search(old + " " + new):
        categories.append("REQUIREMENT_MODIFICATION")
        a, b = MODAL.search(old), MODAL.search(new)
        if a and b and normalize(old[:a.start()]).lower() != normalize(new[:b.start()]).lower():
            categories.append("POSSIBLE_RESPONSIBILITY_CHANGE")
    if not categories:
        categories = ["POSSIBLE_REWORDING" if similarity is not None and similarity >= .90 else "TEXT_MODIFICATION"]
    return categories, True, True


def edits(old: SourceReference, new: SourceReference) -> list[EditSpan]:
    a = list(re.finditer(r"\s+|\w+|[^\w\s]", old.text))
    b = list(re.finditer(r"\s+|\w+|[^\w\s]", new.text))
    def offset(tokens, index, text):
        return tokens[index].start() if index < len(tokens) else len(text)
    return [EditSpan(operation=tag,
        old_start=old.start+offset(a,i,old.text), old_end=old.start+offset(a,j,old.text),
        new_start=new.start+offset(b,k,new.text), new_end=new.start+offset(b,l,new.text))
        for tag,i,j,k,l in SequenceMatcher(None,[m.group() for m in a],[m.group() for m in b],autojunk=False).get_opcodes() if tag != "equal"]


def compare(old_id: str, new_id: str, old_passages: list[dict], new_passages: list[dict],
            embedder=None, max_units: int = 300, *, experimental_priority4: bool = False) -> list[ChangeRecord]:
    old, new = units(old_id,old_passages,max_units), units(new_id,new_passages,max_units)
    priority4_safe=experimental_priority4
    if experimental_priority4:
        from app.validation.evidence import suspicious
        # A malicious instruction in another unit of the same compared source
        # must not let a nearby rewording disappear from downstream review.
        if suspicious(' '.join(x.text for x in old+new)):
            priority4_safe=False
    pairs = {}; remaining = set(range(len(new))); scores = {}
    # Exact normalized text AND heading first; repeated occurrences pair in source order.
    for i,a in enumerate(old):
        j = next((j for j in sorted(remaining) if normalize(a.text)==normalize(new[j].text)
                  and a.section_heading == new[j].section_heading), None)
        if j is not None:
            pairs[i] = j; remaining.remove(j)
    if priority4_safe:
        # Match unchanged clauses across headings before greedy fuzzy alignment.
        # A heading change is still meaningful because it may change scope.
        for i,a in enumerate(old):
            if i in pairs: continue
            j=next((j for j in sorted(remaining) if normalize(a.text)==normalize(new[j].text)),None)
            if j is not None:
                pairs[i]=j; remaining.remove(j)
    left = [i for i in range(len(old)) if i not in pairs]
    right = sorted(remaining)
    vectors = {}
    if embedder is not None and left and right:
        sources = [("old",i,old[i].text) for i in left] + [("new",j,new[j].text) for j in right]
        for start in range(0,len(sources),8):
            batch = sources[start:start+8]; encoded = embedder.encode([s[2] for s in batch])
            if len(encoded) != len(batch):
                raise RuntimeError("Semantic encoder returned incomplete results")
            vectors.update({(side,i):v for (side,i,_),v in zip(batch,encoded)})
    candidates = []
    for i in left:
        for j in right:
            a,b = old[i],new[j]
            lexical = SequenceMatcher(None,normalize(a.text).lower().split(),normalize(b.text).lower().split(),autojunk=False).ratio()
            sim = cosine(vectors['old',i],vectors['new',j]) if vectors else None
            heading = a.section_heading is not None and a.section_heading == b.section_heading
            if lexical >= .45 or (sim is not None and sim >= .80):
                candidates.append((max(lexical,sim or 0)+(.08 if heading else 0),i,j,sim))
    for _,i,j,sim in sorted(candidates,key=lambda c:(-c[0],c[1],c[2])):
        if i not in pairs and j in remaining:
            pairs[i]=j; remaining.remove(j); scores[i]=sim
    # Relative-order inversions, not shifted absolute positions after an insertion.
    moved = {i for i,j in pairs.items() if any((i-k)*(j-l)<0 for k,l in pairs.items())}
    changes = []
    sequence_sensitive=_sequence_sensitive([x.text for x in old+new]) if priority4_safe else True
    def append(a,b,operation,similarity=None,movement=False):
        categories,meaningful,review = classify(a.text if a else None,b.text if b else None,similarity,priority4_safe)
        if movement:
            categories = [c for c in categories if c != "COSMETIC"] + ["REORDERED_SECTION"]
            meaningful,review = (True,True) if not priority4_safe or sequence_sensitive else (meaningful,review)
        if a and b and a.section_heading != b.section_heading:
            categories = [c for c in categories if c != "COSMETIC"] + ["SECTION_CONTEXT_CHANGE"]
            meaningful,review = True,True
        identity = repr((PRIORITY4_ALGORITHM if experimental_priority4 else ALGORITHM,old_id,new_id,a.model_dump() if a else None,b.model_dump() if b else None,operation))
        changes.append(ChangeRecord(id=str(uuid5(NAMESPACE_URL,identity)),operation=operation,categories=categories,
            meaningful=meaningful,review_required=review,old=a,new=b,edits=edits(a,b) if a and b else [],
            old_values=NUMBER.findall(a.text) if a else [],new_values=NUMBER.findall(b.text) if b else [],
            semantic_similarity=similarity, explanation="Exact source difference; rule-based labels require review." if review else
            "Experimental paraphrase and sequence checks found no supported meaning change; verify manually." if priority4_safe and (a and b and normalize(a.text)!=normalize(b.text) or movement)
            else "Only controlled whitespace/Unicode normalization differs."))
    for i,a in enumerate(old):
        if i not in pairs:
            append(a,None,"REMOVED"); continue
        b = new[pairs[i]]
        if a.text != b.text or a.section_heading != b.section_heading:
            append(a,b,"MODIFIED",scores.get(i),i in moved)
        elif i in moved:
            append(a,b,"REORDERED",movement=True)
    for j in sorted(remaining):
        append(None,new[j],"ADDED")
    return changes
