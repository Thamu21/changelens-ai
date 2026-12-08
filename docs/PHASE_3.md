# Phase 3 accepted ? current review

See [Phase 3 acceptance/evaluation review](PHASE_3_EVALUATION.md) for verified installed dependencies, model integrity, user-run 55-test/live HTTP gates and real metrics. The original implementation/setup notes below describe the earlier pending state and are retained as historical instructions. Use existing locks for reproduction; do not resolve again unnecessarily. Phase 4 is now conditionally authorized and implemented; see PHASE_4.md.

# Phase 3 ? Embeddings and Retrieval

## Objective and acceptance

Index extracted versions with actual local CPU embeddings, retrieve relevant passages with exact provenance, persist vectors, and exclude deleted/outdated versions. Unit mocks establish software behavior only. Acceptance additionally requires the real MiniLM/Chroma script to complete, metrics to be measured and reviewed, and full regression tests to pass. Phase 3 is not complete yet. Phase 4 requires user confirmation.

## Technology explanations and AI concepts

| Concept / what | Why and where | Practical mechanism and example | Alternatives / trade-offs / interview takeaway |
| --- | --- | --- | --- |
| PyTorch: tensor inference runtime | embeddings/local.py runs the model on CPU | Executes numerical operations on token representations; device=cpu and CPU-only wheel preserve GPU RAM for Ollama | ONNX runtime could be lighter but changes the approved inference path; CPU trades throughput for simplicity. Explain inference versus training |
| Tokenization: converting text to subword IDs | MiniLM tokenizer and ingestion/chunking.py | A word may become multiple pieces; limits count pieces, not words. Offset mappings locate each piece in original text | Word counting is easier but can exceed the model budget. Explain why 400 words are not necessarily 400 tokens |
| Chunking: bounded source passages | ingestion/chunking.py | Default 400-token slices with 40-token overlap preserve passage/heading/page boundaries and exact character offsets | Tiny chunks lose context; huge ones dilute evidence. Current chunks stay within each parser passage, so short paragraphs are not merged |
| Embeddings: learned vector representations | embeddings/local.py | MiniLM maps text to 384 numbers; vacation request and annual leave can be close despite different wording | Keywords better preserve exact numbers/identifiers. Similarity does not prove contradiction or impact |
| Embedding windows | embeddings/local.py | MiniLM has a 256-piece limit; each source chunk is split into 220-piece windows with overlap 20, embedded in batches, averaged and normalized | Silent truncation loses evidence; averaging preserves coverage but may blur separate facts. Recheck actual token lengths before encoding |
| Vector database: persistent similarity index | retrieval/vector_store.py uses Chroma PersistentClient | Store vectors under stable chunk IDs, cosine HNSW configuration and version/workspace metadata; SQLite retains authoritative text | Direct matrix search is simple at tiny scale; HNSW is approximate and adds consistency work. No Chroma default model download is used |
| Cosine similarity | search scores | Compare vector directions: dot product divided by the product of vector lengths. Unit-normalized vectors make this a dot product | High score is not calibrated probability. Chroma cosine distance becomes similarity=1-distance |
| Semantic search and top-K | retrieval/service.py | Embed a query, select active indexed versions, retrieve nearest chunks, revalidate IDs/metadata against SQLite and return up to K | Always returns nearest candidates, which can still be irrelevant. Empty results do not prove no impact |
| Cache and fingerprints | embedding_cache table, service.py | Reuse vectors for identical text/model configuration; fingerprint includes model revision, library versions, chunking and pooling settings | Cached data needs invalidation. Old fingerprint indexes are excluded until rebuilt |
| Retrieval evaluation | verify_retrieval.py and retrieval_dev.json | Recall@5 measures relevant sources found; Precision@5 measures how many of five slots are relevant; MRR@5 rewards early first relevant hits | Eight hand-authored queries over ten synthetic documents are development evidence, not generalization. Ground truth predates predictions |

