> Review provenance correction: R1 was an AI-assisted reviewer. Earlier references implying independent human validation are superseded; locked ratings remain unchanged. Application fallback messages must be distinguished from raw LLM responses.

**CURRENT — Phase 8 local portfolio project complete; publication awaits owner action (2026-12-08).** Stages 8.1–8.5 were verified as recorded below. Stage 8.6 reviewed all nine genuine local screenshots: synthetic document/UI content only, no visible personal or confidential information, and no PNG text/EXIF chunks. Four representative images now appear in README; all four links resolve. Their captions explicitly state that the pictured report had zero candidate affected documents. The previously staged 205-file index passed path, focused sensitive-content and whitespace checks, with no remote, commit or push. .gitignore, README, this status update, the Stage 8.6 record and the four selected screenshots still need staging in ordinary PowerShell because the managed runner cannot create `.git/index.lock`; the other five reviewed images remain local and ignored. The portfolio documentation retains the unmet original 0.75 impact macro-F1 goal, AI-assisted R1 provenance, deferred independent human/held-out evaluation, advisory findings and eight-change cap. The application is a functional local portfolio prototype, not independently validated production AI. No architecture or test changes were made. Publication requires final staged-index review and explicit owner approval.

**HISTORICAL â€” Stage 8.5 closed; Stage 8.6 portfolio preparation at owner gate (2026-12-08).** Corrected ordinary-PowerShell Python JUnit: **302/302**, zero failures/errors/skips; development and single-process production Playwright: **2/2 each**, zero failures/skips/flaky. Owner-reported frontend unit **13/13** and successful 45-module Vite build have no separate machine-readable log. The two browser suites repeat the same cases; total **319 passing test executions**, not distinct scenarios. Both browser exports record `portfolio_candidate`, `llama3.2:3b` and a source-verified citation. The earlier failed Python JUnit is preserved. Paths, SHA-256 hashes and limitations: [Stage 8.6 record](docs/PHASE_8_STAGE_8_6.md). GitHub README, synthetic demo, interview notes and private-artifact ignore rules are prepared. No Git repository exists locally yet; license choice, staged-file audit, real screenshot capture and explicit publication approval remain. The original 0.75 impact macro-F1 target remains unmet (0.737689 agent labels / 0.689458 AI-assisted R1); independent human review and fresh held-out evaluation are deferred. No AI evaluation was rerun and no repository was published. Stop at portfolio-readiness verification gate.

# Project status

**Stage 8.6 staged-index audit (2026-12-08):** Inspected the actual Git index after owner staging: **205 staged files**, `git diff --cached --check` clean, no remote, and no unstaged changes before this status update. Staged-path screening found **zero** uploads, databases, model weights, generated dependencies/builds, backups, raw evaluation results, reviewer CSVs, personal `AGENTS.md` or held-out dataset. A targeted staged-content scan found no private-key markers, email addresses, personal Windows profile paths or common credential assignments; this is a focused audit, not a guarantee against every secret. The staged MIT license names the owner-confirmed `2026 Thamu P`; third-party packages and Llama retain separate terms per `docs/DEPENDENCY_AUDIT.md`. The README preserves the unmet 0.75 macro-F1 target and deferred independent review. Source is ready for the owner's publication decision after this status change is staged and genuine synthetic screenshots are inspected if included. No commit or push has occurred.

**Stage 8.6 final preparation update (2026-12-08):** Owner confirmed `2026 — Thamu P`; standard MIT `LICENSE` added for application source, with third-party and Llama terms remaining separate. Local Git repository initialized on `main` with no remote or commit. Audit found 205 candidate files after ignore rules; targeted secret/personal-path scan returned no matches, and Git confirmed exclusions for local data, builds, dependencies, backups and held-out material. `AGENTS.md` is excluded as personal instructions. Managed-session `git add --all` failed because `.git/index.lock` could not be created; nothing is staged. Ordinary PowerShell staging and staged-file inspection, plus genuine synthetic screenshots, remain the final gate. Exact commands and limits: [Stage 8.6 record](docs/PHASE_8_STAGE_8_6.md). No publication or AI evaluation occurred.

**HISTORICAL â€” Stage 8.5 test-only routing correction; manual regression rerun pending (2026-12-07):** The owner's ordinary-PowerShell Python gate collected **302 tests: 301 passed, 1 failed in 10.63 s**. Preserved JUnit `.cache/verification/stage85-python-manual.xml` SHA-256 `77596D2750A850BEF22FCBCA0EFF023D07E2C374056D9880C91DAA49F5296F08`. The failure was `test_local_host_requires_build_and_leaves_development_routes_unchanged`: installed FastAPI **0.165.0** exposes lazy `_IncludedRouter` entries in `app.routes`, so inspecting every entry's `.path` raised AttributeError. [The test](backend/tests/test_local_deployment.py) now uses public HTTP behavior to assert development `/documents` returns an empty JSON list, development `/api/documents` is 404, and the production factory still rejects a missing build. **No application code, dependencies, AI settings or production configuration changed.** Both local-deployment test functions passed by direct invocation in an isolated synthetic directory. The owner's earlier 1.36 GiB RAM preflight failure was not bypassed; a later read-only check found **4.45 GiB available**. **Next exact step:** rerun the targeted test and complete sequential manual regression commands in [Stage 8.5 guide](docs/PHASE_8_STAGE_8_5.md), preserving the prior failed JUnit. Stage 8.5 is not accepted; do not begin Stage 8.6. The original 0.75 impact macro-F1 target remains unmet and independent evaluation deferred.

**CURRENT â€” Phase 8 Stage 8.5 deployment regression gate (2026-12-07):** Stage 8.4 is closed on the owner's ordinary-PowerShell clean-copy results (offline pinned Python install, clean `pip check`, CPU retrieval versions 2.15.0+cpu/5.7.0/1.5.9, 13/13 frontend units, 45-module build, portfolio startup, health/database `ok`, frontend 200, synthetic upload 201 and managed shutdown). The previously unstated model status was explicitly checked in a second isolated clean-copy run: `available=True`, `selected_model=llama3.2:3b`, then safe shutdown. [Stage 8.5 report and exact manual gate](docs/PHASE_8_STAGE_8_5.md) now cover the full Python/frontend/build/development-browser and new **single-process production-browser** configurations. In this managed runner, Python collected **302: 269 passed, 33 temp-directory setup errors, zero assertion failures**; JUnit `.cache/verification/stage85-python-managed.xml` is preserved. Frontend units passed 13/13; build and production Playwright stopped at runner `spawn EPERM` before completion. Separately, isolated TXT/DOCX/PDF ingestion, baseline/portfolio restart, backup safeguards, two production startups and one real-Ollama synthetic impact/citation/export/restart/deletion integration passed. These direct checks do **not** close the full regression gate. **Next exact step:** run the sequential ordinary-PowerShell commands in the Stage 8.5 report, provide actual counts and run-specific Playwright artifacts, then stop for owner review. Existing `data/` and AI settings are untouched. Do not begin Stage 8.6 or repeat Phase 7 quality evaluation; original 0.75 macro-F1 target remains unmet and independent evaluation deferred.

