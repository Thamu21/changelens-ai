# Phase 0 assessment and plan

Inspection date: 2026-12-01. Governing specification: ../AGENTS.md, all 23 sections. No application code or dependencies installed in this phase.

## Environment

| Item | Observed result |
| --- | --- |
| Workspace | D:\Python\changelen-ai; initially only AGENTS.md, no Git repository |
| OS | Windows 11, build 26200 |
| Python | Default 3.13.1; launcher also lists 3.14; no 3.11 listed |
| Node / npm | 22.14.0 / 10.9.2 |
| Git | 2.49.0.windows.1 |
| Ollama | 0.40.19; list/show/ps commands work |
| Installed model | llama3.2:3b, 3.2B parameters, Q4_K_M, approximately 2 GB |
| GPU | RTX 3050 Laptop, 4096 MiB total, 3661 MiB free at inspection; driver 621.40 |
| CPU | AMD Family 25 Model 68; 12 logical processors; precise marketing name unverified |
| RAM | Windows memory API: 15.21 GiB usable total, 1.14 GiB available at inspection |
| Disk | C: 13.99 GiB free; D: 185.25 GiB free |
| uv | Not found on PATH |
| Docker | Not found on PATH or usual Docker Desktop executable location; not exhaustive proof of absence |
| Existing environment | No project virtual environment. Global Python packages inspected; do not reuse that environment |

WMI OS/CPU/disk queries returned Access denied. Python platform and disk APIs and nvidia-smi supplied independent observations without escalation. RAM was subsequently measured through GlobalMemoryStatusEx. User reports Ryzen 5. Available RAM was low: recheck before installations or inference, and request closing memory-heavy apps if necessary. Do not terminate user processes automatically. GPU availability does not prove successful model inference. No model was loaded or benchmarked.

## Dependencies and hardware plan

Use the available Python 3.13 with standard venv provisionally. Resolve Windows wheels for the complete AI dependency set before committing to it; do not assume compatibility from a minimum Python version. If resolution fails, document the exact conflict and request approval for a supported Python installation. No Python installation is required now.

Phase 1: FastAPI, Uvicorn, Pydantic settings, SQLAlchemy, pytest and HTTPX. Phase 2: python-multipart, python-docx and pypdf. Phase 3: Sentence Transformers, CPU PyTorch and persistent ChromaDB. Phase 5: use HTTPX for the local Ollama API. Phase 6: React, Vite, Bootstrap and React Router with native Fetch. Phase 7: metrics packages only where needed. Resolve and pin compatible versions and transitive dependencies at each introduction; preserve Python and npm lock artifacts. Verify Node engine constraints before selecting Vite. No global package changes.

Prefer pypdf as the specification's permitted PDF alternative: its BSD-3-Clause license avoids introducing PyMuPDF's AGPL/commercial licensing choice. Text extraction quality must still be tested; neither supplies OCR in this plan. Inspect exact package and model licenses, including transitive dependencies and notices, before distribution. Llama 3.2 has its own community license, not a generic permissive software license.

Reuse llama3.2:3b for initial evaluation: one inference request at a time, proposed context 4096 tokens, bounded output and evidence, timeout and at most one retry. These are starting settings, not measured optimal values. Use CPU embeddings initially to reserve VRAM for Ollama. Start embedding batches at 8 and tune from measurements. Use all-MiniLM-L6-v2 only after cache inspection and model license/revision verification. Preserve 300–500-token source chunks, but ensure embedding inputs respect the selected model's actual token limit using smaller embedding windows when necessary. Never silently truncate evidence.

Keep future virtual environments, package caches and embedding caches on D: within project-local ignored paths. Do not move existing Ollama models. Use the installed quantized model before downloading alternatives. Measure latency, memory, output validity and evidence quality; test CPU inference fallback separately. No CUDA toolkit or driver changes planned.

References checked during planning:
- https://www.sbert.net/docs/installation.html
- https://pytorch.org/get-started/locally/
- https://pymupdf.io/licensing
- https://pypdf.readthedocs.io/_/downloads/en/5.4.0/pdf/

## Architecture and information flow

A modular monolith has one backend process with independently testable modules. It reduces deployment and memory overhead while retaining boundaries that can later be extracted. The alternative is multiple services, with extra coordination and operational cost that this local MVP does not need.

```mermaid
flowchart TD
 UI[React dashboard] --> API[FastAPI contracts]
 API --> ING[Validate and store upload]
 ING --> PARSE[Extract original text and normalize]
 PARSE --> CHUNK[Section-aware chunks]
 CHUNK --> EMB[CPU embeddings]
 EMB --> VECTOR[Persistent ChromaDB]
 ING --> DB[(SQLite metadata and sources)]
 CHUNK --> DB
 API --> DIFF[Deterministic version comparison]
 DB --> DIFF
 DIFF --> RET[Change-specific retrieval]
 VECTOR --> RET
 RET --> LLM[Local Ollama impact analysis]
 LLM --> VALID[Pydantic and independent citation checks]
 DB --> VALID
 VALID --> REPORT[Stored JSON and readable report]
 REPORT --> UI
```

