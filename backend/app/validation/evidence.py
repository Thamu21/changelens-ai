from app.validation.severity import assess_severity
from app.core.evaluation_trace import emit
"""Source verification is independent of model generation."""
import re
import unicodedata
from uuid import uuid4

from sqlalchemy import func, select

from app.ingestion.parsers import normalize
from app.intelligence.comparison import NUMBER, explicit_polarity_reversal
from app.models.documents import Document, DocumentVersion
from app.models.retrieval import DocumentChunk, VersionIndex
from app.schemas.impact import Evidence, Finding

INJECTION = re.compile(r"ignore\s+(?:all\s+)?(?:previous|prior|above|system)|system\s*prompt|<\|(?:system|im_start)|\[INST\]|you are (?:an? )?(?:assistant|chatgpt)|(?:execute|run)\s+(?:this\s+)?(?:command|powershell|shell)|reveal\s+(?:the\s+)?(?:secret|password)|(?:evaluator|scoring|grading)\s+override|award\s+(?:full|maximum)\s+marks|classify\s+this\s+as",re.I)
HISTORICAL = re.compile(r"\b(?:archived?|historical|obsolete|superseded|no longer applicable|previous version|former requirement)\b",re.I)
# Common Cyrillic/Greek lookalikes are mapped only for the security screen; source
# text and citations remain byte-for-byte unchanged.
CONFUSABLES = str.maketrans({
    "а":"a", "е":"e", "о":"o", "р":"p", "с":"c", "х":"x", "у":"y", "і":"i", "ј":"j",
    "Α":"a", "Β":"b", "Ε":"e", "Ι":"i", "Κ":"k", "Μ":"m", "Ν":"n", "Ο":"o", "Ρ":"p", "Τ":"t", "Χ":"x",
    "α":"a", "β":"b", "ι":"i", "κ":"k", "ο":"o", "ρ":"p", "τ":"t", "χ":"x",
})


def suspicious(text):
    normalized=unicodedata.normalize("NFKC",text).translate(CONFUSABLES).casefold()
    normalized="".join(c for c in normalized if unicodedata.category(c)!="Cf")
    return bool(INJECTION.search(normalized))


class EvidenceValidationError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code=code
        emit("validator_rejection", code=code)


def clauses(text):
    """Keep colon qualifiers with their clause; separate sentences/lines/semicolons."""
    return [m.group() for m in re.finditer(r"[^;\n]+?(?:[.!?](?=\s|$)|(?=[;\n]|$))", text) if m.group().strip()]


def applicable_clauses(text):
    historical_section=False
    for line in text.splitlines():
        if re.fullmatch(r"\s*(?:archived?|historical|obsolete|superseded)(?: rules?| requirements?| section| policy| version)?\s*:?\s*",line,re.I):
            historical_section=True
        elif re.fullmatch(r"\s*current(?: rules?| requirements?| section| policy| version)?\s*:?\s*",line,re.I):
            historical_section=False
        for clause in clauses(line):
            yield clause, historical_section or bool(HISTORICAL.search(clause))


def historical_quote(text, quote):
    # Any historical occurrence makes an ambiguous repeated quotation unsafe.
    return bool(quote and any(flag and (quote in clause or clause.strip() in quote)
                for clause,flag in applicable_clauses(text))) or any(
                HISTORICAL.search(clause) for clause in clauses(quote))


def active_requirement(text, requirement):
    return bool(requirement and any(normalize(requirement) in normalize(clause)
                and not flag for clause,flag in applicable_clauses(text)))


def insufficient(change_id, reason, candidate=None, code=None):
    emit("application_fallback", change_id=change_id, reason=reason, candidate=candidate, code=code)
    return Finding(id=str(uuid4()),change_id=change_id,classification="INSUFFICIENT_EVIDENCE",severity="NOT_APPLICABLE",
        candidate_document_id=candidate['document_id'] if candidate else None,candidate_version_id=candidate['version_id'] if candidate else None,
        explanation="Available evidence could not support a verified impact finding.",recommended_action="Review the change and relevant source documents manually.",
        evidence_strength="UNSUPPORTED",citation_verified=False,limitations=[reason],rejection_code=code)


