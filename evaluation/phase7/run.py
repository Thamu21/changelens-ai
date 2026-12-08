"""Run sequential, isolated Phase 7 experiments without modifying runtime defaults.

Usage from project root: .venv/Scripts/python.exe -m evaluation.phase7.run baseline
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys
import time
from uuid import uuid4
from .common import ROOT, digest, load_dataset, metadata, passages, resources, save
from .metrics import compare_events, lexical_rank, retrieval, mean, ratio, latency, classification, IMPACT_CLASSES, reciprocal_rank_fusion

def summaries(rows, cases=None):
    output={}
    groups=defaultdict(list)
    for row in rows: groups[(row['stage'],row.get('method','default'))].append(row)
    for (stage,method),items in groups.items():
        result={'n':len(items),'errors':sum(bool(x.get('error')) for x in items),
                'seconds':latency([x['seconds'] for x in items if 'seconds' in x])}
        if stage=='comparison':
            tp=sum(x['metrics']['tp'] for x in items); fp=sum(x['metrics']['fp'] for x in items); fn=sum(x['metrics']['fn'] for x in items)
            result.update(tp=tp,fp=fp,fn=fn,precision=ratio(tp,tp+fp),recall=ratio(tp,tp+fn),f1=ratio(2*tp,2*tp+fp+fn))
            for k in ('category_correct','meaning_correct','numeric_correct','date_correct','provenance_valid'):
                values=[float(v) for x in items for v in x['metrics'][k]]
                result[k]={'n':len(values),'accuracy':mean(values)}
        elif stage=='retrieval':
            for k in (1,3,5,10):
                result[f'k={k}']={name:{'n':sum(x['metrics'][str(k)][name] is not None for x in items),
                    'mean':mean([x['metrics'][str(k)][name] for x in items])} for name in ('precision','recall','rr','hit_rate','negative_false_hit')}
        elif stage=='impact':
            result['classification']=classification([x['gold'] for x in items],['ERROR' if x.get('error') else x['predicted'] for x in items])
            raw=[x for x in items if x.get('raw')]
            result['raw_classification']=classification([x['gold'] for x in raw],[x['raw']['classification'] for x in raw])
            for name in ('affected_correct','severity_correct','citation_valid','citation_relevance_proxy','abstention_correct','false_abstention','raw_invalid_quote','raw_unsupported_numbers'):
                result[name]={'n':sum(x.get('metrics',{}).get(name) is not None for x in items),
                              'mean':mean([x.get('metrics',{}).get(name) for x in items])}
            attempts=[x for x in items if not x.get('screened')]
            result['structured_output_success']={'n':len(attempts),'rate':ratio(sum(bool(x.get('raw')) for x in attempts),len(attempts))}
            per_case=defaultdict(list)
            for x in items: per_case[x['id']].append(x['predicted'])
            repeated=[v for v in per_case.values() if len(v)>1]
            result['repeat_classification_agreement']={'n_cases':len(repeated),'rate':mean([float(len(set(v))==1) for v in repeated])}
            result['human_faithfulness']=None; result['unsupported_prose_claim_rate']=None; result['human_recommendation_quality']=None
        elif stage=='security': result['expected_control_rate']=mean([float(x['metrics']['control_passed']) for x in items])
        output[f'{stage}/{method}']=result
    semantic=[x for x in rows if x['stage']=='retrieval' and x.get('method')=='semantic']
    lexical=[x for x in rows if x['stage']=='retrieval' and x.get('method')=='lexical-tfidf']
    labels={c['id']:c['relevant'] for c in (cases or [])}
    pairs={(x['id'],x['repeat']):x['ranked'] for x in semantic}
    lex={(x['id'],x['repeat']):x['ranked'] for x in lexical}
    fused=[]
    for key in sorted(set(pairs)&set(lex)):
        ranked,scores=reciprocal_rank_fusion([lex[key],pairs[key]])
        fused.append({'id':key[0],'repeat':key[1],'ranked':ranked,'scores':scores})
    if fused and labels:
        output['retrieval/hybrid-rrf-k60']={'n':len(fused),'fusion':'equal-weight RRF k=60; fixed rank-only rule'}
        for k in (1,3,5,10):
            measures=[retrieval(x['ranked'],labels[x['id']],k) for x in fused]
            output['retrieval/hybrid-rrf-k60'][f'k={k}']={name:{'n':sum(m[name] is not None for m in measures),'mean':mean([m[name] for m in measures])} for name in ('precision','recall','rr','hit_rate','negative_false_hit')}
    return output

def checkpoint(run,out):
    run['summary']=summaries(run['cases'],run.get('dataset_cases')); save(run,out)

def baseline(args,data,run,out,embedder=None):
    from app.intelligence.comparison import compare
    documents={c['id']:c['candidate'] for c in data['cases']}
    for rep in range(args.repeats):
        for c in data['cases']:
            old,new=passages(c['old']),passages(c['new']); start=time.perf_counter()
            predicted=[x.model_dump() for x in compare('old','new',old,new,embedder=embedder)]
            run['cases'].append(dict(stage='comparison',id=c['id'],repeat=rep,method='semantic-assisted' if embedder else 'deterministic',
                seconds=time.perf_counter()-start,metrics=compare_events(c['events'],predicted,old,new),predicted=predicted,phenomenon=c['phenomenon']))
            if embedder is None:
                start=time.perf_counter(); scores=lexical_rank(' '.join(c['old']+c['new']),documents); ranked=[k for k,_ in scores]
                run['cases'].append(dict(stage='retrieval',id=c['id'],repeat=rep,method='lexical-tfidf',seconds=time.perf_counter()-start,
                    metrics={str(k):retrieval(ranked,c['relevant'],k) for k in (1,3,5,10)},ranked=ranked,scores=scores))
        checkpoint(run,out)

def semantic(args,data,run,out):
    from check_resources import require_resources
    require_resources()
    from fastapi.testclient import TestClient
    from app.core.config import Settings
    from app.main import create_app
    settings=Settings(_env_file=None,data_dir=ROOT/'.cache/phase7'/out.name,chunk_tokens=args.chunk_tokens,chunk_overlap=args.overlap)
    app=create_app(settings)
    mapping={}; sources={}
    def req(client,method,path,**kw):
        r=client.request(method,path,**kw)
        if not r.is_success: raise RuntimeError(f'{path}: {r.status_code}: {r.text}')
        return r.json()
    with TestClient(app) as client:
        tick=time.perf_counter(); app.state.retrieval.embedder.load()
        run['embedding_first_load_seconds']=time.perf_counter()-tick
        run['embedding_fingerprint']=app.state.retrieval.embedder.fingerprint
        for c in data['cases']:
            tick=time.perf_counter()
            v=req(client,'POST','/documents/upload',files={'file':('synthetic.txt',c['candidate'].encode())},data={'title':c['title']})
            run['cases'].append(dict(stage='extraction',method='txt',id=c['id'],repeat=0,seconds=time.perf_counter()-tick))
            mapping[v['document_id']]=c['id']; sources[v['id']]=v
            tick=time.perf_counter(); indexed=req(client,'POST',f"/versions/{v['id']}/index")
            run['cases'].append(dict(stage='indexing',method='semantic',id=c['id'],repeat=0,seconds=time.perf_counter()-tick,chunks=indexed['chunk_count']))
            checkpoint(run,out)
        # Actual encode timings, distinct from indexing/chunk/cache/SQLite/Chroma overhead.
        for rep in range(args.repeats):
            tick=time.perf_counter(); app.state.retrieval.embedder.encode([c['candidate'][:1000] for c in data['cases'][:4]])
            run['cases'].append(dict(stage='embedding',method='batch-four',id='fixed-four-passages',repeat=rep,seconds=time.perf_counter()-tick))
        for rep in range(args.repeats):
            for c in data['cases']:
                tick=time.perf_counter(); hits=req(client,'POST','/search',json={'query':' '.join(c['old']+c['new']),'top_k':10})['results']
                seconds=time.perf_counter()-tick
                ranked=list(dict.fromkeys(mapping[h['document_id']] for h in hits))
                valid=[]
                for h in hits:
                    p=next(p for p in sources[h['version_id']]['passages'] if p['identifier']==h['passage_id'])
                    valid.append(p['original_text'][h['start']:h['end']]==h['text'] and p['page_number']==h['page_number'])
                run['cases'].append(dict(stage='retrieval',method='semantic',id=c['id'],repeat=rep,seconds=seconds,
                    metrics={str(k):retrieval(list(dict.fromkeys(mapping[h['document_id']] for h in hits[:k])),c['relevant'],k) for k in (1,3,5,10)},
                    ranked=ranked,hits=hits,source_provenance_valid=valid))
            checkpoint(run,out)
        baseline(args,data,run,out,app.state.retrieval.embedder)
        app.state.retrieval.embedder.unload()

def impact(args,data,run,out):
    from app.core.config import Settings
    from app.intelligence.ollama import OllamaClient, ModelUnavailable, ModelOutputError
    from app.intelligence.comparison import NUMBER
    from app.validation.evidence import validate_finding, suspicious, insufficient
    from .oracle import source_case
    if args.prompt=='concise':
        from .audited_llm import AuditedOllama
        llm=AuditedOllama(Settings(_env_file=None),'concise')
    else: llm=OllamaClient(Settings(_env_file=None))
    run['model']=llm.preflight()
    for rep in range(args.repeats):
        for c in data['cases']:
            tick=time.perf_counter(); row=dict(stage='impact',method='oracle-'+args.context,id=c['id'],repeat=rep,gold=c['impact'],predicted='ERROR')
            with source_case(c,args.context) as (session,change,hit):
                row['context_chars']=len(hit['text'])+sum(len(r.text) for r in (change.old,change.new) if r)
                row['screened']=bool(suspicious(' '.join(c['old']+c['new'])+' '+hit['text']))
                generated=None
                if row['screened']: finding=insufficient(change.id,'Instruction-like candidate passage excluded',hit)
                else:
                    try:
                        model=llm.preflight(); row['model']=model
                        generated=llm.generate(change,hit,model); row['raw']=generated.model_dump()
                        finding=validate_finding(session,change,hit,generated,'source')
                    except ModelOutputError as exc:
                        row['error']=str(exc)
                        if getattr(llm,'last_chat',None):
                            row['raw_envelope']=llm.last_chat.get('message',{}).get('content','')
                            row['prompt_chars']=llm.last_prompt_chars
                            row['ollama_durations']={k:llm.last_chat.get(k) for k in ('total_duration','load_duration','prompt_eval_count','eval_count','eval_duration')}
                        finding=insufficient(change.id,'Invalid model response',hit)
                    except ModelUnavailable as exc:
                        row['error']=str(exc); row['seconds']=time.perf_counter()-tick
                        run['cases'].append(row); checkpoint(run,out)
                        raise  # Resource/availability blocker: do not hammer remaining cases.
                row['predicted']=finding.classification; row['finding']=finding.model_dump()
                if generated and getattr(llm,'last_chat',None):
                    row['prompt_chars']=llm.last_prompt_chars
                    row['ollama_durations']={k:llm.last_chat.get(k) for k in ('total_duration','load_duration','prompt_eval_count','eval_count','eval_duration')}
                affected=finding.classification in {'DIRECT_IMPACT','POTENTIAL_IMPACT'}
                quotes=[e.excerpt for e in finding.evidence]
                row['metrics']={
                    'affected_correct':float(affected==(c['impact'] in {'DIRECT_IMPACT','POTENTIAL_IMPACT'})),
                    'severity_correct':float(finding.severity==c['severity']),
                    'citation_valid':float(all(q in hit['text'] for q in quotes)) if quotes else None,
                    'citation_relevance_proxy':float(all(any(q in s or s in q for s in c['evidence_spans']) for q in quotes)) if quotes else None,
                    'abstention_correct':float(finding.classification=='INSUFFICIENT_EVIDENCE') if c['impact']=='INSUFFICIENT_EVIDENCE' else None,
                    'false_abstention':float(finding.classification=='INSUFFICIENT_EVIDENCE') if c['impact']!='INSUFFICIENT_EVIDENCE' else None,
                    'raw_invalid_quote':float(generated.evidence_quote not in hit['text'] or generated.chunk_id!=hit['chunk_id']) if generated else None,
                    'raw_unsupported_numbers':float(not set(NUMBER.findall(generated.explanation+' '+generated.recommendation))<=set(NUMBER.findall(' '.join(c['old']+c['new'])+' '+hit['text']))) if generated else None}
            row['seconds']=time.perf_counter()-tick; run['cases'].append(row); checkpoint(run,out)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['baseline','semantic','impact','security','pipeline'])
    parser.add_argument('--split',choices=['dev','heldout'],default='dev')
    parser.add_argument('--repeats',type=int,default=3)
    parser.add_argument('--chunk-tokens',type=int,choices=[200,400,500],default=400)
    parser.add_argument('--overlap',type=int,choices=[20,40,50],default=40)
    parser.add_argument('--context',choices=['oracle','full'],default='oracle')
    parser.add_argument('--prompt',choices=['baseline','concise'],default='baseline')
    parser.add_argument('--evaluation-model',choices=['llama3.2:3b','qwen3:4b-instruct-2507-q4_K_M'],default='llama3.2:3b',
                        help='Development pipeline model override only; does not change application defaults')
    parser.add_argument('--application-architecture',choices=['baseline','portfolio_candidate'],default='baseline',
                        help='Development pipeline verification of the application selector; baseline remains the normal default')
    parser.add_argument('--selection',help='Frozen selection JSON required for held-out execution')
    parser.add_argument('--trace', action='store_true', help='Local synthetic pipeline traces under .cache; disabled by default')
    parser.add_argument('--experimental-injection-recovery', action='store_true', help='Development pipeline experiment only; production remains fail-closed')
    parser.add_argument('--experimental-span-ids', action='store_true', help='Development pipeline span-ID experiment only')
    parser.add_argument('--experimental-schema-retry', action='store_true', help='Development pipeline one-retry experiment only')
    parser.add_argument('--experimental-severity-separation', action='store_true', help='Development pipeline Priority 1 experiment only')
    parser.add_argument('--experimental-hybrid-classification', action='store_true', help='Development pipeline Priority 2 experiment only')
    parser.add_argument('--experimental-staged-impact', action='store_true', help='Development pipeline Priority 3 experiment only; may combine with Priority 2')
    parser.add_argument('--experimental-entailment-gate', action='store_true', help='Development-only support gate for the Priority 2 + 3 combination')
    parser.add_argument('--experimental-priority4', action='store_true', help='Development-only guarded paraphrase and movement comparison')
    parser.add_argument('--full-dev', action='store_true', help='Evaluate every authorized development case')
    parser.add_argument('--case-start', type=int, default=0, help='Zero-based first development case for bounded process batch')
    parser.add_argument('--case-stop', type=int, default=30, help='Exclusive last development case for bounded process batch')
    args=parser.parse_args()
    if args.evaluation_model!='llama3.2:3b' and (args.stage!='pipeline' or args.split!='dev' or not args.full_dev or not args.trace):
        parser.error('Qwen model comparison requires a full traced development pipeline run')
    if args.application_architecture!='baseline' and (args.stage!='pipeline' or args.split!='dev' or not args.full_dev or not args.trace):
        parser.error('Portfolio selector verification requires a full traced development pipeline run')
    if args.application_architecture!='baseline' and any((args.experimental_injection_recovery,args.experimental_span_ids,
            args.experimental_schema_retry,args.experimental_severity_separation,args.experimental_hybrid_classification,
            args.experimental_staged_impact,args.experimental_entailment_gate,args.experimental_priority4)):
        parser.error('Do not combine the application selector with evaluator-only feature flags')
    if args.trace and (args.stage!='pipeline' or args.split!='dev'):
        parser.error('--trace is supported only for development pipeline evaluation')
    if args.experimental_injection_recovery and (args.stage!='pipeline' or args.split!='dev' or not args.trace):
        parser.error('Experimental injection recovery requires --trace and a development pipeline run')
    if any((args.experimental_span_ids,args.experimental_schema_retry,args.experimental_severity_separation,args.experimental_hybrid_classification,args.experimental_staged_impact,args.experimental_entailment_gate,args.experimental_priority4,args.full_dev)) and (args.stage!='pipeline' or args.split!='dev' or not args.trace):
        parser.error('Stage 4 options require a traced development pipeline run')
    if sum((args.experimental_span_ids,args.experimental_schema_retry,args.experimental_injection_recovery,args.experimental_severity_separation))>1 or (args.experimental_staged_impact or args.experimental_hybrid_classification) and any((args.experimental_span_ids,args.experimental_schema_retry,args.experimental_injection_recovery,args.experimental_severity_separation)):
        parser.error('Run experimental options independently')
    if args.experimental_entailment_gate and not (args.experimental_hybrid_classification and args.experimental_staged_impact):
        parser.error('Entailment gate requires the combined Priority 2 and Priority 3 development configuration')
    if (args.case_start!=0 or args.case_stop!=30) and (not args.full_dev or not 0<=args.case_start<args.case_stop<=30):
        parser.error('Case bounds require --full-dev and a valid range within 0..30')
    if not 1<=args.repeats<=10: parser.error('Repetitions must be 1..10')
    if args.split=='heldout':
        if not args.selection: parser.error('Freeze a development selection before held-out execution')
        selected=json.loads(Path(args.selection).read_text(encoding='utf-8'))
        if selected['heldout_sha256']!=digest(ROOT/'evaluation/datasets/phase7_heldout.json'): parser.error('Held-out dataset changed')
        if any(getattr(args,k)!=selected[k] for k in ('chunk_tokens','overlap','context','prompt')): parser.error('Configuration differs from frozen selection')
    data=load_dataset(args.split)
    out=ROOT/'evaluation/results'/('phase7-'+args.split+'-'+args.stage+'-'+uuid4().hex)
    run={'metadata':metadata(args),'status':'running','cases':[],'dataset_cases':data['cases'],'limitations':[
        'Small synthetic agent-authored labels; human adjudication pending.',
        'No calibrated confidence or production accuracy claim.',
        'Snapshots are not continuous system/GPU peaks; process lifetime RSS peak includes initialization.',
        'Repeated cases are correlated; repeats do not increase independent dataset size.']}
    checkpoint(run,out)
    try:
        if args.stage=='baseline': baseline(args,data,run,out)
        elif args.stage=='semantic': semantic(args,data,run,out)
        elif args.stage=='impact': impact(args,data,run,out)
        elif args.stage=='security':
            from .security import evaluate
            evaluate(args,data,run,out)
        elif args.stage=='pipeline':
            from .pipeline import evaluate
            evaluate(args,data,run,out)
        run['status']='completed'
    except (Exception,SystemExit) as exc:
        run['status']='blocked_or_failed'; run['error']=f'{type(exc).__name__}: {exc}'
    finally:
        run['metadata']['resource_end']=resources(); checkpoint(run,out)
        from .report import write_report
        write_report(run,out)
        print(out,flush=True); print('Status:',run['status'],flush=True)
    if run['status']!='completed': raise SystemExit(1)

if __name__=='__main__': main()
