"""Summarize actual human annotations; blank forms never become quality scores."""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from .metrics import mean

def summarize(path):
    records=list(csv.DictReader(path.open(encoding='utf-8',newline='')))
    scored=[]; seen=set()
    scores=('evidence_relevance_0_2','faithfulness_0_2','recommendation_0_2')
    for row in records:
        if not row.get('reviewer'): continue
        if not row.get('rationale','').strip(): raise ValueError('Reviewed rows need a rationale')
        key=tuple(row[k] for k in ('run','case','repeat','reviewer'))
        if key in seen: raise ValueError('Duplicate review')
        seen.add(key)
        for field in scores:
            value=int(row[field])
            if value not in (0,1,2): raise ValueError('Scores must be 0, 1 or 2')
            row[field]=value
        if row['unsupported_prose_yes_no_uncertain'] not in ('yes','no','uncertain'): raise ValueError('Unsupported prose needs yes/no/uncertain')
        if row['severity_agrees'] not in ('yes','no'): raise ValueError('Severity agreement needs yes/no')
        scored.append(row)
    groups=defaultdict(list)
    for row in scored: groups[tuple(row[k] for k in ('run','case','repeat'))].append(row)
    paired=[rows for rows in groups.values() if len(rows)>1]
    definite=[r for r in scored if r['unsupported_prose_yes_no_uncertain']!='uncertain']
    return {'reviewed_rows':len(scored),'unique_outputs':len(groups),'total_form_rows':len(records),
        'mean_ordinal_scores':{k:mean([r[k] for r in scored]) for k in scores},
        'unsupported_claim_rate':mean([float(r['unsupported_prose_yes_no_uncertain']=='yes') for r in definite]),
        'unsupported_claim_denominator':len(definite),'uncertain_count':len(scored)-len(definite),
        'severity_agreement':mean([float(r['severity_agrees']=='yes') for r in scored]),
        'multi_reviewer_outputs':len(paired),
        'disagreement_outputs':sum(any(len({r[k] for r in rows})>1 for k in scores) for rows in paired),
        'records':scored,'limitations':'Human-entered ratings; identity not authenticated, non-blind annotations may be biased. Rates weight reviews equally, not independent outputs.'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('csv'); p.add_argument('--output',required=True); a=p.parse_args()
    output=Path(a.output)
    if output.exists(): raise SystemExit('Refusing to overwrite review summary')
    output.write_text(json.dumps(summarize(Path(a.csv)),indent=2),encoding='utf-8')
