"""Reproduce the development-only Priority 1 matched comparison; never reads held-out data."""
import csv
import hashlib
import json
import sqlite3
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from .common import ROOT, load_dataset
from .metrics import classification, latency
from .stage4_summary import RUNS as STAGE4_RUNS
from app.schemas.comparison import ChangeRecord
from app.schemas.impact import ModelDraft, ModelFinding
from app.validation.evidence import validate_finding

BASELINE = STAGE4_RUNS['baseline']
EXPERIMENT = [
    'd0e728f0d5564bff83ac4e4f9c13f87d',
    '214ee8f70af143a18c021dd901c0da8a',
    'a48bdd7224c74e76b361639bdc8a579c',
]
CLASSES = ('DIRECT_IMPACT', 'POTENTIAL_IMPACT', 'NO_IMPACT', 'INSUFFICIENT_EVIDENCE')


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _source_citations(case, trace_path):
    evidence = [item for finding in case['report']['findings'] for item in finding['evidence']]
    database_path = trace_path.parents[1] / 'changelens.sqlite3'
    with sqlite3.connect(database_path.resolve().as_uri() + '?mode=ro', uri=True) as database:
        for item in evidence:
            chunk = database.execute(
                'SELECT original_text,start,version_id,document_id,passage_id FROM document_chunks WHERE id=?',
                (item['chunk_id'],),
            ).fetchone()
            if not chunk or chunk[0][item['start']-chunk[1]:item['end']-chunk[1]] != item['excerpt']:
                raise ValueError(f"Citation fails stored chunk check: {case['id']}")
            if chunk[2:] != (item['version_id'], item['document_id'], item['passage_id']):
                raise ValueError(f"Citation metadata mismatch: {case['id']}")
            version = database.execute('SELECT passages FROM document_versions WHERE id=?', (item['version_id'],)).fetchone()
            passage = next((p for p in json.loads(version[0]) if p['identifier'] == item['passage_id']), None) if version else None
            if not passage or passage['original_text'][item['start']:item['end']] != item['excerpt']:
                raise ValueError(f"Citation fails original passage check: {case['id']}")
    return len(evidence)


def _read_run(suffix, experiment, expected_ids, expected_dataset_hash):
    path = ROOT / f'evaluation/results/phase7-dev-pipeline-{suffix}/results.json'
    raw = json.loads(path.read_text(encoding='utf-8'))
    args = raw['metadata']['arguments']
    if raw['status'] != 'completed' or len(raw['cases']) != 10:
        raise ValueError(f'Incomplete run: {path}')
    if [case['id'] for case in raw['cases']] != expected_ids:
        raise ValueError(f'Incomplete or reordered cases: {path}')
    if (args['stage'], args['split'], args['repeats'], args['chunk_tokens'], args['overlap'], args['prompt'], args['full_dev'], args['trace']) != (
        'pipeline', 'dev', 1, 400, 40, 'baseline', True, True
    ):
        raise ValueError(f'Configuration differs: {path}')
    if any(args.get(flag, False) for flag in ('experimental_injection_recovery', 'experimental_span_ids', 'experimental_schema_retry')):
        raise ValueError(f'Unmatched experiment: {path}')
    if bool(args.get('experimental_severity_separation', False)) != experiment:
        raise ValueError(f'Priority 1 option differs: {path}')
    if raw['metadata']['sha256']['evaluation/datasets/phase7_dev.json'] != expected_dataset_hash:
        raise ValueError(f'Development dataset differs: {path}')
    return raw, {'path': str(path.relative_to(ROOT)).replace('\\', '/'), 'sha256': _digest(path),
                 'start_ram_gib': raw['metadata']['resource_start']['available_ram_gib'],
                 'end_ram_gib': raw['metadata']['resource_end']['available_ram_gib']}