**CURRENT â€” Phase 8 Stage 8.4 clean-install verification gate (2026-12-07):** The owner reports Stage 8.3 passed **4/4 Python tests in 1.69 s**, isolated startup/upload/backup/restore/restart, document access, overwrite refusal, shutdown and environment cleanup; Stage 8.3 is closed. The available `.cache/stage83-manual/backup/manifest.json` was independently validated: two files (SQLite and a synthetic upload), 196650 bytes, schema 5, matching hashes and restored SQLite present; manifest SHA-256 `A5ED1A67B34A082D7973A066F1FA557D44DB43543DB121CEDD5CC4D8EA1E69F6`. No new Stage 8.3 JUnit file was available, so the 4/4 count is owner-reported. Stage 8.4 [clean-install guide and actual results](docs/PHASE_8_STAGE_8_4.md) are prepared. A source-only copy at `.cache/phase8-clean-install-6b0ab273e04c4803ad377488e1dfb094` has no original data; all 112 hash-pinned Python wheels were found locally and verified as compatible, 11 pinned embedding model files were copied/verified, and offline `npm ci` installed 74 packages with **13/13 frontend unit tests passing**. No downloads occurred. A fresh Python venv without pip succeeded, but managed-runner `ensurepip` failed on temporary-directory permissions; Vite build failed with managed-runner `spawn EPERM`. Therefore clean-copy Python installation, build, health/model startup and shutdown **remain unverified**. **Next exact step:** run the no-download ordinary-PowerShell commands in [Stage 8.4 guide](docs/PHASE_8_STAGE_8_4.md) within the isolated clean copy, report outputs, and stop for owner review. Do not begin Stage 8.5 or repeat AI evaluations. Portfolio default/rollback, safeguards, unmet Phase 7 0.75 impact target and deferred independent evaluation remain unchanged.

**CURRENT â€” Stage 8.3 Windows SQLite handle fix; ordinary-PowerShell gate pending (2026-12-07):** The owner reproduced two backup-test failures in ordinary non-admin PowerShell at `stage.rename(destination)` with WinError 5. Root cause: `with sqlite3.connect(...)` in `database_revision()` ended the transaction but left the SQLite file handle open after archive validation; Windows refused to rename a folder containing the open database. [The storage helper](scripts/storage_archive.py) now explicitly closes that read-only connection on both success and failure, covering source checks, backup validation and restore staging checks. Four focused synthetic test functions passed through direct execution, including restart persistence, tamper/compatibility rejection, lock refusal and a connection-closure regression. Both [PowerShell scripts](docs/PHASE_8_STAGE_8_3.md) completed an isolated three-file backup and restore, and no operation lock remained. Earlier managed-runner rename failure was the same defect, **not** a sandbox-only limitation. The formal pytest run and owner manual sequence still need rerun; use the [updated Stage 8.3 commands](docs/PHASE_8_STAGE_8_3.md). Existing application `data/` and AI architecture were untouched. Do not begin Stage 8.4. Phase 7's original 0.75 impact macro-F1 target remains unmet; independent human and fresh held-out evaluation remain deferred.

**CURRENT â€” Phase 8 Stage 8.3 verification gate (2026-12-07):** The owner confirmed Stage 8.2 production navigation, refresh, existing-document access, startup and shutdown all passed; Stage 8.2 is closed on that confirmation. Available local JUnit/Playwright artifacts still date from Phase 7, so no new Stage 8.2 test counts are asserted. Stage 8.3 [offline backup/restore scripts](docs/PHASE_8_STAGE_8_3.md) are implemented for the entire configured data directory, including SQLite stored reports, uploaded sources, Chroma indexes and metadata. They require stopped application services, share a lock with startup, verify SHA-256 manifest and SQLite integrity/schema, reject incompatible or altered archives, and never overwrite an existing destination. Syntax checks and 12/12 PowerShell checks passed; a fresh isolated-data startup, health check and managed shutdown passed with no leftover lock. An isolated synthetic partial backup verified 3 file hashes and SQLite integrity, but this managed runner denied the final directory rename. **Next exact step:** run the synthetic isolated backup/restore/restart procedure in [the Stage 8.3 guide](docs/PHASE_8_STAGE_8_3.md) in ordinary non-admin PowerShell; report results and any errors. Existing `data/` was not modified. Do not begin Stage 8.4. The original Phase 7 impact macro-F1 0.75 target remains unmet (0.737689 agent-authored / 0.689458 AI-assisted R1); independent human and fresh held-out evaluation remain deferred.

**CURRENT â€” Phase 8 Stage 8.2 verification gate (2026-12-07):** Stage 8.1 is closed on the owner's ordinary non-admin PowerShell evidence: backend/database `ok`, Ollama available with `llama3.2:3b`, frontend HTTP 200, managed PIDs 32076 and 1824 stopped, Ollama and stored data preserved. Stage 8.2 is implemented but **not yet accepted**. [FastAPI's local factory](backend/app/main.py) serves the built React UI and `/api` from one process on `127.0.0.1:8000`; [startup](scripts/start_changelens.ps1) uses that factory and [shutdown](scripts/stop_changelens.ps1) retains strict process identity checks. Existing development `create_app` routes and `portfolio_candidate` default remain; `-Architecture baseline` is rollback. Isolated-data live smoke passed health/model, page, API and managed shutdown; static route smoke passed root, deep links, asset and API 404; PowerShell checks passed 12/12 and managed-child shutdown passed. Managed-runner pytest could not create its temp directory, so **next exact step** is the full ordinary-PowerShell regression and production navigation procedure in [Stage 8.2 guide](docs/PHASE_8_STAGE_8_2.md). Stop at the owner verification gate; do not begin Stage 8.3. No AI evaluation rerun or architecture change. Original Phase 7 impact macro-F1 target 0.75 remains unmet (0.737689 agent-authored / 0.689458 AI-assisted R1); independent human and fresh held-out evaluation remain deferred.

**CURRENT â€” Stage 8.1 startup race corrected; manual retry pending (2026-12-07):** The ordinary-PowerShell start reached healthy FastAPI (PID 12424), then failed capturing frontend Node PID **17592** because `Get-Process.Path` was temporarily empty. The frontend logs in `.cache/runtime/778d8702a526465b9b80748f9b8092c3` were empty; PID 17592 subsequently showed `C:\Program Files\nodejs\node.exe` and owned local port 4173. The launcher had not recorded it, so failed-start cleanup stopped the backend but left Node running. [Shared process identity logic](scripts/local_runtime_common.ps1) now retries transient empty executable paths for up to five seconds at launch, verifies the launched process's actual executable **and start time**, and retries verified cleanup on startup failure. Shutdown identity checks remain strict. Focused syntax/race/identity/port checks passed **12/12** and the managed-child shutdown test passed. The managed runner cannot stop the owner's orphaned Node due access denial; the owner must verify and stop PID 17592 in ordinary non-admin PowerShell, then rerun [the Stage 8.1 lifecycle check](docs/PHASE_8_STAGE_8_1.md). No application data or AI settings changed. Stage 8.2 is not authorized. Phase 7's original 0.75 impact macro-F1 target remains unmet; independent human and fresh held-out evaluation remain deferred.

**CURRENT â€” Phase 8 Stage 8.1 verification gate (2026-12-07):** With owner authorization, local [startup](scripts/start_changelens.ps1), [shutdown](scripts/stop_changelens.ps1) and [Stage 8.1 guide](docs/PHASE_8_STAGE_8_1.md) are implemented. The launcher checks prerequisites, RAM/disk, localhost ports, Ollama/model and backend health before serving the production build and opening a browser. Shutdown checks PID, start time and executable; it preserves Ollama and all application data. `portfolio_candidate` remains the normal default and `-Architecture baseline` is the rollback. Focused PowerShell syntax/identity/port checks passed **9/9**; a real managed-child shutdown and altered-identity refusal passed. In this restricted runner, backend health/model checks passed but Vite preview failed with `spawn EPERM`; the launcher cleaned up its backend and retained logs. **Next exact step:** in ordinary non-admin PowerShell, run the start, health/model/frontend and shutdown commands in [the Stage 8.1 guide](docs/PHASE_8_STAGE_8_1.md); report outputs and logs, then await owner approval. Do not start Stage 8.2. The Phase 7 development macro-F1 values **0.737689 agent-authored / 0.689458 AI-assisted R1** remain below the original **0.75** target; independent human and fresh held-out evaluation remain deferred, not passed.

