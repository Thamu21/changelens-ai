"""Freeze a development-only selection before opening the held-out scorecard."""
import argparse
import json
from pathlib import Path
from .common import ROOT,digest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for stage in ['baseline','semantic','impact','security','pipeline']: p.add_argument('--'+stage,required=True)
    p.add_argument('--rationale',required=True); p.add_argument('--output',required=True)
    args=p.parse_args(); evidence={}; configs=[]
    for stage in ['baseline','semantic','impact','security','pipeline']:
        path=Path(getattr(args,stage)); run=json.loads(path.read_text(encoding='utf-8')); a=run['metadata']['arguments']
        if run['status']!='completed' or a['split']!='dev' or a['stage']!=stage: raise SystemExit('Need completed development evidence for each stage')
        if a['repeats']<3: raise SystemExit('Final selection requires at least 3 repetitions')
        evidence[stage]={'path':str(path),'sha256':digest(path)}; configs.append(a)
    selected=configs[1]
    output=Path(args.output)
    if output.exists(): raise SystemExit('Refusing to overwrite a frozen selection')
    output.write_text(json.dumps({'chunk_tokens':selected['chunk_tokens'],'overlap':selected['overlap'],'context':configs[2]['context'],'prompt':configs[2]['prompt'],
        'heldout_sha256':digest(ROOT/'evaluation/datasets/phase7_heldout.json'),
        'evidence':evidence,'rationale':args.rationale,'production_defaults_changed':False},indent=2),encoding='utf-8')

if __name__=='__main__': main()
