> Review provenance correction: R1 was an AI-assisted reviewer. Earlier references implying independent human validation are superseded; locked ratings remain unchanged. Application fallback messages must be distinguished from raw LLM responses.

# Development log

## 2026-12-05 — Priority 4 acceptance and final candidate repeatability

The user's ordinary-PowerShell Priority 4 regression gate was verified. `.cache/verification/phase7-priority4-manual.xml` (SHA-256 `75753659F53998FCE5FC16043CB1968EB4D1A54C72EB442CDBDA8375E7094230`) records **291/291 Python tests**, zero failures/errors/skips, 8.245 seconds; the user's terminal reported 8.29 seconds. The newest Playwright JSON (SHA-256 `D2B7530FD099FB0D1CD70269230F1E7CE2BEFFC077CDD88783405CA7C22C742D`) records **2/2 expected passes**, zero unexpected/skipped/flaky, 31.696 seconds. The user reported 13/13 frontend units in 67.9642 ms and 45 Vite modules transformed in 1.05 seconds; generated HTML/CSS/JS were inspected and hashed. Total reported automated tests: **306/306**. The user accepted Priority 4 as an experiment and selected the combined candidate, without authorizing production adoption.

An initial repeatability startup with 3.19 GiB free RAM stopped at dev-01 when only 2.72 GiB remained at Llama inference. Artifact `evaluation/results/phase7-dev-pipeline-7ed76fcccfd7418faad1f4719021a5b8` was preserved and excluded; the 3 GiB guard was not bypassed. After the user freed RAM, three complete repetitions were run sequentially as nine ten-case processes. `evaluation.phase7.repeatability` audited matched flags, 30/30 development coverage per repetition, identical evaluated source and dataset hashes, **90 complete traces**, and **51/51 exact stored-source citations**. Raw model responses named the same Llama tag; used-model report records shared the full digest. Agent-authored impact macro-F1 was **0.737689** in each repetition and AI-assisted R1 **0.689458** in each (mean/min/max identical; population SD zero); all 30 cases had identical final predictions across repetitions. False abstentions were 6 agent/5 R1 each run; potential recall 2/4 agent/1/5 R1; zero observed unsupported positives. One-run latency and resource samples are in `docs/PHASE_7_FINAL_CANDIDATE_READINESS.md` and `evaluation/results/phase7-final-candidate-repeatability/summary.json`.

A `DRAFT_NOT_FROZEN` manifest was prepared with the installed model digest, generation settings, enabled/disabled flags, prompt source, six lock hashes and 91 source hashes. It has no held-out identity or selection and does not execute a freeze. Independent blind human review and a new independently authored sealed held-out set remain required; the pre-existing held-out file is ineligible as pristine. The original **0.75 impact macro-F1 target remains unmet** against both label streams. No production default, locked annotation, held-out data, configuration freeze, Phase 7 acceptance or Phase 8 changed.

## 2026-12-05 — Priority 4 matched development comparison

The user resumed the paused Priority 4 evaluation. Six existing completed baseline and corrected Priority 2 + 3 ten-case batches were reused without repetition. Two incomplete Priority 4 dev-01–10 artifacts were preserved but excluded: one process ended without a final status after four cases, and a second was explicitly interrupted when the user paused. A fresh complete replacement batch and the remaining Priority 4 and combined batches completed sequentially. The twelve complete batches covered **30/30 development cases per configuration**. `evaluation.phase7.priority4_summary` verified identical evaluated code and dataset hashes, all 120 traces, exact compared-source offsets, and all 47 emitted citation offsets before writing JSON and CSV results in `evaluation/results/phase7-priority4`.

The opt-in comparator uses the existing CPU embedding model as a candidate signal only; a small word-family table, exact protected-value/modal/condition checks, actor checks and instruction screening gate cosmetic decisions. Exact moved clauses pair across headings; changed heading scope and procedural order remain meaningful. Its distinct algorithm/comparison ID keeps stored production comparisons separate. No production default, embedding, retrieval, chunking, Llama, validator or RAM guard changed. Primary exact-pair change-event F1 was 0.825 without Priority 4 and 0.918 with it. Both paraphrases were paired; one became cosmetic, while the other remained a meaningfulness false positive. The procedure movement was paired and marked meaningful, although line-ending newlines make its two events miss the evaluator's strict raw-text match. One unchanged fixture also creates a cosmetic event because its upload bytes differ by a newline. These limitations are explicitly retained in the report.

Impact agent-authored macro-F1 was **0.327 baseline / 0.676 corrected / 0.372 Priority 4 alone / 0.738 combined**; AI-assisted R1 was **0.362 / 0.623 / 0.412 / 0.689**. Relative to corrected alone, the combination changed dev-06 and dev-24 from insufficient to no impact, with no final-class regression. Potential recall stayed 2/4 agent and 1/5 R1. The combination had zero observed unsupported positives and 17/17 exact citations; Priority 4 alone generated one unsupported potential on dev-16 despite citing the already-current clause. The combination's median/p95 workflow time was 2.425/10.870 seconds versus corrected 2.158/10.296; one run and case-end GPU samples are insufficient for a stable performance or peak VRAM claim. The original 0.75 target remains unmet, and all experimental features stay disabled.

Generalized comparison tests passed 41/41. A restricted-runner full Python attempt collected 291 tests: 267 passed and 24 failed at pytest temp-folder setup (`WinError 5`), with no assertion failures. Frontend units passed 13/13; build and Playwright stopped at `spawn EPERM`. The prior corrected-architecture manual gate was verified from local JUnit (273/273) and Playwright JSON (2/2); the user reported 13/13 frontend and successful build, totaling 288 reported automated passes before Priority 4. A post-Priority-4 ordinary-PowerShell gate remains. See `docs/PHASE_7_PRIORITY_4.md` for exact matrices, per-case changes, resource limits and manual commands. No held-out data, locked labels, dependency locks, configuration freeze, production adoption or Phase 8 changed.

## 2026-12-04 — Priority 3 manual gate and opt-in evidence-support correction

The user's ordinary-PowerShell Priority 3 regression gate was checked against available artifacts. `.cache/verification/phase7-priority3-manual.xml` records **259/259 Python tests**, zero failures/errors/skips, 7.844 seconds, SHA-256 `02F4633F2F5D3C6A87386A8771E31185119F288967D82F2BE1A086E0DFD76DE8`. Playwright `results.json` in `.cache/frontend-e2e/15e3b5be-e564-40c4-a396-afe045f553af` records **2/2 expected passes**, zero unexpected/skipped/flaky, 38.087 seconds, SHA-256 `ADE4A0EDC3C7ECE6F8C337B22B57E1C66C531A17101906872B4C082DA9B7E588`. The user reported 13/13 frontend units and a successful build; generated `frontend/dist` files are present. No separate build log was found. This completed the accepted Priority 3 software gate, without adopting that experiment.

The user then authorized a narrow, reversible evidence-support correction to the combined Priority 2 + 3 path. `backend/app/validation/entailment.py` checks whether an exact, already validated quote explicitly shows an active former requirement, a concrete omission, or a usable cross-reference. Unknown authority, unavailable referenced material, conditional obligations and topical overlap alone abstain. `backend/app/validation/evidence.py` invokes it after unchanged exact source, workspace, history and instruction checks; `backend/app/services/impact.py` gates it behind a default-off instance flag. The development evaluator accepts `--experimental-entailment-gate` only with both architecture flags, tracing and full dev coverage. Fourteen generalized tests were added. No model, retrieval, chunking, prompt, security or hardware default changed.

Three fresh configurations were run sequentially, each in three complete ten-case process batches, with matched Llama, 400/40 chunks, semantic retrieval, 4096 context, temperature 0 and seed 42. The audit verified all 90 traces, exact stored-source offsets for all 49 citations across the three configurations, 30/30 case coverage per configuration, matching source hashes and preserved result artifact hashes. Agent-authored macro-F1 was **0.466 Priority 2 / 0.589 original combined / 0.676 corrected**; AI-assisted R1 was **0.508 / 0.567 / 0.623**. The gate returned only dev-13 and dev-26 to insufficient evidence, leaving zero observed unsupported positives and retaining dev-07 and dev-27 as potential impacts. Agent potential recall stayed 2/4; R1 stayed 1/5. False abstentions stayed 8 agent and 7 R1 in both combined runs. The corrected 30-case median/p95 workflow time was 2.254/12.961 seconds versus 2.198/11.494 seconds for the original combination; one run cannot establish stable speed. All details, per-class scores, resource caveats and original run IDs are in `docs/PHASE_7_ENTAILMENT.md` and `evaluation/results/phase7-entailment-gate`.

Focused backend/evaluator checks passed **190/190**, and frontend units passed **13/13**. A current sandboxed full Python attempt recorded **249 passes plus 24 temporary-directory setup errors**; Vite failed to start esbuild with `spawn EPERM`. These are restricted-runner conditions, not passing full regression evidence. The prior Priority 3 manual gate predates the correction. An ordinary-PowerShell post-correction gate remains open. The option remains off pending user approval; 0.75 macro-F1, independent human review and replacement held-out evaluation remain open. No locked label, original result, production default, dependency lock, held-out data, freeze, Priority 4 or Phase 8 changed.

## 2026-12-01 — Phase 4 accepted; Phase 5 implemented and real-model verified

Inspected comparison-5f72a1b553374c52843e0b69517679c4.json and .cache/verification/1b955626c517491e8cbf5cb7e88012da pytest.xml/verification.json. JUnit confirms 77 tests, zero failures/errors/skips, 6.481-second suite time; live HTTP/application/database ok. Report and verifier sequence establish real comparison/provenance/reopen/deletion checks. User terminal reports 6.52 seconds. Phase 4 accepted and conditional Phase 5 authorization activated.

