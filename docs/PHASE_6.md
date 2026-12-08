# Phase 6 — Local frontend

Accepted on 2026-12-02: 128 backend tests and live health passed; both real browser workflows passed. See the final acceptance record below. Earlier pending checks and manual actions are retained as historical troubleshooting evidence and no longer require repetition. Phase 7 has not started.

## Phase 5 acceptance evidence

Both `evaluation/results/impact-680d85a679cd45f09735fbb45d5ecde7.json` and `impact-255e1e3773384240bedd5ec6f0bfe9de.json` record successful real Ollama integration and regression/live HTTP verification. Each contains one verified DIRECT_IMPACT / MEDIUM handbook finding for the 15-to-30-day requirement and two insufficient-evidence findings: screened document instructions and an unrelated candidate with an invalid quotation. The latter is a rejection, not a successful NO_IMPACT prediction. Processing durations were 17.105063 s and 15.052443 s.

The first JUnit file is `.cache/verification/afb00e517e1946b19caff77a84c60314/pytest.xml`: 123 tests, zero failures/errors/skips, 5.869 s (terminal rounded to 5.88 s). The second is `.cache/verification/a76d41b7fc1445a6825860acd960be6e/pytest.xml`: 123 tests, zero failures/errors/skips, 5.762 s. **Health reports are the adjacent `verification.json` files**, both recording tests_passed=true and application/database=ok.

The model was existing local llama3.2:3b, Q4_K_M, context 4096, output budget 384. User-measured RAM was 4.38 GiB and free VRAM 3836 MiB. All 112 Python pins/resolver hashes and 31 earlier pins remain preserved. No models, CUDA packages or Python dependencies were added. CPU-only PyTorch and the existing embedding manifest constraints remain unchanged. Earlier license obligations, including Llama's Community License, still apply.

These are repeat runs of a small synthetic development workflow, not independent held-out evaluations. Exact source matching does not establish correct reasoning; severity is advisory. No impact macro-F1, exhaustive affected-document coverage, calibrated probability or comprehensive injection resistance is claimed.

## Design and learning rationale

| Technology/decision | What, why and practical operation | Location, alternatives and trade-offs |
| --- | --- | --- |
| React | Components render state into the DOM. Uploading a file updates busy/error state; the returned document ID determines navigation. React escapes source text by default. | `frontend/src/pages` and `components`. Plain DOM code is possible, but repeated asynchronous screens become harder to maintain. React adds a build/runtime dependency. |
| Vite | A local development server transforms JSX and bundles production assets. `/api` is proxied to localhost:8000, keeping browser calls same-origin. | `vite.config.js`. Webpack is an alternative with more configuration. Preview is for local verification, not a production deployment architecture. |
| Bootstrap CSS | Provides familiar form, button, spacing and responsive primitives. Restrained custom CSS supplies the sidebar and report/diff presentation. | `main.jsx`, `styles.css`. No Bootstrap JavaScript; React owns interactions. Tailwind/custom CSS are alternatives. CSS classes alone do not guarantee accessibility. |
| React Router | Maps URLs to actual document, version, comparison and analysis IDs. Back/forward and direct links preserve useful context. | `App.jsx`. A hand-written router is possible but duplicates navigation behavior. Production hosting must later support SPA fallback. |
| Local state and one health context | `useState` owns form/filter state; health Context shares availability. The server remains authoritative. | `Layout.jsx`, page components. Redux/query-cache libraries could help a larger application but are unnecessary here. Some bounded repeated GETs remain. |
| Fetch and resource hook | One client handles JSON, multipart, abort, timeout and error envelopes. A hook cancels stale requests, avoids overlapping polls and backs off after errors. | `services/api.js`, `hooks/useResource.js`. Axios or query libraries are alternatives. No optimistic destructive updates or automatic POST retries: a timed-out request may still finish. |
| Background polling | POST /analyses returns 202 and an ID. GET status every two seconds shows actual backend stages/progress and stops at terminal state; health polls every 30 seconds. | `pages/Analyses.jsx`. SSE/WebSockets reduce polling but add lifecycle complexity. Three consecutive GET failures stop automatic retries and show manual retry. |
| Evidence-first presentation | Render exact source excerpts separately from AI advisory recommendations. A verified badge means stored quotation validation, not correct reasoning. | `pages/Report.jsx`. No raw HTML or model-generated HTML rendering. Similarity scores are not probabilities. |
| Native dialog and accessible controls | Deletion requires a dialog, initially focused on Cancel. Labels, text status, keyboard focus, skip link, reduced motion and mobile navigation support accessible use. | `components/ui.jsx`, `Layout.jsx`. A component library is an alternative; actual keyboard, contrast and screen-reader checks remain necessary. |