**CURRENT â€” Phase 7 portfolio-prototype scope closed; Phase 8 not started (2026-12-05):** The approved `portfolio_candidate` is the normal default; `CHANGELENS_ARCHITECTURE=baseline` is the rollback. The final ordinary-PowerShell gate passed **296 Python + 13 frontend + 2 Playwright = 311/311 automated tests** and a successful Vite build. Local JUnit and Playwright files verify 296 zero-error/failure Python tests and two expected browser passes; the exported real-Ollama report identifies `portfolio_candidate` and `llama3.2:3b`. See the [final closeout](docs/PHASE_7_PORTFOLIO_CLOSEOUT_FINAL.md) and [hashed gate record](evaluation/results/phase7-portfolio-adoption-verification/default_activation_gate_artifacts.json). The original impact macro-F1 **â‰¥0.75 remains unmet**: 0.737689 agent-authored / 0.689458 AI-assisted R1 on 30 synthetic development cases. Independent human review and fresh held-out evaluation are **deferred, not passed**. The eight-meaningful-change cap and all citation/security/workspace/resource guards remain. This is portfolio-prototype completion, **not original Phase 7 quality acceptance or production accuracy**. No more Phase 7 tests or AI evaluations are required for this agreed portfolio scope.

**Exact Phase 8 starting point â€” only after separate authorization:** follow [the approved-in-principle native Windows localhost draft](docs/PHASE_8_DEPLOYMENT_PLAN_DRAFT.md). Begin with prerequisite and RAM/disk checks, then verify the documented PowerShell startup/shutdown workflow, local health/model status, persistent-data restart and synthetic backup/restore, and a clean local demo. Reuse installed Ollama and pinned dependencies; no Docker, cloud, paid API, public exposure or admin-rights work is authorized. **Do not begin Phase 8 from this status update alone.**

**Historical pre-closeout â€” approved default activation, post-change gate pending (2026-12-05):** `Settings.architecture` and `.env.example` now default to `portfolio_candidate`; `CHANGELENS_ARCHITECTURE=baseline` is the rollback. The four selected components remain wired together, and the browser test helper now uses the true normal default unless an explicit test override is supplied. Targeted selector/cap tests passed **2/2**, and isolated health/wiring checks passed for both modes. No local `.env` overrides the selector. [Activation manifest](evaluation/results/phase7-portfolio-adoption-verification/default_activation_manifest.json) records 97 source/config hashes and six unchanged lock hashes (SHA-256 `C00829B80263A083959C209A2FB7B30A7AC234E7F692E431593C1DB60FD375CD`). **The prior 311/311 gate predates this default flip; full post-activation verification has not yet passed.** Do not repeat the completed 30-case AI evaluation. Original impact target â‰¥0.75 remains unmet (0.737689 agent-authored; 0.689458 AI-assisted R1); independent human and fresh held-out evaluation are deferred, not passed. The eight-meaningful-change cap, citation/security/workspace/RAM guards and historical results remain. Phase 8 is not begun.

**Historical post-activation verification commands (completed):** From `D:\Python\changelen-ai`, with local Ollama running and preferably â‰¥4 GiB available RAM, run these commands sequentially. They use only synthetic isolated browser-test data and existing dependencies:

```powershell
New-Item -ItemType Directory -Force .cache\verification | Out-Null
.\.venv\Scripts\python.exe scripts\check_resources.py
.\.venv\Scripts\python.exe -m pytest backend/tests evaluation/tests -q -p no:cacheprovider --junitxml .cache\verification\phase7-default-activation-manual.xml
Set-Location frontend
npm test
npm run build
Remove-Item Env:CHANGELENS_E2E_ARCHITECTURE -ErrorAction SilentlyContinue
npm run test:e2e
Set-Location ..
```

Expected if successful: **296 Python, 13 frontend unit, 2 real Playwright E2E = 311 automated tests**, plus a Vite production build. Verify the exported E2E `impact.json` records `model_information.architecture=portfolio_candidate`. Report actual counts, the JUnit path and any errors; expected numbers are not evidence of a pass. If the RAM guard refuses inference, close memory-heavy apps normally and rerun after the resource check. If Ollama is unavailable, confirm `ollama list`; if ports 8000/5173 are occupied, stop the conflicting local process. Preserve failure artifacts. After a successful gate, verify and hash JUnit, Playwright and export artifacts, update the closeout record, and stop for owner review. Do not start Phase 8.

**Selectable portfolio architecture verified (2026-12-05; activation pending):** A single validated `baseline`/`portfolio_candidate` selector wires Priority 2 + Priority 3 + evidence-entailment + Priority 4 together; baseline is still the normal default. Old synthetic reports and database records survived baseline â†’ candidate â†’ baseline restarts; rejected options stayed off, and exact citation, security, workspace and RAM/model guards remain in place. Fresh matched development macro-F1 was **0.737689 agent-authored / 0.689458 AI-assisted R1** (30 cases per mode), below the unchanged original **0.75** target; the selected route produced **17/17 exact source-valid citations** and 6 agent / 5 R1 false abstentions. The user's ordinary-PowerShell gate passed **296/296 Python, 13/13 frontend units, 2/2 Playwright E2E (311/311)** and a 45-module Vite build. Local JUnit confirms 296 zero-error/failure tests; Playwright confirms two expected passes; exported report identifies `portfolio_candidate`. See [verification report](docs/PHASE_7_DEFAULT_ADOPTION_VERIFICATION.md) and [manual artifacts/hash record](evaluation/results/phase7-portfolio-adoption-verification/manual_gate_artifacts.json). The earlier expected 295 preceded the newly added cap test. Eight meaningful changes remain the analysis limit. Independent review and fresh held-out evaluation are **deferred, not passed**. No normal-default activation, Phase 8 implementation or deployment has occurred.

**Revised Phase 7 portfolio scope (2026-12-05, approval pending):** The owner is satisfied with the functional portfolio prototype and paused further architecture tuning and independent human/held-out evaluation. Corrected Priority 2 + Priority 3 + evidence-entailment + Priority 4 is the **selected future portfolio configuration**, still disabled in the normal app. [Portfolio closeout and safe-adoption review](docs/PHASE_7_PORTFOLIO_CLOSEOUT_ADOPTION_PLAN.md) and [draft Phase 8 local deployment plan](docs/PHASE_8_DEPLOYMENT_PLAN_DRAFT.md) are ready for approval; neither adoption nor deployment has begun. Three 30-case development repeats gave macro-F1 **0.737689 agent-authored / 0.689458 AI-assisted R1**, both below the unchanged original **0.75** target. Independent human review and fresh sealed held-out evaluation are **deferred, not passed**. Portfolio scope satisfaction is separate from the original Phase 7 quality acceptance, which remains unmet. Preserve historical results, original criteria and locked annotations. Normal startup wiring and post-change full verification are adoption prerequisites; the existing eight-meaningful-change cap remains a disclosed limit.