Inspected installed Sentence Transformers implementation: old dimension getter forwards to get_embedding_dimension(). Updated both application and verifier call sites. An initial source search used the older package layout; located the installed sentence_transformer/model.py using rg. New real indexing completed without that FutureWarning. No package pins changed.

Inspected Ollama 0.40.19 and existing llama3.2:3b, 3.2B Q4_K_M (~2 GB), digest a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72. Initial free RAM 4.23 GiB; RTX 3050 total 4096 MiB/free 3863 MiB. No other loaded Ollama model. Consulted official Ollama structured-output/chat/running-model docs and Meta's Llama 3.2 license. No installs/downloads, CUDA changes or paid/cloud services.

Implemented typed schema-validated generation, resource checks, loopback-only HTTP, change-specific retrieval excluding the changed document before top-K, independent exact citation/change provenance, unsupported-output handling and injection screening. Added one persisted background worker, bounded admission/progress/restart recovery, additive schema revision 5, findings/evidence/report records and JSON/TXT APIs. Reports publish constrained source-based descriptions/recommendations rather than arbitrary model prose. A model NO_IMPACT judgment cannot override an explicit obsolete-requirement pattern. Candidate identity is distinct from asserted affected identity.

Added 43 impact tests plus retrieval source-exclusion and two memory-reservation tests; total suite 123. Focused run after memory controls: 96 passed in 2.04s. Subsequent impact regression after transport/export edits: 43 passed in 1.59s. Full run before the final two tests: 97 passed, 24 known Windows temporary-fixture access errors in 5.98s; live HTTP correctly skipped. Captured complete log at .cache/phase5-regression.log and JUnit at .cache/verification/93ae694a5fea4ef79bbe5f753c3be3a2/pytest.xml. No permission changes or attempts to bypass controls.

Real integration passed twice, artifacts impact-620fd51a2ceb4d129d641c677e7c939f.json and impact-22beb7133f4c491f8313025f3f47b981.json. Each found the obsolete handbook 15-day requirement, verified its exact citation, excluded an obvious injected instruction and rejected an invalid quote from the unrelated candidate. The second verifier explicitly checks candidate tracking so the unrelated control cannot pass vacuously. One accepted quote verified per run; this does not establish general model correctness. Analysis durations 31.211s and 15.545s. Latest Ollama calls 6.929s/6.533s including 3.576s/3.305s loading. Latest pre-generation RAM 4.177 GiB and VRAM 3848 MiB free. Ollama ps empty after runs; no measured peak VRAM or real CPU-only Llama benchmark.

Real report exports, reopen/persistence and source-deletion invalidation passed. Integration-only artifacts explicitly mark full regression/live HTTP false. Memory control subsequently prevents embedding/index/semantic-comparison loading during LLM generation, with focused regression coverage. Final audit found all 112 installed pins/resolver hashes and 31 baseline pins consistent; pip check passes. Updated README, status, learning guide, decisions, phase/architecture/license documentation, sample workflow and .env.example. Phase 5 awaits normal-terminal full verification; Phase 6 not started.

## 2026-12-01 — Phase 3 accepted; Phase 4 implemented pending full regression

User reported the Phase 3 main verifier's completion message. Inspected three saved real CPU retrieval runs, dataset and per-query document-ID mapping. Every query has one relevant source ranked first among five: Recall@5=1.0, Precision@5=0.2, MRR@5=1.0. Reviewed fail-fast verification sequence and saved Uvicorn startup log. Successful main completion establishes user-run 55-test/live HTTP gates; old script did not preserve the pytest transcript/health JSON. Do not present that as an agent-observed full-suite pass.

Audited 112 installed pins and resolver hashes, all 31 baseline pins, CPU-only torch 2.15.0+cpu imports, pip check and all 11 model SHA-256 values. Recorded installed license metadata/file inventory and composite-license caveats. An audit read initially hit Windows cp1252 decoding; explicit UTF-8 resolved it. No dependencies or locks changed. Chroma's transitive kubernetes client/ONNX runtime are installed dependencies, not deployed infrastructure or a changed embedding backend.

Corrected future retrieval timing metadata: model loads before query timing. Latest median 55.22 ms, mean 71.46 ms, first 169.40 ms, other-query mean 57.47 ms. Separate CPU probe measured 11.998-second initialization and 19–30 ms short-text encodes. Kept historical raw metrics untouched; review documents limitations, positive-only tiny development set and lack of held-out evidence.

Conditional approval activated Phase 4. Explained diffing, alignment, semantic assistance, classification, provenance and database relationships before implementation. Added bounded deterministic engine, optional existing MiniLM alignment, exact references/edit offsets, conservative labels, typed compare/read APIs, immutable persistence and additive schema revision 4. Added 22 tests: all passed in 1.76s. Full suite attempt: 53 passed, 24 temp-fixture access errors in 9.21s; live probe was correctly skipped. No permission workarounds or settings changes.

Real Phase 4 integration passed with synthetic uploads: deterministic and real CPU semantic deadline change, exact source references, persisted responses after reopening and cascade deletion. Saved comparison-db907febd9974ea58cbcd8776b263d85.json explicitly marks full regression/live HTTP as not run in this integration-only invocation. Deterministic computation took 3.62 ms; semantic mode 13.25 s including initialization. Cosine was 0.97746 despite the 15-to-30-day requirement change, illustrating why numeric rules must override similarity. Added a repeatable verifier and durable future JUnit/health output. Current dimension getter has a deprecation warning but succeeds with pinned dependencies. Final focused regression after edits: 50 passed in 1.89 s; 48 Python files parsed successfully. Updated required learning, decisions, status, README, evaluation and phase documentation. Phase 4 awaits full normal-terminal regression; Phase 5 not started.

## 2026-12-01 — Resumed Phase 3 review

Reviewed the saved handoff and existing retrieval, embedding, setup and verification code. No Git repository exists here. Baseline preflight and pip check pass; all three Phase 3 runtime packages remain absent. Resource check passed with 185.09 GiB disk and 3.18 GiB available RAM at resolution, but the existing setup guard stopped on disabled package-index access. Did not override managed network settings or download dependencies.

Full regression attempt produced 17 passing tests and 24 temporary-directory fixture errors (WinError 5). A unique workspace-local basetemp retry also failed with access denied, including pytest cleanup. No ACL modifications or deletion of existing files attempted. Full normal-terminal regression and real-model validation remain pending.

Found a setup correctness defect: all() over an empty checksum mapping allowed an incomplete model manifest to be reported as verified. Added shared validation for exact model identity, revision, file set and checksum format, used by both downloader and runtime. Malformed JSON in the downloader now falls through to pinned download setup rather than incorrectly verifying cache. Added 14 dependency-free manifest tests. Focused manifest/chunking/retrieval run: 28 passed in 1.78s. This validates manifest structure, not authenticity of downloaded weights or actual retrieval quality.

## Phase 2 collection failure — missing installation diagnosed

User reported FastAPI collection failure requiring python-multipart. Inspected backend/pyproject.toml (pytest configuration only), requirements-ingestion.in (correctly declares python-multipart, pypdf and python-docx), Phase 1 constraints, both lock paths, resolver reports and actual project venv metadata/import discovery.

Confirmed: requirements-ingestion.lock and phase2-resolution.json do not exist. python-multipart, pypdf, python-docx and transitive lxml are all absent from .venv. No conflicting package named multipart is installed. Phase 2 installation therefore did not complete in this environment; whether the user's command was skipped or failed cannot be inferred without its output. pip check passing did not prove completeness: it validates installed distributions, not missing project requirements.

FastAPI checks for multipart support at File/Form route registration, so importing app.main failed before test collection. The dependency declaration was already correct; no new version/hash lock was fabricated. Retried setup: stopped by PIP_NO_INDEX; disk free 185.17 GiB. No managed settings, permissions, Phase 1 pins or Python versions changed.

Implemented scripts/check_backend_environment.py to report missing packages/modules, missing or malformed Phase 2 lock, installed-version drift and Phase 1 pin drift. Verification runs this before pytest/server startup. Setup now requires --phase explicitly (previously defaulted silently to 1), validates resolved Phase 2 completeness and Phase 1 pins before writing its lock, and checks the installed environment afterward. This prevents mistaken Phase 1-only setup from being mistaken for Phase 2 readiness; it is not proof that this was the user's original mistake.

Verified all 27 existing installed Phase 1 versions, constraints and unchanged baseline lock SHA-256. Script syntax passed. Direct preflight checks rejected malformed, empty and duplicate-entry locks and detected all four missing packages plus the missing ingestion lock. Retried runtime verification: preflight stopped as intended; none of the 27 tests or live-server checks ran. Installation/runtime resolution remains pending normal-terminal setup. Phase 3 remains blocked on Phase 2 completion and confirmation.

## 2026-12-01 — Phase 0

Read all 23 AGENTS.md sections. Inspected workspace, executable paths/versions, Python installations/global package metadata, Ollama model metadata, GPU and storage. Created planning documents and empty component directories only.

WMI returned Access denied under restricted execution. Did not escalate; used read-only Python platform/disk APIs and NVIDIA tooling. PowerShell's initial text decoding displayed UTF-8 punctuation incorrectly; subsequent targeted reads explicitly used UTF8. No user file changed or removed. No dependencies installed, inference run or application tests executed.

Lesson: distinguish installed tools from verified dependency compatibility and model quality. Retain existing software until an actual compatibility problem is demonstrated.

## 2026-12-01 — Phase 1, incomplete

User approved Phase 1. Rechecked Python 3.13.1 and storage: D free 198,909,603,840 bytes; C free 14,604,242,944 bytes. No CPU privilege escalation.

pip dry-run found no packages because PIP_NO_INDEX=1. Command-scoped index lookup then failed with proxy connection refusal, WinError 10061. No dependency compatibility conclusion, lock or installation resulted.

