# Phase 8 Stage 8.5 — deployment regression gate

**Status:** Closed after the owner's ordinary-PowerShell rerun and inspection of the corrected Python JUnit, development and production Playwright result files, and exported report architecture. The earlier failed JUnit remains preserved. Exact counts and hashes are in [Stage 8.6's gate record](PHASE_8_STAGE_8_6.md). The historical pending instructions below describe the earlier gate and are superseded.

**Manual gate failure and correction, 2026-12-07:** The owner's Python rerun collected **302: 301 passed, 1 failed in 10.63 s**. The preserved `.cache/verification/stage85-python-manual.xml` has SHA-256 `77596D2750A850BEF22FCBCA0EFF023D07E2C374056D9880C91DAA49F5296F08`. The failing test inspected `route.path` for every `app.routes` entry, but installed FastAPI 0.165.0 uses lazy `_IncludedRouter` entries without that attribute. The test now verifies the actual development HTTP contract (`/documents` returns a JSON list; `/api/documents` is 404) while retaining the missing-production-build rejection. Both local-deployment test functions passed by direct invocation with isolated synthetic data. No application or dependency change was needed. The earlier 1.36 GiB RAM preflight refusal was respected; a later check reported 4.45 GiB. The full formal gate still needs rerunning; do not overwrite the failed JUnit.

## What and why

This gate checks that the local production package still works after the deployment changes. The existing Python suite covers parsers, comparison, retrieval, impact guards, citations, persistence and backup safeguards. The existing two Playwright tests cover a real synthetic document workflow and mobile navigation. A new **production E2E mode** runs those same browser tests against the built frontend served by one FastAPI process on `127.0.0.1:8000`, with isolated `.cache/frontend-e2e/<run-id>/data`. It starts no Vite preview server. Development E2E remains available as a separate control. These are regression and integration checks, **not** a repeat of Phase 7 AI quality evaluation.

Where: [production Playwright config](../frontend/playwright.production.config.js), [isolated backend launcher](../scripts/e2e_backend.py), [Node launcher](../scripts/start_e2e_backend.mjs), [frontend scripts](../frontend/package.json). The test-only serving flag selects the existing `create_local_app`; it does not change production architecture, model, citation checks, workspace isolation or resource guards.

## Verified so far

- Stage 8.4 closed after owner-reported offline pinned Python install, clean-copy `pip check`, CPU retrieval versions **2.15.0+cpu / 5.7.0 / 1.5.9**, **13/13** frontend units, Vite **45 modules in 1.05 s**, clean-copy portfolio startup, health/database `ok`, frontend 200, synthetic upload 201 and managed PID 6188 shutdown. The previously omitted model-status detail was explicitly checked in a second isolated clean-copy startup: `available=True`, `selected_model=llama3.2:3b`, health/database `ok`; managed shutdown and host Ollama availability were confirmed. This closes the Stage 8.4 evidence gap.
- The managed-runner full Python attempt collected **302 tests**: **269 passed, 33 temporary-directory setup errors, 0 assertion failures, 0 skips**. JUnit: `.cache/verification/stage85-python-managed.xml` SHA-256 `56F73663F81B8CF5F678ECD8DF97D25A1A2102D7406A9D97197E4D9AAF4BE9AC`; log SHA-256 `B1947F11F294C6A108549176989EEBE9C0E1EADB742234FCC69FC9D4D2860288`. This is a **failed gate**, not 302 passing tests. The affected setup errors include temporary-directory fixtures for PDF/DOCX/TXT ingestion, historical report restart and archive tests. The eight-change cap, unavailable-model handling and comparison resource-bound tests did pass in that run.
- Three format-specific ingestion test functions passed directly against an isolated synthetic workspace: TXT upload/version/duplicate/deletion, DOCX headings/table and PDF text/blank-page handling. Historical comparison/report restart across baseline and portfolio modes, four archive/safeguard test functions, and verified backup/restore passed directly in another isolated workspace. Direct invocation does not replace the full pytest gate.
- A separate real local Ollama integration passed against isolated synthetic documents: upload, versions, indexing/retrieval, comparison, impact, one exact stored-source citation, JSON/TXT report export, restart persistence and deletion. Artifact: `evaluation/results/impact-3bfadc3dd9914f269ea47b2019fd923b.json`, SHA-256 `53BA3BB8AF4CE32D2E0E5D81C06456A4789536EAAAC37CE760E2677DD0CA6F1F`; it records `portfolio_candidate`, three findings and one affected document. Its one scenario does not establish general AI accuracy or security resistance.
- Two sequential single-process production startups passed with isolated synthetic data: `portfolio_candidate` and `baseline`, each with health/database `ok`, selected available `llama3.2:3b`, root and deep-link HTTP 200, then identity-checked managed shutdown. Ollama was not stopped. Frontend units passed 13/13 in the managed runner. Vite build hit `spawn EPERM`, and the production Playwright command hit `spawn EPERM` before tests began. The same browser environment restriction means both browser modes require ordinary PowerShell.