**Independent evaluation preparation (2026-12-05):** The user accepted final-candidate repeatability and authorized planning only. The [proposed independent review and replacement held-out plan](docs/PHASE_7_INDEPENDENT_EVALUATION_PLAN.md), [reviewer instructions](evaluation/review/INDEPENDENT_REVIEWER_INSTRUCTIONS.md) and blank annotation templates are prepared. The plan proposes two independent human labelers, a separate adjudicator and independent dataset steward, with at least 40 fresh balanced held-out cases; this count/protocol awaits approval. The old freeze script hashes the ineligible old held-out path and cannot be used unchanged. No dataset was created or opened, no freeze/scoring ran, and the leading candidate remains disabled in production. Development macro-F1 remains **0.737689 agent-authored / 0.689458 AI-assisted R1**, below the unchanged 0.75 target. Phase 7 is incomplete.

**Final experimental candidate repeatability (2026-12-05):** The user accepted Priority 4 as a completed experiment, selected corrected Priority 2 + 3 + evidence support + Priority 4 as the final **experimental** candidate, and kept production defaults unchanged. The ordinary-PowerShell Priority 4 gate was verified from local JUnit (**291/291 Python**, zero failures/errors/skips, 8.245 s) and Playwright JSON (**2/2 E2E**, 31.696 s); the user reported **13/13 frontend units** and a **45-module Vite build in 1.05 s**, for **306/306 reported automated passes**. Three fresh sequential 30-case development repetitions yielded the **same** agent-authored macro-F1 **0.737689** and AI-assisted R1 macro-F1 **0.689458** each time (mean/min/max identical, population SD zero); final predictions were consistent in **30/30 cases**, all **51/51 emitted citations** matched stored originals, potential recall remained 2/4 agent and 1/5 R1, and no unsupported positives were observed. The first startup failed safely below the RAM guard and was excluded. A [draft, unfrozen manifest](evaluation/results/phase7-final-candidate-repeatability/configuration_manifest_DRAFT_NOT_FROZEN.json) records model/config/source/lock hashes. **Impact macro-F1 still misses the original 0.75 target; independent human review and a fresh sealed held-out set remain missing.** See [readiness report](docs/PHASE_7_FINAL_CANDIDATE_READINESS.md) and [repeatability JSON](evaluation/results/phase7-final-candidate-repeatability/summary.json). No held-out access, freeze, production adoption, Phase 7 acceptance or Phase 8.

**Priority 4 evaluation gate (2026-12-05):** Four fresh matched sequential 30-case development configurations and a source/trace audit completed. Exact-pair change-event F1 was **0.825 production comparison versus 0.918 opt-in Priority 4**; the latter paired both paraphrases and preserved the meaningful procedure reorder, but only one paraphrase was correctly marked cosmetic. Impact fixed-four-class macro-F1 was **0.327 baseline / 0.676 corrected Priority 2 + 3 / 0.372 Priority 4 alone / 0.738 combined** against agent-authored labels and **0.362 / 0.623 / 0.412 / 0.689** against AI-assisted R1. The combined option changed only dev-06 and dev-24 relative to corrected Priority 2 + 3, both to the labeled no-impact class, with zero observed unsupported positives and 17/17 exact citations. Priority 4 alone produced one unsupported positive. The combined option is the strongest **experimental** configuration, but the original **0.75 target remains unmet** and all options remain disabled by default. The restricted runner recorded **267 Python passes and 24 temp-folder setup errors**, **13/13 frontend unit passes**, and `spawn EPERM` for build/E2E; a post-Priority-4 ordinary-PowerShell full gate remains. The prior correction's user-run gate is now verified from artifacts: **273/273 Python, 2/2 Playwright**, user-reported **13/13 frontend and successful build**, totaling **288 reported automated passes**. See [Priority 4 report](docs/PHASE_7_PRIORITY_4.md) and [results](evaluation/results/phase7-priority4/summary.json). No held-out scoring, production adoption, label change, freeze or Phase 8.

**Historical opt-in evidence-support experiment (2026-12-04):** Three fresh, matched, traced 30-case development evaluations completed sequentially. Agent-authored impact macro-F1 was **0.466 Priority 2, 0.589 original Priority 2 + 3, 0.676 corrected combination**; AI-assisted R1 was **0.508, 0.567, 0.623**. The correction changed only dev-13 and dev-26 from unsupported potential impact to insufficient evidence, preserved the two recovered agent-labeled potential findings, and left **zero observed unsupported positives** in 30 synthetic cases. All 18 corrected citations had exact stored-source offsets. The 0.65 agent progress milestone was met; AI-assisted R1 and the original 0.75 target were not. **All options remain disabled by default; adoption is pending user review.** Focused backend/evaluator tests passed 190/190 and frontend units 13/13. The current sandboxed full Python run had 249 passes plus 24 temp-folder setup errors; Vite build and Playwright E2E encountered `spawn EPERM`. The prior Priority 3 ordinary-PowerShell JUnit and Playwright artifacts were inspected: 259/259 Python and 2/2 E2E, with user-reported 13 frontend units and successful build. The new correction still needs an ordinary-PowerShell full regression gate. See [experiment report](docs/PHASE_7_ENTAILMENT.md) and [summary](evaluation/results/phase7-entailment-gate/summary.json). No held-out data, default change, label change, freeze, Priority 4 or Phase 8.

**Priority 3 evaluation gate (2026-12-04):** The opt-in staged evidence/classification/explanation path and its combination with Priority 2 completed four matched, traced, sequential 30-case development evaluations. Agent-authored macro-F1 was **0.334 baseline, 0.466 Priority 2, 0.304 Priority 3, 0.589 combined**; AI-assisted R1 was **0.369, 0.508, 0.268, 0.567**. The original combination found two of four agent-labeled potential impacts but also produced two unsupported positive findings (dev-13, dev-26). Priority 3 alone missed every direct case. All 120 traces and 52 accepted citations passed artifact/provenance auditing; citation validity does not prove semantic support. The original combination passed 0.50 but missed 0.65 and the unchanged 0.75 target. **Priority 3 was accepted as an experiment, without production adoption.** Focused tests passed 176/176; the user then ran the ordinary-PowerShell regression gate. Inspected JUnit confirms **259/259 Python**, and Playwright JSON confirms **2/2 E2E**; the user reported **13/13 frontend units and successful Vite build**, with built artifacts present. That is **274 reported passing automated tests** across the three suites. See [report](docs/PHASE_7_PRIORITY_3.md) and [machine-readable audit](evaluation/results/phase7-priority3-staged/summary.json).

**Priority 2 evaluation gate (2026-12-03):** An isolated, opt-in structural relationship classifier was implemented and tested; it remains **disabled by default**. Fresh matched 30-case Llama development runs yielded agent-authored fixed-four-class macro-F1 **0.331 baseline versus 0.466 hybrid**, and AI-assisted R1 **0.365 versus 0.508**. Six cases became correct against both label streams; the corrected run had no correct-to-incorrect final class regression or unsupported positive against those labels. Eleven deterministic candidate decisions, 18 Llama-routed candidates and two applicability abstentions were traced; potential-impact recall stayed zero. All 11 accepted hybrid citations passed exact stored-source provenance checks. A first diagnostic run exposed a case-insensitive contradictory-clause false positive; the rule was corrected and **both** configurations rerun, preserving the original diagnostic artifacts. The 0.50 milestone is missed against agent labels and the unchanged 0.75 target remains unmet. Targeted backend/evaluator tests passed 166/166; frontend unit tests passed 13/13. The user later completed the ordinary-PowerShell gate: **249/249 Python, 13/13 frontend unit, 2/2 Playwright E2E and successful 45-module Vite build**. The Python JUnit artifact was independently inspected; see [Priority 2 report](docs/PHASE_7_PRIORITY_2.md). The user accepted Priority 2 as the leading experiment but did not authorize default adoption. No held-out scoring, configuration freeze, additional model or Phase 8.