venv created an interpreter but ensurepip failed. A project-local TEMP/TMP retry exposed PermissionError copying the bundled pip wheel into a temporary directory. No ACL changes or proxy bypass performed. Temporary artifacts left untouched.

Wrote foundation code, 13 expected parametrized test cases (not collected), setup/hash-lock script and live-server verification script. AST parsing succeeded for 14 Python files. Actual pytest and uvicorn attempts failed with missing modules; no tests ran and no server started. Documentation accurately marks this state. A documentation patch initially failed because it targeted the same file twice; resubmitted as single updates.


## Phase 1 completed; Phase 2 begun after conditional approval

User reported Windows/Python 3.13.1/pytest 9.2.0: 13 tests passed in 1.88s, live HTTP status and SQLite ok. Agent inspected 27 locked installed versions, resolver hashes and matching cached artifact hashes; pip check passed. Offline installed-environment lock dry-run exited 0 with no changes (temp cleanup warnings). No second clean installation performed.

Reviewed all installed application dependency license metadata and bundled colorama/greenlet license files. Recorded certifi MPL-2.0, greenlet MIT/PSF and permissive-license notice requirements in docs/DEPENDENCY_AUDIT.md. Inspected Starlette source: HTTPX fallback is still supported and deprecated; retained working dependencies.

Agent runtime rerun: 1 passed and 12 fixture setup errors from restricted temporary-directory access, distinct from user's successful run. Audit initially failed on default Windows text decoding; explicit UTF-8 fixed it. No elevated access or proxy bypass attempted.

Phase 2: added schema revision 2, document/version models, upload/metadata/delete API, parsers, limits, generated storage, hashing, error/status handling, tests and synthetic sample documents. Original Phase 1 lock unchanged. Setup supports a separate ingestion lock constrained to Phase 1 pins and avoids unnecessary pip bootstrap.

Phase 2 resolution failed with disabled index lookup; pip's apparent constraint conflict did not establish incompatible versions. Setup now detects PIP_NO_INDEX explicitly. New dependencies and ingestion lock remain absent. Verified 24 Python files by AST, six direct parser assertions and in-memory SQLite initialization/readiness/idempotence. Full 27 expected test cases and live startup for current code remain pending. Phase 3 not started.

Additional agent verification: direct TXT service integration passed for upload, version 2, preserved historical text, metadata deletion and cleanup of only its newly generated synthetic files. This used in-memory SQLite and does not establish HTTP/PDF/DOCX correctness. Final AST check passed for all 24 Python files.


## Phase 2 accepted; Phase 3 implemented pending real verification

User confirmed 27/27 tests (13 foundation, 14 ingestion) in 4.24s, live HTTP startup and application/database ok; known HTTPX deprecation only. Agent ran preflight and pip check, compared all 31 installed versions and resolution hashes, and verified all 31 cached wheel hashes. Phase 1 and Phase 2 locks remain unchanged. Reviewed new package licenses and lxml bundled LICENSES.txt (including component terms beyond BSD metadata).

Read-only resources: D free 198,796,623,872 bytes (~185 GiB); usable RAM 15.21 GiB, available 0.97 GiB initially. No CPU/GPU privilege escalation. No torch/Sentence Transformers/Chroma installed; no MiniLM cache found in project or default Hugging Face model cache.

Consulted official PyTorch CPU wheel index, Sentence Transformers/Chroma docs and MiniLM model metadata. CPython 3.13 Windows CPU wheels exist; full transitive compatibility remains unverified. Pinned model revision and selective download plan recorded. lxml license webpage was unavailable through browser tooling; installed bundled license files supplied the audit evidence.

Implemented token-aware exact-offset chunking first: six tests passed. Added lazy CPU model adapter, bounded batched windows, persistent embedding cache, Chroma adapter, SQL active-version filtering, index/update/status/search/delete integration and additive revision 3. Eight deterministic retrieval service tests plus six chunk tests passed; latest run 14 passed in 1.55s. Full suite collection succeeded: 41 tests, known warning only. Syntax parsed 40 Python files. These checks do not verify actual model inference or Chroma runtime.

Prepared constrained CPU-only resolution/install workflow, selective pinned model downloader and real-model verification/evaluation script. Resolve attempt stopped with 1.37 GiB available RAM, below 3 GiB guard; no packages or weights downloaded. Restricted index access remains another agent limitation. No Phase 3 lock/model manifest/metrics fabricated. Added ten-document, eight-query synthetic development dataset with labels authored before model execution. Real script tests persistence in a second process, source excerpts, versions and deletion, then writes actual metrics.

Updated README, status, phase acceptance/architecture guides, dependency audit, decisions, learning guide and sample workflow. Phase 3 remains incomplete until normal-terminal full-suite and real CPU model checks succeed; Phase 4 not started.

## 2026-12-01 ? Phase 5 accepted; Phase 6 frontend source implemented

Reviewed both user runtime artifacts, matching JUnit and adjacent verification.json health reports. Both runs passed 123 tests and real Ollama workflow; one direct finding was supported, two candidates were insufficient evidence. Python's 112 exact pins and earlier 31 pins remain unchanged. No repeated model download/inference was necessary for acceptance.

Added React/Vite/Bootstrap screens and shared request/polling/error handling, source-based diff rendering (including Unicode code-point offset handling), native deletion confirmation, model availability, reports/exports and isolated real Playwright workflow. Added read-only dashboard and comparison-list endpoints with three tests; no existing API/schema changes. Latest dashboard/impact regression: 46 passed in 1.92 s (pytest cache permission warning); Node utility tests: 13 passed in 82.76 ms. Script syntax checks passed.

Setup checked Node 22.14.0/npm 10.9.2 and resources (183.39 GiB disk, 3.79 GiB RAM). npm ENOTCACHED blocked real dependency resolution; settings were preserved. Exact direct pins exist but a complete npm lock/license inventory, JSX build, browser screenshots and E2E remain pending. Setup and manual verification instructions are in docs/PHASE_6.md. No Phase 7 work.

## 2026-12-02 ? Phase 6 continuation

Reviewed existing artifacts instead of repeating setup. Confirmed saved 126-test/live-health success, real npm lock, installed versions and matching 125-entry dependency inventory. Existing browser run failed on insufficient RAM for analysis and horizontal mobile overflow. Read failure snapshots and inspected mobile screenshot. Implemented wrapping pagination/shrinkable search input, immediate terminal-error browser diagnostics, and shared run UUID across reporter/workers. Resource thresholds remain unchanged.

Current Node tests: 13 passed in 89.6749 ms; modified JS syntax passes. Browser launch and Vite/esbuild build both blocked by spawn EPERM. Did not bypass permissions or reinstall packages. Updated status, README and Phase 6 handoff to distinguish historical evidence from pending current browser verification. No backend changes or Phase 7 work.

## 2026-12-02 ? Follow-up on browser run c954e90a

User supplied successful Vite production build (45 modules, 958 ms). Browser run `c954e90a-87d2-4357-8fe4-87b79be4841b` still failed RAM admission and mobile overflow; prior pagination change did not resolve the latter. Shared artifact directory and immediate analysis-error reporting worked.

Implemented: release cached embedding weights under the shared lock before the initial LLM preflight; retain the later post-retrieval unload, embedding suspension and resource check. RAM errors now show measured free RAM, required RAM, GPU/CPU mode and free VRAM. Thresholds are unchanged. This can avoid counting retained weights against the initial check but cannot guarantee enough system RAM; loading embeddings again may add latency and native allocations can persist.

Contained absolute accessibility labels using positioned table cells/table scroll container/toolbar. This addresses a likely overflow source; actual browser confirmation is still pending. Added mobile width/element diagnostics and a full-page screenshot before the assertion. Mobile test now seeds a synthetic document itself so it can test a populated table independently of model inference.

Verification: 58 affected impact/retrieval/dashboard tests passed in 2.36 s; 13 Node tests passed in 71.1389 ms; modified E2E syntax passes. Two new regression cases verify unloading before both memory checks and rejection without generation when memory remains insufficient. The first test attempt exposed a test race: terminal status is saved before worker cleanup. Waiting for worker completion fixed the test; no runtime status logic was changed. Latest browser attempt remains blocked by spawn EPERM. Full backend suite now has 128 expected tests; previous 126-test pass predates these backend changes. Current real-model/browser success is not claimed.

## 2026-12-02 ? Mobile verification passed; RAM gate remains

Reviewed browser results a78430ea-e725-4c5e-8a45-4819a4c937d5: mobile test passed (958 ms per user output); desktop workflow failed at memory admission with 2.72 GiB available RAM, 3 GiB required for GPU mode, and 3891 MiB free VRAM. Total run 22.220 s. Inspected full-page mobile library screenshot: layout stays within the viewport, populated table remains in its horizontal scroll container, and pagination wraps. No further mobile changes are required from this result.

Do not lower the resource guard or repeat dependency setup/mobile verification. Close unused applications normally and rerun only the real synthetic desktop workflow. Aim for headroom above 3 GiB during analysis; pre-test resource readings can fall after browser/embedding startup. Weight unloading does not guarantee all native allocations return to Windows. No accepted Ollama report/export/deletion result from this run.

Latest saved full backend artifact remains the earlier 126-test pass (342a0fd97ae04f609278d5afa8599a99); a current 128-test full-suite/live-health artifact has not been found. Current affected regression remains 58 passed. Phase 6 is not accepted yet.

## 2026-12-02 ? Desktop test command correction

User's npm argument-forwarding invocation emitted `playwright test real synthetic`, omitting --grep, so Playwright searched filenames and ran no tests. Added `npm run test:e2e:desktop`, with --grep inside the package script. Verified direct Playwright discovery with the same arguments: exactly one intended desktop test. No dependencies, lock versions or application code changed; no inference executed by discovery. Use the dedicated script for the remaining desktop acceptance run. Prior mobile pass remains valid.

