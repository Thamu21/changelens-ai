# ChangeLens AI

**Understand what changed. Discover what it affects.**

ChangeLens AI is a local-first document change and impact analysis portfolio prototype. It ingests PDF, DOCX and TXT files, compares versions, retrieves related passages, and exports advisory impact reports with source-verified citations. It runs with Ollama on Windows without a paid API.

> **Quality boundary:** On 30 synthetic development cases, the selected configuration achieved impact macro-F1 **0.737689** against agent-authored labels and **0.689458** against AI-assisted R1. The original **0.75** target was **not met**. Independent human review and a fresh held-out evaluation are deferred. Findings and severity require human review.

## Architecture

```mermaid
flowchart LR
  UI[React dashboard] --> API[FastAPI localhost server]
  API --> ING[PDF / DOCX / TXT ingestion]
  ING --> SQL[(SQLite metadata and reports)]
  ING --> CH[Section-aware chunks]
  CH --> EMB[CPU MiniLM embeddings]
  EMB --> VEC[(Persistent Chroma)]
  API --> CMP[Version comparison]
  CMP --> RET[Semantic retrieval]
  VEC --> RET
  RET --> IMP[Hybrid rules + local Llama]
  IMP --> VAL[Security, applicability and exact citation checks]
  VAL --> SQL
```

```mermaid
flowchart TD
  OLD[Old version] --> DIFF[Meaningful change detection]
  NEW[New version] --> DIFF
  DIFF --> SEARCH[Find active-version passages]
  SEARCH --> REL[Check identity, scope, applicability and entailment]
  REL --> RULES[Supported explicit relationship]
  REL --> LLM[Ambiguous relationship: Ollama]
  RULES --> CITE[Verify stored-source citations]
  LLM --> CITE
  CITE --> REPORT[Advisory JSON and text report]
```

The normal `portfolio_candidate` architecture combines hybrid impact classification, staged evidence selection, evidence entailment and improved comparison. `baseline` is the rollback option. The stack uses FastAPI, React/Vite, SQLite, persistent Chroma, CPU all-MiniLM-L6-v2 embeddings and local `llama3.2:3b` Q4_K_M. The built React UI and API run in one FastAPI process bound to `127.0.0.1`.

## Actual application screenshots

These screenshots use synthetic local documents. They show a working workflow, not a measured AI accuracy result.

| Workspace overview | Version change, 15 to 30 days |
| --- | --- |
| ![Local dashboard with one completed analysis](docs/screenshots/Screenshot%202026-12-08%20094354.png) | ![Source-backed comparison of the old and new leave deadlines](docs/screenshots/Screenshot%202026-12-08%20095505.png) |

| Semantic search | Advisory report |
| --- | --- |
| ![Search passages from the updated policy and the synthetic FAQ](docs/screenshots/Screenshot%202026-12-08%20095401.png) | ![Report with one change and zero candidate affected documents](docs/screenshots/Screenshot%202026-12-08%20095414.png) |

The pictured report found **zero candidate affected documents** in that run; it must not be presented as a successful impact match. The search screenshot shows related source passages, but retrieval alone does not establish an impact. See the [demo guide](docs/PORTFOLIO_DEMO.md) for the full capture sequence.

## Windows installation and operation

Prerequisites: Windows x64, Python 3.13, Node 22.12–22.x and npm 10.x, Ollama with `llama3.2:3b`, a local CPU embedding model, at least **6 GiB free disk** and **3 GiB available RAM** (4 GiB preferred). Follow the [pinned clean-install guide](docs/PHASE_8_STAGE_8_4.md) for a new checkout. The startup script does not install or download anything.

In ordinary non-admin PowerShell, from the project root after pinned Python setup:

```powershell
.\.venv\Scripts\python.exe scripts\check_resources.py
ollama list
Set-Location frontend
npm ci
npm run build
Set-Location ..
# Copy .env.example to .env only if .env does not exist.
.\scripts\start_changelens.ps1
```

Open `http://127.0.0.1:8000/`. Startup checks resources, the model, port 8000, backend and database health before opening the browser. It preserves stored data. To shut down only the managed application process:

```powershell
.\scripts\stop_changelens.ps1
```

For rollback, stop the current run, then use `.\scripts\start_changelens.ps1 -Architecture baseline`. Ollama remains running. On failure, inspect the printed `.cache/runtime/<run-id>/backend.err.log`, port 8000, Ollama and the resource check. Do not lower RAM guards.

### Backup and restore

Stop the application first. Use a new destination for each backup; restore refuses to overwrite existing data. Checksums and compatibility are validated. See the [backup/restore guide](docs/PHASE_8_STAGE_8_3.md).

```powershell
.\scripts\stop_changelens.ps1
.\scripts\backup_changelens.ps1 -Destination .\backups\changelens-backup-001
.\scripts\restore_changelens.ps1 -Backup .\backups\changelens-backup-001 -TargetDataDir .\restored-data
```

Keep backups private and outside the repository.

## Demo and tests

The [synthetic demonstration](docs/PORTFOLIO_DEMO.md) covers upload, versions, semantic search, comparison, impact, citations and report export, plus a screenshot checklist. Use synthetic documents only. One analysis is capped at **eight meaningful changes**; split larger comparisons into smaller versions.

```powershell
.\.venv\Scripts\python.exe -m pytest backend\tests evaluation\tests -q -p no:cacheprovider
Set-Location frontend
npm test
npm run build
npm run test:e2e
npm run test:e2e:production
```

Stage 8.5 passed **302/302 Python**, **13/13 frontend unit**, **2/2 development browser** and **2/2 single-process production browser** test executions, plus a successful 45-module Vite build. The browser modes reuse the same two synthetic scenarios. The exported production report recorded `portfolio_candidate`, `llama3.2:3b` and an exact source-verified citation. See the [verification record](docs/PHASE_8_STAGE_8_6.md). Passing software tests does not establish AI accuracy.

## Security, evaluation and portfolio notes

Uploaded text is untrusted. The system checks file types, workspace/version identity, exact citations, applicability and evidence entailment, and uses prompt-injection screening and memory/model-size guards. Source-valid quotations are not proof of relevance or reasoning quality. The application cannot guarantee discovery of every affected document. Findings and advisory severity need human review; this is not enterprise-certified or production-accuracy validated.

The original **0.75 impact macro-F1** target remains unmet on synthetic development data. AI-assisted R1 is **not independent human validation**; independent review and replacement held-out evaluation were deferred, not passed. See [Phase 7 closeout](docs/PHASE_7_PORTFOLIO_CLOSEOUT_FINAL.md), [evaluation report](docs/PHASE_7_EVALUATION.md), [decisions](DECISIONS.md), [learning guide](LEARNING_GUIDE.md), [interview notes](docs/PORTFOLIO_TALKING_POINTS.md), and [current status](PROJECT_STATUS.md).

Application source is offered under the [MIT License](LICENSE), copyright 2026 Thamu P. **Built with Llama.** This license does not relicense dependencies, model weights or third-party assets. Review the [dependency license audit](docs/DEPENDENCY_AUDIT.md) and [Llama 3.2 Community License](https://dev.meta.ai/llama/llama3_2/license) before redistributing a packaged application. Local databases, uploads, model weights, caches, raw evaluation artifacts, reviewer CSVs, held-out files and personal agent instructions are excluded from Git. No repository was published by this preparation work.
