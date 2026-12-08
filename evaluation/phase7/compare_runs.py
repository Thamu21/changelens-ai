"""Compare completed development evidence without tuning against held-out."""
import argparse
import json
from pathlib import Path
from .common import digest

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('results',nargs='+'); p.add_argument('--output',required=True); a=p.parse_args()
    rows=[]; dataset_hashes=set(); backend_hashes=set()
    for name in a.results:
        path=Path(name); d=json.loads(path.read_text(encoding='utf-8')); m=d['metadata']; args=m['arguments']
        if args['split']!='dev' or d['status']!='completed': raise SystemExit('Only completed development runs may guide selection')
        dataset_hashes.add(m['sha256']['evaluation/datasets/phase7_dev.json'])
        backend_hashes.add(json.dumps({k:v for k,v in m['sha256'].items() if k.startswith('backend/')},sort_keys=True))
        for key,s in d['summary'].items():
            if not key.startswith(('retrieval/','comparison/','impact/')): continue
            row={'run':path.parent.name,'results_sha256':digest(path),'component':key,'chunk_tokens':args['chunk_tokens'],'overlap':args['overlap'],
                 'context':args['context'],'n':s['n'],'median_seconds':s['seconds']['median'],'p95_seconds':s['seconds']['p95']}
            if key.startswith('retrieval/'):
                row.update(recall5=s['k=5']['recall']['mean'],precision5=s['k=5']['precision']['mean'],mrr5=s['k=5']['rr']['mean'],recall1=s['k=1']['recall']['mean'])
            if key.startswith('comparison/'): row.update(f1=s['f1'],meaning_accuracy=s['meaning_correct']['accuracy'])
            if key.startswith('impact/'): row.update(macro_f1=s['classification']['macro_f1'],classification_accuracy=s['classification']['accuracy'])
            rows.append(row)
    if len(dataset_hashes)>1: raise SystemExit('Dataset changed between experiments')
    out=Path(a.output)
    if out.exists(): raise SystemExit('Refusing to overwrite experiment comparison')
    out.write_text(json.dumps({'rows':rows,'same_backend_hashes':len(backend_hashes)==1,'automatic_selection':False,
        'interpretation':'Compare quality first. Latencies include different component scopes; no paired speedup claim. Defaults remain unchanged until explicitly implemented and regression-tested.'},indent=2),encoding='utf-8')

if __name__=='__main__': main()
