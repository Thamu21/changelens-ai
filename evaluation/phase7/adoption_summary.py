"""Audit fresh baseline/portfolio-selector development runs. Never opens held-out data.

Usage: python -m evaluation.phase7.adoption_summary --baseline ID ID ID --selected ID ID ID
Each set must cover development ranges 0:10, 10:20, 20:30 in that order.
"""
import argparse
import csv
import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path

from .common import ROOT, load_dataset
from .metrics import classification, latency


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit(name, identifiers, expected, dataset_hash, source_reference):
    cases=[]; sources=[]; routes=Counter(); rejections=Counter(); citations=valid_citations=0
    min_ram=[]; peak_rss=[]; gpu_snapshots=[]; model_calls=0
    for start,identifier in zip((0,10,20),identifiers):
        path=ROOT/f'evaluation/results/phase7-dev-pipeline-{identifier}/results.json'
        run=json.loads(path.read_text(encoding='utf-8'))
        cfg=run['metadata']['arguments']
        expected_cfg={'split':'dev','stage':'pipeline','repeats':1,'trace':True,'full_dev':True,
            'chunk_tokens':400,'overlap':40,'context':'oracle','prompt':'baseline','evaluation_model':'llama3.2:3b',
            'case_start':start,'case_stop':start+10,'application_architecture':name}
        if run['status']!='completed' or len(run['cases'])!=10 or any(cfg.get(k)!=v for k,v in expected_cfg.items()):
            raise ValueError(f'Incomplete or mismatched batch: {path}')
        if any(cfg.get(flag) for flag in ('experimental_injection_recovery','experimental_span_ids','experimental_schema_retry',
                'experimental_severity_separation','experimental_hybrid_classification','experimental_staged_impact',
                'experimental_entailment_gate','experimental_priority4')):
            raise ValueError(f'Evaluator-only feature flag set: {path}')
        hashes=run['metadata']['sha256']
        if hashes['evaluation/datasets/phase7_dev.json']!=dataset_hash:
            raise ValueError(f'Development dataset mismatch: {path}')
        code={k:v for k,v in hashes.items() if k.startswith(('backend/app/','evaluation/phase7/'))}
        if source_reference is None: source_reference=code
        elif code!=source_reference: raise ValueError(f'Evaluated code hashes differ: {path}')
        rows=run['cases']
        if [c['id'] for c in rows]!=expected[start:start+10]:
            raise ValueError(f'Case coverage mismatch: {path}')
        sources.append({'path':str(path.relative_to(ROOT)).replace('\\','/'),'sha256':sha(path),
            'start_ram_gib':run['metadata']['resource_start'].get('available_ram_gib')})
        for case in rows:
            if case.get('error') or case.get('evaluation_trace',{}).get('failed'):
                raise ValueError(f'Failed case: {name}/{case["id"]}')
            if case['report']['model_information'].get('architecture')!=name:
                raise ValueError(f'Report lacks architecture provenance: {name}/{case["id"]}')
            trace_path=Path(case['evaluation_trace']['path'])
            events=[json.loads(line) for line in trace_path.read_text(encoding='utf-8').splitlines()]
            if not events or events[0]['event']!='analysis_start' or events[-1]['event']!='analysis_end' or [e['sequence'] for e in events]!=list(range(1,len(events)+1)):
                raise ValueError(f'Incomplete trace: {name}/{case["id"]}')
            prompts=sum(e['event']=='prompt_payload' for e in events)
            raw=sum(e['event']=='raw_llm_response' for e in events)
            if prompts!=raw: raise ValueError(f'Prompt/response mismatch: {name}/{case["id"]}')
            model_calls+=raw
            for event in events:
                if event['event']=='hybrid_route': routes[event.get('route','unknown')]+=1
                if event['event']=='staged_relationship': routes['staged_llm']+=1
                if event['event']=='validator_rejection': rejections[event.get('code','unknown')]+=1
            findings=[f for f in case['report']['findings'] if f['candidate_document_id']]
            with sqlite3.connect((trace_path.parents[1]/'changelens.sqlite3').resolve().as_uri()+'?mode=ro',uri=True) as db:
                for finding in findings:
                    for ev in finding['evidence']:
                        citations+=1
                        chunk=db.execute('SELECT original_text,start,version_id,document_id,passage_id FROM document_chunks WHERE id=?',(ev['chunk_id'],)).fetchone()
                        version=db.execute('SELECT passages FROM document_versions WHERE id=?',(ev['version_id'],)).fetchone()
                        passage=next((p for p in json.loads(version[0]) if p['identifier']==ev['passage_id']),None) if version else None
                        valid=bool(chunk and chunk[0][ev['start']-chunk[1]:ev['end']-chunk[1]]==ev['excerpt']
                            and chunk[2:]==(ev['version_id'],ev['document_id'],ev['passage_id'])
                            and passage and passage['original_text'][ev['start']:ev['end']]==ev['excerpt'])
                        valid_citations+=int(valid)
                        if not valid: raise ValueError(f'Citation provenance failure: {name}/{case["id"]}')
            min_ram.append(case['resources'].get('available_ram_gib'))
            peak_rss.append(case['resources'].get('process_lifetime_peak_rss_mib'))
            gpu_snapshots.append(case['resources'].get('gpu_snapshot'))
        cases.extend(rows)
    return cases,source_reference,{'sources':sources,'routes':dict(routes),'validator_rejections':dict(rejections),
        'citations_valid':valid_citations,'citations_total':citations,'raw_model_responses':model_calls,
        'workflow_seconds':latency([c['seconds'] for c in cases]),
        'analysis_seconds':latency([c['timings']['analysis_seconds'] for c in cases]),
        'minimum_sampled_available_ram_gib':min(v for v in min_ram if v is not None),
        'maximum_evaluator_peak_rss_mib':max(v for v in peak_rss if v is not None),
        'gpu_end_snapshots':sorted(set(v for v in gpu_snapshots if v))}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline',nargs=3,required=True,metavar='ID')
    parser.add_argument('--selected',nargs=3,required=True,metavar='ID')
    args=parser.parse_args()
    dataset=load_dataset('dev')['cases']
    expected=[c['id'] for c in dataset]
    if len(expected)!=30 or len(set(expected))!=30: raise ValueError('Expected 30 distinct development cases')
    gold={c['id']:c for c in dataset}
    r1_path=ROOT/'evaluation/review/phase7_dev_blind_review_R1_progress.csv'
    with r1_path.open(encoding='utf-8-sig',newline='') as stream:
        r1={row['case_id']:row for row in csv.DictReader(stream)}
    if set(r1)!=set(expected): raise ValueError('AI-assisted R1 coverage mismatch')
    dataset_hash=sha(ROOT/'evaluation/datasets/phase7_dev.json')
    summary={'status':'completed_development_comparison','case_count':30,'dataset_sha256':dataset_hash,
        'r1_sha256':sha(r1_path),'r1_provenance':'AI-assisted, not independent human',
        'original_impact_macro_f1_target':0.75,'configurations':{},'case_changes':[],
        'limitations':['One 30-case synthetic development run per configuration; no independent held-out score.',
                       'Citation validity checks source identity, offsets and quote text, not semantic support.',
                       'RAM/GPU readings are snapshots; evaluator RSS excludes Ollama and GPU readings are not inference peaks.']}
    runs={}; hashes=None
    for name,ids in (('baseline',args.baseline),('portfolio_candidate',args.selected)):
        cases,hashes,stats=audit(name,ids,expected,dataset_hash,hashes)
        runs[name]={c['id']:c for c in cases}
        predictions=[runs[name][cid]['predicted'] for cid in expected]
        severities=[next((f['severity'] for f in runs[name][cid]['report']['findings'] if f['candidate_document_id']),'NOT_APPLICABLE') for cid in expected]
        stats['agent_authored']=classification([gold[cid]['impact'] for cid in expected],predictions)
        stats['ai_assisted_r1']=classification([r1[cid]['reviewed_impact'] for cid in expected],predictions)
        for label,reference in (('agent_authored',{cid:gold[cid] for cid in expected}),('ai_assisted_r1',r1)):
            impact_key='impact' if label=='agent_authored' else 'reviewed_impact'
            severity_key='severity' if label=='agent_authored' else 'reviewed_severity'
            stats[f'{label}_false_abstentions']=sum(runs[name][cid]['predicted']=='INSUFFICIENT_EVIDENCE' and reference[cid][impact_key]!='INSUFFICIENT_EVIDENCE' for cid in expected)
            stats[f'{label}_unsupported_positives']=sum(runs[name][cid]['predicted'] in ('DIRECT_IMPACT','POTENTIAL_IMPACT') and reference[cid][impact_key] in ('NO_IMPACT','INSUFFICIENT_EVIDENCE') for cid in expected)
            stats[f'{label}_severity_agreement']=sum(severities[i]==reference[cid][severity_key] for i,cid in enumerate(expected))/30
        summary['configurations'][name]=stats
    summary['evaluated_source_sha256']=hashes
    for cid in expected:
        baseline=runs['baseline'][cid]['predicted']; selected=runs['portfolio_candidate'][cid]['predicted']
        row={'case_id':cid,'baseline':baseline,'selected':selected,'agent_gold':gold[cid]['impact'],'ai_assisted_r1':r1[cid]['reviewed_impact'],
             'agent_change':'improved' if selected==gold[cid]['impact'] and baseline!=selected else 'regressed' if baseline==gold[cid]['impact'] and baseline!=selected else 'unchanged_or_both_wrong',
             'r1_change':'improved' if selected==r1[cid]['reviewed_impact'] and baseline!=selected else 'regressed' if baseline==r1[cid]['reviewed_impact'] and baseline!=selected else 'unchanged_or_both_wrong'}
        summary['case_changes'].append(row)
    out=ROOT/'evaluation/results/phase7-portfolio-adoption-verification'
    if out.exists(): raise FileExistsError(f'Refusing to overwrite: {out}')
    out.mkdir(parents=True)
    (out/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    with (out/'case_changes.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(summary['case_changes'][0])); writer.writeheader(); writer.writerows(summary['case_changes'])
    print(out)

if __name__=='__main__': main()