Learning outcome: build an asynchronous, typed-backend-driven interface without moving retrieval, diffing or citation rules into the browser. Interview example: “A 202 response gives a job identity; polling follows persisted progress, while report retrieval independently revalidates evidence. React only presents those results.”

## API integration and scope

Existing API contracts were inspected and preserved. Two additive read-only routes provide presentation data: GET `/dashboard` returns real SQLite counts/recent records; GET `/comparisons?offset=0&limit=20` lists saved summaries without full source payloads. Both are local-workspace scoped. No schema or Python dependency changes were needed.

Ready index totals include historical versions; the UI labels that scope. Recent high-priority findings are drawn from the latest five completed reports, revalidated through the existing report service, and limited to five findings. They are not an exhaustive priority queue. Library metadata makes at most 20 per-row version requests for the current page; a future measured bottleneck can justify a bulk API. Search query filtering is server-side; processing/status filters clearly apply to the displayed page.

| Screen | Real backend integration |
| --- | --- |
| Dashboard | `/dashboard`, `/health`, `/models/status`; document/version/index/comparison/analysis summaries |
| Library/detail | `/documents`, multipart uploads, version history and source preview, index POST/GET, confirmed DELETE |
| Semantic search | POST `/search`; cosine score, exact excerpts and source/version links |
| Comparison | Existing compare POST/detail GET; old/new passages, meaningful/cosmetic classifications, numerical and movement metadata |
| Analysis | POST `/analyses`, persisted status polling, explicit model unavailable/error states |
| Reports | Existing report GET and JSON/TXT export; severity and classification filters, verified citations and advisory recommendations |
| System status | Real health/model configuration; read-only because no settings mutation API exists |

For “15 days” becoming “30 days”, the backend identifies the edit and preserves exact passage offsets. The UI highlights those supplied offsets; it does not redetect changes. Python counts Unicode code points, whereas JavaScript string indices count UTF-16 units: the renderer uses `Array.from` so an earlier emoji cannot shift the highlight onto the wrong characters. Related handbook findings link to the cited historical version, not whichever version happens to be latest.

```mermaid
flowchart LR
  UI[React pages] --> Client[Fetch /api client]
  Client --> Proxy[Vite loopback proxy]
  Proxy --> API[FastAPI existing services]
  API --> DB[SQLite sources / jobs / reports]
  API --> Vectors[Chroma + CPU embeddings]
  API --> LLM[Existing local Ollama]
  DB --> Validation[Independent source validation]
  Validation --> Report[Verified excerpts + advisory findings]
  Report --> UI
```

## Verification completed and pending

- Node 22.14.0 / npm 10.9.2 inspected before setup. Installed Edge and Chrome found; browser tests use Edge without downloading Chromium.
- Latest setup preflight: 183.39 GiB disk free, 3.79 GiB available RAM. Actual inference performs the existing RAM/VRAM checks again, releases embedding weights and serializes local inference.
- 46 focused backend dashboard/impact tests passed in 1.92 s. One pytest cache-write warning reflects restricted filesystem access. Three new summary tests bring the complete backend suite to 126; collection verified all 126 tests in 0.90 s. Collection is not execution.
- All 13 Node tests passed in 82.76 ms: request contracts, error/abort/timeout behavior, multipart, exports, terminal status and Unicode exact-span rendering. Node's no-isolation mode avoids this session's worker spawn restriction. These tests do not mount React or establish browser correctness.
- Setup/config/E2E JavaScript syntax checks passed. JSX compilation, layout inspection, accessibility review, complete 126-test regression and live frontend E2E remain pending.
- `npm run setup` stopped with ENOTCACHED for @playwright/test because managed npm is offline. No package-lock.json or node_modules was fabricated. Direct dependencies are exactly pinned, but reproducible transitive locking is **not complete** until setup succeeds. No runtime/browser success is claimed.