## Complete the gate in ordinary non-admin PowerShell

Close memory-heavy apps normally until at least 4 GiB RAM is available if practical. Keep the existing Ollama app and `llama3.2:3b`; no new model or package download is needed. Ensure ports 8000 and 5173 are free. Run **sequentially** from the original project root, not the clean copy:

```powershell
Set-Location D:\Python\changelen-ai
.\.venv\Scripts\python.exe scripts\check_resources.py
if ($LASTEXITCODE -ne 0) { throw 'Resource preflight failed' }
New-Item -ItemType Directory -Force .cache\verification | Out-Null
.\.venv\Scripts\python.exe -m pytest backend\tests\test_local_deployment.py -q -p no:cacheprovider --junitxml .cache\verification\stage85-routing-fix-manual.xml
if ($LASTEXITCODE -ne 0) { throw 'Targeted deployment routing test failed' }
.\.venv\Scripts\python.exe -m pytest backend\tests evaluation\tests -q -p no:cacheprovider --junitxml .cache\verification\stage85-python-rerun-manual.xml
if ($LASTEXITCODE -ne 0) { throw 'Python regression failed; preserve the JUnit artifact' }
Set-Location frontend
npm test
if ($LASTEXITCODE -ne 0) { throw 'Frontend unit tests failed' }
npm run build
if ($LASTEXITCODE -ne 0) { throw 'Production build failed' }
npm run test:e2e
if ($LASTEXITCODE -ne 0) { throw 'Development browser workflow failed' }
npm run test:e2e:production
if ($LASTEXITCODE -ne 0) { throw 'Single-process production browser workflow failed' }
Set-Location ..
```

Expected if all pass: the Python runner collects the currently observed **302** tests, frontend units pass **13**, and each Playwright mode runs **2** tests; record actual counts rather than assuming them. The production run must complete real synthetic upload, versioning, retrieval, comparison, Ollama impact, verified citation, JSON/TXT export, deletion and mobile navigation through FastAPI's built frontend. Playwright writes run-specific JSON, screenshots and traces under ignored `.cache/frontend-e2e/<run-id>/`; report both result-directory paths and any failure artifacts. The Stage 8.3 backup/restore gate and isolated direct restart checks cover persistence and overwrite safeguards; the full Python run must also pass their regression tests.

If available RAM falls below the existing analysis guard, stop and close memory-heavy apps normally; do not lower thresholds. If Ollama is unavailable, `ollama list` and `/api/models/status` help diagnose it; automated unavailable-model tests use a mock and do not require stopping Ollama. If the browser runner fails, preserve its JSON/trace and the backend log. Do not delete application data or change model settings to pass tests.

## Limits

The original Phase 7 impact macro-F1 target **0.75** remains unmet: **0.737689** against agent-authored labels and **0.689458** against AI-assisted R1 on synthetic development data. Independent human review and a fresh held-out evaluation remain deferred. Citation validity does not by itself prove reasoning accuracy. Findings and severity remain advisory; the eight-meaningful-change limit remains. No Phase 7 quality evaluation was rerun here.