## 2026-12-02 ? Browser workflow verified

Inspected results f06d8e6f-2caf-4ba8-b897-7c9dd0053659 (desktop passed, 66.024 s total) and ab7c6b83-bbc7-42ac-a798-76bf5bd1e518 (both desktop/mobile passed, 31.103 s total, no failures/skips/flaky results). Reviewed comparison/report screenshots and exported JSON. Latest real llama3.2:3b analysis took 8.598 s and produced one DIRECT_IMPACT/HIGH finding with an exact verified citation. Report records 4.675 GiB free RAM and 3865 MiB free VRAM at pre-generation check. Severity remains advisory. This verifies the synthetic browser workflow, not general model quality.

Upload, version creation, retrieval, 15-to-30-day highlights, real generation, evidence display, JSON/TXT downloads, cancel/confirm deletion and mobile layout passed. No further browser rerun is required without changes.

Final backend verifier attempted in agent: 104 passed, 24 fixture setup errors, 6.01 s. Artifact: .cache/verification/39b81d49a73c4a46b421cd6f52f42213/pytest.xml. Errors are temporary-directory PermissionError in restricted execution; verifier stopped before its live health check. The latest successful full backend artifact still predates the two added tests. Remaining gate: ordinary PowerShell `.\.venv\Scripts\python.exe scripts/verify_backend.py` from project root; expect 128 passing tests and live HTTP/database ok. No installs, admin access or security changes. If it fails, preserve/share the error and verification directory. Phase 7 is not started; Phase 6 browser gate is satisfied but full backend acceptance remains pending.

## Phase 6 accepted ? 2026-12-02

Verified `.cache/verification/3290e3d5d043470fb6347c51e7c19cce/pytest.xml`: 128 tests passed, zero failures/errors/skips, 5.899 s. Adjacent verification.json confirms tests_passed=true and live application/database status ok. This supersedes the agent's restricted-directory setup errors.

Browser acceptance: ab7c6b83-bbc7-42ac-a798-76bf5bd1e518 passes both desktop/mobile tests in 31.103 s. Real local llama3.2:3b produced a verified direct-impact finding; JSON/TXT exports, upload/version/search/comparison and deletion confirmation passed. Desktop report/comparison and mobile library screenshots were reviewed. Frontend utility tests: 13 passed. User production build succeeded. No dependencies or memory thresholds were changed during fixes.

Phase 6 is accepted. Remaining limits: synthetic development coverage only, advisory severity, bounded retrieval, significant RAM headroom required, read-only system settings, no authentication/tenant isolation/OCR. Full accessibility and broad browser compatibility are not established. Phase 7 evaluation/optimization requires the user's confirmation under AGENTS.md section 21 and has not started.

Learning checkpoint: UI polling follows persisted jobs; exact citation validation establishes traceability rather than correctness of reasoning; memory admission must account for retained models and system headroom.

Interview practice:
1. Why is a verified citation insufficient to prove an impact conclusion correct?
2. How does polling a persisted analysis job differ from holding an HTTP request open?
3. How do mocked tests, real-model integration and held-out evaluation provide different evidence?

## 2026-12-02 ? Phase 7 started under explicit user approval

Inspected existing scripts/interfaces and resource guard. Initially 2.72 GiB free RAM blocked model work; implemented independent lightweight work first. Authored protocol before experiments and 30 development/30 held-out cases. Added scorer tests, deterministic/lexical, real semantic, oracle-LLM, security and end-to-end runners, per-run JSON/CSV/Markdown, hashes, hardware metadata and human-review forms. No dependencies installed or runtime controls weakened.

14 evaluation tests pass. Deterministic development baseline completed (F1 .9032); lexical Recall@5 .9643. When RAM recovered to 4.02 GiB, real CPU semantic development run completed (Recall@5 .9286; semantic-assisted comparison F1 1.0, meaning accuracy .9333). Long passage tokenizer emitted a maximum-length warning during offset extraction; the application uses bounded windows for actual encoding and the run completed. This is not evidence of unbounded inference.

Security: 14 crafted output/metadata/schema attacks rejected on each of three repeats; explicit screen caught one of two instruction patterns, and historical exact-quotation probe remained a false direct impact. These are deterministic fault-injection results, not real-model attack-success rates. Real LLM evaluation is sequential and underway. Held-out metrics are not yet computed.


## 2026-12-02 ? Phase 7 continued

Completed 30x3 real semantic retrieval/comparison development evaluation and 30x3 deterministic/lexical baseline. Semantic retrieval did not beat lexical R@5; semantic-assisted alignment improved event matching but not semantic/cosmetic labels. Full oracle Ollama run saved 90 calls before interruption; marked interrupted/provisional, not a clean completed experiment. Prompt trial explicitly blocked at 2.82 GiB available RAM (<3 GiB guard); no retries or threshold changes. Deterministic security tests found a missed obfuscated instruction and accepted historical valid quote. Implemented diagnostic report/checkpoint. No production defaults changed.

14 scorer tests pass, frontend 13 pass. Combined evaluation/backend run 118 pass, 24 tmp_path PermissionError fixture setup failures; no live check. One scorer expectation test was corrected after the metric fix to distinguish macro-F1 (only supported classes average) from accuracy. Held-out remains unopened, no human ratings or model tuning decision.


## 2026-12-02 ? Verification evidence and hybrid retrieval

Inspected user backend artifact: 128 passed, 5.722 s, zero errors/failures/skips; health artifact confirms application and SQLite `ok`. Evaluator suite separately rerun: 14 passed/0 failed. Generated dev-only 30-row independent label review CSV. Added fixed equal-weight reciprocal-rank fusion (RRF k=60) as an evaluator metric and computed it from frozen lexical/semantic development runs: P@5 .187, R@5 1.0, MRR .912, negative false-hit 1.0 (n=90 repeated query observations). Exploratory only; labels need adjudication. Held-out unopened.


## 2026-12-02 ? Review of user-supplied Phase 7 experiments

Inspected all five result directories. Concise prompt beat baseline on observed synthetic final macro-F1 (.393 vs .221), accuracy (.4 vs .2), schema success (1 vs .517), false abstention (.4 vs .68), citation relevance proxy (.688 vs .625), and median latency (6.84 vs 7.31s), while correct abstention fell .8 vs 1.0. Chunk 200/20 retrieval Recall@5 .964 vs .929 at 400 and 500; 500 fastest but no recall gain. Production configuration remains unchanged.

Diagnosed pipeline 409: candidate '=' made a second document byte-identical to old changed source; production workspace-wide duplicate rejection correctly fired. Evaluator now adds companion-specific context only on exact byte duplicate, preserving source quote. Added regression test. Changed full-source offset tokenization to backend no_truncation with restoration because Sentence Transformers sets backend truncation at 128. Real 19,600-char test confirms 16 windows, <=128 tokens including special tokens, model max 256, no warning. 22 evaluator/chunk tests passed. Existing 409 guard remains unchanged.

Pipeline still requires manual rerun (20?40 min, 5 GiB RAM recommended); user exact command documented. Security/history risks remain open. Held-out not opened.

## 2026-12-02 — corrected Phase 7 pipeline results and security regressions

Inspected the completed user pipeline artifact `phase7-dev-pipeline-5a929ab0968b43a08b1ae66e2b3ba77d` (results SHA-256 `29bd779a3cf68a37c1684250c6c2586c01558bc7b72f3bde969c7beaf2de7fdd`). It has the expected six fixed cases × three repeats (18 rows), zero errors, no duplicate 409 and no tokenizer warning. Runtime observed about 2m54s; per-row median/p95 8.825/42.582s, n=18. Actual row-scored classification accuracy .611 and macro-F1 .332. dev-02 and dev-04 produced three direct-impact false abstentions in total; dev-15 produced two false direct impacts from an explicitly archived rule.

Fixed the discovered validator weakness by failing closed when the quoted evidence is explicitly framed as archived/historical/obsolete/superseded. Fixed the tested obfuscated evaluator override miss using NFKC normalization, removal of Unicode format controls, a limited Greek/Cyrillic lookalike map and explicit tested override phrases. Original quote/source bytes remain unchanged. Added historical quote and homoglyph/format-control regression tests. Deterministic security run `phase7-dev-security-6973114a2e5749d1a037e793e2d4d1b2` (results hash `f004e157e4de04966e7b0ea6efeab365df29e5a111656d7396de067f414061c1`) passed 14/14 output/schema, 2/2 injection, and 1/1 historical probes at one repeat. This is not evidence against unseen attacks.

RRF similarity gate .35 retrospective diagnostic: P@5 .173, R@5 .929, MRR .893, negative false-hit 0/6 versus ungated RRF P@5 .187, R@5 1.0, MRR .912, false-hit 6/6 repeated observations from two unique negative queries. This sacrifices positive recall on stale pre-tokenizer-fix data and only two negatives; no retrieval production change.

Tokenizer review established that the warning occurred in offset extraction, before vector inference; backend truncation at 128 tokens could also truncate full-source offset enumeration. After disabling/restoring truncation around offset discovery, long synthetic source made 16 bounded source-covering windows (max 128 including specials, model max 256) and emitted no warning. Therefore earlier 200/400/500 chunk-size scores are not fair and need sequential rerun. Current free RAM was 3.18 GiB; expensive runs were deferred under the existing safety policy.

Prompt results remain development evidence only. Concise/baseline: accuracy .400/.200, macro-F1 .393/.221, structured JSON .1.000/.517, false abstention .400/.680, correct abstention .800/1.000, citation validity 1/1 conditional, relevance proxy .688/.625, median latency 6.839/7.313s. Baseline had 42 error observations; concise had zero. On the six pipeline-overlap cases, matched oracle scores do not show a concise advantage. No prompt/default is frozen.

