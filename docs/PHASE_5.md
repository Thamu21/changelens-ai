# Phase 5 — Local LLM impact analysis

Accepted after review of both manual 123-test/live HTTP/real Ollama verification runs. See [Phase 6 acceptance evidence](PHASE_6.md) for exact artifacts, health report locations and measurements. Earlier pending-gate notes below are historical; Phase 6 is now authorized and implemented in source, awaiting frontend build/browser acceptance.

## Phase 4 acceptance and warning fix

Reviewed `evaluation/results/comparison-5f72a1b553374c52843e0b69517679c4.json`: integration_passed, regression_and_live_http_passed and real_cpu_embeddings are true. `.cache/verification/1b955626c517491e8cbf5cb7e88012da/pytest.xml` contains 77 tests, zero failures/errors/skips, suite time 6.481 seconds (user terminal: 6.52 seconds). The adjacent verification.json records successful tests and HTTP application/database status ok. The report records exact offsets, stable change identity, deterministic computation 3.67 ms and semantic computation 10.975 s including model initialization. The verifier checks reopen/persistence/deletion before writing its success artifact. Phase 4 is accepted within its documented scope; this is not a general comparison-quality benchmark.

Inspected installed Sentence Transformers 5.7.0 source: deprecated `get_sentence_embedding_dimension()` forwards directly to `get_embedding_dimension()`. Updated both application and retrieval verifier call sites to the supported method. Real Phase 5 CPU indexing ran successfully with no such FutureWarning. No package or model pins changed. Existing dependency audit still verifies 112 installed pins/resolver hashes and all 31 Phase 2 pins; pip check passes.

## What, why, where and how

| Concept | Practical implementation | Alternatives, limitations and learning |
| --- | --- | --- |
| Local LLM inference | `intelligence/ollama.py` sends loopback HTTP JSON to existing Ollama. A quantized instruction model proposes impact/severity and quotations. No model pull, tools or hosted API | Paid APIs would violate this project's runtime constraints. Smaller local models save memory but can misclassify or misquote. Explain inference versus training and why quantization reduces weight memory |
| RAG | `services/impact.py` builds a query from old/new source text; retrieval embeds it and returns active chunks from other documents. Candidate filtering occurs before top-K | Whole-corpus prompting exceeds context; keywords may better preserve exact values but are deferred until comparative evaluation. Retrieval supplies evidence, not a guarantee of relevance or coverage |
| Structured output | Pydantic's `ModelFinding` schema is sent as Ollama's format. JSON parsing forbids extra fields and validates enums, lengths and impact/severity consistency | Prompt-only JSON is less reliable; JSON grammar cannot establish truth. Valid syntax and evidence validity are separate engineering gates |
| Grounding | Candidate chunk ID, source quote and old/new change quote are constrained to supplied data | Grounded quotations can still be used to support a wrong inference. No chain-of-thought or generated prose is treated as source evidence |
| Independent citation verification | `validation/evidence.py` resolves SQLite document/version/chunk, workspace, active index, metadata, original passage slices and exact quote offsets; change references are checked against their stored versions too | Model self-verification is insufficient. Current policy requires exact substring quotation, stricter than whitespace-tolerant matching; even benign formatting differences can be rejected |
| Conservative classification | Four impact classes, four severity labels. A DIRECT proposal requires the cited complete former requirement and a numerical modification/removal pattern; otherwise downgrade to POTENTIAL. NO_IMPACT cannot override that explicit obsolete pattern | This rule checks literal support, not logical applicability. Historical quotations/exceptions can still confuse classification; human review required. Semantic judgments remain advisory |
| Recommendations | Publish source-based templates identifying the cited requirement and updated text. Model classification/severity guide triage, but unverified model explanations/recommendations are withheld | Less expressive than free-form LLM reports, with less opportunity to present invented consequences as facts. This is deliberately not a general business-impact reasoner |
| Hallucination mitigation | Invalid IDs/quotes, unsupported numeric claims, schema failures and obvious injected instructions become INSUFFICIENT_EVIDENCE. No invented confidence scores | Numeric screening does not validate all possible claims. Verified citations establish traceability, not entailment; classification quality remains uncalibrated |
| Prompt-injection mitigation | System instructions separate analysis policy from JSON document data. Regex screening rejects obvious instruction attacks. No tools, shell execution, credentials or external inference routes | Screening can miss obfuscated attacks and reject legitimate text discussing attacks. No claim of comprehensive prompt-injection immunity |
| Background jobs | One in-process executor, persisted progress, bounded admission (409 if busy), restart recovery marks interrupted work failed | No Redis/Celery needed for a local single-process app. Shutdown waits for the bounded current HTTP request; work resumes only via a new submission |
| Consistent reports | One SQLite transaction saves findings, evidence references, report and completed state. Deleting a considered source invalidates derived analyses/reports | No cross-database distributed transaction claimed. Historical reports retain versions but reject unavailable/reindexed source chunks at read/export time |