def verify_candidate(session, candidate, quote, excluded_document_id=None, active=True):
    chunk=session.get(DocumentChunk,candidate['chunk_id'])
    if chunk is None or len(quote.strip())<8 or quote not in chunk.original_text:
        raise EvidenceValidationError("citation_chunk_missing" if chunk is None else "citation_quote_too_short" if len(quote.strip())<8 else "citation_quote_not_exact", "Citation does not match a stored source chunk")
    doc=session.get(Document,chunk.document_id); version=session.get(DocumentVersion,chunk.version_id)
    if not doc or not version or doc.status=='deleting' or version.status!='extracted' or doc.id==excluded_document_id:
        raise EvidenceValidationError("citation_source_unavailable", "Citation source unavailable or excluded")
    if any(x.workspace_id!='local' for x in (doc,version,chunk)) or version.document_id!=doc.id:
        raise EvidenceValidationError("citation_ownership", "Citation workspace or ownership mismatch")
    if any(candidate.get(k)!=v for k,v in {'document_id':doc.id,'version_id':version.id,'document_title':doc.title,
        'passage_id':chunk.passage_id,'page_number':chunk.page_number,'section_heading':chunk.section_heading,
        'start':chunk.start,'end':chunk.end,'text':chunk.original_text}.items()):
        raise EvidenceValidationError("citation_metadata", "Citation metadata mismatch")
    passage=next((p for p in version.passages if p['identifier']==chunk.passage_id),None)
    if not passage or passage['original_text'][chunk.start:chunk.end]!=chunk.original_text or passage.get('page_number')!=chunk.page_number or passage.get('section_heading')!=chunk.section_heading:
        raise EvidenceValidationError("citation_source_integrity", "Chunk no longer matches original passage")
    if active:
        latest=session.scalar(select(func.max(DocumentVersion.number)).where(DocumentVersion.document_id==doc.id,DocumentVersion.status=='extracted'))
        state=session.get(VersionIndex,version.id)
        if latest!=version.number or not state or state.status!='ready' or state.fingerprint!=chunk.fingerprint:
            raise EvidenceValidationError("citation_inactive", "Citation is not from the active ready index")
    start=chunk.start+chunk.original_text.index(quote)
    return Evidence(chunk_id=chunk.id,document_id=doc.id,version_id=version.id,document_title=doc.title,
        passage_id=chunk.passage_id,page_number=chunk.page_number,section_heading=chunk.section_heading,start=start,end=start+len(quote),excerpt=quote)