Sentence Transformers provides the text encoder interface over PyTorch. Model: sentence-transformers/all-MiniLM-L6-v2, revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41, upstream Apache-2.0 metadata. Pinned safetensors and tokenizer files are verified against a local SHA-256 manifest. Runtime uses local_files_only=True, trust_remote_code=False and offline Hugging Face settings. Actual model files are not present yet.

Official references:
- https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2
- https://huggingface.co/api/models/sentence-transformers/all-MiniLM-L6-v2
- https://sbert.net/docs/installation.html
- https://download.pytorch.org/whl/cpu/torch/
- https://cookbook.chromadb.dev/core/configuration/

## Architecture and persistence

```mermaid
flowchart TD
 U[Extracted version in SQLite] --> C[Exact-offset source chunks]
 C --> W[Bounded token windows]
 W --> E[CPU MiniLM batched vectors]
 E --> CACHE[SQLite embedding cache]
 E --> V[Persistent Chroma cosine index]
 C --> SQL[SQLite document_chunks]
 V --> READY[Commit index ready after both stores succeed]
 Q[Search query] --> E
 SQL --> FILTER[Latest extracted version per document]
 FILTER --> V
 V --> CHECK[Revalidate candidate IDs and source metadata in SQLite]
 CHECK --> R[Source excerpts and advisory similarity]
```

```mermaid
erDiagram
 Documents ||--o{ DocumentVersions : contains
 DocumentVersions ||--o{ DocumentChunks : contains
 DocumentVersions ||--o| VersionIndexes : tracks
 EmbeddingCache {
  string key PK
  string fingerprint
  json vector
 }
 DocumentChunks {
  string id PK
  string version_id FK
  string document_id FK
  string workspace_id
  int ordinal
  string passage_id
  int start
  int end
  text original_text
  text normalized_text
  int page_number
  string section_heading
  string fingerprint
 }
 VersionIndexes {
  string version_id PK
  string fingerprint
  string status
  string error
  int chunk_count
 }
```

Revision 3 adds tables without altering existing rows. Chunks also have creation timestamps; index records track update time. Unique version/ordinal constraints and deterministic chunk hashes prevent duplicates. Sources remain in SQLite. Chroma stores vector IDs and metadata, not a second authoritative copy of the text.

Indexing is explicit: POST /versions/{version_id}/index after upload. GET on the same path reports status. A repeated request reuses a ready index only if expected IDs still exist; missing vectors trigger rebuild from cached embeddings where available. Partial failure stays index_failed. Restart turns interrupted indexing into a retryable failure. No cross-database atomic transaction is claimed.

POST /search accepts query, top_k (1?20, default 5), and optional document_id. It searches only each document's latest successfully extracted version when that version has a ready current-fingerprint index. A newly extracted but unindexed version suppresses old results; failed extraction leaves the last successfully extracted version eligible. Historical versions remain stored for future comparisons but excluded from active search. SQL filtering happens before vector query and after candidate retrieval.

Deletion first hides the document, then removes Chroma vectors and files before cascading metadata deletion. Failures remain retryable. The derived embedding cache is cleared on deletion rather than retaining vectors derived from removed text. All mutation/search coordination uses the existing single-process lock. Multiple Uvicorn workers are not supported by this design.

## Compatibility, resources and downloads

The official PyTorch index contains +cpu wheels for cp313-cp313-win_amd64. This establishes candidate availability, not compatibility of the full pinned graph. Sentence Transformers, Transformers, Chroma and all transitives must resolve together with the 31 Phase 2 pins unchanged and import successfully. No new Python version or constraint relaxation is authorized.

setup_retrieval.py resolve selects torch from the official CPU index, supplies that exact wheel URL to a combined binary-only resolver, checks baseline pins and rejects nvidia/cuda/triton/torchvision/torchaudio packages. It writes a separate requirements-retrieval.lock and torch-wheel.lock.json only after successful resolution. install uses hashes plus the exact CPU wheel link, not a competing extra package index. Both prior locks remain unchanged. Missing compatible wheels must stop the process.

