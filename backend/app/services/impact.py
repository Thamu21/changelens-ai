from app.core.evaluation_trace import emit, traced_analysis
from app.validation.injection_recovery import recover
from concurrent.futures import ThreadPoolExecutor
import threading
import time
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import delete, select

from app.intelligence.ollama import ModelOutputError, ModelUnavailable
from app.intelligence.relationship import classify as classify_relationship
from app.models.documents import Document
from app.models.impact import Analysis, AnalysisSource, ImpactFinding, EvidenceReference, Report
from app.models.retrieval import DocumentChunk
from app.schemas.impact import AnalysisStatus, ImpactReport, ModelFinding
from app.validation.evidence import insufficient, suspicious, validate_finding, verify_candidate
from app.intelligence.staged_impact import select_evidence, distinct_entity_scope

LIMITATIONS=[
    "Search covers indexed active local versions only; absent results do not prove absence of impact.",
    "Top-K and candidate budgets may omit affected sources; no complete-discovery claim is made.",
    "Severity and non-mechanical semantic judgments require human review; no calibrated confidence.",
    "Exact citations establish traceability, not truth or semantic entailment. Unverified generated prose is withheld.",
    "Prompt isolation and instruction-pattern screening are mitigations, not a complete injection defense.",
    "Historical report snapshot: sources were active when analyzed; subsequent edits require a new analysis.",
]


