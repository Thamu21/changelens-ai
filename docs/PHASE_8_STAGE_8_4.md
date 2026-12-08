# Phase 8 Stage 8.4 — clean installation verification

**Status:** Closed on owner-reported ordinary non-admin PowerShell completion (2026-12-07): offline pinned Python install, `pip check`, CPU retrieval versions 2.15.0+cpu/5.7.0/1.5.9, 13/13 frontend units, 45-module Vite build in 1.05 s, portfolio startup, health/database `ok`, frontend 200, synthetic upload 201 and managed PID 6188 shutdown. The omitted model-status detail was explicitly verified in a second isolated clean-copy startup: `available=True`, `selected_model=llama3.2:3b`; safe shutdown left Ollama running. Earlier managed-runner blockers below are historical. Stage 8.5 has a separate gate.

## Why this check exists

A working developer directory can hide missing setup steps because it already has packages, model files and a build. Stage 8.4 tests a separate copy without `.venv`, `node_modules`, `dist`, `.env` or application `data/`. The production app uses the same `portfolio_candidate` default and `-Architecture baseline` rollback; no AI architecture or evaluation data changed.

## Actual clean-copy preparation and results

- Source-only copy: `D:\Python\changelen-ai\.cache\phase8-clean-install-6b0ab273e04c4803ad377488e1dfb094` (224 tracked source paths plus root instructions/config). The protected `.pytest_cache` in an earlier copy attempt was excluded by creating this fresh copy from source files; the earlier partial copy was left untouched. No original `data/`, `.venv`, frontend `node_modules`, build or evaluation dataset was copied.
- Host prerequisites: Python **3.13.1**, Node **22.14.0**, npm **10.9.2**, existing Ollama `llama3.2:3b`; free disk **166.54 GiB**, available RAM **3.97 GiB** at the initial check. No admin rights or paid service was used.
- Python dependency cache: all **112** artifacts in `backend/requirements-retrieval.lock` matched the SHA-256 hashes of local pip HTTP-cache wheels. The [offline wheelhouse helper](../scripts/prepare_offline_wheels.py) copied them to the clean copy's `.cache/wheelhouse-final`; all 112 filenames passed compatibility checks for this Python. **No package download occurred.** Preliminary wheelhouse attempts under the same ignored clean copy remain historical and should not be used.
- Embedding model: the existing local MiniLM files were copied, with **11 pinned files** verified against `backend/embedding-model.lock.json` hashes. Ollama's installed model is reused from the host; no model download occurred.
- Frontend: `npm ci --offline --ignore-scripts --no-audit --no-fund` succeeded from the existing local npm cache (**74 packages**). `npm test` passed **13/13** in the clean copy. Vite build was attempted but this managed runner denied esbuild child-process spawning (`spawn EPERM`).
- Python: creating a fresh venv with `--without-pip` succeeded; Python 3.13.1 runs inside it. The normal `venv`/`ensurepip` step failed because this managed runner denied writes to its temporary directory. Thus **no clean-copy Python packages were installed**, and backend startup has not been claimed. The same steps require ordinary PowerShell verification; do not relax permissions or install with admin rights.
- Existing project lock SHA-256 values: `requirements.lock` `FBF0ED1B1AFFD0A534026410D4580753194BE13683FED3EA5573C85FE93DBBA6`; `requirements-ingestion.lock` `7FC276294EDFE64396F6FCCD6948801EC4282FEF13DF6B4C1A8E313A4DFF7C18`; `requirements-retrieval.lock` `3C6DF9F3BF37E56D0679EB6A448A37CBA06E247BFD8309DC7CC39AF81A2F5E86`; embedding manifest `2FACB2AD7FCAD69004BB61D73956FFF2B7D395B096CB2E9AA27E6D34FB54B1B4`; frontend lock `E4D2B7F16A3E87C8D9F1E0F97DEFB1FC9A45155256DA357EDD5EC475A9D0F7B4`.

## Complete the gate in ordinary, non-admin PowerShell

These commands operate **only inside the separate clean copy**. They use the already prepared wheelhouse and npm cache without network downloads. Close memory-heavy programs normally if available RAM falls below 3 GiB; 4 GiB or more is preferred for Ollama inference. Start the existing Ollama Windows app first.

