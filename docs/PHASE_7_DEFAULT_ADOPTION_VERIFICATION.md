# Phase 7 selectable architecture verification and default activation history

**Final status:** The normal-default ordinary-PowerShell gate passed **311/311** automated tests plus a build. JUnit, Playwright and exported architecture metadata were verified. See the [final Phase 7 portfolio closeout](PHASE_7_PORTFOLIO_CLOSEOUT_FINAL.md). Earlier pending-gate language below is historical. The original 0.75 impact target remains unmet; independent review/held-out evaluation is deferred. Phase 8 is not started.

**Subsequent activation, 2026-12-05:** The owner approved normal-default activation. Code and `.env.example` now default to `portfolio_candidate`; `baseline` remains the explicit rollback. The E2E helper now follows the real application default unless explicitly overridden. Targeted checks passed, but the [post-change full PowerShell gate](../PROJECT_STATUS.md) is pending. The earlier successful 311/311 gate below is pre-activation evidence. No 30-case evaluation was repeated; the original 0.75 target remains unmet. See the [activation manifest](../evaluation/results/phase7-portfolio-adoption-verification/default_activation_manifest.json). Earlier status language below describes the prior selectable-only stage.

**Status, 2026-12-05:** Implementation, matched development evaluation and the owner's ordinary-PowerShell regression gate are complete. **Default activation and Phase 8 deployment remain unauthorized.** `CHANGELENS_ARCHITECTURE=portfolio_candidate` selects the four-part architecture for a local run. Omission, or `baseline`, keeps the existing normal behavior. Rejected experiments remain off. Independent human review and a fresh held-out evaluation remain **deferred, not passed**. The original impact macro-F1 target **≥0.75 remains unmet**.

## What changed, why, how and where

| Change | Plain-language reason and implementation |
| --- | --- |
| One validated selector | `backend/app/core/config.py` accepts exactly `baseline` or `portfolio_candidate`. This avoids accidentally turning on only some of the four measured parts. `.env.example` documents `baseline`, which remains the default. An invalid value fails configuration validation. |
| Startup wiring | `backend/app/main.py` sets Priority 4 comparison and Priority 2 hybrid, Priority 3 staged impact and the evidence-entailment gate together when the candidate is selected. It leaves injection recovery, blanket span IDs, schema retry and severity separation off. No retrieval, embedding, chunking, model, timeout or guard setting changed. |
| Report provenance | `backend/app/services/impact.py` records `architecture` in new report model metadata. A reader can tell whether a report came from baseline or the selected route. Older reports without this field remain readable. |
| Browser verification selector | `scripts/start_e2e_backend.mjs` and `scripts/e2e_backend.py` accept only a dedicated test-run architecture value. The browser test still uses an isolated synthetic data directory; production defaults are unchanged. |
| Development evaluator selector | `evaluation/phase7/run.py` and `pipeline.py` can run the actual application selector on development cases. The command refuses mixing this selector with separate evaluator experiment flags. `adoption_summary.py` audits case coverage, matched settings, complete traces, original stored-source citation offsets and both label streams. It opens development data only. |
| Compatibility and cap tests | `backend/tests/test_architecture_adoption.py` verifies mode wiring, rollback, invalid values, old comparison/report/database visibility after restart and distinct Priority 4 comparison identity. A new impact test verifies the ninth meaningful change is rejected with HTTP 413 and does not occupy the worker. A pre-existing trace test helper now waits for the worker reservation to release before submitting another job, removing a test race without changing the application guard. |

The eight-meaningful-change limit remains `CHANGELENS_IMPACT_MAX_CHANGES=8` in `backend/app/core/config.py`. `backend/app/services/impact.py` returns HTTP 413 with **“Too many meaningful changes for one bounded analysis”** when a comparison exceeds it. Priority 4 may reduce cosmetic events but does not guarantee that a short document fits. No batching or limit increase was introduced. For a portfolio demo, use small synthetic documents and show this limit honestly; documents above the cap require a separately approved bounded-batching feature.

To inspect the selected route manually **before default activation**, run the existing backend from an ordinary PowerShell window after Ollama is available:

```powershell
Set-Location 'D:\Python\changelen-ai'
$env:CHANGELENS_ARCHITECTURE='portfolio_candidate'
.\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
```

Stop it with Ctrl+C, then run `Remove-Item Env:CHANGELENS_ARCHITECTURE` in that window to restore the inherited baseline setting. For an explicit rollback check, use `$env:CHANGELENS_ARCHITECTURE='baseline'` instead. These modes use the same local storage; inspect historical reports rather than deleting or rewriting them. The production default itself remains `baseline`.

## Fresh matched development evaluation