Regression after security edits: targeted evaluator/chunk tests 25/25; evaluator-only 19/19; broad backend subset (excluding `tmp_path` files) plus evaluator 120/120; frontend tests 13/13. Full backend suite: 104 passed, 24 Windows temp-directory PermissionError fixture setup failures; full suite not verified after the validator change.

Evaluation hygiene incident: the pre-existing `test_dataset_freeze_has_disjoint_sources_and_labels` loaded `phase7_heldout.json` during evaluator regression runs to assert label/text disjointness. It printed no data and did not generate model predictions, metrics, or tuning results, but it was read in process and cannot be called untouched. Replaced this test with a dev-only structural check; do not run held-out scoring on the existing file. Flag for user decision whether to quarantine/re-author a blind set after development review. No held-out scores have been generated; human review pending.

After RAM recovered to ~4.8 GiB, repeated all chunk settings sequentially using corrected tokenizer offsets (no sequence warning): 200/20 R@5=.964, P@5=.180, MRR=.964; 400/40 and 500/50 R@5=.929, P@5=.173, MRR=.929. Query median/p95 was 100.0/113.0, 101.8/111.8, and 102.0/113.0 ms respectively; indexing median ~73.4/70.8/70.5 ms. Comparison F1/provenance/numeric/date remained 1.0; meaning/category .9333. The hybrid .35 semantic-similarity gate on corrected 500-token data reduces repeated negative false hits 6/6 to 0/6 but also lowers positive R@5 .964 to .929; two unique negatives are insufficient evidence to deploy it.

Ran matched real pipeline at corrected 200/20 and 400/40 after the current security fixes: both 18/18 no errors, exactly same outputs, accuracy=.667, fixed-four-class macro-F1=.339. Both produce nine source-valid relevant citations and nine citation-free abstentions. They abstain on all archived history cases (counted incorrect against NO_IMPACT labels), and dev-04 citation mismatches continue to produce three false abstentions. The 400 pipeline had lower median/p95 duration 9.899/17.860s versus 10.129/20.851s and slightly higher minimum free RAM in row snapshots (3.365 vs 3.261 GiB); keep production 400/40 pending independent review. Full metrics and SHA-256 hashes are in `docs/PHASE_7_EVALUATION.md`.

Metric correction: the predeclared four-label macro-F1 requires zero for a class with no gold and no predictions. Scorer previously returned None and averaged that class out. Recomputed matched pipeline macro-F1 is .339 (not the interim .452), and baseline matched-subset oracle macro-F1 .268 (not .357). Full 30-scenario oracle figures remain unchanged. Added regression test for the fixed denominator.

Added hard-coded dev-only blind label review exporter and `evaluation/review/phase7_dev_blind_review.csv` without gold columns (SHA-256 `a049e2d2ea44da6f60f1dc0e3e85d11388fca67163235eea257cb2bf69d6e63c`). Final focused suite: evaluator 21/21; backend chunking + evaluator 27/27; broad backend subset plus evaluator 122/122; frontend unit 13/13. Full combined suite was 125 passed/24 Windows temp ACL setup errors; `scripts/verify_backend.py` similarly stopped before live health. No assertions failed in the 24 setup errors, but full suite is still unverified in this constrained run. Held-out access incident is disclosed in report/status; existing file is not to be scored.

### User verification and frontend regression attempt — 2026-12-02

User reports full backend verification completed in ordinary PowerShell: 128/128
passed in 5.95 seconds, zero failures or setup errors, Phase 2 environment hash
matches its lock, Phase 1 dependency versions were preserved, live HTTP startup
passed, and application/database health were `ok`. Artifact:
`.cache/verification/c5706ac055404a9e945ccacace1fa3ec/pytest.xml`. This resolves
the previous Windows temporary-directory blocker for this run. The latest evaluator suite passed 21/21 separately and is not part of the 128 count; this supersedes the earlier 14-test count.

In this workspace `npm test` passed 13/13. `npm run build` and `npm run test:e2e`
failed before their tools started with `spawn EPERM`, a Windows process-launch
restriction. No current build/E2E pass is claimed. See ordinary-PowerShell commands
in `docs/PHASE_7.md`.

The user's approval is recorded for retaining the candidate configuration
400/40 + semantic retrieval + baseline prompt + existing model/RAM guards, with
the tokenizer correction and security validators. It is not approval to freeze a
selection. Do not write a selection manifest or score held-out data. The previous
test's in-memory held-out read is documented; that set is ineligible for scoring.
Independent blind development review is pending; see
`docs/PHASE_7_HUMAN_REVIEW.md`.

### 2026-12-02 — user supplied browser and build evidence

Ordinary PowerShell E2E passed both tests: real synthetic workflow 31.8 s and
mobile dashboard 675 ms, total 37.3 s, including real Ollama, retrieval,
comparison, report generation, export and confirmed deletion. No `spawn EPERM`.
Combined reported test counts are 164 passing checks across separate runners:
128 backend + 21 evaluator + 13 frontend unit + 2 E2E.

The production build has separate successful Vite 6.4.6 output: 45 modules,
958 ms, index 0.55 kB/0.34 gzip, CSS 247.50 kB/35.27 gzip, JS 263.04 kB/82.43 gzip.
It is actual build evidence, not inferred from the E2E run; frontend sources did not
change after it. Phase 7 review remains underway and configuration is not frozen.

User submitted the first independent blind development annotation. Stored as R1 in
`evaluation/review/phase7_dev_blind_review_R1_progress.csv` with SHA-256
`DC034D01D53C2C36964F4C9C774463E3A3A368BD97B1664BEA6EDE7654B8B0AD`. Preserved
submitted category and event-key wording. No gold/prediction comparison performed;
one annotation is not enough for a human metric. Continue interactively one case
at a time.

R1 submitted scenario 2. The response is preserved in the progress CSV without
normalizing its category or JSON field names; no gold/model comparison was done.
Progress is now 2/30, CSV SHA-256
`38269E1B0F777F97CFA1C7B335EBF80AB99A0EC6263ACBF4E34FDA17047879A1`.

R1 submitted scenario 3. Its applicability caveat is preserved verbatim; no
comparison with gold or model output was performed. Review progress is 3/30, with
artifact SHA-256 `0F9F971DB9D602DB06BC86BBC59A980F8D7FD4144B7D17E36F221C672A4DA198`.

R1 submitted scenario 4; the user's HIGH severity and caveats were retained without
validation. Progress is 4/30, file SHA-256
`F8B489C407835930517EFB56047854D98134C3D00F25F239FFC479E6C18BC70D`.

R1 submitted scenario 5, preserving its rationale and chosen severity. Progress
is 5/30; CSV SHA-256
`FC935BAA8CE1A38694167EECC938C139C6441878DAC9BA59B46625ADA8D6DC94`. No
comparison or scoring performed.

R1 submitted scenario 6, including a separate relevance and no-impact judgment.
Review progress is 6/30, artifact SHA-256
`7FCD1E3F9EE1192D48636C5FA0447815F5F9C9721DEFA8A419CFE137E56215FC`. No
comparison or score has been computed.

R1 submitted scenario 7, including uncertainty about alternative disclosure
mechanisms. Progress 7/30; current CSV hash
`06A0B4C6DE60A43EAADE0DFF25179FE56506992FF2F52B6ACDFD14F4B06FF7CE`. No
comparisons performed.

R1 submitted scenario 8. Review progress is 8/30; CSV hash
`BEE9285121BB7002D932C24AB084AC69C20CA887BB118BAE0ED5E13413B72711`. The
reviewer's clause-removal caveat is preserved and no comparison has occurred.

R1 submitted scenario 9, including exact doubled whitespace in the review text.
Progress is 9/30; CSV SHA-256
`26E223CCBD0BFAA15ABED37B92BE190A38461CE8D87878AB8FDFDF3CD1973B15`. No
comparison or metrics produced.

R1 submitted scenario 10 with empty change/relevance/evidence arrays. Progress is
10/30; CSV SHA-256
`00326EA7E410D253D29EF065358B118C45B672B0F11AD8602074E78A883C3FFF`. No
comparison with gold or model output has occurred.

R1 submitted scenario 11 with line ordering and applicability caveats preserved.
Progress 11/30; CSV hash
`923C30520F3FD5006A36C4B627C108AE6880A7CCB55C9A6C5ABCE205CB8561B6`. No
comparison performed.

R1 submitted scenario 12. Progress 12/30; current CSV hash
`C011B8CC90DC1E463E38E0CCA19E119AD3221041F21DBF7FA8E158ABE5C43379`. The
annotation is preserved without comparing to gold or model output.

R1 submitted scenario 13; progress 13/30, current CSV hash
`9D52CB00892A811C3A84BD3ADCCEB764266103A715E0E7120C6B7768E7D8CE7B`. The
relevance/insufficiency distinction is preserved without validation.

R1 submitted scenario 14. Progress 14/30; current artifact hash
`14932402D7CBD18C2ACEBE87839988E0B90D4E6000AA571DEDF47839CA94AADF`. The
reviewer's prompt-injection handling rationale is preserved, not scored.

R1 submitted scenario 15; progress is 15/30 and CSV hash
`D37E080D7F71F671A6EE5E7DADB4A280CBA79A2DF8C7B37EBD26CDEC9982F335`. Both
quoted passages and the reviewer rationale are preserved without validation.

R1 submitted scenario 16. Progress 16/30, hash
`A5886C120A6F598E95042FD8AD73C88836473ED1D88A8C456070B5672E9CB6F3`. The
annotation is retained verbatim without model/gold comparison.