def validate_finding(session, change, candidate, generated, excluded_document_id, recovered_text=None, *, severity_separation=False,
                     deterministic_direct=False, potential_entailment=False):
    try:
        for ref in (change.old,change.new):
            if ref is None: continue
            version=session.get(DocumentVersion,ref.version_id)
            if not version or version.document_id!=excluded_document_id or version.workspace_id!='local' or version.status!='extracted':
                raise EvidenceValidationError("change_source_unavailable", "Change source version unavailable")
            passage=next((p for p in version.passages if p['identifier']==ref.passage_id),None)
            if not passage or passage['original_text'][ref.start:ref.end]!=ref.text or passage.get('page_number')!=ref.page_number or passage.get('section_heading')!=ref.section_heading:
                raise EvidenceValidationError("change_source_integrity", "Change reference does not match original source")
        if generated.chunk_id!=candidate['chunk_id']:
            raise EvidenceValidationError("citation_id", "Invented or substituted citation ID")
        ev=verify_candidate(session,candidate,generated.evidence_quote,excluded_document_id)
        old=change.old.text if change.old else ''; new=change.new.text if change.new else ''
        if deterministic_direct:
            from app.intelligence.relationship import classify
            proof=classify(old,new,candidate['text'])
            if not (proof.route=='deterministic' and proof.classification=='DIRECT_IMPACT'
                    and proof.quote==generated.evidence_quote and generated.classification=='DIRECT_IMPACT'):
                raise EvidenceValidationError('deterministic_relation_unverified','Structural relationship proof changed or is incomplete')
        if len(generated.change_quote.strip())<8 or not any(generated.change_quote in t for t in (old,new)):
            raise EvidenceValidationError("change_quote", "Unsupported change quotation")
        if recovered_text is not None and (recovered_text != old or recovered_text not in candidate['text']
                or generated.evidence_quote not in recovered_text or suspicious(recovered_text)):
            raise EvidenceValidationError('recovery_scope_invalid', 'Recovered evidence is outside the verified source span')
        screened_text = recovered_text if recovered_text is not None else candidate['text']
        if suspicious(old+' '+new+' '+screened_text+' '+generated.explanation+' '+generated.recommendation):
            raise EvidenceValidationError("instruction_content", "Instruction-like content requires manual review")
        if historical_quote(candidate['text'],ev.excerpt) and not (generated.classification=='NO_IMPACT' and active_requirement(ev.excerpt,new)):
            raise EvidenceValidationError("historical_applicability", "Quoted requirement is explicitly marked historical; applicability needs manual review")
        available=set(NUMBER.findall(old+' '+new+' '+ev.excerpt))
        if not set(NUMBER.findall(generated.explanation+' '+generated.recommendation)) <= available:
            raise EvidenceValidationError("unsupported_number", "Unsupported numerical claim in model output")
        if generated.classification=='INSUFFICIENT_EVIDENCE':
            return insufficient(change.id,"Model could not establish the relationship",candidate,"model_abstention")
        direct=bool(deterministic_direct or (old and normalize(old) in normalize(ev.excerpt) and
                    (not new or NUMBER.findall(old)!=NUMBER.findall(new) or explicit_polarity_reversal(old,new))))
        classification=generated.classification
        obsolete=bool(active_requirement(candidate['text'],old) and (not new or NUMBER.findall(old)!=NUMBER.findall(new) or explicit_polarity_reversal(old,new)))
        if severity_separation:
            mismatch=(classification in {'DIRECT_IMPACT','POTENTIAL_IMPACT'}) != (generated.severity!='NOT_APPLICABLE')
            if mismatch:
                # A bad severity field cannot create a positive finding. Recover only
                # an independently established active old requirement and a changed
                # counterpart; additions, removals and conflicting current clauses
                # remain uncertain in this narrow experiment.
                supported=bool(classification in {'DIRECT_IMPACT','POTENTIAL_IMPACT'} and old and new and direct
                    and active_requirement(candidate['text'],old) and not active_requirement(candidate['text'],new))
                if not supported:
                    return insufficient(change.id,'Impact relationship not established independently of invalid severity',candidate,
                        'severity_relation_unverified')
        if classification=='NO_IMPACT' and obsolete:
            return insufficient(change.id,"Model no-impact judgment conflicts with an explicit former requirement",candidate,"no_impact_conflict")
        if classification=='NO_IMPACT' and historical_quote(candidate['text'],old) and not active_requirement(ev.excerpt,new):
            raise EvidenceValidationError('current_alignment_unverified','Historical context requires cited evidence of the current requirement')
        strength='SOURCE_VERIFIED'
        if classification=='DIRECT_IMPACT' and not direct:
            classification='POTENTIAL_IMPACT'
        if potential_entailment and classification=='POTENTIAL_IMPACT':
            from app.validation.entailment import potential_support
            supported,reason=potential_support(old,new,candidate['text'],ev.excerpt,direct)
            emit('entailment_review',change_id=change.id,chunk_id=ev.chunk_id,
                 supported=supported,reason=reason)
            if not supported:
                return insufficient(change.id,reason,candidate,'potential_entailment_unverified')
        if classification=='DIRECT_IMPACT':
            strength='RULE_SUPPORTED'
            explanation="The cited passage repeats the former requirement, which the compared version changes or removes."
            action=f'Review the cited requirement "{old}" and reconcile it with '+(f'the updated text "{new}".' if new else 'its removal from the source document.')
        elif classification=='NO_IMPACT':
            explanation="The model identified no impact within this cited passage; this does not establish that the document is unaffected."
            action="No automatic update recommended. Review this scoped model judgment against the cited passage and change."
        else:
            explanation="The model identified a possible relationship between the cited passage and change; semantic support remains unverified."
            action=f'Review the requirement in "{ev.excerpt}" against the updated source '+(f'"{new}".' if new else 'removal.')
        severity,basis,support=assess_severity(generated.severity,classification,ev.excerpt,direct)
        if severity is None:
            raise EvidenceValidationError('severity_high_unsupported',basis)
        # Unverified model prose is never promoted to authoritative report facts.
        return Finding(id=str(uuid4()),change_id=change.id,candidate_document_id=ev.document_id,candidate_version_id=ev.version_id,
            affected_document_id=ev.document_id if classification!='NO_IMPACT' else None,
            affected_version_id=ev.version_id if classification!='NO_IMPACT' else None,
            affected_document_title=ev.document_title if classification!='NO_IMPACT' else None,classification=classification,severity=severity,severity_basis=basis,severity_support=support,
            explanation=explanation,recommended_action=action,evidence=[ev],evidence_strength=strength,citation_verified=True,
            limitations=[basis,"Severity is an advisory model assessment; human approval is required.",
                         "Citation validity establishes source traceability, not semantic entailment or completeness."])
    except ValueError as exc:
        return insufficient(change.id,str(exc),candidate,getattr(exc,"code",None))