Six sequential real-Ollama pipeline batches covered the **same 30 development cases exactly once per mode**, in 0–10/10–20/20–30 process ranges. Both used `llama3.2:3b` Q4_K_M (full installed digest `a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72`), 400/40 chunks, CPU `all-MiniLM-L6-v2`, semantic top-K 3, baseline prompt, 4096 context, temperature 0, seed 42 and unchanged guards. All separate evaluator experiment flags were false. The candidate used the new **application selector**, not manual evaluator flags. All six batches completed with complete traces and no case errors. The [machine-readable summary](../evaluation/results/phase7-portfolio-adoption-verification/summary.json) contains each run path/hash, full confusion matrix and per-class scores; [case changes](../evaluation/results/phase7-portfolio-adoption-verification/case_changes.csv) list every case. The audit script is `evaluation/phase7/adoption_summary.py`.

| Metric, 30 cases per mode | Fresh baseline | Selectable portfolio candidate |
| --- | ---: | ---: |
| Agent-authored accuracy / fixed-four-class macro-F1 | 12/30 / **0.334122** | 23/30 / **0.737689** |
| AI-assisted R1 accuracy / macro-F1 | 13/30 / **0.369281** | 23/30 / **0.689458** |
| Agent / R1 potential-impact recall | 0/4 / 0/5 | 2/4 / 1/5 |
| Agent / R1 false abstentions | 16 / 15 | 6 / 5 |
| Agent / R1 unsupported positive classifications | 1 / 1 | 0 / 0 observed |
| Agent / R1 severity agreement | 17/30 / 18/30 | 21/30 / 22/30 |
| Source-valid emitted citations | 7/7 | 17/17 |
| Raw model responses | 31 | 10 |
| Median / nearest-rank p95 workflow duration, n=30 | 9.819 / 24.918 s | 2.244 / 9.505 s |
| Minimum **sampled** available RAM | 2.769 GiB | 4.291 GiB |
| Maximum evaluator-process peak RSS | 752 MiB | 756 MiB |

Selected-route per-class **precision / recall / F1** against agent labels: DIRECT **1.000/.833/.909**, POTENTIAL **1.000/.500/.667**, NO **.857/.667/.750**, INSUFFICIENT **.455/1.000/.625**. Against AI-assisted R1: DIRECT **1.000/.833/.909**, POTENTIAL **.500/.200/.286**, NO **.857/.857/.857**, INSUFFICIENT **.545/1.000/.706**. Full baseline per-class results and both confusion matrices are in the JSON. The candidate changed 12 case classifications versus baseline: **11 improved against agent labels, 10 improved against R1, and no newly correct baseline case became incorrect**; some changed cases still disagree with labels. Do not describe these as human-validated gains.

The lower candidate latency is observed on these sequential runs, with fewer model responses; differing system load and routing prevent a stable service-level claim. Available RAM snapshots can fall below the guard **after** a valid preflight; this occurred in the baseline observations and does not imply the guard was disabled. GPU end-of-case readings were 352 MiB on a 4096 MiB RTX 3050; they are **not peak inference VRAM**. Evaluator RSS excludes Ollama. Citation checks reopened the stored SQLite chunks and version passages and verified IDs, offsets and exact excerpts; exact provenance does not prove semantic support or complete retrieval. Zero observed unsupported positives on 30 synthetic cases is not a general guarantee.

This fresh candidate score matches the three prior development repetitions but **still misses 0.75 against both label streams**. The old held-out set was not accessed or scored. No labels, historical results or original criteria were changed.

## Persistence, safeguards and verification status

An isolated direct integration check started the same synthetic SQLite data under baseline, saved a comparison and historical report, restarted under the candidate, read/exported the old report and old version, created a distinct Priority 4 comparison, then restarted baseline and read the old records again. All three direct compatibility checks passed. The normal database schema was unchanged. Security screening, exact citation/workspace/version/offset validation, localhost-only model transport, RAM/VRAM/model-size checks and single-analysis reservation remain in their original paths. The candidate's 30-case audit revalidated 17/17 emitted citations from stored source. New reports identify the selected architecture; historical reports with no such field still deserialize.

**Restricted-runner evidence (historical attempt):** 296 Python tests collected; **269 passed, 27 pytest temporary-directory setup errors**, zero assertion failures after correcting the trace-test race. The setup errors were Windows `PermissionError [WinError 5]` in the managed runner's pytest temp root. JUnit and terminal log are `.cache/verification/phase7-adoption-restricted-after-helper.xml` and `.log`; **this attempt is not a full Python pass**. Frontend units passed **13/13** in the runner. Vite build and Playwright E2E stopped at `spawn EPERM` before executing there. The earlier 306/306 ordinary-PowerShell gate predates this code change and remains historical.