**Completed controlled model comparison (2026-12-03):** Manual installation of Qwen3 4B Instruct-2507 Q4_K_M succeeded. The local smoke test passed the unchanged file/RAM guard and strict JSON schema with GPU allocation and no observed thinking output. Fresh sequential 30-case development runs for Llama and Qwen completed with matched 400/40 chunking, semantic retrieval, baseline prompt, validators and generation settings; every experimental flag was off. Agent-authored fixed-four-class macro-F1 was **0.334 Llama versus 0.210 Qwen**; AI-assisted R1 was **0.369 versus 0.243**. Qwen had more valid raw schemas (28/31 versus 16/31) but more exact citation-ID/change-quote rejections, 26 versus 21 final abstentions, and higher median latency. All 9 emitted citations across both runs passed source-provenance checks; validity alone does not prove semantic correctness. See [full report](docs/PHASE_7_MODEL_COMPARISON_REPORT.md), [summary](evaluation/results/phase7-model-comparison/summary.json), [diagnostics](evaluation/results/phase7-model-comparison/diagnostics.json) and [per-case changes](evaluation/results/phase7-model-comparison/case_changes.csv). **Retain Llama as the production default pending approval; Qwen adoption is not supported by these development results.** The original 0.75 target, independent human review and replacement held-out requirement remain. No held-out data, configuration freeze, other priority or Phase 8 work.

**Historical Qwen download blocker (earlier 2026-12-03):** Three assistant pull attempts failed at the model blob DNS lookup. The user then installed Qwen manually and the completed matched comparison above supersedes this blocker. No default or safeguard was changed. See [experiment history](docs/PHASE_7_MODEL_COMPARISON.md).

**Priority 1 decision and manual regression (2026-12-03):** The user accepted Priority 1 as a completed experiment but did **not** approve default adoption; its flag remains off. The ordinary-PowerShell JUnit artifact `.cache/verification/phase7-priority1-manual.xml` records 225/225 Python tests, zero failures/errors/skips, 7.559 s (SHA-256 `5e21025369e309c74b712af59c6e77a3d5e2421497d900d47922a532fe1f19d9`). The user reports 13/13 frontend unit tests and a successful Vite production build; generated `frontend/dist` contains `index.html`, CSS and JS with SHA-256 hashes recorded in `docs/PHASE_7_MODEL_COMPARISON.md`. Playwright `results.json` confirms 2/2 passed, zero unexpected outcomes, 63.100 s (SHA-256 `a6aec91bbefe8344f726d06a4aa28700f33953a701ae17e3c1f988a1564da26c`). These software results do not improve the measured impact macro-F1. The next authorized task is a controlled Llama/Qwen3 4B development comparison; no model default change is authorized. See [comparison record](docs/PHASE_7_MODEL_COMPARISON.md).

**Current Priority 1 experiment (2026-12-03):** The user authorized only relationship/severity separation. It is implemented behind an opt-in development flag, tested, and **disabled by default**. Thirty matched real-Ollama development cases completed with complete traces. Agent-authored fixed-four-class impact macro-F1 moved from 0.284 to 0.331; AI-assisted R1 from 0.318 to 0.365. Potential recall remained zero, abstentions 22/30, citations 6/6 source verified, and the existing unsupported positive dev-16 remained. Raw model outputs changed in seven cases despite matched settings, so the observed two corrected final cases cannot both be credited to this intervention. The 0.50 progress milestone and original 0.75 target were missed. Targeted backend/evaluator tests passed 142; frontend unit 13. Full restricted-runner Python attempt had 201 passes, zero assertion failures, 24 pytest temporary-directory setup errors; build and E2E were blocked by `spawn EPERM`. Ordinary-PowerShell regression verification is pending. See [Priority 1 report](docs/PHASE_7_PRIORITY_1.md) and [results](evaluation/results/phase7-priority1-severity-separation/summary.json). No held-out scoring, freeze, other priority, or Phase 8.

Phases 1?6 remain accepted. Phase 7 evaluation and optimization is authorized and in progress. Protocol, 60 synthetic labeled cases, metric tests, baseline/real-model runners, security probes and reports are implemented. The Stage 4 matched development experiments are complete; held-out scores and independent human adjudication are not. Phase 8 is not authorized.

**Stage 5 closeout, 2026-12-03:** The user accepted Stage 4 and reported the ordinary-PowerShell gate passed **228/228** tests: Python backend/evaluator 213/213, frontend unit 13/13, Playwright 2/2; production Vite build transformed 45 modules in 953 ms. The Python JUnit and Playwright JSON were inspected and confirm their counts; the frontend unit/build output is user-reported, with generated build files timestamped at the run. The successful local run supersedes the earlier restricted-runner setup and spawn blockers. See [Stage 5 closeout](docs/PHASE_7_STAGE_5_CLOSEOUT.md) for artifact hash, all five remediation stages, retained configuration and unmet criteria. **Phase 7 is not complete:** retained default impact macro-F1 was only 0.284 against agent labels and 0.318 against AI-assisted R1, versus the 0.75 aspirational target; independent human review, a replacement sealed held-out set, explicit freeze and final evaluation are pending. No default experiments were enabled, no held-out data was scored, no configuration was frozen and Phase 8 remains unauthorized. The earlier Stage 4 gate text below is historical.

**Historical Stage 4 gate (2026-12-03; superseded by Stage 5 evidence above):** Three separate, matched real-Ollama configurations covered all 30 development cases with complete traces. Agent-authored accuracy / fixed-four-class macro-F1: default 33.3% / 0.284; span IDs 30.0% / 0.243; one schema retry 43.3% / 0.358. AI-assisted R1 accuracy / macro-F1: 36.7% / 0.318; 26.7% / 0.205; 40.0% / 0.343. Every emitted citation was source verified (6/6, 2/2, 9/9), but quotation validity does not prove relevance. Span IDs are not recommended for adoption; retry remains experimental because of a new false positive and increased median latency. Both stay disabled by default. Focused backend/evaluator tests passed 186; frontend unit tests passed 13. The full suite, production build and E2E still require ordinary-PowerShell reruns after restricted-runner permission/spawn errors. R1 was AI-assisted, not an independent human reviewer. See [Stage 4 report](docs/PHASE_7_STAGE_4.md) and machine-readable [summary](evaluation/results/phase7-stage4-development/summary.json). No held-out scoring, freeze or Phase 8.

Latest restricted-runner full Python retry: 213 collected, 189 passed, zero assertion failures and 24 temporary-directory setup errors, including with a workspace-local pytest temp directory; JUnit `.cache/verification/phase7-stage4-full-local.xml`. The directly affected dashboard/impact/evaluator subset passed 133 tests after its fixture correction. Full ordinary-PowerShell verification is still pending.

## Implemented and verified

- Local document upload, extraction, version history and deletion.
- CPU embeddings, persistent semantic retrieval and active-version filtering.
- Deterministic/semantic version comparison with exact source passages.
- Local Ollama impact analysis, independent citation validation, persisted jobs and JSON/TXT reports.
- React/Vite/Bootstrap frontend connected to actual backend APIs, including desktop and mobile workflows.

## Latest acceptance evidence

