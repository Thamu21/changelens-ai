"""Summarize matched, traced, development-only Llama and Qwen pipeline batches."""
import argparse
import csv
import hashlib
import json
import sqlite3
from pathlib import Path

from .common import ROOT, load_dataset
from .metrics import classification, latency
from app.schemas.impact import ModelFinding


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--llama', nargs=3, required=True, metavar='RUN_ID')
    parser.add_argument('--qwen', nargs=3, required=True, metavar='RUN_ID')
    cli = parser.parse_args()
    runs = {'llama':cli.llama, 'qwen':cli.qwen}
    models = {'llama':'llama3.2:3b', 'qwen':'qwen3:4b-instruct-2507-q4_K_M'}
    cases = load_dataset('dev')['cases']
    expected = [c['id'] for c in cases]
    gold = {c['id']: c for c in cases}
    review_path = ROOT/'evaluation/review/phase7_dev_blind_review_R1_progress.csv'
    reviewer = {r['case_id']: r for r in csv.DictReader(review_path.open(encoding='utf-8-sig', newline=''))}
    if set(reviewer) != set(expected):
        raise ValueError('Locked AI-assisted R1 review lacks case coverage')
    output = ROOT/'evaluation/results/phase7-model-comparison'
    output.mkdir(parents=True, exist_ok=True)
    summary = {'split':'dev','n_unique_cases':len(expected),'reviewer':'AI-assisted R1; not independent human validation',
               'review_sha256':hashlib.sha256(review_path.read_bytes()).hexdigest(),'configurations':{}}
    detail = []
    for config, ids in runs.items():
        observations = []
        sources = []
        for suffix in ids:
            path = ROOT/f'evaluation/results/phase7-dev-pipeline-{suffix}/results.json'
            raw = json.loads(path.read_text(encoding='utf-8'))
            if raw['status'] != 'completed' or len(raw['cases']) != 10:
                raise ValueError(f'Incomplete run: {path}')
            args = raw['metadata']['arguments']
            if (args['stage'],args['split'],args['chunk_tokens'],args['overlap'],args['repeats'],args['full_dev'],args['trace'],args['prompt'],args['evaluation_model']) != ('pipeline','dev',400,40,1,True,True,'baseline',models[config]):
                raise ValueError(f'Configuration mismatch: {path}')
            if any(args.get(flag,False) for flag in ('experimental_injection_recovery','experimental_span_ids','experimental_schema_retry','experimental_severity_separation')):
                raise ValueError(f'Experimental option mismatch: {path}')
            if raw['metadata']['sha256']['evaluation/datasets/phase7_dev.json'] != hashlib.sha256((ROOT/'evaluation/datasets/phase7_dev.json').read_bytes()).hexdigest():
                raise ValueError(f'Development dataset hash mismatch: {path}')
            sources.append({'path':str(path.relative_to(ROOT)).replace('\\','/'), 'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                            'start_ram_gib':raw['metadata'].get('resource_start',{}).get('available_ram_gib'),
                            'end_ram_gib':raw['metadata'].get('resource_end',{}).get('available_ram_gib')})
            observations.extend(raw['cases'])
        if [c['id'] for c in observations] != expected:
            raise ValueError(f'Incomplete or reordered case coverage: {config}')
        trace_valid = 0
        provenance_checked = 0
        schema_attempts = schema_valid = retry_cases = retry_success = 0
        for case in observations:
            trace = case.get('evaluation_trace',{})
            path = Path(trace.get('path',''))
            if case.get('error') or trace.get('failed') or not path.exists():
                raise ValueError(f'Missing case or trace: {config}/{case["id"]}')
            events = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
            if (not events or events[0]['event']!='analysis_start' or events[-1]['event']!='analysis_end'
                    or [e['sequence'] for e in events] != list(range(1,len(events)+1))
                    or sum(e['event']=='application_report' for e in events)!=1):
                raise ValueError(f'Incomplete trace: {config}/{case["id"]}')
            trace_valid += 1
            raw_responses = [e for e in events if e['event']=='raw_llm_response']
            prompts = [e for e in events if e['event']=='prompt_payload']
            if len(raw_responses)!=len(prompts) or any(e.get('attempt',1)!=1 for e in raw_responses):
                raise ValueError(f'Unexpected inference attempts: {config}/{case["id"]}')
            if any(e.get('attempt')==2 for e in raw_responses):
                retry_cases += 1
            validations=[]
            schema = ModelFinding
            for event in raw_responses:
                schema_attempts += 1
                try:
                    schema.model_validate_json(event['response']['message']['content'])
                    schema_valid += 1
                    validations.append(True)
                except (ValueError,KeyError,TypeError):
                    validations.append(False)
            if any(e['event']=='schema_validation' and e.get('attempt')==2 and e.get('valid') for e in events):
                retry_success += 1
            finding = case['report']['findings'][0] if case['report']['findings'] else None
            evidence = [ev for f in case['report']['findings'] for ev in f['evidence']]
            database_path = path.parents[1]/'changelens.sqlite3'
            with sqlite3.connect(database_path.resolve().as_uri()+'?mode=ro', uri=True) as database:
                for ev in evidence:
                    chunk = database.execute('SELECT original_text,start,version_id,document_id,passage_id FROM document_chunks WHERE id=?',(ev['chunk_id'],)).fetchone()
                    if not chunk or chunk[0][ev['start']-chunk[1]:ev['end']-chunk[1]] != ev['excerpt'] or chunk[2:] != (ev['version_id'],ev['document_id'],ev['passage_id']):
                        raise ValueError(f'Invalid stored chunk provenance: {config}/{case["id"]}')
                    version = database.execute('SELECT passages FROM document_versions WHERE id=?',(ev['version_id'],)).fetchone()
                    passage = next((p for p in json.loads(version[0]) if p['identifier']==ev['passage_id']), None) if version else None
                    if not passage or passage['original_text'][ev['start']:ev['end']] != ev['excerpt']:
                        raise ValueError(f'Invalid original passage provenance: {config}/{case["id"]}')
                    provenance_checked += 1
            citation_valid = case['metrics'].get('citation_valid')
            authored_relevance = case['metrics'].get('citation_relevance_proxy')
            r1_quotes = json.loads(reviewer[case['id']]['reviewed_evidence_json'])
            r1_relevance = all(any(ev['excerpt'] in quote or quote in ev['excerpt'] for quote in r1_quotes) for ev in evidence) if evidence and r1_quotes else None
            model_info = case['report']['model_information']
            if model_info.get('used') and model_info.get('name') != models[config]:
                raise ValueError(f'Model identity mismatch: {config}/{case["id"]}')
            row = {'config':config,'id':case['id'],'authored_impact':gold[case['id']]['impact'],
                   'r1_impact':reviewer[case['id']]['reviewed_impact'],'predicted':case['predicted'],
                   'authored_severity':gold[case['id']]['severity'],'r1_severity':reviewer[case['id']]['reviewed_severity'],
                   'predicted_severity':finding['severity'] if finding else 'NOT_APPLICABLE',
                   'citation_count':len(evidence),'citation_valid':citation_valid,'authored_evidence_relevance_proxy':authored_relevance,
                   'r1_quote_overlap_proxy':r1_relevance,'structured_attempts':len(raw_responses),
                   'structured_valid_attempts':sum(validations),'retried':any(e.get('attempt')==2 for e in raw_responses),
                   'seconds':case['seconds'],'analysis_seconds':case['timings'].get('analysis_seconds'),
                   'rejection_code':finding.get('rejection_code') if finding else None,
                   'model_name':model_info.get('name'), 'model_digest':model_info.get('digest'),
                   'model_quantization':model_info.get('quantization'),
                   'trace_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
            detail.append(row)
        predictions = [row['predicted'] for row in detail if row['config']==config]
        subset = [row for row in detail if row['config']==config]
        cited = [row for row in subset if row['citation_count']]
        cfg = {'sources':sources,'model':models[config], 'model_digests':sorted({r['model_digest'] for r in subset if r['model_digest']}),
               'model_quantizations':sorted({r['model_quantization'] for r in subset if r['model_quantization']}),
               'cases':len(subset),'trace_complete':trace_valid,
               'agent_authored':classification([row['authored_impact'] for row in subset],predictions),
               'ai_assisted_r1':classification([row['r1_impact'] for row in subset],predictions),
               'agent_severity_agreement':sum(row['authored_severity']==row['predicted_severity'] for row in subset)/len(subset),
               'r1_severity_agreement':sum(row['r1_severity']==row['predicted_severity'] for row in subset)/len(subset),
               'citation_count':sum(row['citation_count'] for row in subset),
               'provenance_checked':provenance_checked,
               'citation_validity':sum(row['citation_valid'] is True for row in cited)/len(cited) if cited else None,
               'citation_validity_n':len(cited),
               'agent_evidence_relevance_proxy':sum(row['authored_evidence_relevance_proxy'] is True for row in cited)/len(cited) if cited else None,
               'r1_quote_overlap_proxy':sum(row['r1_quote_overlap_proxy'] is True for row in cited if row['r1_quote_overlap_proxy'] is not None)/sum(row['r1_quote_overlap_proxy'] is not None for row in cited) if any(row['r1_quote_overlap_proxy'] is not None for row in cited) else None,
               'r1_quote_overlap_n':sum(row['r1_quote_overlap_proxy'] is not None for row in cited),
               'abstentions':sum(row['predicted']=='INSUFFICIENT_EVIDENCE' for row in subset),
               'false_abstentions_agent':sum(row['predicted']=='INSUFFICIENT_EVIDENCE' and row['authored_impact']!='INSUFFICIENT_EVIDENCE' for row in subset),
               'false_abstentions_r1':sum(row['predicted']=='INSUFFICIENT_EVIDENCE' and row['r1_impact']!='INSUFFICIENT_EVIDENCE' for row in subset),
               'unsupported_positive_agent':sum(row['predicted'] in ('DIRECT_IMPACT','POTENTIAL_IMPACT') and row['authored_impact'] in ('NO_IMPACT','INSUFFICIENT_EVIDENCE') for row in subset),
               'unsupported_positive_r1':sum(row['predicted'] in ('DIRECT_IMPACT','POTENTIAL_IMPACT') and row['r1_impact'] in ('NO_IMPACT','INSUFFICIENT_EVIDENCE') for row in subset),
               'structured_attempts':schema_attempts,'structured_valid_attempts':schema_valid,
               'structured_attempt_validity':schema_valid/schema_attempts if schema_attempts else None,
               'retry_cases':retry_cases,'retry_success':retry_success,
               'latency_seconds':latency([row['seconds'] for row in subset]),
               'analysis_latency_seconds':latency([row['analysis_seconds'] for row in subset if row['analysis_seconds'] is not None]),
               'min_available_ram_gib':min(c['resources']['available_ram_gib'] for c in observations),
               'max_process_peak_rss_mib':max(c['resources']['process_lifetime_peak_rss_mib'] for c in observations),
               'gpu_case_end_snapshots':[c['resources'].get('gpu_snapshot') for c in observations]}
        summary['configurations'][config]=cfg
    (output/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    with (output/'cases.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(detail[0]));writer.writeheader();writer.writerows(detail)
    print(output)


if __name__=='__main__':
    main()
