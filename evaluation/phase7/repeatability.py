"""Audit three complete sequential dev repetitions of the selected candidate.

Usage: python -m evaluation.phase7.repeatability --runs ID1 ... ID9
IDs are three consecutive 0:10, 10:20, 20:30 batches per repetition.
The script only opens the development dataset and existing local run artifacts.
"""
import argparse
import csv
import hashlib
import json
import math
import sqlite3
from collections import Counter
from pathlib import Path

from .common import ROOT, load_dataset
from .metrics import classification, latency


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def distribution(values):
    mean=sum(values)/len(values)
    return {'n':len(values),'mean':mean,'min':min(values),'max':max(values),
            'population_stddev':math.sqrt(sum((value-mean)**2 for value in values)/len(values))}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs',nargs=9,required=True,metavar='RUN_ID')
    args=parser.parse_args()
    dataset=load_dataset('dev')['cases']
    if len(dataset)!=30 or len({case['id'] for case in dataset})!=30:
        raise ValueError('Expected 30 unique development scenarios')
    expected=[case['id'] for case in dataset]
    gold={case['id']:case for case in dataset}
    r1_path=ROOT/'evaluation/review/phase7_dev_blind_review_R1_progress.csv'
    r1={row['case_id']:row for row in csv.DictReader(r1_path.open(encoding='utf-8-sig',newline=''))}
    if set(r1)!=set(expected):
        raise ValueError('AI-assisted R1 coverage mismatch')
    dataset_hash=digest(ROOT/'evaluation/datasets/phase7_dev.json')
    result={'status':'development_repeatability_only','repetitions':[],
            'dataset_sha256':dataset_hash,'r1_sha256':digest(r1_path),
            'r1_reviewer':'AI-assisted, not independent human',
            'limitations':['Three repeats of one synthetic dataset are correlated, not 90 independent scenarios.',
                           'GPU snapshots after each case are not peak inference VRAM.',
                           'Exact citations do not prove semantic support or complete discovery.']}
    reference_hashes=None
    all_predictions={case_id:[] for case_id in expected}
    for repetition in range(3):
        cases=[]; sources=[]
        for batch,start in enumerate((0,10,20)):
            identifier=args.runs[repetition*3+batch]
            source=ROOT/f'evaluation/results/phase7-dev-pipeline-{identifier}/results.json'
            run=json.loads(source.read_text(encoding='utf-8'))
            if run['status']!='completed' or len(run['cases'])!=10:
                raise ValueError(f'Incomplete result: {source}')
            cfg=run['metadata']['arguments']
            required={'stage':'pipeline','split':'dev','trace':True,'full_dev':True,'repeats':1,
                'chunk_tokens':400,'overlap':40,'prompt':'baseline','evaluation_model':'llama3.2:3b',
                'case_start':start,'case_stop':start+10,
                'experimental_hybrid_classification':True,
                'experimental_staged_impact':True,
                'experimental_entailment_gate':True,'experimental_priority4':True}
            if any(cfg.get(key)!=value for key,value in required.items()):
                raise ValueError(f'Configuration mismatch: {source}')
            if any(cfg.get(key) for key in ('experimental_injection_recovery','experimental_span_ids',
                    'experimental_schema_retry','experimental_severity_separation')):
                raise ValueError(f'Unselected experiment enabled: {source}')
            if run['metadata']['sha256']['evaluation/datasets/phase7_dev.json']!=dataset_hash:
                raise ValueError(f'Development dataset hash mismatch: {source}')
            code={key:value for key,value in run['metadata']['sha256'].items()
                  if key.startswith('backend/app/') or key.startswith('evaluation/phase7/')}
            if reference_hashes is None: reference_hashes=code
            if code!=reference_hashes:
                raise ValueError(f'Evaluated source hashes changed: {source}')
            sources.append({'path':str(source.relative_to(ROOT)).replace('\\','/'),
                            'sha256':digest(source),
                            'available_ram_start_gib':run['metadata']['resource_start'].get('available_ram_gib'),
                            'resource_start':run['metadata']['resource_start']})
            cases.extend(run['cases'])
        if [case['id'] for case in cases]!=expected:
            raise ValueError(f'Case order or coverage mismatch in repetition {repetition+1}')
        exact_citations=0; citation_count=0; traces=0; routes=Counter(); fallbacks=Counter()
        predictions=[]; predicted_severities=[]; case_rows=[]
        for case in cases:
            if case.get('error'):
                raise ValueError(f'Case failure: {case["id"]}')
            trace_path=Path(case.get('evaluation_trace',{}).get('path',''))
            if not trace_path.is_file() or case['evaluation_trace'].get('failed'):
                raise ValueError(f'Missing/failed trace: {case["id"]}')
            events=[json.loads(line) for line in trace_path.read_text(encoding='utf-8').splitlines()]
            if not events or events[0]['event']!='analysis_start' or events[-1]['event']!='analysis_end' or [e['sequence'] for e in events]!=list(range(1,len(events)+1)):
                raise ValueError(f'Incomplete trace: {case["id"]}')
            if sum(e['event']=='prompt_payload' for e in events)!=sum(e['event']=='raw_llm_response' for e in events):
                raise ValueError(f'Missing model prompt/response: {case["id"]}')
            traces+=1
            for event in events:
                if event['event']=='hybrid_route': routes['priority2_'+event['route']]+=1
                if event['event']=='staged_relationship': routes['stage3_model_classified']+=1
                if event['event']=='entailment_review': routes['entailment_supported' if event['supported'] else 'entailment_rejected']+=1
                if event['event']=='application_fallback' and event.get('code'): fallbacks[event['code']]+=1
            findings=[finding for finding in case['report']['findings'] if finding['candidate_document_id']]
            evidences=[ev for finding in findings for ev in finding['evidence']]
            with sqlite3.connect((trace_path.parents[1]/'changelens.sqlite3').resolve().as_uri()+'?mode=ro',uri=True) as db:
                for ev in evidences:
                    chunk=db.execute('SELECT original_text,start,version_id,document_id,passage_id FROM document_chunks WHERE id=?',(ev['chunk_id'],)).fetchone()
                    version=db.execute('SELECT passages FROM document_versions WHERE id=?',(ev['version_id'],)).fetchone()
                    passage=next((p for p in json.loads(version[0]) if p['identifier']==ev['passage_id']),None) if version else None
                    valid=bool(chunk and chunk[0][ev['start']-chunk[1]:ev['end']-chunk[1]]==ev['excerpt']
                        and chunk[2:]==(ev['version_id'],ev['document_id'],ev['passage_id'])
                        and passage and passage['original_text'][ev['start']:ev['end']]==ev['excerpt'])
                    citation_count+=1; exact_citations+=int(valid)
                    if not valid: raise ValueError(f'Citation provenance failed: {case["id"]}')
            predicted=case['predicted']
            predictions.append(predicted); all_predictions[case['id']].append(predicted)
            severity=findings[0]['severity'] if findings else 'NOT_APPLICABLE'
            predicted_severities.append(severity)
            case_rows.append({'id':case['id'],'predicted':predicted,'severity':severity,
                'agent':gold[case['id']]['impact'],'r1':r1[case['id']]['reviewed_impact'],
                'seconds':case['seconds'],'analysis_seconds':case['timings'].get('analysis_seconds'),
                'comparison_seconds':case['timings'].get('comparison_seconds'),
                'citation_count':len(evidences),'trace_sha256':digest(trace_path)})
        agent=classification([gold[case_id]['impact'] for case_id in expected],predictions)
        reviewer=classification([r1[case_id]['reviewed_impact'] for case_id in expected],predictions)
        def false_abstentions(stream):
            labels=[gold[case_id]['impact'] if stream=='agent' else r1[case_id]['reviewed_impact'] for case_id in expected]
            return sum(p=='INSUFFICIENT_EVIDENCE' and label!='INSUFFICIENT_EVIDENCE' for p,label in zip(predictions,labels))
        def unsupported(stream):
            labels=[gold[case_id]['impact'] if stream=='agent' else r1[case_id]['reviewed_impact'] for case_id in expected]
            return sum(p in ('DIRECT_IMPACT','POTENTIAL_IMPACT') and label in ('NO_IMPACT','INSUFFICIENT_EVIDENCE') for p,label in zip(predictions,labels))
        result['repetitions'].append({'number':repetition+1,'sources':sources,
            'agent_authored':agent,'ai_assisted_r1':reviewer,
            'false_abstentions_agent':false_abstentions('agent'),
            'false_abstentions_r1':false_abstentions('r1'),
            'unsupported_positives_agent':unsupported('agent'),
            'unsupported_positives_r1':unsupported('r1'),
            'severity_agreement_agent':sum(value==gold[case_id]['severity'] for value,case_id in zip(predicted_severities,expected))/30,
            'severity_agreement_r1':sum(value==r1[case_id]['reviewed_severity'] for value,case_id in zip(predicted_severities,expected))/30,
            'citation_count':citation_count,'exact_citations':exact_citations,
            'trace_complete':traces,'routes':dict(routes),'fallbacks':dict(fallbacks),
            'latency_seconds':latency([case['seconds'] for case in cases]),
            'analysis_latency_seconds':latency([case['timings']['analysis_seconds'] for case in cases]),
            'comparison_latency_seconds':latency([case['timings']['comparison_seconds'] for case in cases]),
            'min_available_ram_gib':min(case['resources']['available_ram_gib'] for case in cases),
            'max_process_peak_rss_mib':max(case['resources']['process_lifetime_peak_rss_mib'] for case in cases),
            'gpu_case_end_snapshots':[case['resources'].get('gpu_snapshot') for case in cases],
            'cases':case_rows})
    agent_f1=[rep['agent_authored']['macro_f1'] for rep in result['repetitions']]
    r1_f1=[rep['ai_assisted_r1']['macro_f1'] for rep in result['repetitions']]
    consistency={case_id:{'predictions':values,'all_same':len(set(values))==1}
                 for case_id,values in all_predictions.items()}
    result['summary']={'agent_macro_f1':distribution(agent_f1),
        'r1_macro_f1':distribution(r1_f1),
        'prediction_consistency':{'all_same_cases':sum(row['all_same'] for row in consistency.values()),
            'n_cases':30,'per_case':consistency},
        'citation_count':sum(rep['citation_count'] for rep in result['repetitions']),
        'exact_citations':sum(rep['exact_citations'] for rep in result['repetitions'])}
    out=ROOT/'evaluation/results/phase7-final-candidate-repeatability'
    out.mkdir(parents=True,exist_ok=True)
    (out/'summary.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    with (out/'cases.csv').open('w',encoding='utf-8',newline='') as file:
        fields=['repetition','id','predicted','severity','agent','r1','seconds','analysis_seconds','comparison_seconds','citation_count','trace_sha256']
        writer=csv.DictWriter(file,fieldnames=fields); writer.writeheader()
        for rep in result['repetitions']:
            for row in rep['cases']: writer.writerow({'repetition':rep['number'],**row})
    print(out)


if __name__=='__main__': main()
