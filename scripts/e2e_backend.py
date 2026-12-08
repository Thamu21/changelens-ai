"""Start an isolated real backend for browser tests; never use the user's data dir."""
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
from app.core.config import Settings
from app.main import create_app, create_local_app
import uvicorn

if __name__=='__main__':
    target=Path(os.environ['CHANGELENS_E2E_DIR']).resolve()
    if not target.is_relative_to((ROOT/'.cache/frontend-e2e').resolve()):
        raise SystemExit('Refusing non-isolated browser-test data path')
    # E2E control variable is not an application setting.
    os.environ.pop('CHANGELENS_E2E_DIR',None)
    architecture=os.environ.pop('CHANGELENS_E2E_ARCHITECTURE',None)
    serving=os.environ.pop('CHANGELENS_E2E_SERVING',None)
    if architecture is not None and architecture not in {'baseline','portfolio_candidate'}:
        raise SystemExit('E2E architecture must be baseline or portfolio_candidate')
    if serving not in {None,'production'}:
        raise SystemExit('E2E serving mode must be production')
    options={'architecture':architecture} if architecture is not None else {}
    factory=create_local_app if serving=='production' else create_app
    uvicorn.run(factory(Settings(_env_file=None,data_dir=target,**options)),host='127.0.0.1',port=8000,log_level='info',access_log=False)
