# Phase 8 local deployment plan â€” draft only

**Current status (2026-12-08):** Stages 8.1-8.5 were locally verified. Stage 8.6 portfolio materials are prepared for owner review. See [Stage 8.6](PHASE_8_STAGE_8_6.md) for artifact hashes, repository audit and publication checks. Older pending notes are historical. No repository has been published.

**Stage 8.5 update, 2026-12-07:** Stage 8.4 clean-copy setup passed by owner confirmation and explicit model-status follow-up. The [deployment regression report](PHASE_8_STAGE_8_5.md) is at the ordinary-PowerShell gate. Stage 8.6 is not authorized.

**Stage 8.4 update, 2026-12-07:** Stage 8.3 closed on owner-reported synthetic backup/restore/restart verification and independently checked manifest hashes. A separate [clean-install copy and offline verification record](PHASE_8_STAGE_8_4.md) are at the ordinary-PowerShell gate. Stage 8.5 is not authorized.

**Stage 8.3 update, 2026-12-07:** Stage 8.2 is closed on owner-confirmed production navigation and shutdown. Offline [backup/restore implementation and verification instructions](PHASE_8_STAGE_8_3.md) are at a separate gate. The older proposed steps below remain historical; Stage 8.4 is not authorized.

**Stage 8.2 update, 2026-12-07:** The owner closed Stage 8.1 and authorized local production serving only. The single-process implementation and pending ordinary-PowerShell gate are in [Stage 8.2 guide](PHASE_8_STAGE_8_2.md). The older two-process workflow below is historical; no later Phase 8 stage is authorized.

**Stage 8.1 update, 2026-12-07:** The owner authorized only local startup/shutdown implementation. See [Stage 8.1 implementation and verification gate](PHASE_8_STAGE_8_1.md). The older proposed manual-terminal workflow below is historical; Stage 8.2 and later deployment work remain unstarted.

**Starting point after Phase 7 portfolio closeout:** The normal-default 311/311 software gate is verified in [the final closeout](PHASE_7_PORTFOLIO_CLOSEOUT_FINAL.md). This document remains a plan; Phase 8 implementation and deployment have not begun and need separate authorization.

**2026-12-05:** The portfolio architecture default was activated with owner approval, but its post-change regression gate is pending. Phase 8 remains a reviewed plan only; no implementation or deployment has begun.

**Approval status, 2026-12-05:** The owner approved the native Windows localhost strategy **in principle**, and requested the PowerShell startup/shutdown workflow below. Phase 8 implementation and deployment remain **unauthorized and unstarted**. The portfolio architecture is verified as an explicit selector but has not been activated as the normal default.

**Planning artifact, 2026-12-05. No deployment work has begun.** Phase 8 and default adoption require the owner's separate approval. The intended audience is a portfolio reviewer or a new developer running ChangeLens AI on the owner's Windows 16 GB RAM / RTX 3050 4 GB VRAM laptop with a â‚¹0 budget.

## Preferred deployment shape

Use **native Windows localhost** first: one FastAPI process, one React production build served locally, existing host Ollama with `llama3.2:3b`, SQLite and persistent ChromaDB under the project data directory, and the existing CPU embedding files. This uses already installed components and avoids GPU-container setup. Docker/Compose can be documented as an optional later path only after checking Docker availability, licensing and RAM overhead; do not make it mandatory. A local laptop service is not an always-online SaaS.

**What:** FastAPI serves API requests; the built React files are the browser UI; Ollama runs the local language model; SQLite stores records and ChromaDB stores vectors. **Why:** They make a repeatable, zero-subscription demo without uploading documents. **How/where:** The browser calls loopback API endpoints; the backend reads/writes `data/`, loads the CPU embedder for indexing/retrieval, unloads it before Ollama inference, and uses the host Ollama loopback endpoint. Alternatives such as a public cloud VM, paid model API or Docker GPU stack add cost and setup risk and are unnecessary for this laptop. The engineering lesson is that packaging and process management are separate from AI model quality; in an interview, explain why storage persistence, model lifecycle and resource checks matter even for a local prototype.

## Proposed implementation order after approval

