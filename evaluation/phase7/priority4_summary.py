"""Audit four matched Priority 4 development configurations; dev only."""
import argparse
import csv
import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path

from .common import ROOT, load_dataset
from .metrics import classification, latency
from app.schemas.impact import ModelFinding, RelationshipDecision


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('baseline','corrected','priority4','combined'):
        parser.add_argument('--'+name,nargs=3,required=True,metavar='RUN_ID')
    args=parser.parse_args()
    runs={name:getattr(args,name) for name in ('baseline','corrected','priority4','combined')}
    dev=load_dataset('dev')['cases']
    if len(dev)!=30 or len({c['id'] for c in dev})!=30:
        raise ValueError('Expected 30 unique development cases')
    expected=[c['id'] for c in dev]; gold={c['id']:c for c in dev}
    review_path=ROOT/'evaluation/review/phase7_dev_blind_review_R1_progress.csv'
    review={r['case_id']:r for r in csv.DictReader(review_path.open(encoding='utf-8-sig',newline=''))}
    if set(review)!=set(expected): raise ValueError('AI-assisted R1 coverage mismatch')
    out=ROOT/'evaluation/results/phase7-priority4'
    out.mkdir(parents=True,exist_ok=True)
    result={'split':'dev','cases':30,'reviewer':'AI-assisted R1, not independent human review',
            'dataset_sha256':sha(ROOT/'evaluation/datasets/phase7_dev.json'),
            'r1_sha256':sha(review_path),'configurations':{},'case_changes':[]}
    details=[]; reference_hashes=None
    for name,identifiers in runs.items():
        observations=[]; sources=[]
        for segment,index in zip(identifiers,range(0,30,10)):
            source=ROOT/f'evaluation/results/phase7-dev-pipeline-{segment}/results.json'
            run=json.loads(source.read_text(encoding='utf-8'))
            if run['status']!='completed' or len(run['cases'])!=10:
                raise ValueError(f'Incomplete run {source}')
            cfg=run['metadata']['arguments']
            expected_cfg={'stage':'pipeline','split':'dev','repeats':1,'full_dev':True,
                'trace':True,'chunk_tokens':400,'overlap':40,'prompt':'baseline',
                'evaluation_model':'llama3.2:3b','case_start':index,'case_stop':index+10,
                'experimental_hybrid_classification':name in ('corrected','combined'),
                'experimental_staged_impact':name in ('corrected','combined'),
                'experimental_entailment_gate':name in ('corrected','combined'),
                'experimental_priority4':name in ('priority4','combined')}
            if any(cfg.get(k)!=v for k,v in expected_cfg.items()):
                raise ValueError(f'Configuration mismatch: {source}')
            if any(cfg.get(flag) for flag in ('experimental_injection_recovery','experimental_span_ids',
                    'experimental_schema_retry','experimental_severity_separation')):
                raise ValueError(f'Unapproved experiment enabled: {source}')
            if run['metadata']['sha256']['evaluation/datasets/phase7_dev.json']!=result['dataset_sha256']:
                raise ValueError(f'Dataset changed: {source}')
            code_hashes={key:value for key,value in run['metadata']['sha256'].items()
                         if key.startswith('backend/app/') or key.startswith('evaluation/phase7/')}
            if reference_hashes is None: reference_hashes=code_hashes
            if code_hashes!=reference_hashes:
                raise ValueError(f'Evaluated source hashes differ: {source}')
            sources.append({'path':str(source.relative_to(ROOT)).replace('\\','/'),'sha256':sha(source),
                            'start_ram_gib':run['metadata']['resource_start'].get('available_ram_gib')})
            observations.extend(run['cases'])
        if [c['id'] for c in observations]!=expected:
            raise ValueError(f'Case order or coverage mismatch: {name}')
        routes=Counter(); rejection_codes=Counter(); fallback_codes=Counter(); citation_count=0; valid_citations=0
        comparison_counts=Counter(); meaning_correct=[]; category_correct=[]; missed_genuine=[]
        phenomenon_counts={}
        attempts=valid_attempts=0; trace_count=0; relevance_agent=[]; relevance_r1=[]
        for case in observations:
            path=Path(case.get('evaluation_trace',{}).get('path',''))
            if case.get('error') or not path.is_file() or case['evaluation_trace'].get('failed'):
                raise ValueError(f'Case error or missing trace: {name}/{case["id"]}')
            events=[json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
            if not events or events[0]['event']!='analysis_start' or events[-1]['event']!='analysis_end' or [e['sequence'] for e in events]!=list(range(1,len(events)+1)):
                raise ValueError(f'Incomplete trace: {name}/{case["id"]}')
            trace_count+=1
            for event in events:
                if event['event']=='hybrid_route': routes['priority2_'+event['route']]+=1
                if event['event']=='staged_evidence_selection': routes['stage3_selected' if event.get('quote') else 'stage3_abstained']+=1
                if event['event']=='staged_relationship': routes['stage3_model_classified']+=1
                if event['event']=='validator_rejection': rejection_codes[event['code']]+=1
                if event['event']=='entailment_review': routes['entailment_supported' if event['supported'] else 'entailment_rejected']+=1
                if event['event']=='application_fallback' and event.get('code'): fallback_codes[event['code']]+=1
            raw=[e for e in events if e['event']=='raw_llm_response']
            prompts=[e for e in events if e['event']=='prompt_payload']
            if len(raw)!=len(prompts): raise ValueError(f'Missing prompt/response: {name}/{case["id"]}')
            for event in raw:
                attempts+=1
                try:
                    schema=RelationshipDecision if event.get('stage')=='relationship' else ModelFinding
                    schema.model_validate_json(event['response']['message']['content'])
                    valid_attempts+=1
                except (ValueError,KeyError,TypeError): pass
            findings=[f for f in case['report']['findings'] if f['candidate_document_id']]
            evidences=[ev for f in findings for ev in f['evidence']]
            with sqlite3.connect((path.parents[1]/'changelens.sqlite3').resolve().as_uri()+'?mode=ro',uri=True) as db:
                comparison=case['comparison']; predicted_changes=comparison['changes']
                gold_events=gold[case['id']]['events']; matched=set(); matched_pairs=[]
                for event in gold_events:
                    match=next((i for i,p in enumerate(predicted_changes) if i not in matched and
                        (p['old']['text'] if p['old'] else None)==event['old'] and
                        (p['new']['text'] if p['new'] else None)==event['new']),None)
                    matched_pairs.append(match)
                    if match is not None:
                        matched.add(match)
                        meaning_correct.append(predicted_changes[match]['meaningful']==event['meaningful'])
                        category_correct.append(event['category'] in predicted_changes[match]['categories'])
                    elif event['meaningful']:
                        missed_genuine.append(case['id'])
                comparison_counts.update(tp=len(matched),fp=len(predicted_changes)-len(matched),fn=len(gold_events)-len(matched))
                phenomenon_counts[case['id']]={'phenomenon':gold[case['id']]['phenomenon'],
                    'tp':len(matched),'fp':len(predicted_changes)-len(matched),'fn':len(gold_events)-len(matched),
                    'meaning_correct':sum(predicted_changes[i]['meaningful']==event['meaningful'] for event,i in zip(gold_events,matched_pairs) if i is not None),
                    'meaning_n':len(matched),'meaningful_detected':comparison['meaningful_changes'],
                    'categories':[p['categories'] for p in predicted_changes]}
                for p in predicted_changes:
                    for ref in (p['old'],p['new']):
                        if not ref: continue
                        version=db.execute('SELECT passages FROM document_versions WHERE id=?',(ref['version_id'],)).fetchone()
                        source=next((x for x in json.loads(version[0]) if x['identifier']==ref['passage_id']),None) if version else None
                        if not source or source['original_text'][ref['start']:ref['end']]!=ref['text'] or source.get('page_number')!=ref['page_number'] or source.get('section_heading')!=ref['section_heading']:
                            raise ValueError(f'Comparison source offset failed: {name}/{case["id"]}')
                for ev in evidences:
                    chunk=db.execute('SELECT original_text,start,version_id,document_id,passage_id FROM document_chunks WHERE id=?',(ev['chunk_id'],)).fetchone()
                    version=db.execute('SELECT passages FROM document_versions WHERE id=?',(ev['version_id'],)).fetchone()
                    passage=next((p for p in json.loads(version[0]) if p['identifier']==ev['passage_id']),None) if version else None
                    valid=bool(chunk and chunk[0][ev['start']-chunk[1]:ev['end']-chunk[1]]==ev['excerpt']
                               and chunk[2:]==(ev['version_id'],ev['document_id'],ev['passage_id'])
                               and passage and passage['original_text'][ev['start']:ev['end']]==ev['excerpt'])
                    citation_count+=1; valid_citations+=int(valid)
                    if not valid: raise ValueError(f'Citation provenance failed: {name}/{case["id"]}')
            if evidences:
                relevance_agent.extend(any(ev['excerpt'] in q or q in ev['excerpt'] for q in gold[case['id']]['evidence_spans']) for ev in evidences)
                r1_quotes=json.loads(review[case['id']]['reviewed_evidence_json'])
                if r1_quotes:
                    relevance_r1.extend(any(ev['excerpt'] in q or q in ev['excerpt'] for q in r1_quotes) for ev in evidences)
            finding=findings[0] if findings else None
            details.append({'config':name,'id':case['id'],'predicted':case['predicted'],
                'agent_impact':gold[case['id']]['impact'],'r1_impact':review[case['id']]['reviewed_impact'],
                'agent_severity':gold[case['id']]['severity'],'r1_severity':review[case['id']]['reviewed_severity'],
                'predicted_severity':finding['severity'] if finding else 'NOT_APPLICABLE',
                'citation_count':len(evidences),'rejection_code':finding.get('rejection_code') if finding else None,
                'seconds':case['seconds'],'analysis_seconds':case['timings'].get('analysis_seconds'),
                'comparison_seconds':case['timings'].get('comparison_seconds'),
                'meaningful_changes':comparison['meaningful_changes'],
                'comparison_tp':phenomenon_counts[case['id']]['tp'],
                'comparison_fp':phenomenon_counts[case['id']]['fp'],
                'comparison_fn':phenomenon_counts[case['id']]['fn'],
                'trace_sha256':sha(path)})
        subset=[r for r in details if r['config']==name]
        predictions=[r['predicted'] for r in subset]
        agent=classification([r['agent_impact'] for r in subset],predictions)
        r1=classification([r['r1_impact'] for r in subset],predictions)
        tp,fp,fn=(comparison_counts[k] for k in ('tp','fp','fn'))
        result['configurations'][name]={'sources':sources,'agent_authored':agent,'ai_assisted_r1':r1,
            'comparison':{'tp':tp,'fp':fp,'fn':fn,
                'precision':tp/(tp+fp) if tp+fp else None,
                'recall':tp/(tp+fn) if tp+fn else None,
                'f1':2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None,
                'meaningful_accuracy_on_matched':sum(meaning_correct)/len(meaning_correct) if meaning_correct else None,
                'meaningful_n':len(meaning_correct),
                'category_accuracy_on_matched':sum(category_correct)/len(category_correct) if category_correct else None,
                'missed_genuine_events':missed_genuine,
                'per_case':phenomenon_counts},
            'trace_complete':trace_count,'candidate_routes':dict(routes),'validator_rejections':dict(rejection_codes),
            'fallback_codes':dict(fallback_codes),
            'schema_attempts':attempts,'schema_valid_attempts':valid_attempts,
            'citation_count':citation_count,'exact_provenance_valid':valid_citations,
            'agent_quote_overlap_proxy':sum(relevance_agent)/len(relevance_agent) if relevance_agent else None,
            'agent_quote_overlap_n':len(relevance_agent),
            'r1_quote_overlap_proxy':sum(relevance_r1)/len(relevance_r1) if relevance_r1 else None,
            'r1_quote_overlap_n':len(relevance_r1),
            'false_abstentions_agent':sum(r['predicted']=='INSUFFICIENT_EVIDENCE' and r['agent_impact']!='INSUFFICIENT_EVIDENCE' for r in subset),
            'false_abstentions_r1':sum(r['predicted']=='INSUFFICIENT_EVIDENCE' and r['r1_impact']!='INSUFFICIENT_EVIDENCE' for r in subset),
            'unsupported_positives_agent':sum(r['predicted'] in ('DIRECT_IMPACT','POTENTIAL_IMPACT') and r['agent_impact'] in ('NO_IMPACT','INSUFFICIENT_EVIDENCE') for r in subset),
            'unsupported_positives_r1':sum(r['predicted'] in ('DIRECT_IMPACT','POTENTIAL_IMPACT') and r['r1_impact'] in ('NO_IMPACT','INSUFFICIENT_EVIDENCE') for r in subset),
            'severity_agreement_agent':sum(r['agent_severity']==r['predicted_severity'] for r in subset)/30,
            'severity_agreement_r1':sum(r['r1_severity']==r['predicted_severity'] for r in subset)/30,
            'latency_seconds':latency([r['seconds'] for r in subset]),
            'analysis_latency_seconds':latency([r['analysis_seconds'] for r in subset if r['analysis_seconds'] is not None]),
            'comparison_latency_seconds':latency([r['comparison_seconds'] for r in subset if r['comparison_seconds'] is not None]),
            'min_available_ram_gib':min(c['resources']['available_ram_gib'] for c in observations),
            'max_process_peak_rss_mib':max(c['resources']['process_lifetime_peak_rss_mib'] for c in observations),
            'gpu_case_end_snapshots':[c['resources'].get('gpu_snapshot') for c in observations],
            'explanation_faithfulness':'Manual semantic review pending; deterministic template and validator are not proof of entailment'}
    by={(r['config'],r['id']):r for r in details}
    for case_id in expected:
        base=by['baseline',case_id]
        row={'id':case_id,'agent_label':base['agent_impact'],'r1_label':base['r1_impact']}
        for name in runs:
            current=by[name,case_id]
            row[name]=current['predicted']
            for label,key in (('agent','agent_impact'),('r1','r1_impact')):
                row[name+'_'+label+'_outcome']=('improved' if current['predicted']==current[key] and base['predicted']!=base[key]
                    else 'regressed' if current['predicted']!=current[key] and base['predicted']==base[key]
                    else 'unchanged_correct' if current['predicted']==current[key] else 'unchanged_wrong')
        result['case_changes'].append(row)
    (out/'summary.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    for filename,rows in (('cases.csv',details),('case_changes.csv',result['case_changes'])):
        with (out/filename).open('w',encoding='utf-8',newline='') as file:
            writer=csv.DictWriter(file,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    print(out)


if __name__=='__main__': main()