**Successful ordinary-PowerShell gate, verified from local artifacts:** The user's JUnit `.cache/verification/phase7-adoption-manual.xml` records **296 Python tests, zero errors/failures/skips, 9.664-second suite time** (terminal reported 9.71 s), SHA-256 `8D96C290FC6E008AC261C4589FFB143041E537511E6397CBF6B87481D595FF54`. The latest Playwright `results.json` at `.cache/frontend-e2e/fe30b90e-1d30-4e0f-b80c-1a0aa8467007/results.json` records **2 expected, zero unexpected/skipped/flaky, 27.008 s**, SHA-256 `DB1BE10A2733D0AEE3E6D800F251807E40A739E6D52CCAA137ED690EE33AB0CF`. The real synthetic workflow took **21.209 s** and mobile **0.643 s**. Its exported `impact.json` records architecture `portfolio_candidate`, model `llama3.2:3b` and one citation-verified finding; SHA-256 `5734EE8C9E6BF3E29A3D90277312C67EB98CDF26707C72BB4AEA01C51CEEC4C5`. The user reports **13/13 frontend unit tests** and a successful **45-module Vite build in 1.05 s**; no separate machine-readable unit/build log was available. Generated build files were inspected with current timestamps and hashes in the [manual artifact record](../evaluation/results/phase7-portfolio-adoption-verification/manual_gate_artifacts.json). Total reported automated tests: **311/311**. Available RAM was 6.01 GiB and disk 166.55 GiB; the temporary architecture variable was removed. No `spawn EPERM` or pytest temp error occurred in this ordinary-PowerShell run.

The earlier expected **295** Python tests was given before adding the generalized ninth-meaningful-change cap regression test. Collection and the successful JUnit both confirm **296**: the prior 291 Python tests, four parametrized selector/compatibility tests and one cap test. This reconciles the count; it is not a missing or duplicate test.

**Reproduction commands for the completed ordinary-PowerShell gate.** The managed runner blocks pytest temp directories and child-process spawning, so future post-default-change gates should also use ordinary PowerShell. These commands change only local test artifacts, start localhost test services, use synthetic documents and the existing installed Llama; they do not install software, use paid services or change production data. From `D:\Python\changelen-ai`, with Ollama working and preferably ≥4 GiB free RAM, run sequentially:

```powershell
New-Item -ItemType Directory -Force .cache\verification | Out-Null
.\.venv\Scripts\python.exe scripts\check_resources.py
.\.venv\Scripts\python.exe -m pytest backend/tests evaluation/tests -q -p no:cacheprovider --junitxml .cache\verification\phase7-adoption-manual.xml
Set-Location frontend
npm test
npm run build
$env:CHANGELENS_E2E_ARCHITECTURE='portfolio_candidate'
npm run test:e2e
Remove-Item Env:CHANGELENS_E2E_ARCHITECTURE
Set-Location ..
```

The completed run observed **296 Python**, **13 frontend unit**, successful Vite build, **2 Playwright E2E** (311 automated tests). The E2E command starts isolated backend/frontend localhost servers and exercises real Ollama, upload, versioning, retrieval, comparison, report export and deletion. For a future run, record actual counts and artifacts rather than assuming the expected numbers. If RAM is below 3 GiB at inference (5 GiB CPU fallback), close memory-heavy apps normally and retry after the resource check; do not weaken guards. If Ollama is unavailable, confirm `ollama list` and its local app/server. If ordinary PowerShell shows a failure, retain the JUnit and Playwright trace for diagnosis. If ports 8000/5173 are occupied, stop the conflicting local process before rerunning. The suite should not run concurrently with another memory-heavy workload.

## Configuration and artifact record

The new [source/configuration manifest](../evaluation/results/phase7-portfolio-adoption-verification/source_manifest_final_v2.json) records 96 source hashes (including the trace-test helper), six dependency-lock hashes, the installed Llama digest, selector values, candidate components, rejected flags, safeguards and new artifact hashes (SHA-256 of this manifest: `01A9A41D8D8274DB8F6916F9501844027235DCE1CE7503395D342E0DB9D937AF`). An interim manifest omitted the changed trace-test helper and is preserved as a superseded local record. The final v2 manifest is **not** a held-out evaluation freeze and does not select a production default. Its result summary SHA-256 is `8239307EA46B6939EE94DD9EE4344E1C8BF812C9432CC8D8F197C6554A0FDA34`; case CSV SHA-256 is `BF1756739833297DDAA634C501D169107ABD7276F9EAD6B70ABB06AB840A2448`. The previous Phase 7 baseline, repeatability report, annotations and draft unfrozen manifest remain unchanged.

The later [manual-gate artifact record](../evaluation/results/phase7-portfolio-adoption-verification/manual_gate_artifacts.json) (SHA-256 `01606A71746D68CC75B56AB238C0815DEAB6F5BEC1E5072D2E9019D40A36670E`) adds the observed JUnit, Playwright report, selected-route exported report and generated build hashes. All 96 recorded source hashes and six dependency-lock hashes were rechecked with **zero mismatches** after the gate. It remains a verification record, not a configuration freeze.

**Adoption readiness:** The selector, all four measured components, baseline rollback, historical report/database compatibility, rejected-feature isolation and unchanged safeguards are implemented and verified. The matched development and real synthetic browser results are recorded. **No additional manual verification is required for this selectable route.** If the owner approves making it the normal default, change the default value and example configuration in a separate reviewable step, then rerun the targeted selector/rollback and ordinary-PowerShell regression/E2E gate on that new default. Until that approval, `baseline` remains the normal default. Phase 8 implementation and deployment remain unstarted.