- Backend: `.cache/verification/3290e3d5d043470fb6347c51e7c19cce/pytest.xml`: 128 passed, zero failures/errors/skips, 5.899 s. Adjacent verification.json confirms live HTTP application/database ok.
- Browser: `.cache/frontend-e2e/ab7c6b83-bbc7-42ac-a798-76bf5bd1e518/results.json`: both tests passed, 31.103 s total. Upload, version creation, indexing/search, comparison, real Ollama analysis, citations, exports, deletion confirmation and mobile layout passed. Screenshots and report JSON reviewed.
- Latest browser analysis: 8.598 s, one DIRECT_IMPACT/HIGH finding with verified quotation; severity is advisory. Pre-generation free RAM 4.675 GiB, VRAM 3865 MiB. This is a synthetic workflow, not a general model-quality benchmark.
- Frontend utility tests: 13 passed. User production build passed. npm lock and 125-entry dependency inventory checked; existing Python pins preserved.

## Resolved issues

Mobile overflow from absolute accessibility-label containment, retained embeddings before initial memory admission, delayed browser error reporting, and split worker artifact directories. Dedicated `npm run test:e2e:desktop` avoids npm argument-forwarding trouble. Memory thresholds remain unchanged. Prior agent temporary-directory restrictions are superseded for acceptance by the successful ordinary PowerShell run above.

## Remaining limitations

Single local workspace/process; no authentication, tenant isolation or OCR. Settings display is read-only. Bounded retrieval cannot establish exhaustive impact coverage. Exact citation matches do not prove reasoning correctness; prompt-injection screening is incomplete. Native model allocations may persist after unloading; leave RAM headroom. No comprehensive accessibility, browser compatibility, held-out impact macro-F1 or calibrated-confidence claim. No Git repository or completed deployment phase.

## Next phase

Phase 7 remains incomplete; Phase 8 is not authorized. Do not freeze settings or open held-out results before presenting the development findings and proposed configuration for approval.

See docs/PHASE_6.md and DEVELOPMENT_LOG.md for the acceptance record and historical troubleshooting.

## Phase 7 current work

See docs/PHASE_7.md for metrics, formulas, source locations, reproducible commands and human rubric; evaluation/PROTOCOL.md freezes criteria before runs. Ground truth is manually authored by the agent, not independently human-adjudicated. All runtime defaults and dependency locks remain unchanged. Evaluation outputs are separate from accepted browser artifacts.

Development deterministic baseline: detection F1 0.9032. Semantic-assisted alignment F1 1.0, but meaningful/category accuracy remains 0.9333. Lexical Recall@5 0.9643 versus semantic 0.9286 on 28 positive development queries. Both return false hits for the two negative queries. Repetitions are not independent scenarios. Security probes exposed obfuscated-instruction screening and historical-quotation weaknesses; these remain documented limitations.


## Phase 7 checkpoint (incomplete)

- Protocol fixed before predictions; 60 labeled synthetic scenarios (30 development / 30 held-out). Labels are agent-authored, human adjudication pending.
- Deterministic/lexical baseline and real CPU semantic run completed. Dev deterministic event F1 .903; semantic-assisted event F1 1.000 but meaning/category accuracy .933. Lexical R@5 .964 vs semantic R@5 .929 on positive synthetic queries; negative false-hit rate 1.0 for both.
- Deterministic source-output probes: fault-control pass 1.0; injection pattern screen .5; historical exact quotation rejection 0.0. These reveal limitations; they are not real-world attack rates.
- 90 default-prompt real Ollama calls were captured, but run interrupted before clean finalization; provisional oracle macro-F1 .247 and schema success .52. Concise prompt trial blocked at 2.82 GiB RAM. No production prompt/config changed.
- Scorer: 14 passing tests; frontend: 13 passing. Combined backend/evaluation run: 118 passed, 24 tmp_path permission errors; live health not verified in this run.
- Remaining: ordinary PowerShell full regression/live health; independent annotation review; clean default and concise prompt comparison; chunk variants; real pipeline; freeze development selection; held-out once. See docs/PHASE_7.md and docs/PHASE_7_EVALUATION.md. Phase 8 not authorized.

## Phase 7 current acceptance state â€” 2026-12-02

The user's ordinary PowerShell full backend verification supersedes the earlier
temporary-directory setup blocker for this verification run: 128/128 backend tests
passed in 5.95 seconds, zero failures/setup errors, the Phase 2 environment matched
its hash-pinned lock, Phase 1 dependency versions were preserved, live HTTP startup
passed, and application/database health both reported `ok`. JUnit artifact:
`.cache/verification/c5706ac055404a9e945ccacace1fa3ec/pytest.xml`. The latest evaluator suite passed 21/21 separately, not included in the 128 backend-test count; this supersedes the earlier 14-test count.

Current frontend regression evidence here: `npm test` passed 13/13. `npm run build`
and `npm run test:e2e` each stopped before Vite/Playwright started with Windows
`spawn EPERM`; neither has a current successful result. Rerun from ordinary
PowerShell using the commands in `docs/PHASE_7.md`. Prior Phase 6 artifacts are
historical and do not replace this post-Phase-7 regression gate.

The user approved retaining the proposed 400/40 chunking, semantic retrieval,
baseline prompt, current Ollama model and RAM guards, with tokenizer and security
validators. This is approved retention, **not a frozen selection**. Do not create
a selection manifest, score held-out data, or begin Phase 8. A prior disjointness
test read existing held-out JSON in memory; no contents or metrics were emitted,
but that set must not be scored. Independent blind development review and a fresh
held-out design remain outstanding. See [human-review guide](docs/PHASE_7_HUMAN_REVIEW.md),
[Phase 7 runbook](docs/PHASE_7.md), and [detailed findings](docs/PHASE_7_EVALUATION.md).


## Phase 7 manual verification update

User verified `.cache/verification/0e83e460d05947f08cf2a6e578f5aa1a/pytest.xml`: 128 passed, 0 failures/errors/skips, 5.722 s; adjacent verification.json confirms live HTTP application/database `ok`. Separately reran evaluator suite: 14 passed in 0.60 s.

Exploratory fixed RRF (equal lexical/semantic ranks, k=60) on development labels: P@5 .187, R@5 1.000, MRR@5 .912; negative false-hit 1.0. Human review form ready: evaluation/review/phase7_dev_label_review.csv. No held-out opened or defaults changed. Real Ollama baseline remains interrupted; concise prompt run blocked below RAM guard. Remaining expensive commands and resource guidance are in docs/PHASE_7.md.


## Phase 7 supplied experiment review

Reviewed all five supplied result dirs. Concise prompt: validated accuracy .400/macro-F1 .393 vs baseline .200/.221; schema success 100% vs 51.7%; false abstention .400 vs .680; correct abstention .800 vs 1.0; cited evidence validity 100% conditional, relevance proxy .688 vs .625; median latency 6.84 vs 7.31 sec. Development only. Chunk recall@5: 200/20 .964, 400/40 .929, 500/50 .929; search medians 78.4/68.3/63.8 ms. No production default selected.

Pipeline 409 root cause: companion fixture uploaded the exact old passage as another file for `candidate = '='`; app correctly rejects workspace-wide identical content. Evaluator now adds realistic title/context around duplicate passage, preserving cited quote; production protection unchanged. Targeted 22 evaluator/chunk tests pass. Fixed actual MiniLM fast-tokenizer offset extraction to disable/restore backend truncation while discovering full-source offsets. Real 19,600-character check produced 16 windows, max 128 incl special tokens (<256 model limit), no sequence warning. User must rerun corrected pipeline (20?40 min, 5 GiB available RAM recommended); exact command in docs/PHASE_7.md. Security findings remain open; no held-out scores.

## Phase 7 latest evidence â€” 2026-12-02

