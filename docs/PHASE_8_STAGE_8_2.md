# Phase 8 Stage 8.2 — local production serving

**Status:** Closed on owner confirmation (2026-12-07): production navigation, refresh, existing-document access, startup and shutdown passed in ordinary non-admin PowerShell. No new Stage 8.2 JUnit or Playwright artifact was available locally, so exact test counts are not claimed. Stage 8.3 has a separate gate.

## What, why, where and how

The new `create_local_app` factory in [backend/app/main.py](../backend/app/main.py) calls the existing application factory, places its API under `/api`, and serves the existing `frontend/dist` build on the same localhost port. React navigation paths such as `/documents/123` and `/reports/123` return the built `index.html`; the browser then renders the requested page. `/api/...` remains JSON API traffic, and `/assets/...` serves only built files. Missing API paths and missing assets return 404 instead of the React page. The existing `create_app` factory still has root API paths for development and existing tests.

The [startup script](../scripts/start_changelens.ps1) now launches only Uvicorn with `create_local_app`, waits for database health, model status and the built page, then opens `http://127.0.0.1:8000/`. The [shutdown script](../scripts/stop_changelens.ps1) reuses its PID, start-time and executable checks. A state file from Stage 8.1 with a recorded frontend process can still be safely stopped. Node/Vite is needed to **build** the frontend, but no Node preview server is needed to **run** this local production mode. Nothing installs, downloads or listens beyond localhost.

This avoids a second server and its extra port/process, while preserving FastAPI's existing document, citation, security, architecture and RAM safeguards. The trade-off is that frontend source edits require a fresh `npm run build` before the local production view changes. The script rejects a missing build rather than serving partial content. For an interview: explain that one origin lets the browser call `/api` without a runtime proxy or cross-origin request, while React still needs a safe fallback for its page URLs.

## Verification in ordinary non-admin PowerShell

Use the existing Ollama app and synthetic data only. At least 3 GiB RAM and 6 GiB disk are required by the launcher; 4 GiB RAM or more is preferred. No administrator rights are needed.

```powershell
Set-Location D:\Python\changelen-ai
.\scripts\tests\test_local_runtime.ps1
.\scripts\tests\test_stop_changelens.ps1
.\.venv\Scripts\python.exe -m pytest backend\tests\test_local_deployment.py backend\tests\test_foundation.py -q -p no:cacheprovider
.\.venv\Scripts\python.exe -m pytest backend\tests evaluation\tests -q -p no:cacheprovider
Set-Location frontend
npm test
npm run build
npm run test:e2e
Set-Location ..
.\scripts\start_changelens.ps1 -NoBrowser
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8000/api/models/status
(Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/).StatusCode
(Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/documents).StatusCode
(Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/api/documents).StatusCode
.\scripts\stop_changelens.ps1
```

Expected: tests and build pass; health and database are `ok`; model status is available with `llama3.2:3b`; all three page/API status checks are 200; shutdown stops only the recorded application process and leaves Ollama available. In a browser, open `http://127.0.0.1:8000/`, navigate to Document library and Reports, refresh those pages directly, and confirm their content loads. For a baseline rollback run, use `start_changelens.ps1 -Architecture baseline` after shutdown.

If a step fails, run `stop_changelens.ps1` if a managed process is recorded, then inspect the printed `.cache/runtime/<run-id>/backend.err.log`. If port 8000 is occupied, stop its owner normally; the launcher will not stop it. If the build is missing, run `npm run build` in `frontend`. If the RAM guard rejects startup, close memory-heavy apps normally. Do not delete application data to troubleshoot deployment.

## Evidence and limits

Stage 8.1 was manually verified in ordinary non-admin PowerShell: backend/database `ok`, Ollama available with `llama3.2:3b`, frontend HTTP 200, both managed processes stopped, and Ollama retained. Stage 8.2's isolated-data live smoke in the managed runner passed health, model, React page, API route and managed shutdown on a single Python process. Static route smoke returned 200 for root, deep links and a built asset; missing API path returned 404. PowerShell syntax/identity/port checks passed 12/12 and the managed-child shutdown test passed. Pytest could not create its temporary directory under managed-runner permissions, so the full regression and production-browser check must run in ordinary PowerShell before accepting Stage 8.2.

The app remains a local portfolio prototype. The original 0.75 impact macro-F1 target was not met: development results were 0.737689 against agent-authored labels and 0.689458 against AI-assisted R1. Independent human review and fresh held-out evaluation are deferred, not passed. Findings remain advisory, and the eight-meaningful-change analysis limit remains.