1. Complete and verify the separate [portfolio default-adoption plan](PHASE_7_PORTFOLIO_CLOSEOUT_ADOPTION_PLAN.md). Record the adopted mode, model digest, dependency-lock hashes and exact regression artifacts. Do not deploy a partly wired experimental route.
2. Inspect installed Python, Node, Ollama, available disk/RAM and the existing embedding/model files. Reuse pinned dependency locks; download nothing unless a prerequisite is genuinely missing and approved. Maintain 3 GiB GPU-mode available-RAM and 5 GiB CPU fallback safeguards, model size cap and one-analysis concurrency.
3. Document one reproducible native startup path in PowerShell. Run backend bound to `127.0.0.1:8000`, serve the Vite production build on localhost (or add a small static host only if justified), keep Ollama at `127.0.0.1:11434`, and use only permitted localhost CORS origins. Provide explicit startup, health/model-status, shutdown and troubleshooting commands. Do not expose ports publicly or change firewall/router settings.
4. Specify persistent storage and backup: SQLite, ChromaDB vectors and uploaded synthetic demo files must survive normal restarts. Test a **copy-based backup and restore** on synthetic data with all app processes stopped; preserve version, report and citation references. Verify deletion removes intended indexes. Never commit `data/`, `.env`, model files, traces or uploads; `.gitignore` already excludes these paths.
5. Provide `.env.example` and a settings table with safe localhost defaults, upload/extraction limits, chunking, retrieval, model timeout and resource constraints. Keep secrets out of source. If there is no authentication, state that access is intended for the local machine only. Uploaded content remains untrusted; prompt-injection screening is a mitigation rather than a guarantee.
6. Run the full post-adoption Python/frontend/build/browser gate and a clean-install walkthrough on a separate local checkout or isolated data directory. Use synthetic PDFs/DOCX/TXT for upload, version history, comparison, search, impact analysis, JSON/readable export, restart persistence, and confirmed deletion. Verify failures below RAM guard and when Ollama is unavailable. Record actual command output and hardware snapshots.
7. Prepare a portfolio demo script and screenshots from the working app. Include the measured 30-case development results, the unmet 0.75 target, AI-assisted R1 provenance, deferred independent review/held-out evaluation, eight-change analysis cap, and advisory nature of severity. Avoid customer or confidential files.
8. Only if native deployment is stable and the owner asks for it, evaluate optional Dockerfiles/Compose with host Ollama connectivity and mounted persistent data. Measure extra RAM on this laptop before recommending it. Docker is not yet present in this repository and is not required for the zero-budget native demo.

## Phase 8 review gates

- Owner explicitly approves default adoption implementation and its new regression evidence.
- Owner separately approves Phase 8 implementation/deployment after reviewing this plan.
- Native localhost startup, persistent storage, health/model status, full synthetic workflow and export succeed from documented commands.
- Resource checks remain active; no cloud inference, subscription, admin rights, public network exposure or new model download is presumed.
- Documentation distinguishes portfolio readiness from unmet original Phase 7 quality acceptance. No claim of independent validation, production accuracy or certified security.

Until those approvals, these are **planned tasks**, not completed features or verified deployment claims.

## Draft native PowerShell startup and shutdown workflow

This is a **proposed Phase 8 operator workflow**, included for review. Do not treat it as a completed deployment or run it on confidential documents. After default adoption is separately approved and a production build passes, open three ordinary PowerShell terminals. Everything binds to the local machine.

**Terminal 1 â€” prerequisites and local Ollama.** From the project root:

```powershell
Set-Location 'D:\Python\changelen-ai'
if (-not (Test-Path -LiteralPath '.\.venv\Scripts\python.exe')) { throw 'Python venv missing. Follow the pinned local setup instructions before starting.' }
if (-not (Test-Path -LiteralPath '.\frontend\dist\index.html')) { throw 'Production frontend build missing. Run npm run build in frontend after verification.' }
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) { throw 'Ollama command missing. Start the existing local Ollama installation; do not download a model automatically.' }
.\.venv\Scripts\python.exe scripts\check_resources.py
ollama list
Invoke-RestMethod 'http://127.0.0.1:11434/api/tags'
```

Expected: a positive disk/RAM report, `llama3.2:3b` in `ollama list`, and a JSON model list from localhost. If the REST call fails, start Ollama from its existing Windows app or in this terminal with `ollama serve` and retry. If Llama is missing, stop; do not silently substitute Qwen or download another model. If available RAM is below 3 GiB (or 5 GiB for CPU-only inference), close memory-heavy applications normally and retry; do not weaken the guard.

**Terminal 2 â€” backend.** After the eventual adoption approval, the chosen architecture will be the normal default. Until then, the selector can be set explicitly for verification only. Start the backend locally:

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
```

In a fourth PowerShell window, check:

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/health'
Invoke-RestMethod 'http://127.0.0.1:8000/models/status'
```

Expected: health `status=ok`, `database=ok`, and model status `available=true`. If port 8000 is in use, stop the conflicting local process or inspect it; do not switch to a public bind address. If the database is unavailable, check `data/` permissions and free disk space before retrying. A healthy database does not guarantee model readiness.

**Terminal 3 â€” built frontend preview.** The current Vite configuration proxies `/api` to the local backend in preview mode, so the browser can stay on one origin:

```powershell
Set-Location 'D:\Python\changelen-ai\frontend'
npm run preview
```

Open `http://127.0.0.1:4173`. If the page is missing or stale, run the verified production build in `frontend` and restart preview. If the page loads but API actions fail, check backend health and the preview proxy; do not expose either service to the network.

**Shutdown:** press **Ctrl+C** in the frontend preview terminal, then in the backend terminal. If this workflow started `ollama serve` in Terminal 1, press **Ctrl+C** there last. If Ollama was already running as a shared Windows app, leave it running or quit it normally from its tray icon when no other local work needs it. Confirm the preview and backend windows have exited; normal shutdown should retain `data/` persistence. This workflow performs no automatic deletion or system setting change.