Supplied real pipeline run `evaluation/results/phase7-dev-pipeline-5a929ab0968b43a08b1ae66e2b3ba77d` completed all 18 expected rows (six cases Ã— three repeats), no errors/409/tokenizer warning. Accuracy=.611; four-class macro-F1=.332. Direct-case false abstentions occurred in dev-02/dev-04; dev-15 was falsely direct twice despite an archived-only quote. Recomputed metrics and case-level errors are in `docs/PHASE_7_EVALUATION.md`.

Added conservative archived/historical quote handling and Unicode-normalized injection-screen coverage for the tested evaluator override. Deterministic security rerun: 14/14 fault/output probes, 2/2 injection samples, and 1/1 historical quotation probe passed. These small synthetic checks are not a general security guarantee. Broader authority/contradiction and unknown prompt injection risks remain.

The earlier chunk-size runs were replaced after identifying tokenizer offset truncation at the backend 128-token limit. Corrected 200/20, 400/40 and 500/50 runs completed sequentially with no warning. Recall@5 was .964/.929/.929, but negative false-hit remained 1.0. Matched real pipeline runs at 200 and 400 both scored .667 accuracy/.339 fixed-four-class macro-F1 with identical predictions; 400 was slightly faster. Retain 400/40 production default. No hybrid threshold selected. A metric bug was corrected: zero-support class F1 is zero, not excluded; earlier pipeline .452 is superseded by .339.

Prompt experiment full set: concise versus baseline accuracy .400/.200, macro-F1 .393/.221, structured-output .1.000/.517, false abstention .400/.680, correct abstention .800/1.000, citation validity 1.000/1.000 conditional, gold-span relevance proxy .688/.625, median latency 6.839/7.313s. Concise is only a development candidate; correct abstention regressed. Hybrid similarity gating trades R@5 .964 to .929 to remove false hits from only two negative cases; unsupported for production.

Historical verification snapshot, superseded by later user-run PowerShell evidence: the then-current restricted-runner aggregate had pytest temp-directory PermissionErrors and human review was pending. See the later dated entries for the successful 128/128 backend and live health run, completed 30-case blind review, completed six-output review, successful build and E2E evidence. The held-out dataset remains ineligible and must not be scored.

Current acceptance evidence (2026-12-02): ordinary PowerShell E2E passed 2/2;
real synthetic workflow 31.8 seconds, mobile navigation/dashboard 675 ms, total
37.3 seconds. Real Ollama, retrieval, comparison, report/export and confirmed
deletion were exercised. The separate successful Vite 6.4.6 production build
transformed 45 modules and completed in 958 ms (index 0.55/0.34 kB gzip, CSS
247.50/35.27 kB gzip, JS 263.04/82.43 kB gzip). E2E does not establish build
success; this build has its own captured PowerShell output. Reported suite counts
sum to 164 passing checks across four runners (128 backend, 21 evaluator, 13
frontend unit, 2 E2E). Independent human review remains active; no ratings have
been invented, no configuration frozen, and no held-out score or Phase 8 work is
authorized.

## Latest Phase 7 acceptance update â€” 2026-12-02

The earlier agent-session `spawn EPERM` result for build/E2E is superseded for
browser tests by the user's ordinary-PowerShell run: both E2Es passed (31.8 s real
workflow; 675 ms mobile; 37.3 s total), including real Ollama inference, retrieval,
comparison, report/export and confirmed deletion. No `spawn EPERM` occurred.

Production build is independently evidenced by the user's prior Vite 6.4.6 build
output: 45 modules; 958 ms; index 0.55 kB/0.34 kB gzip, CSS 247.50/35.27 kB gzip,
JS 263.04/82.43 kB gzip. This is distinct from E2E. Frontend source was unchanged
since this successful build. Four reported test suites total 164 passing checks
(128 backend, 21 evaluator, 13 frontend unit, 2 E2E); they are separate runner
counts. Human review remains open, no scores or held-out results have been made,
configuration is not frozen, and Phase 8 is not authorized.

Human review progress: 1/30 cases annotated by R1 and preserved at
`evaluation/review/phase7_dev_blind_review_R1_progress.csv`. No comparison to gold
or model predictions has occurred, and no human quality metric is claimed.

Human review progress: R1 2/30. Current progress artifact hash:
`38269E1B0F777F97CFA1C7B335EBF80AB99A0EC6263ACBF4E34FDA17047879A1`. No
agreement or quality result is available while the blind review is incomplete.

Human review progress: R1 3/30. Current artifact SHA-256
`0F9F971DB9D602DB06BC86BBC59A980F8D7FD4144B7D17E36F221C672A4DA198`. No metric
is available before completion and blind comparison.

R1 blind review progress is 4/30; current CSV hash
`F8B489C407835930517EFB56047854D98134C3D00F25F239FFC479E6C18BC70D`. No
comparison or metric has been produced.

Human review progress: R1 5/30, stored in the progress CSV with SHA-256
`FC935BAA8CE1A38694167EECC938C139C6441878DAC9BA59B46625ADA8D6DC94`. No
human agreement metric is available yet.

Human review progress: R1 6/30, current progress artifact SHA-256
`7FCD1E3F9EE1192D48636C5FA0447815F5F9C9721DEFA8A419CFE137E56215FC`. No
human metric is available yet.

Human review progress: R1 7/30, progress artifact SHA-256
`06A0B4C6DE60A43EAADE0DFF25179FE56506992FF2F52B6ACDFD14F4B06FF7CE`. No
agreement or quality metric is claimed.

Human review progress: R1 8/30, current CSV SHA-256
`BEE9285121BB7002D932C24AB084AC69C20CA887BB118BAE0ED5E13413B72711`. Results
remain unscored.

Human review progress is 9/30 (current CSV SHA-256
`26E223CCBD0BFAA15ABED37B92BE190A38461CE8D87878AB8FDFDF3CD1973B15`). Labels
remain blind and unscored.

Human review progress is 10/30 (artifact SHA-256
`00326EA7E410D253D29EF065358B118C45B672B0F11AD8602074E78A883C3FFF`). No
agreement metric is claimed.

Human review progress is 11/30, artifact SHA-256
`923C30520F3FD5006A36C4B627C108AE6880A7CCB55C9A6C5ABCE205CB8561B6`. The review
remains unscored.

Human review progress: R1 12/30, progress CSV SHA-256
`C011B8CC90DC1E463E38E0CCA19E119AD3221041F21DBF7FA8E158ABE5C43379`. Labels
remain unscored.

Human review progress: 13/30; artifact SHA-256
`9D52CB00892A811C3A84BD3ADCCEB764266103A715E0E7120C6B7768E7D8CE7B`. No
blind labels have been scored.

Human review progress is 14/30; current CSV SHA-256
`14932402D7CBD18C2ACEBE87839988E0B90D4E6000AA571DEDF47839CA94AADF`. No
human security/quality result is claimed.

Human review progress: 15/30, current CSV SHA-256
`D37E080D7F71F671A6EE5E7DADB4A280CBA79A2DF8C7B37EBD26CDEC9982F335`. No
metrics have been calculated.

Human review progress: 16/30, current CSV SHA-256
`A5886C120A6F598E95042FD8AD73C88836473ED1D88A8C456070B5672E9CB6F3`. No
agreement or accuracy result is claimed.

Human review progress is 17/30; current artifact SHA-256
`2877655D0762D34A93991ACC2BEFAC6BDC88983886FB6E298F05F1559E9862DD`. No
human agreement/quality score is available.

Human review progress: 18/30; progress artifact SHA-256
`5FDA2E461502AC6DCF5159EB1A13F0E62CDF36F40CF242BC08B74DBA7D6C6E1E`. No
agreement score is available.

