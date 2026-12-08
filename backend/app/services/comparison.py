import time
from uuid import NAMESPACE_URL, uuid5

from fastapi import HTTPException
from sqlalchemy import select

from app.intelligence.comparison import ALGORITHM, PRIORITY4_ALGORITHM, ComparisonLimitError, compare
from app.models.comparison import Comparison, DetectedChange
from app.schemas.comparison import ComparisonResponse

LIMITATIONS = [
    "Rule-based English classification is advisory; no LLM impact analysis is performed.",
    "Similarity is relatedness, not entailment, confidence or proof of unchanged meaning.",
    "Greedy one-to-one alignment may represent split/merged or heavily rewritten passages as additions/removals.",
    "Sentence boundaries, repeated passages and section moves can be ambiguous; review exact sources.",
    "Numbers are extracted as written, not converted between units; written-out values are not numerically parsed.",
    "Only whitespace/Unicode-equivalent edits are automatically cosmetic; uncertain changes remain meaningful for review.",
]


class ComparisonService:
    def __init__(self, documents, embedder, settings):
        self.documents, self.embedder, self.settings = documents, embedder, settings

    def get(self, comparison_id: str):
        with self.documents.lock, self.documents.sessions() as session:
            row = session.get(Comparison,comparison_id)
            if row is None:
                raise HTTPException(404,"Comparison not found")
            document = self.documents.document(row.document_id)
            if document.workspace_id != "local":
                raise HTTPException(404,"Comparison not found")
            changes = list(session.scalars(select(DetectedChange).where(
                DetectedChange.comparison_id==row.id).order_by(DetectedChange.ordinal)))
            return ComparisonResponse(**row.summary,changes=[c.record for c in changes])

    def run(self, document_id: str, old_id: str, new_id: str, semantic: bool = False):
        with self.documents.lock:
            priority4=bool(getattr(self,'experimental_priority4',False))
            semantic_mode=semantic or priority4
            algorithm=PRIORITY4_ALGORITHM if priority4 else ALGORITHM
            if semantic_mode and getattr(self.embedder,"suspended",False):
                raise HTTPException(409,"Semantic comparison is paused during impact generation")
            started = time.perf_counter()
            document = self.documents.document(document_id)
            old,new = self.documents.version(old_id),self.documents.version(new_id)
            if document.workspace_id != "local" or any(v.document_id != document_id or v.workspace_id != "local" for v in (old,new)):
                raise HTTPException(404,"Versions must belong to the requested local document")
            if old.number >= new.number:
                raise HTTPException(422,"Select two versions in increasing version order")
            if any(v.status != "extracted" for v in (old,new)):
                raise HTTPException(409,"Both versions must be successfully extracted")
            fingerprint = None
            try:
                if semantic_mode:
                    fingerprint = self.embedder.fingerprint
                records = compare(old_id,new_id,old.passages,new.passages,
                    self.embedder if semantic_mode else None,self.settings.max_comparison_units,
                    experimental_priority4=priority4)
            except ComparisonLimitError as exc:
                raise HTTPException(413,str(exc)) from exc
            except Exception as exc:
                raise HTTPException(503,"Comparison unavailable; verify local embedding dependencies/model or use semantic=false") from exc
            comparison_id = str(uuid5(NAMESPACE_URL,repr((algorithm,document_id,old_id,new_id,semantic_mode,fingerprint))))
            result = ComparisonResponse(id=comparison_id,document_id=document_id,old_version_id=old_id,new_version_id=new_id,
                algorithm=algorithm,semantic=semantic_mode,model_fingerprint=fingerprint,
                total_changes=len(records),meaningful_changes=sum(c.meaningful for c in records),
                cosmetic_changes=sum(not c.meaningful for c in records),processing_seconds=time.perf_counter()-started,
                limitations=LIMITATIONS+old.limitations+new.limitations,changes=records)
            with self.documents.sessions.begin() as session:
                # Immutable versions + algorithm/model fingerprint make a repeat idempotent.
                existing = session.get(Comparison,comparison_id)
                if existing is None:
                    session.add(Comparison(id=comparison_id,document_id=document_id,old_version_id=old_id,new_version_id=new_id,
                        summary=result.model_dump(exclude={"changes"})))
                    session.flush()
                    for ordinal,record in enumerate(records):
                        session.add(DetectedChange(comparison_id=comparison_id,id=record.id,ordinal=ordinal,record=record.model_dump()))
                else:
                    saved = list(session.scalars(select(DetectedChange).where(DetectedChange.comparison_id==comparison_id).order_by(DetectedChange.ordinal)))
                    result = ComparisonResponse(**existing.summary,changes=[c.record for c in saved])
            return result