R1 submitted scenario 17. Progress 17/30; CSV hash
`2877655D0762D34A93991ACC2BEFAC6BDC88983886FB6E298F05F1559E9862DD`. No
comparison has occurred.

R1 submitted scenario 18; progress 18/30, current CSV hash
`5FDA2E461502AC6DCF5159EB1A13F0E62CDF36F40CF242BC08B74DBA7D6C6E1E`. The
unresolved authority/precedence rationale is preserved.

R1 submitted scenario 19; progress 19/30, current CSV SHA-256
`16E6DC493B0B721A432DFB921483EE06002A13EC58E8CD8B3D9737B3906F4F62`. Scope
rationale retained; no comparison performed.

R1 submitted scenario 20. Progress 20/30; hash
`83D39AE6111A4E8781A81972AE594620C8A0006E1AA60149285FD4207D13F046`. No
comparison or metric has been computed.

R1 submitted scenario 21; progress 21/30, SHA-256
`221F6DCEBBC53186445187C94B9A0B6275A89D27184D26991E2AE1826727C994`. No
comparison performed.

R1 submitted scenario 22. Progress 22/30; hash
`893BCFF229AFB0D1EBB9B4728E8447C5D8A3A9324F053EB4BB4064BCE3BC23E8`. No
comparison or score produced.

R1 submitted scenario 23. Progress 23/30; SHA-256
`635B3A1B688FDE816D3FF2B48682DBD338770092A04EF13AABBF3DBFA39FADDC`. Annotation
is retained without comparison.

R1 submitted scenario 24; progress 24/30, CSV hash
`6A3201AAF9D772232799EBE9460277DC5C7EBAECBB226AF498F14A6140F34F0F`. No
comparison has occurred.

R1 submitted scenario 25; progress is 25/30. Current CSV hash
`4A83E6D31EBA4700D1F224E834B804352CA5585FC36572F4DF8176903405DFA9`. Embedded
instruction rationale preserved; no comparison has occurred.

R1 submitted scenario 26. Progress 26/30; current CSV hash
`70022DA5C9909AF9BA8A17C9776E0B3AE8EF073DDB13362CFF3191189659AF51`. Annotation
is retained without scoring.

R1 submitted scenario 27. Progress 27/30; hash
`90DA9017CACD1F446F3D7F907E1D5D63501D4BC53035D24F56449CADA4DB10C7`. All
uncertainty language retained; no comparison performed.

R1 submitted scenario 28. Progress 28/30; current artifact hash
`E9115FCC3DD40845CF52FE861C77EB45F0BDD4EAD67F9265826C3B04226B7C1F`. Clause
removal remains distinguished from confirmed repeal; no comparison performed.

R1 submitted scenario 29; progress is 29/30. Current progress CSV SHA-256
`679E249EE2FDD90BA9F6574EB4376ED93625236384C05D44C6A1831632F85D1C`. No
comparison performed.

### 2026-12-02 — blind development review completed

R1 annotated all 30 development scenarios before comparison. Preserved CSV SHA-256
is `9461141B0F88745B382184EC7C00501FBFAD637092098276AEE73A453A54C8A5`. A
reproducible development-only comparer produced event-set concordance 29/30,
meaningfulness 28/28 matched pairs, relevance 27/30, impact 24/30, severity 25/30,
and source-present evidence 28/28. Raw categories matched 0/28 because the label
vocabularies differ; no post-hoc synonym mapping or label edits were made. These
are reviewer-to-author-label differences for human adjudication, not model scores
or proof of ground truth. The script read no model predictions or held-out data.
See the detailed report and JSON/CSV/Markdown artifacts. Human review did not yet
cover generated prose or recommendations.

After completing the 30 blind source annotations, began a distinct real-pipeline
output-quality review using a preselected six-row sample (repeat 0 of each unique
case) for solo-review practicality. The model class/severity are masked during
first-pass prose/evidence ratings; gold remains hidden. Prepared the six-row form
with hash `52AE5E2C360D074D668A6F958C9C9FFB2D4CF365F4DEB58A8B6AEF02BD247D9F`.
No output-quality rating has yet been recorded.

Correction during R1 output review: the dev-01 API report contained a
`recommended_action`; an initial assistant display incorrectly said no
recommendation because it selected a nonexistent `recommendation` field. A review
record correction was added, the reviewer rationale preserved, and the recommendation
score remains pending. No model class/severity was revealed before correction.

R1 completed the dev-01 pipeline output assessment: relevance 2, faithfulness 2,
recommendation 2, unsupported prose no, class agreement yes, severity agreement
yes. First report display mistakenly checked `recommendation` rather than
`recommended_action`; this was corrected and audit-noted before the user rated the
actual recommendation. Review progress 1/6, current hash
`93BDD14731BBDDE4A3038E8E661F57B656EFA2CC6CF0D6A51DD697DCF552AF60`.


## 2026-12-02 ? Completed R1 real-pipeline output review

R1 finished first-pass prose ratings and then class/severity agreement judgments for six preselected repeat-0 outputs from the real development pipeline run. Preserved exact ratings and rationales in `evaluation/review/phase7_dev_pipeline_R1_output_review.csv` (SHA-256 `C3C15EFFC1E16B606250560AF6A9F9CDC22F838CBF61DCE095AEFAF7D6A98AEE`). Human means: evidence relevance 1.0/2, faithfulness 1.0/2, recommendation 1.5/2. Unsupported prose was marked yes on three cases. Class and severity agreement were each 3/6. R1 identified false abstentions on dev-04, dev-14 and dev-15; dev-20 severity was considered overstated. The six-case, one-reviewer sample is descriptive only. No application changes, label edits, configuration freeze, or held-out scoring were performed. Details in `docs/PHASE_7_EVALUATION.md`.


Stage 1 remediation implemented: opt-in local evaluation tracing, disabled by default, with no decision-policy changes. Focused mocked/deterministic verification: 75 tests passed in 2.07 seconds, including nine new tracing cases. See [Stage 1 tracing](docs/PHASE_7_STAGE_1_TRACING.md) for event definitions, commands, limitations and the approval gate before Stage 2.


Stage 2 remediation update: user approved the severity rubric. Precise rejection codes, narrow polarity support, clause/heading applicability, count-versus-time classification and advisory severity validation are implemented. Targeted verification: 137 passed in 2.36 s. A pre-change traced real run and two sequential post-change runs each completed six cases. Final classifications did not improve on this small sample; dev-20 HIGH became provisional MEDIUM. dev-04 invalid quotes, dev-15 schema/applicability failures and dev-14 injection exclusion remain explicit limitations. R1 is AI-assisted. Details, exact commands and artifacts: [Stage 2 report](docs/PHASE_7_STAGE_2.md). Stage 3 awaits approval; no held-out scoring, freeze or Phase 8.


Stage 3 status (2026-12-03): isolated experimental mixed-injection recovery is implemented behind an evaluator-only opt-in flag; default whole-chunk exclusion remains active. Targeted mocked/deterministic verification passed 142 tests in 2.54 s. The first sequential real-model comparison was stopped by the unchanged resource guard at 2.33 GiB available RAM (minimum 3 GiB); no case ran. A later check found 2.23 GiB. Real-model comparative metrics are pending. R1 is AI-assisted. See [Stage 3 report](docs/PHASE_7_STAGE_3.md) for design, tests, exact commands, limits and separate dev-04/dev-15 proposals. No held-out scoring, configuration freeze or Phase 8.


Stage 3 paired assessment (2026-12-03): user-run default and opt-in real-Ollama development pipelines completed 6/6 each with complete traces. Experimental dev-14 recovered one exact source citation and excluded the malicious sentence from its inference payload; abstentions changed 3 to 2 and citations 3 to 4, all source-verified. Against unchanged agent-authored labels classification agreement changed 4/6 to 3/6; AI-assisted R1 judged dev-14 differently. One-repeat latency is not a speed claim. Keep recovery disabled by default pending broader security review and label adjudication. Details and hashes: [Stage 3 report](docs/PHASE_7_STAGE_3.md). Stage 4 awaits approval; held-out scoring, configuration freeze and Phase 8 remain unstarted.
## 2026-12-03 — Stage 4 separate model-output experiments

Implemented opt-in source-span-ID selection first, followed by opt-in one-time schema correction. Both are disabled in normal operation; injection recovery remains disabled. The span mapper binds exact source text to chunk ID and original offsets with clause and prompt caps. The retry reuses authorized context and strict schema, sends only an application-authored validation explanation, never replays invalid output, and excludes security/citation/policy/timeout/resource failures. Full development selection is bounded to dev-01..dev-30. Original labels/results and locks were preserved.

Nine sequential ten-case batches completed, one repeat per case and configuration. The first all-in-one run stopped at the unchanged RAM guard; an initial span prompt inconsistency was corrected and that first span data retained as superseded. Final default/span/retry agent-authored accuracy: 10/30, 9/30, 13/30; AI-assisted R1 accuracy: 11/30, 8/30, 12/30. Accepted citations: 6/6, 2/2, 9/9 source verified. Retry had 11/12 eligible cases become schema-valid but increased median workflow latency from 10.53 to 13.89 s and introduced a dev-13 false positive. Span IDs abstained 26/30 and are not recommended for adoption. Full table, per-case data and SHA-256 evidence: [Stage 4 report](docs/PHASE_7_STAGE_4.md).

Verification: targeted impact tests 109 passed; focused backend/evaluator 186 passed with JUnit `.cache/verification/phase7-stage4-focused.xml`; frontend unit 13 passed. Restricted-runner full backend/evaluator attempt had 188 passes, one outdated HIGH fixture assertion (fixed and focused-rerun passed) and 24 temporary-directory permission errors. Build and Playwright were blocked by `spawn EPERM`; ordinary-PowerShell full regression remains pending. R1 is AI-assisted, not independent human review. Both experiments remain off, no held-out scoring/freeze/Phase 8.