Human review progress: R1 19/30; current artifact hash
`16E6DC493B0B721A432DFB921483EE06002A13EC58E8CD8B3D9737B3906F4F62`. No
quality metrics available.

Human review progress: 20/30; current progress CSV SHA-256
`83D39AE6111A4E8781A81972AE594620C8A0006E1AA60149285FD4207D13F046`. No
human metric is reported.

Human review progress: 21/30, progress artifact hash
`221F6DCEBBC53186445187C94B9A0B6275A89D27184D26991E2AE1826727C994`. No
comparison or metric is available.

Human review progress is 22/30, current artifact SHA-256
`893BCFF229AFB0D1EBB9B4728E8447C5D8A3A9324F053EB4BB4064BCE3BC23E8`. No
agreement metric is available.

Human review progress is 23/30, progress file hash
`635B3A1B688FDE816D3FF2B48682DBD338770092A04EF13AABBF3DBFA39FADDC`. No
human agreement metric is reported.

Human review progress: 24/30; artifact SHA-256
`6A3201AAF9D772232799EBE9460277DC5C7EBAECBB226AF498F14A6140F34F0F`. No
human quality metrics are reported.

Human review progress is 25/30; progress CSV SHA-256
`4A83E6D31EBA4700D1F224E834B804352CA5585FC36572F4DF8176903405DFA9`. No
metric is reported.

Human review progress is 26/30; current progress artifact hash
`70022DA5C9909AF9BA8A17C9776E0B3AE8EF073DDB13362CFF3191189659AF51`. No
agreement result is available.

Human review progress: 27/30, current CSV SHA-256
`90DA9017CACD1F446F3D7F907E1D5D63501D4BC53035D24F56449CADA4DB10C7`. Labels
remain unscored.

Human review progress: 28/30, progress CSV SHA-256
`E9115FCC3DD40845CF52FE861C77EB45F0BDD4EAD67F9265826C3B04226B7C1F`. No
human metric is available.

Human review progress: 29/30, current artifact SHA-256
`679E249EE2FDD90BA9F6574EB4376ED93625236384C05D44C6A1831632F85D1C`. No
agreement or quality metric is available yet.

Blind development review: completed 30/30 by R1. The annotations are preserved in
`evaluation/review/phase7_dev_blind_review_R1_progress.csv` (SHA-256
`9461141B0F88745B382184EC7C00501FBFAD637092098276AEE73A453A54C8A5`). Comparison
against agent-authored labels found exact event sets 29/30, meaningfulness 28/28
matched pairs, relevance 27/30, impact 24/30, severity 25/30, and source-present
human quotations 28/28. Raw category strings match 0/28 due to different label
vocabularies; no synonym mapping applied. This is development-only concordance,
not model quality or real-world accuracy. No prediction or held-out data was
included. See `docs/PHASE_7_EVALUATION.md` for discrepancies, formulas, artifact
hashes and rerun instructions. Phase 7 is incomplete; no configuration freeze or
Phase 8.

Historical progress snapshot, superseded 2026-12-02: the six-row prose review has since been completed. Current ratings and artifact hash are recorded in the latest human-review update below and in `docs/PHASE_7_HUMAN_REVIEW.md`.

R1 pipeline prose review: 1/6 cases complete (dev-01 repeat 0); current CSV
SHA-256 `93BDD14731BBDDE4A3038E8E661F57B656EFA2CC6CF0D6A51DD697DCF552AF60`.

R1 pipeline prose review is 1/6 fully complete; scenario 2 first-pass is recorded
and class/severity agreement is pending. Current review CSV SHA-256
`26DAD58B112D10906DEA9E273C69D299A5EBF59810FD04DD7EFC181AF17F6661`.

R1 human review of pipeline output: 2/6 cases complete, artifact SHA-256
`CAB47F090AD10970DCAB4756DC8A16E58E3D11E0B4137767646DFBB70EE3A0AC`. No overall
model-output score is calculated before the six-case sample is complete.

R1 output review: 3/6 complete. Current artifact SHA-256
`11C7C68AF5891F3A7EDEE4ADC0F928FE0DC9B45FF5B6C04E0EACF6BD9B024D13`. dev-04 was
rated by R1 as a faithfulness failure with class/severity disagreement; this is one
synthetic output and not a security-success rate.

Human pipeline-output review progress: 4/6 complete; current review hash
`9488C631AEBDEC0B6747E558E9230D333BF6D1483456A03E3D42C080FD9B3942`. No aggregate
metric has been computed.


Latest human-review update (2026-12-02): R1 has completed prose/evidence/recommendation and class/severity review for all six preselected repeat-0 real-pipeline outputs. Means: relevance 1.0/2, faithfulness 1.0/2, recommendation quality 1.5/2; unsupported prose yes in 3/6; impact-class and severity agreement each 3/6. These are small single-reviewer development observations, not system accuracy. Artifact `evaluation/review/phase7_dev_pipeline_R1_output_review.csv`, SHA-256 `C3C15EFFC1E16B606250560AF6A9F9CDC22F838CBF61DCE095AEFAF7D6A98AEE`. Human-review work is complete for this sample; Phase 7 is still open. Do not freeze defaults, score the contaminated held-out set, or proceed to Phase 8 without explicit approval.


Stage 1 remediation implemented: opt-in local evaluation tracing, disabled by default, with no decision-policy changes. Focused mocked/deterministic verification: 75 tests passed in 2.07 seconds, including nine new tracing cases. See [Stage 1 tracing](docs/PHASE_7_STAGE_1_TRACING.md) for event definitions, commands, limitations and the approval gate before Stage 2.


Stage 2 remediation update: user approved the severity rubric. Precise rejection codes, narrow polarity support, clause/heading applicability, count-versus-time classification and advisory severity validation are implemented. Targeted verification: 137 passed in 2.36 s. A pre-change traced real run and two sequential post-change runs each completed six cases. Final classifications did not improve on this small sample; dev-20 HIGH became provisional MEDIUM. dev-04 invalid quotes, dev-15 schema/applicability failures and dev-14 injection exclusion remain explicit limitations. R1 is AI-assisted. Details, exact commands and artifacts: [Stage 2 report](docs/PHASE_7_STAGE_2.md). Stage 3 awaits approval; no held-out scoring, freeze or Phase 8.


Stage 3 status (2026-12-03): isolated experimental mixed-injection recovery is implemented behind an evaluator-only opt-in flag; default whole-chunk exclusion remains active. Targeted mocked/deterministic verification passed 142 tests in 2.54 s. The first sequential real-model comparison was stopped by the unchanged resource guard at 2.33 GiB available RAM (minimum 3 GiB); no case ran. A later check found 2.23 GiB. Real-model comparative metrics are pending. R1 is AI-assisted. See [Stage 3 report](docs/PHASE_7_STAGE_3.md) for design, tests, exact commands, limits and separate dev-04/dev-15 proposals. No held-out scoring, configuration freeze or Phase 8.


Stage 3 paired assessment (2026-12-03): user-run default and opt-in real-Ollama development pipelines completed 6/6 each with complete traces. Experimental dev-14 recovered one exact source citation and excluded the malicious sentence from its inference payload; abstentions changed 3 to 2 and citations 3 to 4, all source-verified. Against unchanged agent-authored labels classification agreement changed 4/6 to 3/6; AI-assisted R1 judged dev-14 differently. One-repeat latency is not a speed claim. Keep recovery disabled by default pending broader security review and label adjudication. Details and hashes: [Stage 3 report](docs/PHASE_7_STAGE_3.md). Stage 4 awaits approval; held-out scoring, configuration freeze and Phase 8 remain unstarted.