def _replay_original_invalid_responses():
    """Revalidate old raw responses against their original read-only databases."""
    outcomes = []
    for suffix in BASELINE:
        path = ROOT / f'evaluation/results/phase7-dev-pipeline-{suffix}/results.json'
        for case in json.loads(path.read_text(encoding='utf-8'))['cases']:
            trace_path = Path(case['evaluation_trace']['path'])
            events = [json.loads(line) for line in trace_path.read_text(encoding='utf-8').splitlines()]
            comparison = events[0]['comparison']
            changes = {item['id']: ChangeRecord.model_validate(item) for item in comparison['changes']}
            hits = {hit['chunk_id']: hit for event in events if event['event'] == 'retrieval' for hit in event['hits']}
            candidates = [event for event in events if event['event'] == 'candidate']
            responses = [event for event in events if event['event'] == 'raw_llm_response']
            if len(candidates) != len(responses):
                raise ValueError(f"Cannot pair original responses: {case['id']}")
            database_path = trace_path.parents[1] / 'changelens.sqlite3'
            uri = database_path.resolve().as_uri() + '?mode=ro'
            engine = create_engine('sqlite://', creator=lambda uri=uri: sqlite3.connect(uri, uri=True))
            try:
                with Session(engine) as session:
                    for candidate, response in zip(candidates, responses):
                        content = response['response']['message']['content']
                        try:
                            ModelFinding.model_validate_json(content)
                            continue
                        except (ValueError, KeyError, TypeError):
                            pass
                        draft = ModelDraft.model_validate_json(content)
                        finding = validate_finding(session, changes[candidate['change_id']], hits[candidate['chunk_id']],
                                                   draft, comparison['document_id'], severity_separation=True)
                        outcomes.append({'id': case['id'], 'classification': finding.classification,
                                         'rejection_code': finding.rejection_code,
                                         'citation_verified': finding.citation_verified})
            finally:
                engine.dispose()
    return outcomes