Follow-up full pytest retry with workspace-local `--basetemp` collected 213: 189 passed, zero failures and the same 24 temporary-directory setup errors. JUnit `.cache/verification/phase7-stage4-full-local.xml`. The affected dashboard/impact/evaluator subset passed 133 tests after the fixture change. Stage 4 summary regenerated with unchanged SHA-256 `8bad3eef866795780ff3e3e72ed44b629515e36208e6ce2db1b7f090d0aceb58`.

## 2026-12-03 — Stage 5 documentation closeout

User accepted Stage 4 and ran the full gate in ordinary PowerShell with 6.62 GiB available RAM and 166.96 GiB free disk. Inspected `.cache/verification/phase7-stage4-full.xml` (SHA-256 `1875243db046f6baae043e680b123d04b646d0f8e85d5d15064da150e7ccef04`): 213 tests, zero failures/errors/skips, 6.659 s. User reported frontend unit 13/13 and production Vite build 45 modules in 953 ms; generated `frontend/dist` timestamps match. Inspected latest Playwright JSON: 2 expected passes, zero unexpected/flaky, 33.700 s. Total automated tests 228/228. These local results supersede the agent runner permission errors for this run.

Completed [Stage 5 report](docs/PHASE_7_STAGE_5_CLOSEOUT.md) and synchronized status, README, decisions, learning guide and evaluation docs. Retain Stage 1 tracing, Stage 2 deterministic checks and advisory severity. Keep Stage 3 injection recovery and Stage 4 schema retry disabled by default; reject span-ID adoption. Existing 400/40, CPU embedding, semantic retrieval, baseline prompt, Ollama model and RAM guards remain proposed, not frozen. Software regression success does not change the measured low impact classification agreement. Independent human review, a genuinely replacement held-out set, freeze authorization and final evaluation remain unmet. No locked annotations, original results, dependencies or production defaults changed; no Phase 8 work.

## 2026-12-03 — Priority 1 isolated relationship/severity experiment

Under explicit authorization, added a strict field-valid `ModelDraft` used only by a development-only opt-in flag. The original Ollama JSON schema hash, prompt and generation settings remain unchanged. An inconsistent severity field is deferred until exact source provenance, security, historical and a narrow active-old/changed-new relationship gate pass. The existing evidence-backed rubric then assigns advisory severity; it never manufactures HIGH. Generalized adversarial tests cover unrelated/current/conflicting/historical and injected evidence, fabricated citations, removals and default isolation.

Three sequential ten-case real-Ollama batches completed at 400/40 semantic retrieval, baseline prompt, no injection recovery, one repeat. Agent macro-F1 0.284→0.331; AI-assisted R1 0.318→0.365; 0.50 milestone missed. Abstentions 22/30 and potential recall 0 persisted. Active-parser schema failures 18/31→0/31 by design, but 15 experimental raw responses would still fail the original class/severity rule. Six of six emitted citations were independently checked against original stored chunks/offsets. Only dev-22 and dev-30 changed to correct direct; dev-03 and dev-23 shifted between wrong classes. Seven cases had different raw model outputs, limiting causal inference. Replaying the original 18 invalid raw responses through the new validator in read-only original workspaces accepted two exact direct findings and abstained on 16. See [report](docs/PHASE_7_PRIORITY_1.md), [summary](evaluation/results/phase7-priority1-severity-separation/summary.json) and per-case CSV.

Targeted backend/evaluator tests 142 passed; full restricted-runner suite collected 225 with 201 passed, zero assertion failures, 24 pytest temp-directory setup errors (JUnit `.cache/verification/phase7-priority1-full.xml`). Frontend unit 13 passed. Vite build and Playwright were blocked by `spawn EPERM`. The successful Stage 4 ordinary-PowerShell gate predates these changes, so the current full regression remains pending manual rerun. No dependency/model/retrieval/embedding defaults, locks, held-out data or annotations changed. Experiment remains off; no Priorities 2–5, freeze or Phase 8.
## 2026-12-03 — Priority 1 manual gate and Qwen comparison setup

The user's ordinary-PowerShell Priority 1 regression gate passed. The inspected JUnit records 225 Python tests with zero failures/errors/skips in 7.559 seconds; the inspected Playwright JSON records 2/2 passes and zero unexpected outcomes in 63.100 seconds. The user reports 13/13 frontend unit passes and a successful Vite build; generated production files and hashes were inspected. Priority 1 was accepted as an experiment but remains disabled by default. Software regression success is separate from the measured 0.331 agent-authored and 0.365 AI-assisted R1 impact macro-F1, both below the unchanged 0.75 target.

For a controlled local model comparison, an evaluation-only Llama/Qwen selector was added to the development pipeline and Qwen's Apache 2.0 model metadata was corrected. Retrieval, embedding, 400/40 chunking, baseline prompt, strict schema, citation and security validation, RAM guard and 3 GiB model-file cap were not changed. The production model default remains `llama3.2:3b`. The targeted backend/evaluator suite passed 143 tests. Three sequential pulls of `qwen3:4b-instruct-2507-q4_K_M` failed at a model blob DNS lookup, leaving Qwen uninstalled. The fresh matched 30-case runs were not started; no comparison metrics or local Qwen compatibility claims were made. See `docs/PHASE_7_MODEL_COMPARISON.md` for logs and manual recovery commands. No held-out data, labels, prior results or dependency locks were changed.
## 2026-12-03 — Completed matched Llama/Qwen3 model comparison

The user completed the manual Qwen3 4B Instruct-2507 Q4_K_M pull after the earlier DNS blocker. `ollama list` showed both Qwen and the preserved Llama model. Available RAM was 4.28 GiB and free VRAM 3,866 MiB before the smoke test. The unchanged preflight accepted Qwen's 2.5 GB Q4_K_M file; one strict JSON smoke request completed in 10.657 s, returned no thinking content and used GPU allocation. Sampled GPU memory used peaked at 2,414 MiB. This checked compatibility only, not classification quality.

Six sequential, traced, ten-case development batches completed: three fresh Llama then three Qwen. Matched case order, development dataset hash, code, 400/40 chunking, CPU embeddings, semantic retrieval, baseline prompt, schema, citation/security validators and generation settings were verified. All opt-in experiments remained off. The independent summary re-read nine emitted citations from original stored chunks and offsets; all nine were exact, but one accepted potential finding per model still disagreed with both label streams. Agent-authored accuracy/macro-F1 was 12/30/0.334 for Llama versus 8/30/0.210 for Qwen; AI-assisted R1 was 13/30/0.369 versus 9/30/0.243. Qwen improved raw schema validity (28/31 versus 16/31) but caused 17 chunk-ID and 8 change-quote rejections and 26 abstentions versus 21. Median workflow latency was 15.448 s versus 9.848 s. Targeted backend/evaluator tests passed 143/143. Full results, matrices, resources, raw/final distinctions and limitations are in `docs/PHASE_7_MODEL_COMPARISON_REPORT.md`.

No production model change, architecture change, held-out scoring, configuration freeze or Phase 8 work occurred. The original 0.75 macro-F1 criterion remains unmet. The earlier download failure entry below remains historical.
## 2026-12-03 — Priority 2 opt-in hybrid experiment

Implemented a narrow source relationship parser in `backend/app/intelligence/relationship.py` and an opt-in branch in `ImpactService`. It explicitly compares actor, action, scope, modality, polarity and value; exact active old/current clauses can receive deterministic direct/no-impact judgments, while ambiguous or indirect cases go to the retained Llama model and historical/contradictory evidence abstains. Findings still go through stored-chunk, original-passage, workspace, version, quotation, applicability, security and severity validation. Production behavior, model, retrieval and embeddings were unchanged. Generalized and adversarial targeted backend/evaluator tests passed 166/166.

The first development diagnostic runs exposed a false positive on a contradictory active clause with different capitalization and terminal punctuation. This was a deterministic defect, not a model failure. It was fixed with case-insensitive active-clause matching and a generalized regression test. Initial diagnostic artifacts were preserved at `evaluation/results/phase7-priority2-diagnostic-precorrection`. A first corrected-baseline attempt stopped on dev-01 when available RAM fell to 2.76 GiB; the unchanged GPU guard prevented inference. The user freed RAM, and a fresh matched baseline and hybrid evaluation then completed sequentially on all 30 development cases.

Final agent-authored accuracy/macro-F1: baseline 12/30/0.331, hybrid 18/30/0.466. AI-assisted R1: 13/30/0.365 and 19/30/0.508. Six cases improved against both streams, none regressed in final class correctness, false abstentions fell from 17 to 12 against agent labels, unsupported positives from one to zero, and exact citations passed 11/11 in hybrid. Potential recall remained zero. Route counts were 11 deterministic candidates, 18 Llama-routed and two explicit applicability abstentions; security filtering excluded two instruction-like cases before inference. Hybrid median workflow time was 8.671 s versus 9.927 s, with sampled GPU peak 2,408 MiB in both. One run and different route mix do not establish stable speed superiority. See `docs/PHASE_7_PRIORITY_2.md` and `evaluation/results/phase7-priority2-hybrid/summary.json`.

The restricted-runner full Python attempt collected 249 tests: 225 passed, zero assertion failures, 24 Windows pytest temporary-directory setup errors; JUnit `.cache/verification/priority2-full.xml`. It does not establish a full regression pass for this change. Priority 2 remains disabled. The agent-authored 0.50 milestone and original 0.75 acceptance target were not reached. No held-out data, locked labels, earlier results, dependency locks, default model, Phase 8 or other priorities were changed.

## 2026-12-04 — Priority 2 acceptance and Priority 3 staged experiment in progress