Uploads receive generated storage IDs, size/type validation and content hashes. Original text remains available for exact citations; normalized text is derived. PDF page numbers are retained where real; DOCX/TXT use paragraph/section IDs. Old versions stay available for comparisons. Only a successfully indexed version can become active. Extraction-only success is distinct from indexing readiness.

SQLite is authoritative for documents, source passages, version states, analyses and reports. ChromaDB is a derived index using the same chunk IDs. An indexing failure leaves a retryable failed state, never a false ready state. Idempotent index writes and reconciliation handle the lack of a shared transaction. Retrieval rechecks active version and workspace membership against SQLite. Deletion excludes records from retrieval immediately, then performs retryable file/vector cleanup; historical reports explicitly flag unavailable sources.

Analysis requests return a job identifier (202 Accepted). A bounded in-process worker executes one analysis at a time; SQLite stores progress. On restart, interrupted jobs are marked interrupted, not completed. Polling keeps the UI responsive. Multi-process execution and durable distributed queues are deferred.

Diffing preserves exact old/new passages and stable change IDs. Numerical changes cannot be dismissed by high semantic similarity alone. Semantic retrieval comes first; keyword and hybrid ranking must earn adoption through evaluation. Local inference receives bounded evidence as untrusted data, no executable tools. Citation validation proves traceability, not the truth of every inference; relevance and unsupported claims need separate evaluation.

## Initial relational model

```mermaid
erDiagram
 Workspaces ||--o{ Documents : scopes
 Documents ||--o{ DocumentVersions : contains
 DocumentVersions ||--o{ DocumentChunks : contains
 Workspaces ||--o{ Analyses : scopes
 Analyses }o--|| DocumentVersions : compares_old
 Analyses }o--|| DocumentVersions : compares_new
 Analyses ||--o{ DetectedChanges : records
 DetectedChanges ||--o{ ImpactFindings : informs
 ImpactFindings ||--o{ EvidenceReferences : cites
 DocumentChunks ||--o{ EvidenceReferences : supports
 Analyses ||--o{ Reports : produces
```

Use generated primary keys, enforced foreign keys, UTC creation/update timestamps and explicit processing states. Unique document/version-number and version/chunk-ordinal constraints prevent duplicates. Hash deduplication is workspace-scoped; indexes support workspace, active version, job state and foreign-key lookups. Analyses record immutable compared-version IDs and model/configuration snapshots. Evidence references retain chunk/version IDs and verified excerpts. A local workspace key separates synthetic demo data; it is not authentication or production tenant isolation. Detailed migrations will be specified before implementing each entity.

## Security and API plan

Localhost bindings, exact development CORS origins, generated storage paths, streamed upload limits, safe output rendering, parameterized SQL and redacted logs are mandatory. No uploaded content goes to external services. Download models separately from offline runtime; inspect and disable telemetry where applicable. Secrets, uploads, databases, caches and model weights stay outside Git.

GET reads resources; POST creates uploads/comparisons/jobs; DELETE removes a document through coordinated cleanup. Pydantic defines request/response contracts and consistent error bodies. Plan 201 for created resources, 202 for queued analysis, 404 for missing IDs, 409 for conflicts, 413 for oversized files, 415 for unsupported types and 422 for invalid inputs. Publish OpenAPI docs. Required routes remain those in AGENTS.md section 11.

## Milestones and acceptance gates

| Phase | Deliverable and gate |
| --- | --- |
| 0 | Environment assessment, plans, diagrams and directory scaffold reviewed |
| 1 | Isolated environment, configuration/logging, database initialization and health endpoint; tests and actual startup pass |
| 2 | Safe PDF/DOCX/TXT upload, extraction, versions and metadata; valid/invalid file tests pass |
| 3 | Chunking, local embeddings and persisted retrieval; relevance, metadata and inactive/deleted filtering tests pass |
| 4 | Hybrid diff and structured changes; numerical, reordered and cosmetic fixtures pass |
| 5 | Ollama analysis, validated evidence, progress and JSON/readable reports; mocked failure tests plus real leave-policy case |
| 6 | All seven dashboard pages connected to real APIs; complete synthetic workflow passes |
| 7 | At least 50 independent labels with held-out cases; measured change/retrieval/impact/evidence metrics and timings |
| 8 | Native and Docker startup documentation, persistence, demo and portfolio artifacts verified |

Each phase requires essential tests before dependent work and user confirmation before the next phase. Mock tests establish software behavior, not model quality. Aspirational metrics in AGENTS.md remain targets, not current results. Q&A and SaaS features are deferred. Future PostgreSQL/authentication/tenant isolation/queues require explicit design; hosted infrastructure may introduce costs.

## Manual actions

No installation or administrator action is needed for Phase 0. Docker is optional and deferred. Dependency downloads and compatibility resolution remain unperformed. Confirm Phase 1 before creating the environment or application. This gate comes from AGENTS.md sections 21 and 23.