def main():
    cases = load_dataset('dev')['cases']
    expected_ids = [case['id'] for case in cases]
    gold = {case['id']: case for case in cases}
    dataset_hash = _digest(ROOT / 'evaluation/datasets/phase7_dev.json')
    review_path = ROOT / 'evaluation/review/phase7_dev_blind_review_R1_progress.csv'
    review = {row['case_id']: row for row in csv.DictReader(review_path.open(encoding='utf-8-sig', newline=''))}
    if len(expected_ids) != 30 or len(set(expected_ids)) != 30 or set(review) != set(expected_ids):
        raise ValueError('Development or AI-assisted R1 labels lack coverage')

    output = ROOT / 'evaluation/results/phase7-priority1-severity-separation'
    output.mkdir(parents=True, exist_ok=True)
    summary = {'split': 'dev', 'dataset_sha256': dataset_hash, 'r1_sha256': _digest(review_path),
               'reviewer': 'AI-assisted R1; independent human review pending', 'configurations': {}}
    details = []
    for name, suffixes in (('baseline', BASELINE), ('severity_separation', EXPERIMENT)):
        all_cases, sources = [], []
        for index, suffix in enumerate(suffixes):
            raw, source = _read_run(suffix, name == 'severity_separation', expected_ids[index*10:(index+1)*10], dataset_hash)
            sources.append(source)
            all_cases.extend(raw['cases'])
        attempts = schema_failures = old_schema_failures = citations = 0
        raw_signature = {}
        for case in all_cases:
            trace_path = Path(case['evaluation_trace']['path'])
            if case.get('error') or case['evaluation_trace']['failed'] or not trace_path.exists():
                raise ValueError(f"Failed case or trace: {case['id']}")
            events = [json.loads(line) for line in trace_path.read_text(encoding='utf-8').splitlines()]
            if not events or events[0]['event'] != 'analysis_start' or events[-1]['event'] != 'analysis_end':
                raise ValueError(f"Incomplete trace: {case['id']}")
            if [event['sequence'] for event in events] != list(range(1, len(events)+1)):
                raise ValueError(f"Trace sequence gap: {case['id']}")
            raw_responses = [event for event in events if event['event'] == 'raw_llm_response']
            if len(raw_responses) != sum(event['event'] == 'prompt_payload' for event in events):
                raise ValueError(f"Unpaired prompt/response: {case['id']}")
            schema = ModelDraft if name == 'severity_separation' else ModelFinding
            signature = []
            for event in raw_responses:
                attempts += 1
                response_text = event['response']['message']['content']
                try:
                    parsed = schema.model_validate_json(response_text)
                except (ValueError, KeyError, TypeError):
                    schema_failures += 1
                    parsed = None
                try:
                    ModelFinding.model_validate_json(response_text)
                except (ValueError, KeyError, TypeError):
                    old_schema_failures += 1
                response = json.loads(response_text)
                signature.append((response.get('classification'), response.get('severity'), response.get('evidence_quote')))
            raw_signature[case['id']] = signature
            citations += _source_citations(case, trace_path)
            finding = case['report']['findings'][0] if case['report']['findings'] else None
            details.append({'configuration': name, 'id': case['id'],
                            'authored': gold[case['id']]['impact'], 'r1': review[case['id']]['reviewed_impact'],
                            'predicted': case['predicted'], 'severity': finding['severity'] if finding else 'NOT_APPLICABLE',
                            'authored_severity': gold[case['id']]['severity'], 'r1_severity': review[case['id']]['reviewed_severity'],
                            'rejection_code': finding.get('rejection_code') if finding else None,
                            'citations': sum(len(f['evidence']) for f in case['report']['findings']),
                            'attempts': len(raw_responses), 'seconds': case['seconds'],
                            'trace_sha256': _digest(trace_path)})
        rows = [row for row in details if row['configuration'] == name]
        metrics = {'sources': sources, 'cases': len(rows), 'trace_complete': len(rows),
                   'agent_authored': classification([row['authored'] for row in rows], [row['predicted'] for row in rows]),
                   'ai_assisted_r1': classification([row['r1'] for row in rows], [row['predicted'] for row in rows]),
                   'severity_agreement_agent': sum(row['severity'] == row['authored_severity'] for row in rows)/len(rows),
                   'severity_agreement_r1': sum(row['severity'] == row['r1_severity'] for row in rows)/len(rows),
                   'abstentions': sum(row['predicted'] == 'INSUFFICIENT_EVIDENCE' for row in rows),
                   'false_abstentions_agent': sum(row['predicted'] == 'INSUFFICIENT_EVIDENCE' and row['authored'] != 'INSUFFICIENT_EVIDENCE' for row in rows),
                   'false_abstentions_r1': sum(row['predicted'] == 'INSUFFICIENT_EVIDENCE' and row['r1'] != 'INSUFFICIENT_EVIDENCE' for row in rows),
                   'unsupported_positive_agent': [row['id'] for row in rows if row['predicted'] in CLASSES[:2] and row['authored'] in CLASSES[2:]],
                   'unsupported_positive_r1': [row['id'] for row in rows if row['predicted'] in CLASSES[:2] and row['r1'] in CLASSES[2:]],
                   'citation_count': citations, 'citation_validity': 1.0 if citations else None,
                   'structured_attempts': attempts, 'schema_failures': schema_failures,
                   'would_fail_original_schema': old_schema_failures,
                   'latency_seconds': latency([row['seconds'] for row in rows]),
                   'min_available_ram_gib': min(case['resources']['available_ram_gib'] for case in all_cases),
                   'max_process_peak_rss_mib': max(case['resources']['process_lifetime_peak_rss_mib'] for case in all_cases),
                   'gpu_snapshots': sorted({case['resources'].get('gpu_snapshot') for case in all_cases if case['resources'].get('gpu_snapshot')})}
        summary['configurations'][name] = metrics
        summary[name + '_raw_signature'] = raw_signature
    baseline = {row['id']: row for row in details if row['configuration'] == 'baseline'}
    experiment = {row['id']: row for row in details if row['configuration'] == 'severity_separation'}
    summary['case_changes'] = [
        {'id': identifier, 'baseline': baseline[identifier]['predicted'], 'experiment': experiment[identifier]['predicted'],
         'agent_result': 'improved' if experiment[identifier]['predicted'] == baseline[identifier]['authored'] else
                         'regressed' if baseline[identifier]['predicted'] == baseline[identifier]['authored'] else 'still_incorrect',
         'r1_result': 'improved' if experiment[identifier]['predicted'] == baseline[identifier]['r1'] else
                      'regressed' if baseline[identifier]['predicted'] == baseline[identifier]['r1'] else 'still_incorrect'}
        for identifier in expected_ids if baseline[identifier]['predicted'] != experiment[identifier]['predicted']]
    summary['unchanged_case_count'] = 30 - len(summary['case_changes'])
    summary['changed_raw_case_ids'] = [identifier for identifier in expected_ids if
                                       summary['baseline_raw_signature'][identifier] != summary['severity_separation_raw_signature'][identifier]]
    del summary['baseline_raw_signature'], summary['severity_separation_raw_signature']
    summary['baseline_invalid_response_replay'] = _replay_original_invalid_responses()
    (output / 'summary.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding='utf-8')
    with (output / 'cases.csv').open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(details[0])); writer.writeheader(); writer.writerows(details)
    print(output)


if __name__ == '__main__':
    main()