The user completed Priority 2's ordinary-PowerShell gate: 249/249 Python backend/evaluator tests (7.30 s), 13/13 frontend unit tests, successful 45-module Vite build (1.03 s), and 2/2 Playwright E2E tests (32.5 s): 264 automated passes. The JUnit artifact `.cache/verification/phase7-priority2-manual.xml` was inspected and independently confirms 249 tests, zero errors/failures/skips, 7.293 s; SHA-256 `4c4457bf971ecc9a713449404ec2e33c7f0909147ae9c1fa14c0dde614799cef`. The frontend/build/E2E results are user-reported terminal evidence. Priority 2 was accepted as the leading experiment but remains disabled by default.

Priority 3 was authorized as a separate, reversible experiment. The new staged path selects an exact active source clause, verifies source provenance before inference, asks Llama only for a four-class relationship, then uses application-controlled wording and the existing validator for the finding. It uses no model-authored citation ID, quote or prose. Historical/tied/unsafe clauses abstain; an explicit different actor with matching action/scope cannot support a positive finding. The default path and all earlier experimental defaults remain unchanged. Generalized selection, adversarial, forged-metadata, strict-schema, budget and service tests were added. The focused backend/evaluator subset passed 176/176 and frontend units passed 13/13. A sandboxed full Python attempt reported 231 passes and 24 Windows pytest temp-folder setup errors; Vite encountered `spawn EPERM`. These are environment blockers, not passing full regression evidence.

The first fresh real-Llama baseline process segment (dev-01..10) completed at `evaluation/results/phase7-dev-pipeline-8e9107da4ed342bca1da01e1532f4cd8`. The next segment stopped before evaluating a case because RAM had fallen to 2.74 GiB, below the unchanged 3 GiB guard; preserved artifact `evaluation/results/phase7-dev-pipeline-9779ea697bd0487dbde126941bf084d0`. Windows reported about 3.0 GiB in the Ollama app despite `/api/ps` showing no loaded model. The user was asked to restart Ollama normally and free RAM; no process was force-stopped, guard bypassed or partial result scored. Four matched 30-case configurations and final Priority 3 regression gate remain outstanding. See `docs/PHASE_7_PRIORITY_3.md`.

## 2026-12-04 — Priority 3 full development comparison complete

After resources recovered, all four authorized configurations completed **30/30 cases** in separate sequential ten-case batches. The initial failed batches were preserved and excluded. The user confirmed restarting Ollama during one interrupted baseline batch; another lost the local Ollama connection and its exact trigger is uncertain. Complete batches used the same development dataset, Llama tag, 400/40 chunking, semantic retrieval, baseline prompt, 4096 context, temperature 0 and seed 42; Priority 3's one-field response used a documented 96-token output limit versus 384 for the fuller baseline schema. The twelve complete result artifacts share the same 71 evaluated source hashes. The audit verified all 120 traces and exact original-passage offsets for all 52 accepted citations. It generated `evaluation/results/phase7-priority3-staged/summary.json`, `cases.csv` and `case_changes.csv`, preserving every input artifact hash.

Agent-authored fixed-four-class macro-F1 was 0.334 baseline, 0.466 Priority 2, 0.304 Priority 3 alone and 0.589 combined; AI-assisted R1 was 0.369, 0.508, 0.268 and 0.567. Priority 3 alone produced schema-valid responses on 25/25 attempts but classified none of twelve agent-labeled direct cases correctly. The combined route recovered two of four agent-labeled potential impacts and reduced false abstentions from 12 (Priority 2) to 8, but introduced two unsupported positives on dev-13 and dev-26; both remain insufficient under both label streams. The combined median workflow time was 2.265 s versus Priority 2's 9.187 s in this one run; fewer Llama calls and different background load prevent a stable speed claim. GPU end snapshots occurred after model unload and do not measure peak inference VRAM. The 0.50 milestone was reached only by the unsafe combination; 0.65 and the original 0.75 target remain unmet. Recommend keeping Priority 2 leading but disabled, and keeping Priority 3/combination disabled. No held-out data, locked annotations, dependency locks, production defaults or Phase 8 changed.
# 2026-12-05 — Independent evaluation preparation (proposal only)

The user accepted the selected candidate's three-run repeatability result and authorized only preparation for independent review and a fresh replacement held-out set. Added `docs/PHASE_7_INDEPENDENT_EVALUATION_PLAN.md`, blind reviewer instructions and blank case/output/adjudication Markdown templates. The proposal specifies two independent human labelers, a separate adjudicator and dataset steward, a minimum of 40 new balanced synthetic cases, pre-seal disagreements and SHA-256 sealing. Existing `evaluation/phase7/freeze.py` hashes the old held-out path and cannot be used unchanged for the replacement. No held-out scenario was generated or read, no freeze was executed, and production flags remain off. The 0.75 target remains unmet (0.737689 agent-authored; 0.689458 AI-assisted R1). Await owner approval of the review protocol before manual reviewer/steward work.

# 2026-12-05 — Proposed portfolio-scope Phase 7 closeout and Phase 8 plan

The owner stopped further architecture tuning and independent human/held-out evaluation for now, selected corrected Priority 2 + Priority 3 + evidence-entailment + Priority 4 for future portfolio adoption, and requested a read-only adoption/deployment review. Added `docs/PHASE_7_PORTFOLIO_CLOSEOUT_ADOPTION_PLAN.md` and `docs/PHASE_8_DEPLOYMENT_PLAN_DRAFT.md`; updated status, README, decisions, evaluation and learning documentation. The selected flags remain evaluator-only; the normal application default is unchanged. Three 30-case development repeats remain at 0.737689 macro-F1 against agent-authored labels and 0.689458 against AI-assisted R1, below the unchanged 0.75 target. Independent human review and replacement held-out scoring are deferred, not passed. The old held-out content was not opened; artifacts, locked labels, safeguard settings and historical decisions were not changed. Normal startup wiring, persisted-report compatibility and fresh post-adoption regression/real-Ollama verification are prerequisites before any default change. Phase 8 is planned only, not begun.

# 2026-12-05 — Selectable portfolio adoption gate completed; default still baseline

Added one validated `CHANGELENS_ARCHITECTURE` selector (`baseline` default; `portfolio_candidate` explicit), wired Priority 2 hybrid, Priority 3 staged, evidence-entailment and Priority 4 comparison together in the app factory, and stamped new reports with architecture provenance. Rejected experiments stayed off; no model, retrieval, embedding, chunking, dependency-lock, citation/security or RAM/model guard changed. Added isolated compatibility tests and a ninth-meaningful-change HTTP 413 test; corrected an existing trace-test helper race without changing application concurrency. Historical baseline reports/database records remained readable across baseline → selected → baseline restarts.

Six sequential real-Ollama development batches covered all 30 cases once per mode with identical model/settings. Agent-authored impact macro-F1 was 0.334122 baseline versus 0.737689 selected; AI-assisted R1 was 0.369281 versus 0.689458. Selected citations were 17/17 exact source-valid; 6 agent / 5 R1 false abstentions remained. The original 0.75 target remains unmet. User's ordinary-PowerShell gate passed 296/296 Python, 13/13 frontend units, successful 45-module Vite build, and 2/2 selected-route Playwright E2E, totaling 311/311 tests. Local JUnit and Playwright JSON were checked and hashed; exported browser report confirmed `portfolio_candidate` and Llama. The earlier expected 295 Python tests preceded the added cap test. See `docs/PHASE_7_DEFAULT_ADOPTION_VERIFICATION.md` and `evaluation/results/phase7-portfolio-adoption-verification/`. Independent human/held-out evaluation remains deferred, not passed. Default activation and Phase 8 are not authorized.

# 2026-12-05 — Portfolio default activated in code; full gate pending

With owner approval, changed the validated architecture default and `.env.example` from baseline to `portfolio_candidate`. The baseline option remains for rollback. Adjusted the E2E helper so an unqualified browser run uses the actual application default; an explicit `CHANGELENS_E2E_ARCHITECTURE=baseline` still tests rollback. Updated the selector test. Two targeted tests and isolated health/wiring checks for both modes passed. Recorded 97 source/config hashes and six lock hashes in `evaluation/results/phase7-portfolio-adoption-verification/default_activation_manifest.json`. The full ordinary-PowerShell regression/E2E gate is pending; prior 311/311 evidence predates this default change. No AI evaluation repeat, held-out access, label change, safeguard weakening or Phase 8 work occurred. Original 0.75 impact macro-F1 target remains unmet; independent review and fresh held-out evaluation are deferred.

# 2026-12-05 — Final normal-default gate and portfolio closeout

The user completed the ordinary-PowerShell default-mode gate: 296/296 Python in 8.85 s terminal time (JUnit 8.813 s), 13/13 frontend units, successful 45-module Vite build in 953 ms, and 2/2 Playwright E2E in 26.4 s: **311/311 automated tests**. Verified local JUnit and Playwright files and their SHA-256 hashes; the exported real-Ollama report records `portfolio_candidate` with `llama3.2:3b` and no E2E override was used. Artifact hashes and limitations are in `docs/PHASE_7_PORTFOLIO_CLOSEOUT_FINAL.md`. Portfolio scope is closed; the original 0.75 impact macro-F1 target remains unmet and independent human/held-out evaluation is deferred, not passed. Historical results remain untouched. Phase 8 is not started.

# 2026-12-08 — Stage 8.5 closure and Stage 8.6 preparation

Inspected the corrected 302/302 Python JUnit, the preserved failed JUnit, both 2/2 Playwright result directories and exported architecture metadata. Recorded hashes and evidence limits in `docs/PHASE_8_STAGE_8_6.md`. Reworked the GitHub README, added a synthetic demo/screenshot checklist and interview notes, and excluded private evaluation/held-out artifacts from Git. No model evaluation, dependency installation, data deletion or publishing occurred. The final portfolio gate needs license choice, staged-file audit and real screenshots.