Example: source policy changes 15 to 30 days. Retrieval finds a handbook repeating the complete 15-day sentence. Llama proposes DIRECT_IMPACT; SQLite verifies the sentence and its offsets. The rule supports the obsolete-number pattern. The report recommends reviewing that exact requirement against the new 30-day sentence. It does not claim a quantified business loss or automatically edit the handbook.

Sources: [Ollama chat API](https://docs.ollama.com/api/chat), [structured output](https://docs.ollama.com/capabilities/structured-outputs), [running models](https://docs.ollama.com/api/ps). Installed package source establishes the embedding getter rename.

## Model and hardware decisions

Inspected installed Ollama 0.40.19. Existing `llama3.2:3b`, 3.2B parameters, Q4_K_M, approximately 2 GB, digest `a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72`. No download/install. Initial RAM 4.23 GiB available, RTX 3050 4096 MiB total / 3863 MiB free. Model context capability is much larger than needed; application requests only 4096 context tokens and at most 384 generated tokens. Temperature 0 and seed 42 reduce variation but do not guarantee reproducibility across runs/hardware/runtime versions.

Windows preflight reads available RAM and `nvidia-smi` free VRAM before inference. GPU auto-offload requires at least 2800 MiB free VRAM and 3 GiB RAM. Otherwise CPU fallback requests num_gpu=0 and requires 5 GiB RAM. `CHANGELENS_OLLAMA_CPU_ONLY=true` explicitly selects that fallback; it was tested through mocks, not a real CPU-only Llama benchmark. These thresholds are conservative gates, not exact memory predictions. A GPU runtime failure fails the job rather than automatically starting another expensive attempt.

Reject absent models, remote/cloud metadata, model artifacts above 3 GiB and other simultaneously loaded Ollama models. Do not automatically stop another user's model. Model status probes never generate text. Only literal loopback HTTP endpoints are configurable; redirects and environmental HTTP proxies are disabled for that connection.

Retrieve all bounded candidates first, unload the CPU embedding weights, then generate. Embedding/index/search/semantic-comparison operations return 409 during LLM generation; deterministic comparison remains available. Python allocators/imported libraries may retain RAM after model unload. Ollama keep_alive=0 unloads after each request (verified no model in `ollama ps` after real runs), at the cost of repeated loading. Peak GPU allocation was not measured; num_gpu=-1 records requested auto-offload, not proof of a particular GPU layer placement.

Default budgets: 8 meaningful changes, 3 candidates per change, 12 candidates total, 2000-character retrieval query and 2400 total UTF-8 bytes across old/new/evidence text per model call. Over-budget inputs produce explicit insufficient evidence or request rejection; no silent evidence truncation. Schema and system prompt also consume context. A truncated completion is rejected. Timeout is 90 seconds per request, configurable 10–180; zero automatic generation retries. A client timeout cannot guarantee immediate cancellation of Ollama's server-side computation; inspect `ollama ps` before retrying a failed run.

## Architecture and schema

```mermaid
flowchart TD
 C[Stored comparison] --> A[POST analyses: persist queued job]
 A --> W[One background worker]
 W --> R[Old and new query: retrieve other active documents]
 R --> B[Bound candidates and screen instructions]
 B --> U[Release CPU embedder; reserve model memory]
 U --> O[Local Ollama JSON generation]
 O --> P[Pydantic schema validation]
 P --> V[Independent SQLite citations and support checks]
 V --> I[Verified finding or insufficient evidence]
 I --> T[Atomic findings/evidence/report commit]
 T --> E[GET status / findings / report / JSON or TXT export]
```

```mermaid
erDiagram
 Comparisons ||--o{ Analyses : generates
 Analyses ||--o{ AnalysisSources : considered
 Documents ||--o{ AnalysisSources : identifies
 Analyses ||--o{ ImpactFindings : contains
 ImpactFindings ||--o{ EvidenceReferences : cites
 DocumentChunks ||--o{ EvidenceReferences : verifies
 Analyses ||--o| Reports : produces
```

Revision 5 is additive. Analysis comparison FK, source document associations, finding analysis FK, evidence finding/chunk FKs and report analysis FK have deletion semantics; PKs prevent duplicate association/evidence rows. Status/comparison/finding change IDs are indexed. Analyses track created/updated timestamps; reports track creation. Validated immutable finding/report snapshots are JSON-backed. Change IDs remain traceable through the parent comparison. Files, private databases and weights stay ignored.

Source deletion removes all analyses that considered that document (including rejected candidates), and source-policy deletion cascades through comparison ownership. Reports recheck source existence and exact provenance when fetched/exported. A newer document version does not rewrite historical reports; the historical-snapshot limitation is explicit. Reindexing away a cited chunk can make report access return 409 and require rerunning. No partial report is returned as completed after a failed job.

## API workflow

1. Upload source and related documents; add the new source version. Index related versions explicitly.
2. POST `/documents/{id}/compare` with old/new version UUIDs.
3. GET `/models/status` to inspect configured/installed/running local models.
4. POST `/analyses` with `{"comparison_id":"<UUID>"}`. Returns 202 and job ID.
5. GET `/analyses/{id}` for queued/retrieving/analyzing/completed/failed, progress and safe error. GET `/analyses` lists paginated jobs.
6. GET `/analyses/{id}/findings`, `/reports/{id}`, or `/reports/{id}/export?format=json` / `format=txt` after completion.

202 means accepted, not successful analysis. 409 means busy, report incomplete/stale or memory reservation; 413 means too many meaningful changes; malformed input/unknown fields are 422; unknown IDs are 404. Operational model/index failures persist failed status; per-candidate schema/citation failures become insufficient evidence in a completed report. GET/export of reports with unavailable source chunks fails closed. TXT exports are plain text with attachment/nosniff headers, not executable HTML.

Every finding has change identity, candidate identity when available, classification/severity, explanation, recommended action, limitations, evidence strength and review flag. Affected identity is set only for impact proposals; candidate identity is not an assertion of impact. NO_IMPACT is scoped to a retrieved passage, never a guarantee that a whole document is unaffected. Missing evidence is not a confidence score.

## Actual tests and measured evidence

43 new impact tests cover source/workspace/metadata checks, fabricated citations, unsupported numbers, invalid schema/severity, unavailable/timeout/malformed/truncated/tool responses, injection screening, async lifecycle, busy admission, restart recovery, persisted reports, exports, source invalidation, CPU/GPU resource decisions and cloud rejection. Additional retrieval/comparison tests check pre-top-K source exclusion and model-memory reservation. Current suite: 123 tests.

Focused run after memory controls: 96 passed in 2.04 s. Subsequent impact-only run after transport/export edits: 43 passed in 1.59 s. Full regression attempt before the last two memory-reservation tests: 97 passed, 24 fixture setup errors in 5.98 s (121 then-collected tests). These are the known restricted Windows temporary-directory failures, not observed assertion regressions. Live HTTP was correctly not run after that failed gate. Full current-suite normal-terminal verification remains required.

Real Ollama integration artifacts:

| Run | Analysis duration | LLM call durations | Outcome |
| --- | ---: | --- | --- |
| impact-620fd51a2ceb4d129d641c677e7c939f.json | 31.211 s | 13.613 s, 13.727 s | One supported handbook conflict; instruction candidate excluded; unrelated citation rejected |
| impact-22beb7133f4c491f8313025f3f47b981.json | 15.545 s | 6.929 s, 6.533 s | Same outcomes; explicit candidate tracking verifies the negative control was examined |

Latest pre-generation resources after releasing embeddings: 4.177 GiB RAM / 3848 MiB VRAM free. Ollama reported loading times 3.576 s and 3.305 s inside its call durations. Local analysis timer covers retrieval through report preparation, not all script startup/upload/index work. Cache/system conditions vary; two runs are not a performance benchmark. Both used the real existing model, verified persisted reports after reopening, JSON/TXT exports and deletion invalidation. Reopening was in the same process, not an OS crash/restart test. Interrupted job recovery has deterministic test coverage.

The accepted handbook citation was exact (1/1 accepted citations verified per run). One of two generated candidate outputs failed citation validation; this demonstrates a real model weakness and successful rejection, not general 100% accuracy. The unrelated document was not successfully classified as NO_IMPACT in these real runs: it became INSUFFICIENT_EVIDENCE. The screened attack tests an obvious pattern, not adversarial robustness of the model. No impact macro-F1, held-out unsupported-claim rate, calibration or broad injection-resistance score has been measured. Do not generalize from a single synthetic business scenario. Development/held-out datasets and broader evaluation remain Phase 7 work.

## License and distribution

Built with Llama. Llama 3.2 uses Meta's Community License, not Apache/MIT. Review attribution, agreement/notice distribution, acceptable-use and commercial terms before distributing a product or service. This phase uses existing local weights and distributes no model weights. See [Meta license](https://dev.meta.ai/llama/llama3_2/license) and DEPENDENCY_AUDIT.md. No paid API/cloud inference or new framework introduced.

## MANUAL ACTION REQUIRED — final acceptance

Action: run the verifier in ordinary PowerShell from the project root. Reason: the agent's restricted temporary-directory access prevents the complete regression/live HTTP gate. Safety: no installations, paid calls, cloud inference, administrator rights or actual user-document deletion. Uses existing local model, checks hardware, creates an isolated synthetic workspace and deletes only its own synthetic handbook to test invalidation. Do not change access controls or dependency pins.

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe scripts/check_resources.py
if ($LASTEXITCODE -ne 0) { throw 'Close memory-heavy applications normally, then retry.' }
ollama list
ollama ps
.\.venv\Scripts\python.exe scripts/verify_impact.py
if ($LASTEXITCODE -ne 0) { throw 'Verification failed; stop and share the complete error.' }
```

Expected: all 123 tests pass, live localhost HTTP/SQLite health succeeds, real Ollama finds the handbook's obsolete requirement, rejected/negative candidates do not become unsupported impacts, citations/export/reopen/deletion checks pass. Script prints a new `evaluation/results/impact-<run>.json`; `.cache/verification/<run>/pytest.xml` and verification.json record regression/health evidence.

Troubleshooting: if Ollama is unavailable, start the already-installed Ollama app and retry after `ollama list` succeeds; do not pull a new model. If another model is running, stop only your own unused model via `ollama stop <exact-name-from-ollama-ps>`. If memory is low, close unnecessary applications normally. CPU-only testing requires at least 5 GiB free RAM: set `$env:CHANGELENS_OLLAMA_CPU_ONLY='true'` for that terminal before running; clear that process-local variable afterward if you want auto-offload. On model/assertion/test failure, preserve output and report paths; do not relax validation merely to pass. Confirmation: share completion output, JUnit/health artifact paths and generated report. Do not share secrets or confidential documents.

Interview questions: Why does schema-valid JSON still need citation validation? How do retrieval failure and no impact differ? Why does exact quotation not prove entailment? How do you prevent partial jobs from appearing complete? What does a local model's resource budget trade against latency?
