"""Representative real API workflow; isolated corpus per case, sequential models."""
import time
import hashlib
from .common import ROOT,resources

def companion_fixture_text(case, source_texts=None):
    """Add realistic document context when candidate bytes duplicate the changed source."""
    candidate=case['candidate']
    changed=source_texts or ('\n'.join(case['old']), '\n'.join(case['new']))
    if any(hashlib.sha256(candidate.encode()).digest()==hashlib.sha256(text.encode()).digest() for text in changed):
        return f"{case['title']}\nCompanion procedure and reference text.\n\n{candidate}"
    return candidate

def source_fixture_text(case):
    """Represent empty/identical clauses without weakening upload duplicate checks."""
    old='\n'.join(case['old']); new='\n'.join(case['new'])
    if not old or not new:
        return 'Synthetic source record.\n'+old, 'Synthetic source record.\n'+new, 'empty_clause_wrapper'
    if old==new:
        return old, new+'\n', 'unchanged_bytes_variant'
    return old,new,'literal'

def citation_metrics(findings, source_text, gold_spans):
    citations=[ev for finding in findings for ev in finding.get('evidence',[])]
    if not citations:
        return {'citation_count':0,'citation_valid':None,'citation_relevance_proxy':None}
    return {'citation_count':len(citations),
        'citation_valid':all(ev['excerpt'] in source_text for ev in citations),
        'citation_relevance_proxy':all(any(ev['excerpt'] in span or span in ev['excerpt'] for span in gold_spans)
                                       for ev in citations)}

def evaluate(args,data,run,out):
    from check_resources import require_resources
    require_resources()
    from fastapi.testclient import TestClient
    from app.core.config import Settings
    from app.main import create_app
    from .run import checkpoint
    selected=data['cases'] if getattr(args,'full_dev',False) else [c for c in data['cases'] if c['phenomenon'] in {'number','negation','history','injection'}][:6]
    if getattr(args,'full_dev',False) and (len(selected)!=30 or len({c['id'] for c in selected})!=30):
        raise ValueError('Full development selection must contain 30 unique cases')
    if getattr(args,'full_dev',False):
        selected=selected[args.case_start:args.case_stop]
    for rep in range(args.repeats):
        for c in selected:
            tick=time.perf_counter(); row=dict(stage='pipeline',method='real-api',id=c['id'],repeat=rep,gold=c['impact'],predicted='ERROR',timings={})
            settings=Settings(_env_file=None,data_dir=ROOT/'.cache/phase7'/out.name/f"{c['id']}-{rep}",chunk_tokens=args.chunk_tokens,chunk_overlap=args.overlap,
                              ollama_model=args.evaluation_model,architecture=getattr(args,'application_architecture','baseline'))
            app=create_app(settings)
            try:
                with TestClient(app) as client:
                    if getattr(args, "trace", False):
                        from app.core.evaluation_trace import EvaluationTrace
                        app.state.analyses.evaluation_trace = EvaluationTrace(settings.data_dir / "evaluation-traces")
                    if getattr(args, "experimental_injection_recovery", False):
                        app.state.analyses.experimental_injection_recovery = True
                    if getattr(args, 'experimental_span_ids', False):
                        app.state.analyses.experimental_span_ids = True
                    if getattr(args, 'experimental_schema_retry', False):
                        app.state.analyses.experimental_schema_retry = True
                    if getattr(args, 'experimental_severity_separation', False):
                        app.state.analyses.experimental_severity_separation = True
                    if getattr(args, 'experimental_hybrid_classification', False):
                        app.state.analyses.experimental_hybrid_classification = True
                    if getattr(args, 'experimental_staged_impact', False):
                        app.state.analyses.experimental_staged_impact = True
                    if getattr(args, 'experimental_entailment_gate', False):
                        app.state.analyses.experimental_entailment_gate = True
                    if getattr(args, 'experimental_priority4', False):
                        app.state.comparisons.experimental_priority4 = True
                    def req(method,path,**kw):
                        r=client.request(method,path,**kw)
                        if not r.is_success: raise RuntimeError(f'{path}: {r.status_code}: {r.text}')
                        return r.json()
                    def upload(text,title,path='/documents/upload'):
                        return req('POST',path,files={'file':('synthetic.txt',text.encode())},data={'title':title})
                    start=time.perf_counter()
                    old_text,new_text,fixture_variant=source_fixture_text(c)
                    row['source_fixture_variant']=fixture_variant
                    old=upload(old_text,'Changed source')
                    new=upload(new_text,'Changed source',f"/documents/{old['document_id']}/versions")
                    companion_text=companion_fixture_text(c,(old_text,new_text))
                    if companion_text==old_text:
                        raise AssertionError('Pipeline companion fixture duplicates changed source bytes')
                    companion=upload(companion_text,c['title'])
                    row['timings']['upload_extraction_seconds']=time.perf_counter()-start
                    start=time.perf_counter(); index=req('POST',f"/versions/{companion['id']}/index")
                    if index['status']!='ready': raise RuntimeError('Index not ready')
                    row['timings']['indexing_seconds']=time.perf_counter()-start
                    start=time.perf_counter(); comparison=req('POST',f"/documents/{old['document_id']}/compare",json={'old_version_id':old['id'],'new_version_id':new['id']})
                    row['comparison']=comparison
                    row['timings']['comparison_seconds']=time.perf_counter()-start
                    job=req('POST','/analyses',json={'comparison_id':comparison['id']}); deadline=time.monotonic()+300
                    while time.monotonic()<deadline:
                        state=req('GET',f"/analyses/{job['id']}")
                        if state['status'] in {'completed','failed'}: break
                        time.sleep(.2)
                    if state['status']!='completed': raise RuntimeError(str(state))
                    report=req('GET',f"/reports/{job['id']}"); row['report']=report
                    row['timings']['analysis_seconds']=report['processing_seconds']
                    findings=[f for f in report['findings'] if f['candidate_document_id']==companion['document_id']]
                    citation_quality=citation_metrics(findings,companion_text,c['evidence_spans'])
                    row['predicted']=findings[0]['classification'] if findings else 'NO_IMPACT' if comparison['meaningful_changes']==0 else 'INSUFFICIENT_EVIDENCE'
                    row['metrics']={'classification_correct':row['predicted']==c['impact'],'matching_findings':len(findings),
                        **citation_quality,
                        'source_fixture_bytes_unique':companion_text!='\n'.join(c['old'])}
            except Exception as exc: row['error']=f'{type(exc).__name__}: {exc}'
            finally:
                trace=getattr(getattr(app.state, 'analyses', None), 'evaluation_trace', None)
                if trace is not None:
                    row['evaluation_trace']={'path':str(trace.path), 'failed':trace.failed}
                row['seconds']=time.perf_counter()-tick; row['resources']=resources(); run['cases'].append(row); checkpoint(run,out)
            if row.get('error'): raise RuntimeError('Pipeline failed; saved actual failure, stopped to avoid repeated resource failures')