```powershell
$clean = 'D:\Python\changelen-ai\.cache\phase8-clean-install-6b0ab273e04c4803ad377488e1dfb094'
Set-Location $clean
python scripts\check_resources.py
if ($LASTEXITCODE -ne 0) { throw 'Resource check failed' }
python -m venv .venv
if ($LASTEXITCODE -ne 0) { throw 'Fresh Python environment failed' }
$env:PIP_NO_INDEX = '1'
try {
  .\.venv\Scripts\python.exe -m pip install --no-index --find-links .cache\wheelhouse-final --require-hashes --only-binary=:all: -r backend\requirements-retrieval.lock
  if ($LASTEXITCODE -ne 0) { throw 'Offline pinned install failed; stop before any download' }
  .\.venv\Scripts\python.exe -m pip check
  if ($LASTEXITCODE -ne 0) { throw 'Installed dependencies conflict' }
} finally { Remove-Item Env:PIP_NO_INDEX -ErrorAction SilentlyContinue }
.\.venv\Scripts\python.exe scripts\setup_retrieval.py check
if ($LASTEXITCODE -ne 0) { throw 'CPU retrieval environment check failed' }
Copy-Item .env.example .env
Set-Location frontend
npm test
if ($LASTEXITCODE -ne 0) { throw 'Frontend unit tests failed' }
npm run build
if ($LASTEXITCODE -ne 0) { throw 'Production frontend build failed' }
Set-Location ..
$previousDataDir = [Environment]::GetEnvironmentVariable('CHANGELENS_DATA_DIR','Process')
$env:CHANGELENS_DATA_DIR = '.cache\stage84-synthetic-data'
try {
  .\scripts\start_changelens.ps1 -NoBrowser
  Invoke-RestMethod http://127.0.0.1:8000/health
  Invoke-RestMethod http://127.0.0.1:8000/api/models/status
  (Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/).StatusCode
  .\.venv\Scripts\python.exe -c "import httpx; r=httpx.post('http://127.0.0.1:8000/api/documents/upload', files={'file':('clean-install.txt', b'Synthetic staff policy requires a 10 day notice.', 'text/plain')}, data={'title':'Clean install synthetic'}); print(r.status_code); r.raise_for_status()"
  if ($LASTEXITCODE -ne 0) { throw 'Synthetic clean-copy upload failed' }
} finally {
  if (Test-Path .cache\runtime\managed-processes.json) { .\scripts\stop_changelens.ps1 }
  if ($null -eq $previousDataDir) { Remove-Item Env:CHANGELENS_DATA_DIR -ErrorAction SilentlyContinue }
  else { $env:CHANGELENS_DATA_DIR = $previousDataDir }
}
```

Expected: resource check passes; pip installs only pinned cached wheels and `pip check` succeeds; retrieval check confirms CPU PyTorch, MiniLM and Chroma versions; frontend build succeeds; health and database are `ok`; model status is available with `llama3.2:3b`; page returns 200; synthetic upload returns 201; shutdown stops only the clean-copy managed application process. The clean copy's new `data/` is isolated from the existing project. Optionally restart and verify `/api/documents` lists `Clean install synthetic`, then stop again. Report actual output and any failed command before this stage is accepted.

If `python -m venv` still fails in ordinary PowerShell, report its complete error; do not change system permissions. If pip says a wheel is missing, **stop**: the command is offline and no download should be authorized implicitly. If Ollama/model is unavailable, use `ollama list` to inspect the existing host service. If Vite build fails, preserve its error. If startup fails, inspect the printed `.cache/runtime/<run-id>/backend.err.log`; run `stop_changelens.ps1` if a managed state exists. No step requires deleting or moving the original project's data.

## New-user assumptions and limits

This verification reused a local pip wheel cache, npm cache, pinned embedding files, installed Edge and the host Ollama model. A genuinely new machine lacks those assets. Its first setup may need roughly 0.4–1 GiB of Python wheels, about 90 MiB of embedding files and a roughly 2 GiB Ollama model, plus Node packages; review download size and source before starting. The scripts do not install Python, Node or Ollama system software. Native localhost is the supported deployment; no Docker, cloud, public exposure or paid API is needed.

Software setup success does not prove AI accuracy. The original Phase 7 impact macro-F1 target **0.75** remains unmet: **0.737689** agent-authored and **0.689458** AI-assisted R1 on synthetic development cases. Independent human review and fresh held-out evaluation remain deferred, not passed. The eight-meaningful-change cap and advisory nature of findings remain.
