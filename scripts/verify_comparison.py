"""Real upload/comparison/persistence verification using isolated synthetic data."""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "backend"))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--integration-only",action="store_true",help="Skip regression/live HTTP probe; report that limitation explicitly")
    args=parser.parse_args()
    if not args.integration_only:
        subprocess.run([sys.executable,"scripts/verify_backend.py"],cwd=ROOT,check=True)
    from check_resources import require_resources
    require_resources()
    from fastapi.testclient import TestClient
    from app.core.config import Settings
    from app.main import create_app
    workspace=ROOT / ".cache/comparison-verification" / uuid4().hex
    settings=Settings(_env_file=None,data_dir=workspace)
    start=time.perf_counter()
    with TestClient(create_app(settings)) as client:
        def upload(path,text):
            r=client.post(path,files={"file":("synthetic-policy.txt",text.encode())})
            assert r.status_code==201,r.text
            return r.json()
        old=upload("/documents/upload","Employees must request planned leave at least 15 days in advance.")
        new=upload(f"/documents/{old['document_id']}/versions","Employees must request planned leave at least 30 days in advance.")
        body={"old_version_id":old['id'],"new_version_id":new['id']}
        responses=[]
        for semantic in (False,True):
            r=client.post(f"/documents/{old['document_id']}/compare",json={**body,"semantic":semantic})
            assert r.status_code==200,r.text
            data=r.json(); assert data['total_changes']==1 and data['meaningful_changes']==1
            c=data['changes'][0]
            assert c['old_values']==['15'] and c['new_values']==['30']
            assert 'CHANGED_DEADLINE' in c['categories']
            if semantic: assert c['semantic_similarity'] is not None
            for side,version in [('old',old),('new',new)]:
                ref=c[side]; passage=next(p for p in version['passages'] if p['identifier']==ref['passage_id'])
                assert passage['original_text'][ref['start']:ref['end']]==ref['text']
            responses.append(data)
    with TestClient(create_app(settings)) as client:
        for data in responses:
            assert client.get('/comparisons/'+data['id']).json()==data
        assert client.delete('/documents/'+old['document_id']).status_code==204
        for data in responses:
            assert client.get('/comparisons/'+data['id']).status_code==404
    output=ROOT / 'evaluation/results' / f'comparison-{workspace.name}.json'
    output.write_text(json.dumps({'integration_passed':True,'regression_and_live_http_passed':not args.integration_only,
        'real_cpu_embeddings':True,'seconds':time.perf_counter()-start,'comparisons':responses,
        'limitations':'One synthetic deadline scenario; not a quality benchmark. Persistence reopened in the same process.'},indent=2),encoding='utf-8')
    print('Comparison upload, real CPU assistance, exact provenance, restart and deletion checks passed:',output)


if __name__=='__main__':
    main()
