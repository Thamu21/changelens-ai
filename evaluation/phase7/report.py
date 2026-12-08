"""Render actual results, denominators, failures and pending human judgments."""
import json
from .metrics import mean

def write_report(run,out):
    meta=run['metadata']; args=meta['arguments']
    lines=['# ChangeLens AI evaluation report', '',f"Run: `{out.name}`. Status: **{run['status']}**.",
           f"Split: {args['split']}; stage: {args['stage']}; repetitions: {args['repeats']}.",
           '', '## Methodology','',
           'Protocol: evaluation/PROTOCOL.md. Labels were authored before predictions and await independent human adjudication.',
           'JSON retains exact predictions, source hashes, configuration, resource snapshots and failures. CSV provides per-case rows.',
           'Oracle impact isolates model/validator behavior; only pipeline rows establish end-to-end behavior.',
           'No production-quality or calibrated-confidence claims. Repeated scenarios are not independent samples.',
           '', '## Results','', '```json',json.dumps(run.get('summary',{}),indent=2),'```',
           '', '## Failure analysis','']
    if run.get('error'): lines.append('Run blocked/failed: '+run['error'])
    failures=[]
    for row in run['cases']:
        m=row.get('metrics',{}); reason=None
        if row.get('error'): reason=row['error']
        elif row['stage']=='comparison' and (m['fp'] or m['fn'] or not all(m['meaning_correct']) or not all(m['category_correct']) or not all(m['numeric_correct'])):
            reason=f"FP={m['fp']}, FN={m['fn']}; category={m['category_correct']}; meaningful={m['meaning_correct']}; values={m['numeric_correct']}"
        elif row['stage']=='retrieval' and (m['5']['missed'] or m['5']['negative_false_hit']):
            reason=f"K=5 missing={m['5']['missed']}; negative false hit={m['5']['negative_false_hit']}"
        elif row['stage'] in {'impact','pipeline'} and row.get('gold')!=row.get('predicted'):
            reason=f"gold={row.get('gold')}, prediction={row.get('predicted')}"
        elif row['stage']=='security' and not m['control_passed']: reason='Control did not reject/screen misleading content'
        if reason: failures.append(f"- {row['stage']}/{row.get('method','default')} `{row['id']}` repeat {row['repeat']}: {reason}")
    lines.extend(failures or ['No scored failures in completed rows. This does not imply unrun stages passed.'])
    lines+=['','## Human review and limitations','',
            'Review raw and accepted outputs using the protocol rubric. `human_review.csv` is blank by design; copy it before annotating.',
            'Faithfulness, unsupported prose claim rate and recommendation quality remain unmeasured until adjudication.',
            'Citation validity is source traceability; labeled-span relevance is only a proxy for reasoning correctness.',
            'GPU snapshots include other processes. RSS peak is evaluator process lifetime only, excludes Ollama; no continuous GPU peak claim.',
            'Fresh-process first load is cold at application level; OS cache is not flushed. Ollama unloads after each request.',
            '', '## Optimization decision','',
            'No runtime defaults changed by this evaluator. Compare completed development runs before selecting changes; held-out results are reporting-only.',
            'Blocked stages must be completed before a real-model optimization benefit can be claimed.',
            '', '## Reproduction','', 'Arguments:','```json',json.dumps(args,indent=2),'```']
    (out/'report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

if __name__=='__main__':
    import argparse
    from pathlib import Path
    p=argparse.ArgumentParser(); p.add_argument('result'); args=p.parse_args()
    path=Path(args.result); write_report(json.loads(path.read_text(encoding='utf-8')),path.parent)