The real Playwright test uploads synthetic old/new leave policies and a handbook into an isolated SQLite/Chroma directory, indexes, searches, compares, runs local Ollama, checks accepted evidence, downloads both reports, exercises cancel/confirm deletion and takes desktop/mobile screenshots. It never attaches to the user's data workspace. It refuses occupied test ports rather than reusing an unknown server. Real model output can vary; a failed finding assertion must be investigated, not loosened to force a pass. A separate mobile test checks navigation and horizontal page overflow. Full screen-reader and browser compatibility coverage is not automated.

## MANUAL ACTION REQUIRED

**Action:** Resolve the npm lock, build and run the real browser acceptance workflow in ordinary PowerShell. **Reason:** this agent's managed offline cache lacks required packages; dependency resolution and browser validation cannot be completed here. This is a tooling limitation, not a new approval requirement. **Location:** project root, then `frontend`. **Safety:** downloads only pinned frontend development packages from npm; no paid service, model download, public exposure, administrator access or security-setting change. Tests create isolated synthetic documents and delete only their disposable synthetic example. Resource-intensive inference is local and checked by the backend. Stop your own local dev servers normally before the tests so ports 8000/5173 are free.

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe scripts/check_resources.py
# Stop after any failing command; do not continue to dependent steps.
ollama list
ollama ps
.\.venv\Scripts\python.exe scripts/verify_backend.py
Set-Location frontend
node --version
npm --version
npm run setup
npm run test:e2e
```

Keep the existing llama3.2:3b model; no `ollama pull` is needed. If other large models are loaded, close their owning applications normally before inference. Setup checks resources, generates a real npm v3 lock, validates registry/integrity metadata, runs `npm ci --ignore-scripts`, verifies direct pins/protected Python lock hashes, writes `docs/FRONTEND_DEPENDENCY_INVENTORY.json`, runs unit tests and builds. Browser downloads are disabled. Inventory is for license review; it does not certify commercial compliance or absence of vulnerabilities. Review resolved license files and security advisories before accepting/distributing the graph; no automatic dependency upgrades are authorized by the helper.

**Expected result:** 126 backend tests and live HTTP health pass; npm setup completes, including 13 frontend unit tests and a production build; both browser tests pass. Browser results, screenshots and report downloads are saved beneath `.cache/frontend-e2e/<run-id>/`; JUnit and health remain beneath `.cache/verification/<run-id>/`. Keep `frontend/package-lock.json` as source-controlled reproducibility evidence once generated.

**Troubleshooting:** for ENOTCACHED/network/proxy errors, share the error and do not override managed controls. For unsupported Node engines, report versions before changing system software. If Edge is absent, report that rather than downloading a browser automatically. If RAM/VRAM is insufficient, close unnecessary applications normally and rerun resource checks. A 409 while the LLM owns memory is a deliberate constraint; wait for its completion. For model or citation failures, keep the artifacts and inspect the backend error/report. Do not weaken source validation to make tests pass.

**Confirmation:** provide setup/build output, generated lock and inventory, backend verification directory, browser results.json and screenshots. Phase 6 acceptance requires reviewing these results. Phase 7 still requires separate explicit confirmation.

For normal development, start the documented backend command in one terminal and `npm run dev` from frontend in another; open http://127.0.0.1:5173. For a built local preview run `npm run preview` and open http://127.0.0.1:4173, with the backend still running. Use synthetic documents. No authentication, tenant isolation or production deployment is introduced in this phase.

## Continuation review ? 2026-12-02

The existing backend run `342a0fd97ae04f609278d5afa8599a99` passes all 126 tests (5.856 s, no failures/errors/skips) and live HTTP health. The existing npm v3 lock and 125-entry inventory match direct pins, installed versions and registry/integrity metadata. Existing dist assets predate this continuation; they do not prove the latest layout fix builds.

Browser result `316f5e8c-1c26-422a-b0ab-f70c5e731932` contains two failures, not two unexecuted tests. Analysis correctly stopped at the RAM guard; its failure snapshot explicitly reports insufficient RAM. The mobile library overflowed the viewport. Pagination now wraps and search inputs can shrink. The browser workflow now reports a terminal job error without waiting four minutes, and a shared inherited run ID keeps artifacts together across Playwright workers. These changes need browser verification. No resource guard was lowered.

Current checks: 13 Node tests passed in 89.6749 ms; modified JavaScript syntax checks passed. Both browser and Vite build attempts failed with `spawn EPERM` (Vite at esbuild service launch). No packages were installed and no model generation was run in this continuation. Existing browser screenshots were inspected; current visual acceptance remains pending.

### MANUAL ACTION REQUIRED

- **Action:** Run the remaining build and browser checks in ordinary PowerShell.
- **Reason:** This agent session cannot spawn the required build/browser subprocesses (`EPERM`).
- **Safety:** Local build and isolated synthetic test data only; existing packages, Edge and Ollama are reused. No administrator privileges, public service, paid operation or permission-setting change.
- **Location/instructions:** Close unnecessary applications normally to free RAM; leave test ports 8000/5173 free. Run the following, stopping after any failed command. No setup/reinstallation or backend regression repetition is needed.

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe scripts/check_resources.py
Set-Location frontend
npm run build
npm run test:e2e
```