class ImpactService:
    def __init__(self, settings, documents, comparisons, retrieval, llm):
        self.settings,self.documents,self.comparisons,self.retrieval,self.llm=settings,documents,comparisons,retrieval,llm
        self.sessions=documents.sessions; self.lock=documents.lock
        self.executor=ThreadPoolExecutor(max_workers=1,thread_name_prefix='changelens-impact')
        self.reservation=threading.Lock(); self.stopping=threading.Event()

    def recover(self):
        with self.lock,self.sessions.begin() as s:
            for row in s.scalars(select(Analysis).where(Analysis.status.in_(['queued','retrieving','analyzing']))):
                row.status='failed'; row.error='Interrupted by application restart; submit a new analysis'

    def close(self):
        self.stopping.set()
        self.executor.shutdown(wait=True,cancel_futures=False)

    def submit(self, comparison_id):
        if self.stopping.is_set() or not self.reservation.acquire(blocking=False):
            raise HTTPException(409,'One analysis is already running or the application is stopping')
        try:
            comparison=self.comparisons.get(comparison_id)
            if comparison.meaningful_changes>self.settings.impact_max_changes:
                raise HTTPException(413,'Too many meaningful changes for one bounded analysis')
            identifier=str(uuid4())
            with self.lock,self.sessions.begin() as s:
                row=Analysis(id=identifier,comparison_id=comparison_id,status='queued',progress=0,error=None)
                s.add(row); s.flush(); response=AnalysisStatus.model_validate(row)
            self.executor.submit(self.run,identifier,comparison)
            return response
        except Exception:
            self.reservation.release()
            raise

    def update(self,identifier,**values):
        with self.lock,self.sessions.begin() as s:
            row=s.get(Analysis,identifier)
            if not row:
                raise ModelUnavailable('Analysis source was deleted')
            for k,v in values.items(): setattr(row,k,v)

    @traced_analysis
    def run(self,identifier,comparison):
        started=time.perf_counter()
        try:
            self.update(identifier,status='retrieving',progress=5)
            changes=[c for c in comparison.changes if c.meaningful]
            work=[]; findings=[]; deterministic_sources={}; budget=self.settings.impact_max_candidates
            model={'name':self.settings.ollama_model,'used':False}
            if changes:
                # Search/indexing may already have loaded embeddings in this process.
                # Release those weights before assessing room for the LLM.
                with self.lock:
                    unload=getattr(self.retrieval.embedder,'unload',None)
                    if unload: unload()
                    self.llm.preflight()
            for change in changes:
                if self.stopping.is_set(): raise ModelUnavailable('Application shutdown interrupted analysis')
                text=' '.join(ref.text for ref in (change.old,change.new) if ref)
                if suspicious(text):
                    findings.append(insufficient(change.id,'Instruction-like source change requires manual review')); continue
                if len(text)>2000:
                    findings.append(insufficient(change.id,'Change exceeds retrieval query budget')); continue
                hits=self.retrieval.search(text,self.settings.impact_top_k,exclude_document_id=comparison.document_id)
                emit("retrieval", change_id=change.id, query=text, hits=hits)
                if not hits:
                    findings.append(insufficient(change.id,'No related indexed passages retrieved; coverage is incomplete'))
                for hit in hits:
                    if budget<=0:
                        findings.append(insufficient(change.id,'Candidate budget exhausted; remaining evidence not analyzed')); break
                    budget-=1
                    with self.lock,self.sessions.begin() as s:
                        if not s.get(Analysis,identifier): raise ModelUnavailable('Analysis deleted')
                        if not s.get(Document,hit['document_id']): continue
                        s.merge(AnalysisSource(analysis_id=identifier,document_id=hit['document_id']))
                    if suspicious(hit['text']):
                        recovered = recover(hit['text'],change.old.text if change.old else '',change.new.text if change.new else '') if getattr(self,'experimental_injection_recovery',False) else None
                        if recovered is None:
                            findings.append(insufficient(change.id,'Instruction-like candidate passage excluded',hit)); continue
                        emit('injection_recovery',chunk_id=hit['chunk_id'],start=recovered.start,end=recovered.end,text=recovered.text)
                        work.append((change,hit,recovered))
                        continue
                    if getattr(self,'experimental_hybrid_classification',False):
                        decision=classify_relationship(change.old.text if change.old else '',change.new.text if change.new else '',hit['text'])
                        emit('hybrid_route',change_id=change.id,chunk_id=hit['chunk_id'],route=decision.route,
                             classification=decision.classification,reason=decision.reason,
                             parsed_old=decision.old.__dict__ if decision.old else None,
                             parsed_new=decision.new.__dict__ if decision.new else None)
                        if decision.route=='insufficient':
                            findings.append(insufficient(change.id,decision.reason,hit,'hybrid_applicability_unverified'))
                            continue
                        if decision.route=='deterministic':
                            generated=ModelFinding(classification=decision.classification,
                                severity='MEDIUM' if decision.classification=='DIRECT_IMPACT' else 'NOT_APPLICABLE',
                                chunk_id=hit['chunk_id'],evidence_quote=decision.quote,
                                change_quote=change.new.text if change.new else change.old.text,
                                explanation='Exact active source relationship requires review.',
                                recommendation='Review the cited requirement against the updated source.')
                            with self.lock,self.sessions() as s:
                                finding=validate_finding(s,change,hit,generated,comparison.document_id,
                                    deterministic_direct=decision.classification=='DIRECT_IMPACT')
                            deterministic_sources[hit['chunk_id']]=hit
                            findings.append(finding)
                            continue
                    if getattr(self,'experimental_staged_impact',False):
                        quote,reason=select_evidence(change.old.text if change.old else '',
                                                     change.new.text if change.new else '',hit['text'])
                        emit('staged_evidence_selection',change_id=change.id,chunk_id=hit['chunk_id'],
                             quote=quote,reason=reason)
                        if quote is None:
                            findings.append(insufficient(change.id,reason,hit,'staged_evidence_unverified'))
                            continue
                        with self.lock,self.sessions() as s:
                            try: verify_candidate(s,hit,quote,comparison.document_id)
                            except ValueError as exc:
                                findings.append(insufficient(change.id,str(exc),hit,getattr(exc,'code',None)))
                                continue
                        work.append((change,hit,quote))
                    else:
                        work.append((change,hit,None))
            with self.lock:
                unload=getattr(self.retrieval.embedder,'unload',None)
                if unload: unload()
                self.retrieval.embedder.suspended=True
            if work:
                model=self.llm.preflight(); model['used']=True
            for i,(change,hit,recovered) in enumerate(work):
                if self.stopping.is_set(): raise ModelUnavailable('Application shutdown interrupted analysis')
                self.update(identifier,status='analyzing',progress=20+int(70*i/max(1,len(work))))
                try:
                    emit("candidate", change_id=change.id, chunk_id=hit['chunk_id'])
                    if getattr(self,'experimental_staged_impact',False):
                        decision=self.llm.classify_selected(change,hit,recovered,model)
                        emit('staged_relationship',change_id=change.id,chunk_id=hit['chunk_id'],
                             classification=decision.classification)
                        if decision.classification in {'DIRECT_IMPACT','POTENTIAL_IMPACT'} and distinct_entity_scope(
                                change.old.text if change.old else '', change.new.text if change.new else '', recovered):
                            findings.append(insufficient(change.id,'Cited clause applies to a different actor',hit,
                                                          'staged_entity_scope_mismatch'))
                            continue
                        generated=ModelFinding(classification=decision.classification,
                            severity='MEDIUM' if decision.classification in {'DIRECT_IMPACT','POTENTIAL_IMPACT'} else 'NOT_APPLICABLE',
                            chunk_id=hit['chunk_id'],evidence_quote=recovered,
                            change_quote=change.new.text if change.new else change.old.text,
                            explanation='Review the relationship supported by the selected source clause.',
                            recommendation='Review the cited source clause against the changed requirement.')
                    else:
                        inference_hit={**hit,'text':recovered.text} if recovered else hit
                        generator=self.llm.generate_span if getattr(self,'experimental_span_ids',False) else self.llm.generate
                        if not getattr(self,'experimental_span_ids',False):
                            self.llm.experimental_schema_retry=bool(getattr(self,'experimental_schema_retry',False))
                            self.llm.experimental_severity_separation=bool(getattr(self,'experimental_severity_separation',False))
                        generated=generator(change,inference_hit,model)
                    emit("citation_selection", change_id=change.id, generated=generated.model_dump())
                    with self.lock,self.sessions() as s:
                        finding=validate_finding(s,change,hit,generated,comparison.document_id,
                            recovered.text if recovered and not getattr(self,'experimental_staged_impact',False) else None,
                            severity_separation=bool(getattr(self,'experimental_severity_separation',False)),
                            potential_entailment=bool(getattr(self,'experimental_entailment_gate',False)))
                except ModelOutputError:
                    finding=insufficient(change.id,'Malformed, incomplete or over-budget model response',hit)
                findings.append(finding)
            with self.lock,self.sessions.begin() as s:
                row=s.get(Analysis,identifier)
                if not row: return
                # Recheck after inference: uploads/deletion/reindexing may have changed sources.
                lookup={**deterministic_sources,**{hit['chunk_id']:hit for _,hit,_ in work}}
                for i,finding in enumerate(findings):
                    try:
                        for ev in finding.evidence: verify_candidate(s,lookup[ev.chunk_id],ev.excerpt,comparison.document_id)
                    except ValueError:
                        findings[i]=insufficient(finding.change_id,'Source changed during analysis; rerun',lookup[finding.evidence[0].chunk_id])
                affected=sorted({f.affected_document_id for f in findings if f.classification in {'DIRECT_IMPACT','POTENTIAL_IMPACT'} and f.affected_document_id})
                distribution={v:sum(f.severity==v for f in findings) for v in ('HIGH','MEDIUM','LOW','NOT_APPLICABLE')}
                model['architecture']=self.settings.architecture
                report=ImpactReport(analysis_id=identifier,comparison_id=comparison.id,
                    executive_summary=f'{len(changes)} meaningful changes reviewed; {len(affected)} candidate affected documents; {sum(f.classification=="INSUFFICIENT_EVIDENCE" for f in findings)} insufficient-evidence findings.',
                    old_version_id=comparison.old_version_id,new_version_id=comparison.new_version_id,total_changes=comparison.total_changes,
                    meaningful_changes=comparison.meaningful_changes,cosmetic_changes=comparison.cosmetic_changes,affected_documents=affected,
                    severity_distribution=distribution,findings=findings,limitations=LIMITATIONS,model_information=model,processing_seconds=time.perf_counter()-started)
                for finding in findings:
                    s.add(ImpactFinding(id=finding.id,analysis_id=identifier,change_id=finding.change_id,record=finding.model_dump())); s.flush()
                    for ev in finding.evidence:
                        s.add(EvidenceReference(finding_id=finding.id,chunk_id=ev.chunk_id,record=ev.model_dump()))
                emit("application_report", report=report.model_dump())
                s.add(Report(analysis_id=identifier,record=report.model_dump()))
                row.status='completed'; row.progress=100; row.error=None
        except Exception as exc:
            message=str(exc) if isinstance(exc,ModelUnavailable) else 'Analysis failed; verify local model/index and retry'
            try: self.update(identifier,status='failed',error=message)
            except ModelUnavailable: pass
        finally:
            with self.lock:
                self.retrieval.embedder.suspended=False
            self.reservation.release()

    def get(self,identifier):
        with self.lock,self.sessions() as s:
            row=s.get(Analysis,identifier)
            if not row: raise HTTPException(404,'Analysis not found')
            return AnalysisStatus.model_validate(row)

    def list(self,offset=0,limit=50):
        with self.lock,self.sessions() as s:
            return [AnalysisStatus.model_validate(r) for r in s.scalars(select(Analysis).order_by(Analysis.created_at.desc(),Analysis.id).offset(offset).limit(limit))]

    def report(self,identifier):
        with self.lock,self.sessions() as s:
            row=s.get(Analysis,identifier)
            if not row: raise HTTPException(404,'Analysis not found')
            report=s.get(Report,identifier)
            if not report: raise HTTPException(409,'Report is not complete')
            parsed=ImpactReport.model_validate(report.record)
            for finding in parsed.findings:
                for ev in finding.evidence:
                    chunk=s.get(DocumentChunk,ev.chunk_id)
                    if not chunk: raise HTTPException(409,'Report source index changed; rerun analysis')
                    candidate={'chunk_id':ev.chunk_id,'document_id':ev.document_id,'version_id':ev.version_id,'document_title':ev.document_title,
                        'passage_id':ev.passage_id,'page_number':ev.page_number,'section_heading':ev.section_heading,'start':chunk.start,'end':chunk.end,'text':chunk.original_text}
                    try: verified=verify_candidate(s,candidate,ev.excerpt,active=False)
                    except ValueError as exc: raise HTTPException(409,'Report source changed; rerun analysis') from exc
                    if verified!=ev: raise HTTPException(409,'Report provenance changed; rerun analysis')
            return parsed

    def invalidate_document(self,document_id):
        # Called under DocumentService.lock before files/chunks are removed.
        with self.sessions.begin() as s:
            ids=select(AnalysisSource.analysis_id).where(AnalysisSource.document_id==document_id)
            s.execute(delete(Analysis).where(Analysis.id.in_(ids)))