Planning estimate (not a measured resolution): 0.4?1 GiB package downloads; 2?4 GiB installed/cache footprint. MiniLM required safetensors/config/tokenizer files are roughly 90 MB. The model downloader inspects exact selected file sizes and refuses an unexpected total above 120 MiB. It excludes ONNX, OpenVINO, TensorFlow and duplicate .bin weights. Resolver downloads may occur while checking compatibility, but no packages install during resolve. Minimum guard: 6 GiB free disk and 3 GiB available RAM; higher free RAM is preferable for Windows responsiveness. Initial available RAM was only 0.97 GiB; resolve stopped at 1.37 GiB.

No existing project or standard Hugging Face cache for this model was found during inspection. Repeated model setup verifies its manifest and avoids downloads when intact. Package cache remains on D:. No GPU driver, CUDA toolkit, system settings or Ollama models are changed. Exact Phase 3 dependency licenses remain pending installation.

## Verification and evaluation

Observed: 14 new deterministic tests passed in 1.55s; full collection found 41 tests. No real embeddings, persistent Chroma runtime or retrieval scores have been verified yet.

verify_retrieval.py runs dependency/CPU checks, all 41 tests and the live backend probe, then real model integration in two independent processes. It verifies upload-to-index, active-version replacement, duplicate indexing, long input, exact source references, persisted retrieval after reopening and deletion cleanup. It writes measured Recall@5, Precision@5, MRR@5 and timings to evaluation/results/retrieval-<run-id>.json. Metrics are document-level over five chunk hits with duplicate documents collapsed; the first timed query includes cold model load. The ten-document/eight-query dataset is a small development set, not held-out. Targets are aspirational, and misses must be reported honestly. Final acceptance cannot substitute fake vectors for this run.

## MANUAL ACTION REQUIRED

Action: close memory-heavy applications normally, then run the ordered steps in ordinary PowerShell outside Codex. Reason: low available memory and restricted package access prevent installation/inference here. Safety: no administrator rights, no system settings changes, no document uploads. These commands download packages from package indexes and pinned public model files from Hugging Face into project directories; runtime inference stays local. Test scripts delete only their newly created synthetic documents.

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe scripts/check_resources.py
if ($LASTEXITCODE -ne 0) { throw 'Insufficient resources. Close applications normally and retry.' }

.\.venv\Scripts\python.exe scripts/setup_retrieval.py resolve
if ($LASTEXITCODE -ne 0) { throw 'Resolution failed. Stop and share output; preserve constraints.' }

.\.venv\Scripts\python.exe scripts/setup_retrieval.py install
if ($LASTEXITCODE -ne 0) { throw 'Installation failed. Stop and share output.' }

.\.venv\Scripts\python.exe scripts/download_embedding_model.py
if ($LASTEXITCODE -ne 0) { throw 'Model setup failed. Stop and share output.' }

.\.venv\Scripts\python.exe scripts/verify_retrieval.py
if ($LASTEXITCODE -ne 0) { throw 'Verification failed. Share test output and indicated logs.' }
```

Expected: resource check passes; resolution writes exact locks without changing the baseline; install/pip check/CPU imports succeed; selected model files download once; 55 tests (including 14 manifest regressions added during resume review) and live HTTP check pass; real persistent retrieval checks complete; a JSON file contains actual metrics. These outcomes have not yet occurred. Reproduction after locks exist uses install without another resolve.

Troubleshooting: stop at the first failure. Do not change Python, loosen pins, install a CUDA wheel or alter proxy/permission controls. Share the complete resolver error for conflicts; share pytest traces for tests, or the direct model/Chroma exception for integration. Do not share .env or credentials. Provide command output and the generated metrics JSON. No Phase 4 work starts without explicit confirmation after Phase 3 completion.

Interview questions: How does tokenization differ from splitting on spaces? Why is cosine not confidence? Why recheck vector results against SQL? Why separate mocked tests from real retrieval evaluation?