- **Expected result:** Production build succeeds and both browser tests pass. Artifacts should now share one `.cache/frontend-e2e/<run-id>/` directory, including results.json and desktop/mobile screenshots. The desktop test must reach real Ollama findings, verified citations, exports and deletion confirmation.
- **Troubleshooting:** If analysis fails for memory, close unused applications normally and retry; do not lower safety thresholds. If EPERM persists in ordinary PowerShell, share the complete error without changing security settings. A model/citation failure needs investigation, not a weakened assertion.
- **Confirmation:** Share the new run directory/results and build output. Phase 6 is not accepted until browser results and screenshots are reviewed; Phase 7 has not started.

## 2026-12-02 ? Follow-up on browser run c954e90a

User supplied successful Vite production build (45 modules, 958 ms). Browser run `c954e90a-87d2-4357-8fe4-87b79be4841b` still failed RAM admission and mobile overflow; prior pagination change did not resolve the latter. Shared artifact directory and immediate analysis-error reporting worked.

Implemented: release cached embedding weights under the shared lock before the initial LLM preflight; retain the later post-retrieval unload, embedding suspension and resource check. RAM errors now show measured free RAM, required RAM, GPU/CPU mode and free VRAM. Thresholds are unchanged. This can avoid counting retained weights against the initial check but cannot guarantee enough system RAM; loading embeddings again may add latency and native allocations can persist.

Contained absolute accessibility labels using positioned table cells/table scroll container/toolbar. This addresses a likely overflow source; actual browser confirmation is still pending. Added mobile width/element diagnostics and a full-page screenshot before the assertion. Mobile test now seeds a synthetic document itself so it can test a populated table independently of model inference.

Verification: 58 affected impact/retrieval/dashboard tests passed in 2.36 s; 13 Node tests passed in 71.1389 ms; modified E2E syntax passes. Two new regression cases verify unloading before both memory checks and rejection without generation when memory remains insufficient. The first test attempt exposed a test race: terminal status is saved before worker cleanup. Waiting for worker completion fixed the test; no runtime status logic was changed. Latest browser attempt remains blocked by spawn EPERM. Full backend suite now has 128 expected tests; previous 126-test pass predates these backend changes. Current real-model/browser success is not claimed.

### Remaining manual verification after follow-up fixes

**Action/reason:** Run the updated backend regression and frontend build/browser tests in ordinary PowerShell because this agent cannot spawn browser/build subprocesses. **Safety/location:** Project directory only; existing dependencies, local services and isolated synthetic data. No administrator access, downloads or security-setting changes. Leave ports 8000/5173 free; close unused applications normally for memory headroom.

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe scripts/verify_backend.py
Set-Location frontend
npm run build
npm run test:e2e
```

Stop after any failure. **Expected result:** 128 backend tests and live health pass, build succeeds, both browser tests pass. **Troubleshooting/confirmation:** Share output and the new results directory. RAM failures now include measurements; do not lower thresholds. For remaining overflow, share the attached mobile-layout JSON and screenshot. Phase 6 remains pending; Phase 7 has not started.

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
