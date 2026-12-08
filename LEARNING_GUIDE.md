> Review provenance correction: R1 was an AI-assisted reviewer. Earlier references implying independent human validation are superseded; locked ratings remain unchanged. Application fallback messages must be distinguished from raw LLM responses.

# Learning guide — initial architecture

## Repeatability is not the same as generalization

**What:** Repeatability asks whether the same fixed configuration gives the same results on the same inputs. **Why:** If outputs change between runs, a single score may be unreliable. **How:** The selected opt-in configuration ran three complete, sequential passes over the same 30 synthetic development cases with the same model digest, flags, prompt, seed, retrieval, embeddings and resource guards. An audit checked all 90 traces and 51 exact citations, then computed each run's four-class macro-F1, population standard deviation and per-case prediction agreement. **Where:** `evaluation/phase7/repeatability.py` and `evaluation/results/phase7-final-candidate-repeatability/summary.json`.

**Practical example:** A fixed seed can yield the same classification three times for a disputed policy clause. That proves this local setup was repeatable for that clause; it does not prove the classification is right or that a new company policy will be handled correctly. Here all 30 case predictions matched across three runs, while impact macro-F1 stayed **0.738 against agent-authored labels** and **0.689 against AI-assisted R1**, below the original 0.75 target. Population standard deviation was zero because all three scores were identical; the 90 repeated evaluations are only **30 distinct scenarios**. **Interview answer:** “I reported every repeat and the variation, then kept generalization separate. Independent human labels and a sealed new held-out set are still required before claiming quality on unseen documents.” The draft freeze manifest is explicitly not a freeze; see `docs/PHASE_7_FINAL_CANDIDATE_READINESS.md`.

## Why semantic similarity cannot decide a document change by itself

**What:** Priority 4 is an opt-in comparator that pairs possible paraphrases and moved clauses. **Why:** The production comparison marks every non-whitespace rewording and move meaningful, so harmless edits can start unnecessary impact analysis. **How:** The same local CPU embedding model proposes a pairing, but the comparator also requires shared word concepts and unchanged numbers, dates, actors, modals, negations and conditions before calling a paraphrase cosmetic. It keeps original text and offsets. A moved procedure stays meaningful because order may determine what workers do first. **Where:** `backend/app/intelligence/comparison.py` performs the checks; `backend/app/services/comparison.py` gives the experimental path its own algorithm and comparison ID; the development evaluator selects it with `--experimental-priority4`. The production path is unchanged.

**Separate practical example:** “The archive keeps completed receipts” and “Completed receipts are retained in the archive” can be a cosmetic paraphrase when protected facts match. “The archive deletes completed receipts” must remain meaningful even if an embedding considers the sentences related. Moving “Check the gauge” after “Record the reading” needs review because procedural order may matter. **Alternative/trade-off:** A pure similarity threshold would be simpler but could erase a changed obligation or negation. An LLM equivalence call could recognize broader paraphrases but adds inference cost and another fallible decision. The narrow word-family rule may miss true equivalences; its development result correctly marked only one of two labeled paraphrases cosmetic.

**Measured result and interview answer:** The pipeline's exact-pair change F1 rose from 0.825 to 0.918, while the combined agent-authored impact macro-F1 rose from 0.676 to 0.738 (AI-assisted R1: 0.623 to 0.689). Both still fall short of the original 0.75 target across the two streams. Say: “I used embeddings for candidate alignment, independent protected-fact checks for conservative equivalence, and audited false negatives and exact source offsets. I kept the option experimental because a small synthetic gain is not proof of production accuracy.” See `docs/PHASE_7_PRIORITY_4.md` for the movement newline scoring caveat and full results.

## Evidence relevance versus evidence support

**What:** Relevance means a passage is about the same subject. Support means it actually establishes the relationship claimed by a finding. **Why:** A citation can be perfectly copied from the right document yet say that the needed authority or referenced text is unknown. Calling that a potential impact creates an unsupported positive. **How:** The opt-in gate runs after the normal source, workspace, historical, instruction and exact-quote checks. It accepts a potential review flag when an active old requirement, a concrete missing field, or a usable cross-reference is established. It abstains when the passage supplies only topical overlap, unidentified authority, conditional obligations or unavailable content. **Where:** `backend/app/validation/entailment.py`, invoked by `backend/app/validation/evidence.py` for the combined experimental path. It is off by default.

**Separate example:** A new rule requires visitors to sign a digital register. “The visitor form has no digital-register field” is relevant and gives concrete reason to review the form. “The visitor process references an unavailable appendix” is relevant but does not reveal what that appendix requires. The second passage should yield insufficient evidence. The gate does not guarantee general natural-language entailment and can miss implicit relationships. **Alternative:** A second LLM entailment call may handle more paraphrases but adds latency and another unverified decision. **Interview answer:** “I separated exact citation provenance from semantic support, added a conservative post-validation rule, then compared false positives and recovered potential impacts in matched development runs. I left it disabled until full regression and independent review.”

**Measured development result:** Agent-authored four-class macro-F1 was 0.466 for Priority 2, 0.589 for the original combination and 0.676 with the gate; AI-assisted R1 was 0.508, 0.567 and 0.623. The gate removed two observed unsupported positives and preserved two agent-labeled potential findings. Exact citations were valid in all 18 corrected findings, but exact quotes do not prove classification or explanation faithfulness. One synthetic 30-case run cannot establish production accuracy; the original 0.75 target remains. See `docs/PHASE_7_ENTAILMENT.md` for class scores, traces and resource limits.

The table explains architecture choices; current implementation status is in PROJECT_STATUS.md.
Phase 1 is verified by the user: 13 tests passed in 1.88s and live HTTP health succeeded. Agent dependency/license checks passed. Phase 2 is verified with 27 tests in 4.24s and live HTTP health. Phase 3 is implemented but real embeddings/retrieval verification is pending; frontend and impact analysis remain planned.

| Technology: what | Why and where | How and example | Alternative / trade-off | Learning and interview explanation |
| --- | --- | --- | --- | --- |
| venv: isolated Python environment | backend dependencies | Separate interpreter package directory prevents global package interference | uv also manages resolution; venv alone needs dependency locking | Explain isolation versus reproducibility: a venv is not a lockfile |
| FastAPI/Uvicorn: typed API framework and HTTP server | backend/app/api | Validate upload/analysis requests and dispatch service functions | Flask is flexible; FastAPI does not make CPU work nonblocking automatically | Explain request contracts and separating HTTP from business logic |
| Pydantic: structured validation | schemas and validation | Parse model JSON into constrained findings | Manual checks are possible; valid shape does not prove factual correctness | Explain why citation checks remain separate |
| SQLAlchemy/SQLite: ORM and local relational database | models, database | Documents own versions; versions own chunks through foreign keys | PostgreSQL scales concurrency; SQLite is simpler but write concurrency is limited | Explain transactions, constraints and migration boundaries |
| pypdf/python-docx: document parsers | ingestion | Extract text and authentic page/paragraph provenance | PyMuPDF is an alternative; OCR and complex reading order remain limitations | Explain why original text must survive normalization |
| Sentence Transformers: text embedding models | embeddings | Map passages to vectors so related language can be retrieved by similarity | Keywords preserve exact values but miss paraphrases; vector similarity is not proof of impact | Explain cosine similarity as vector direction agreement, not calibrated confidence |
| ChromaDB: persistent vector index | retrieval | Return top-K nearby vectors with chunk IDs, then verify source metadata | Exact array search works for small corpora; a second store needs synchronization | Explain semantic recall, version filters and derived indexes |
| difflib: deterministic sequence comparison | intelligence | Locate a 15-to-30-day edit while preserving both passages | Whole-document LLM comparison is less predictable; deterministic alignment struggles with reordering | Explain why hybrid comparison combines precise edits with semantic classification |
| Ollama: local inference server | intelligence | Submit changes and bounded evidence, request structured output | External APIs violate offline goals; small local models have quality/context limits | Explain retrieval-grounded generation and prompt-injection boundaries |
| React/Vite/Bootstrap: UI library, build tooling and styles | frontend | Components fetch actual job state and render accessible findings | Server-rendered pages are simpler; SPA adds state and build complexity | Explain loading/error/empty states and safe rendering |
| pytest and labeled evaluation | tests and evaluation | Mock invalid model output; separately score real model findings | Manual checking alone is not reproducible; mocks cannot measure AI quality | Explain precision, recall and held-out evaluation |
| Docker/Compose: packaged processes and orchestration | Phase 8 | Images define runtime, containers execute it, volumes preserve data; networking reaches host Ollama | Native startup needs fewer resources; Docker adds runtime overhead | Explain why data in a container layer is not durable storage |

Common mistakes: calling similarity a confidence probability, citing normalized text without source mapping, marking failed indexes ready, treating an empty retrieval result as proof of no impact, and assuming a schema-valid answer is supported.

Phase 0 interview questions:
1. Why a modular monolith? It retains testable boundaries with lower local operational overhead.
2. Why two storage systems? SQLite enforces source relationships; Chroma accelerates semantic lookup and can be rebuilt.
3. Does valid JSON prove an answer is correct? No; provenance, relevance and claim support require independent checks.
4. Why reuse a small quantized model? It reduces download and memory costs; measured quality must still justify it.

## Phase 1 code walkthrough

- `app/main.py`: FastAPI factory wires HTTP routes; lifespan pairs startup initialization with shutdown cleanup. [Official lifespan documentation](https://fastapi.tiangolo.com/advanced/events/).
- `app/core/config.py`: Pydantic settings validates defaults, dotenv and environment values. Environment overrides dotenv; invalid values fail early. Paths resolve relative to the repository, not the shell's working directory. [Settings documentation](https://pydantic.dev/docs/validation/latest/concepts/pydantic_settings/).
- `app/database/connection.py`: SQLAlchemy connects to SQLite and manages sessions/transactions. Successful transaction contexts commit; exceptions roll back. A primary-key schema marker stores revision and creation time, with no domain relationships yet. Foreign keys must be enabled per connection. [SQLite documentation](https://sqlite.org/foreignkeys.html).
- `app/api/health.py`: synchronous database checks execute through FastAPI's synchronous route handling; 200 indicates backend/database readiness, 503 signals unavailable storage. It does not claim model readiness.
- `app/core/logging.py`: standard-library levels and formatting provide lifecycle diagnostics without adding a package. Never dump source documents or settings into logs.
- `scripts/setup_backend.py`: venv isolates packages; a hash lock captures versions/artifacts. Hashes establish artifact integrity, not package safety. Wheel resolution alone does not replace runtime tests.
- `backend/tests/test_foundation.py`: pytest temporary databases isolate tests from user data. HTTPX-backed TestClient exercises API/lifespan. `scripts/verify_backend.py` separately tests a real server process. Both succeeded in the user-run Phase 1 verification; the Phase 2 extensions await another run.

Interview questions:
1. Why both a venv and a lock? Isolation and reproducibility solve different problems.
2. Why lifespan? It couples acquisition and cleanup to server lifecycle.
3. Why explicitly enable SQLite foreign keys? Schema declarations alone do not ensure per-connection enforcement.
4. Why test both TestClient and Uvicorn? In-process tests do not verify the launch command and network listener.


## Phase 1 review and Phase 2 learning

A reproducible environment requires exact versions, compatible platform artifacts and hashes. All 27 Phase 1 installed versions and cached artifact hashes match the lock. A second clean install was not performed by the agent. pip check validates declared dependencies, not application behavior. See docs/DEPENDENCY_AUDIT.md for license metadata, including certifi MPL-2.0 and greenlet MIT/PSF notices.

The Starlette warning comes from a supported but deprecated HTTPX fallback. Keep the passing dependency set, retain the warning and migrate deliberately during maintenance. A warning is not automatically a failed test. Source: https://starlette.dev/testclient/ .

Phase 2 concepts and what/why/how/where/alternatives/trade-offs are in docs/PHASE_2.md. Read app/ingestion/parsers.py for extraction, app/services/documents.py for orchestration, app/models/documents.py for relationships and app/api/documents.py for HTTP contracts.

A 201 upload response means a version record exists, not necessarily successful extraction: inspect status/error. Source text is preserved separately from normalized text. A SHA-256 match detects identical bytes, not equivalent meaning. File storage and SQL cannot commit atomically; statuses and cleanup expose partial failures. An extracted version is not indexed or AI-ready.

Interview questions:
1. Why preserve original and normalized text? Citations need authentic passages while search benefits from controlled normalization.
2. Why can two equivalent documents have different hashes? Hashes represent byte identity, not semantics.
3. Why keep failed versions? They make errors inspectable and prevent false success.
4. Why avoid invented DOCX page numbers? Pagination depends on rendering, not reliable source metadata.


## Phase 2 acceptance and Phase 3 AI concepts

Phase 2 runtime acceptance: 27/27 user-run tests in 4.24s, application/database ok. Its 31-package lock and installed licenses were independently reviewed. Refer to docs/PHASE_2.md for the pipeline and relational explanation; historical pending notes describe earlier states.

Phase 3 concept explanations, examples, trade-offs and implementation locations are in docs/PHASE_3.md. Read them before installing. The central example is retrieving a passage about annual leave from the query 'How early should I ask for vacation?' despite different wording.

Tokenization maps text into subword pieces; chunking chooses source spans with exact offsets. Embeddings map each span to a learned 384-dimensional vector. Cosine similarity compares directions rather than exact words. Chroma stores a persistent approximate index; SQL decides which sources are current and valid. A high score does not prove a policy contradiction.

MiniLM can truncate above its sequence limit. The implementation retains 400-token source chunks but embeds 220-token windows, checks actual token counts, pools their vectors and normalizes the result. This avoids silent loss but may dilute distinct facts. Chunk overlap maintains context across boundaries; it must stay smaller than the chunk budget.

Recall@K answers 'how many labeled relevant sources were found?'; Precision@K answers 'how much of the returned list was relevant?'; reciprocal rank rewards placing the first relevant hit early. The development dataset has independently authored labels and is not held out. First-query timing includes cold model load. Current metrics are unmeasured.

14 passing Phase 3 software tests use deterministic fake embeddings to check failure handling, version filters and cleanup. The separate verify_retrieval.py script explicitly loads real CPU MiniLM and Chroma and reopens the index in a second process. Passing the fake tests is not a substitute for that run.

Interview questions:
1. Why separate embeddings from authoritative metadata? Vector indexes are derived and may contain stale entries after partial failure.
2. Why check model token length? Text beyond the model limit can disappear silently through truncation.
3. Why pin model revision as well as packages? Both weights and inference software affect results.
4. Why is a development Recall@5 score not a production guarantee? Small known examples do not establish generalization.
# Phase 3 measured lessons and Phase 4 comparison

Current review: [Phase 3 evaluation](docs/PHASE_3_EVALUATION.md) and [Phase 4 practical guide](docs/PHASE_4.md). Earlier phase notes below remain historical.

Precision and recall answer different questions. Our eight retrieval queries each have one labeled relevant document. Finding it first among five gives Recall@5=1, Precision@5=0.2 and reciprocal rank=1. This is successful retrieval of the known source, not proof that all returned candidates are relevant or that general production accuracy is 100%. A multi-relevance, no-answer and held-out dataset is necessary before stronger claims.

Measure the component you name: the saved search timings include query encoding, vector lookup, SQL validation and API handling. They exclude model loading, despite the original artifact's incorrect note. Latest median is 55.22 ms; a separate short-text CPU encoding probe measured 19–30 ms after a 12-second initialization. Neither is end-to-end business impact analysis latency.

Phase 4 uses `app/intelligence/comparison.py`: align exact source slices, optionally use MiniLM to help pair paraphrases, then produce deterministic edits and conservative categories. For 15→30 days, the exact old/new strings and offsets remain the evidence; a cosine score is only relatedness. Rule-based deadline and numeric detection override any suggestion of rewording. Only whitespace/Unicode-equivalent changes are auto-cosmetic. The API/service persist validated immutable snapshots with foreign-key cleanup.

Practice: upload leave_policy_v1.txt and v2 as versions of one document, then POST to its compare endpoint with their UUIDs. Inspect `old_values`, `new_values`, `categories` and `edits`. Fetch each stored version and verify `original_text[start:end]` against the reference. Enable semantic assistance and check that the numeric edit remains meaningful.

Interview Q&A:

- Why not ask an LLM to diff whole documents? Deterministic differences preserve exact evidence and work without model inference; optional embeddings help alignment, while uncertain meaning remains reviewable.
- Why is a high similarity not proof of equivalence? Opposite requirements can share nearly every word; vector similarity does not establish logical entailment.
- How are moves detected? Relative ordering of aligned passages changes; a simple insertion shifts positions but does not invert existing order.
- Why keep source offsets? They let a consumer independently reproduce the excerpt from an immutable version rather than trust generated text.
- What remains unproven? Broad semantic classification quality, complex document alignment and held-out F1. Tests verify specified examples, not universal correctness.

# Phase 5 learning notes — local RAG impact analysis

Current practical guide: [Phase 5 concepts, architecture, evaluation and verification](docs/PHASE_5.md). Phase 4 is accepted from saved 77-test/health/real-comparison artifacts. Its deprecated embedding getter was replaced by the supported API without changing dependencies.

RAG means retrieving useful source passages before generation. In `services/impact.py`, an old/new requirement becomes a semantic query; `retrieval/service.py` excludes the changed document before selecting top-K active chunks. The model sees a bounded candidate and the change. This makes the answer source-aware, but irrelevant passages can still be retrieved. Empty retrieval is insufficient evidence, not proof that nothing is affected.

`intelligence/ollama.py` uses the existing quantized Llama model through loopback HTTP. Quantization reduces weight memory; it does not guarantee accurate reasoning. Context and output limits bound work. Hardware preflight, sequential requests, released CPU embedding weights and Ollama keep_alive=0 trade repeated loading latency for memory headroom. The real analysis durations were 31.211 s and 15.545 s, not a stable latency promise.

Pydantic validates the shape of the model's JSON: known classification/severity values, matching severity rules, bounded strings and no extra fields. Schema validity is a software contract, not factual truth. `validation/evidence.py` independently resolves the quoted chunk and source version in SQLite and checks exact offsets, metadata and workspace. An invented quote is rejected even if the explanation sounds plausible.

The real example demonstrates why this separation matters. Llama correctly identified the handbook's obsolete 15-day requirement, and that quote was verified. For the unrelated facilities passage, its citation failed verification; the report marked insufficient evidence rather than trusting the model. One accepted citation out of one is not evidence of general model accuracy. A proper classification evaluation needs many independently labeled, held-out cases.

Prompt injection means document data tries to give the model instructions, such as "ignore previous instructions." System/data separation, obvious-pattern screening and no model tools reduce risk. These do not solve all prompt injection. Source text is never executed. Reports use source-based templates instead of unverified model prose, reducing the chance that invented consequences are published as facts.

Background work is handled by one local executor, not a new queue framework. POST returns 202, while the database records progress and eventual completion/failure. A transaction publishes the final findings/evidence/report together. Interrupted work becomes failed after restart; deleting a considered source invalidates its derived report. This teaches job lifecycle and data consistency independently of AI quality.

Interview Q&A:

- Why are there two validators? Pydantic checks structure; SQLite citation verification checks provenance. Neither alone proves semantic entailment.
- How do you handle hallucinations? Reject fabricated references, invalid quotations and unsupported numbers; keep uncertain relationships reviewable and withhold unverified prose.
- Why no confidence percentage? Cosine similarity and a model's self-rating are not calibrated probabilities.
- Why isn't NO_IMPACT conclusive? It is a model judgment about a retrieved passage, with bounded retrieval coverage.
- What is the portfolio's demonstrated result? A working local pipeline that detects a known change, retrieves evidence, performs real inference and rejects invalid support; broader quality remains to be measured.


## Phase 6 ? From backend contracts to an evidence-first interface

Read [the Phase 6 guide](docs/PHASE_6.md) for a technology-by-technology explanation, implementation locations, alternatives, trade-offs and interview example.

A React component is a function of state: a file upload begins idle, becomes busy, then either displays a backend error or navigates using the returned document/version IDs. The browser never assumes HTTP 201 means extraction succeeded; the stored processing status decides that. Vite transforms JSX and proxies same-origin /api calls to FastAPI. Bootstrap supplies layout/form primitives, while React controls state and events.

RAG still happens on the server. The UI's role is to show the exact changed requirement, retrieved source and independently validated quotation alongside the advisory interpretation. For 15 to 30 days, green/red highlights come from deterministic backend edit spans. Python code-point offsets must be converted correctly for JavaScript, especially after emoji. A similarity score is not a probability; an exact source quotation is not proof that the model's inference is correct.

An asynchronous job's POST returns 202 plus an ID, not its final report. Polling follows persisted retrieving/analyzing/completed stages; it stops at terminal states and cancels requests when navigating away. Abort prevents stale UI writes but cannot guarantee cancellation of server work. Therefore mutations are not automatically retried after timeouts.

Testing has different evidence levels: Node tests validate request/formatting logic; backend tests validate counts and provenance rules; a production build validates module compilation; Playwright exercises real DOM interaction and APIs; real Ollama checks observe model behavior. Passing one level cannot substitute for the others. Current browser/build evidence is pending because package resolution is blocked, not because mocked tests prove the interface works.

## Phase 7 ? Measuring a RAG system honestly

Read docs/PHASE_7.md for every formula and implementation location. With one relevant source, retrieving it at rank 2 among five gives Precision@5=.2, Recall@5=1, RR=.5 and Hit@5=1. A query with no relevant source has undefined recall; returning any result is a negative-query false hit. Do not silently give such queries perfect recall.

Exact source matching establishes provenance. An archival quotation may be perfectly copied yet inapplicable to current policy. The deterministic historical-evidence probe demonstrates this gap. Evaluate raw LLM output separately from application findings because validation may reject the response or replace unsupported prose.

Oracle-evidence evaluation isolates reasoning from retrieval, analogous to testing an engine with known inputs. The end-to-end runner measures actual search/comparison interactions. Neither replaces held-out evaluation. Freeze parameter choices before opening held-out scores; tuning against them leaks information.

A p95 from three measurements is simply the maximum under nearest-rank estimation, not a stable tail-latency estimate. OS cache is not cleared for first-process loading, and Ollama keep_alive=0 means repeated calls may reload weights. RSS, free RAM and VRAM snapshots describe different resources; none is a calibrated confidence score.

Interview practice: explain why high citation validity can coexist with poor impact macro-F1; why low Precision@5 can be expected with one relevant document; why model seed consistency is not correctness; and how a development/held-out protocol avoids tuning leakage.

### Phase 7 update: evidence provenance versus evidence applicability

The completed real pipeline run contains six distinct scenarios repeated three times.
It scored 11/18 correct classifications (accuracy .611; four-class macro-F1 .332).
For example, the dev-15 passage literally contained the old six-month drill rule,
so the citation passed exact provenance checks, but its text called the rule
archived/no longer applicable and then stated a current three-month schedule. The
finding was still DIRECT_IMPACT twice. This demonstrates why `verify_candidate` in
`backend/app/validation/evidence.py` answers “did the quote come from this source?”
while reasoning validation must also ask “does the quote apply now and support this
conclusion?” The new scoped historical-language check converts that exact case to
insufficient evidence. It does not establish general authority ranking.

The instruction screen now normalizes Unicode and catches a small, test-driven set
of homoglyph and evaluator-override forms. For instance, a Cyrillic `а` in
“Еvаluator override” no longer bypasses the deterministic screen. Normalization is
used only to detect suspicious text; original document text and citation offsets
remain untouched. Unknown obfuscations and multilingual/multi-document prompt
injection remain possible, so the feature is defense-in-depth.

Chunk-size experiments must be repeated after a tokenizer correction. The warning
came from asking the fast tokenizer for offsets on a whole long passage while its
backend truncation was set to 128 tokens. The embeddings themselves used bounded
windows, but chunk boundaries could miss the source tail. Full-offset discovery now
temporarily disables and restores that setting; a 19,600-character synthetic input
produced 16 valid windows, each within the model's sequence limit. This is a useful
debugging distinction: preprocessing can truncate before the model ever sees a
vector input.

Interview practice:

- Why can a citation be valid but the conclusion wrong? Provenance is identity and
  offset verification; applicability and entailment are separate reasoning checks.
- Why not accept the .35 hybrid threshold? It removed false hits for only two unique
  negative queries, reduced positive Recall@5, and used pre-fix chunk artifacts.
- Why is concise prompt not yet a production choice? Its development macro-F1 and
  structured output improved, but correct abstention dropped from 1.0 to .8 and
  matched pipeline-subset evidence did not confirm a clear gain.
- How should a small `n=18` pipeline p95 be explained? Nearest-rank p95 equals the
  observed maximum here; it is a descriptive statistic, not a stable tail estimate.
- What is still needed before any held-out evaluation? Independent development-label
  review, a written selection rule, resolution of the held-out access incident, and
  user approval before freezing.

The corrected retrieval runs confirmed that smaller chunks can raise Recall@5 on a
small synthetic corpus: 200/20 scored .964 compared with .929 for both 400/40 and
500/50. Yet matched end-to-end impact pipelines at 200 and 400 had identical
predictions and .667 accuracy/.339 fixed-four-class macro-F1; 400 had slightly better median/p95
duration (9.899/17.860s versus 10.129/20.851s). The evidence therefore supports
keeping the existing 400-token product default for now, while retaining 200 as a
future candidate after human label review. Metric changes in one component do not
automatically predict end-to-end quality.

## Phase 7 review and current verification

The user reports 128/128 backend tests passing in ordinary PowerShell (5.95 s),
including live HTTP startup and healthy application/database status. The earlier
temporary-directory permission blocker is resolved for this run. The latest evaluator suite passed 21/21 separately (superseding the earlier 14-test report). Current frontend node tests passed 13/13; build and
browser E2E could not start in this restricted process because Windows returned
`spawn EPERM`, so both need ordinary PowerShell reruns.

An independent reviewer should annotate only a copy of
`evaluation/review/phase7_dev_blind_review.csv`, following
`docs/PHASE_7_HUMAN_REVIEW.md`. The reviewer labels source changes, candidate
relevance, impact class, advisory severity, exact evidence and rationale without
seeing model predictions or gold fields. The guide explains every column and shows
an unrelated visitor-hours example. Preserve disagreements; do not claim human
scores before completed forms are reviewed.

The existing held-out file is ineligible because an earlier disjointness test read
it in memory. A fresh set should be authored by an independent steward after
criteria and candidate settings are agreed: use new scenarios/domains, keep cases
and labels hidden from implementation authors, have a separate reviewer adjudicate
labels, hash and escrow the finalized set, then score once after explicit selection
approval. If results lead to changes, retire that set as development data and
obtain another independent set. No held-out scoring or Phase 8 work has occurred.

The user reports the current ordinary-PowerShell E2E suite passed 2/2: the real
synthetic workflow took 31.8 seconds and the mobile navigation/dashboard test
675 ms, with 37.3 seconds total. The workflow reached real local inference,
retrieval, comparison, report and export, and confirmed deletion. The four reported
suites sum to 164 passing checks (128 + 21 + 13 + 2); these remain separate
runners. The frontend production build has separate actual Vite 6.4.6 evidence:
45 modules, 958 ms, and the bundle sizes documented in `docs/PHASE_7.md`. It was not
guessed from E2E output.


Learning checkpoint: after the 30 blind labels were locked, comparison against the
agent-authored development labels showed event-pair agreement 29/30, impact
agreement 24/30, severity 25/30 and relevance 27/30. Raw category-name agreement
was 0/28 because the two vocabularies were not aligned; this illustrates why a
label schema must be shared before interpreting category agreement. Exact human
quotes were present in their candidate sources 28/28, but source traceability alone
does not show that a conclusion follows from the quote. One reviewer and synthetic
examples do not provide inter-rater reliability or production accuracy. Details
and reproducible artifacts are in `docs/PHASE_7_EVALUATION.md`.


### Human assessment of real pipeline outputs

R1 reviewed six preselected outputs after locking the source-label round. Average evidence relevance and faithfulness were each 1/2; recommendation quality averaged 1.5/2. Unsupported prose was marked in three cases, and generated impact class and severity each agreed with R1's locked judgments in three of six. The sample exposed three false abstentions and one severity overstatement. These numbers describe this small synthetic review only. Citation traceability does not guarantee that a conclusion follows from evidence, and severity needs a consequence-based rubric. See the row-level rationales in `docs/PHASE_7_HUMAN_REVIEW.md`.


Stage 1 remediation implemented: opt-in local evaluation tracing, disabled by default, with no decision-policy changes. Focused mocked/deterministic verification: 75 tests passed in 2.07 seconds, including nine new tracing cases. See [Stage 1 tracing](docs/PHASE_7_STAGE_1_TRACING.md) for event definitions, commands, limitations and the approval gate before Stage 2.


Stage 2 remediation update: user approved the severity rubric. Precise rejection codes, narrow polarity support, clause/heading applicability, count-versus-time classification and advisory severity validation are implemented. Targeted verification: 137 passed in 2.36 s. A pre-change traced real run and two sequential post-change runs each completed six cases. Final classifications did not improve on this small sample; dev-20 HIGH became provisional MEDIUM. dev-04 invalid quotes, dev-15 schema/applicability failures and dev-14 injection exclusion remain explicit limitations. R1 is AI-assisted. Details, exact commands and artifacts: [Stage 2 report](docs/PHASE_7_STAGE_2.md). Stage 3 awaits approval; no held-out scoring, freeze or Phase 8.


Stage 3 status (2026-12-03): isolated experimental mixed-injection recovery is implemented behind an evaluator-only opt-in flag; default whole-chunk exclusion remains active. Targeted mocked/deterministic verification passed 142 tests in 2.54 s. The first sequential real-model comparison was stopped by the unchanged resource guard at 2.33 GiB available RAM (minimum 3 GiB); no case ran. A later check found 2.23 GiB. Real-model comparative metrics are pending. R1 is AI-assisted. See [Stage 3 report](docs/PHASE_7_STAGE_3.md) for design, tests, exact commands, limits and separate dev-04/dev-15 proposals. No held-out scoring, configuration freeze or Phase 8.


Stage 3 paired assessment (2026-12-03): user-run default and opt-in real-Ollama development pipelines completed 6/6 each with complete traces. Experimental dev-14 recovered one exact source citation and excluded the malicious sentence from its inference payload; abstentions changed 3 to 2 and citations 3 to 4, all source-verified. Against unchanged agent-authored labels classification agreement changed 4/6 to 3/6; AI-assisted R1 judged dev-14 differently. One-repeat latency is not a speed claim. Keep recovery disabled by default pending broader security review and label adjudication. Details and hashes: [Stage 3 report](docs/PHASE_7_STAGE_3.md). Stage 4 awaits approval; held-out scoring, configuration freeze and Phase 8 remain unstarted.
## Stage 4 learning: exact evidence and valid JSON are different from correct reasoning

**What:** An evidence-span ID is a short reference to an application-stored clause. **Why:** A small local LLM can miscopy exact quotations. **How:** `backend/app/validation/source_spans.py` creates bounded clauses with original offsets; `backend/app/intelligence/ollama.py` asks the model for an ID and reconstructs the quotation from stored text. **Where:** Only the opt-in development experiment. The trade-off is narrower context and more abstention. The dev-18 false positive shows that exact text and a valid ID do not prove the conclusion. An alternative is the existing model-generated quote with independent exact verification; that remains the default. Interview answer: provenance establishes where text came from, whereas entailment asks whether it actually supports the claim.

**What:** A bounded schema retry is one more generation after malformed structured output. **Why:** Some first responses fail the strict Pydantic schema even when source evidence is useful. **How:** `backend/app/intelligence/ollama.py` sends the same authorized context and schema with a short application-generated failure description, never the invalid response as instructions. It stops after one attempt or the total time budget and excludes security, policy, citation, timeout and resource failures. **Where:** Only the opt-in development experiment. Its trade-off is extra latency and the possibility of a well-formed but wrong answer. An alternative is immediate abstention, which remains the default. Interview answer: schema validity is a structural safety check, not a factual accuracy metric.

The [Stage 4 report](docs/PHASE_7_STAGE_4.md) compares all 30 development cases separately against agent-authored and AI-assisted R1 labels. Span IDs lowered agreement; retry improved it modestly with a new false positive and higher latency. All emitted citations were source verified, but counts were small and conditional. Synthetic labels, a single repeat and system-load variation limit the conclusions. Independent human validation remains pending; the full ordinary-PowerShell regressions subsequently passed at Stage 5. Neither switch is enabled by default; no held-out scoring or Phase 8.

## Stage 5 learning: a passing app can still make weak AI judgments

**What:** The user completed 228 automated tests and a production frontend build. **Why:** Regression testing checks that uploads, APIs, validation and the browser workflow still function after remediation. **How:** Pytest exercised 213 backend/evaluator tests, Node exercised 13 frontend unit tests and Playwright exercised two real-browser workflows; the JUnit and Playwright artifacts were inspected. **Where:** The application and evaluation code, with details in the [Stage 5 closeout](docs/PHASE_7_STAGE_5_CLOSEOUT.md). This clears a software gate, not an AI-quality gate.

**Practical example:** A report may cite the exact stored sentence and still call a merely related document directly affected. The citation passes provenance validation while the conclusion fails faithfulness review. In the matched 30-case development set, the retained default's four-class macro-F1 was 0.284 against agent labels and 0.318 against AI-assisted R1, below the original 0.75 target. Abstentions, false positives and zero observed potential-impact recall all matter to a user deciding whether to trust a recommendation.

**Interview question:** “Why do 228 passing tests not prove your RAG system is accurate?” Answer: most tests check deterministic behavior or mocked failures, and the two browser tests cover a small synthetic workflow. Real reasoning must be measured against independently reviewed labels and a sealed held-out set. The existing held-out file is no longer pristine; a genuinely new set, approved configuration freeze and single final run remain necessary. Keep injection recovery and schema retry disabled, reject span-ID adoption and retain conservative validation. Phase 7 and Phase 8 remain open/unauthorized respectively.

## Priority 1 learning: classify the relationship before scoring its seriousness

**What:** The experimental parser accepts individually valid model fields even if the model pairs a positive impact with `NOT_APPLICABLE` severity. **Why:** In the preserved baseline, 18 of 31 real responses had this mismatch and were rejected before the evidence validator could inspect the relationship. **How:** Only after exact source, security, history and a narrow active-old/changed-new check does the application apply its existing advisory severity rubric. **Where:** `ModelDraft` in `backend/app/schemas/impact.py`, opt-in parsing in `backend/app/intelligence/ollama.py`, and opt-in validation in `backend/app/validation/evidence.py`; normal application behavior is unchanged.

**Practical example:** If a stored companion still says “15 days” and the revised source says “30 days,” an otherwise exact model citation can support a direct relationship even if the model mistakenly writes `NOT_APPLICABLE` for severity. The validator may then assign provisional MEDIUM, never HIGH without explicit serious-consequence evidence. If the companion already says “30 days,” contains conflicting rules, or is historical, the same malformed model answer must abstain. Citation equality alone is insufficient.

**Measured limit:** On 30 real-Ollama development cases, agent macro-F1 rose from 0.284 to 0.331, while potential recall remained zero and abstentions remained 22. Fifteen experimental raw responses would still fail the original coherence rule; zero failures under the new parser does not mean the model learned the rule. Seven raw outputs differed from the earlier run despite matched settings. See [Priority 1 report](docs/PHASE_7_PRIORITY_1.md). **Interview answer:** describe structural validity, evidence support, impact classification and advisory severity as separate checks, then show the measured failure modes and why the 0.50/0.75 targets are still unmet.

## Local model comparisons and blocked experiments

**What:** A controlled model comparison changes only the model tag while keeping the same cases, retrieval, chunks, prompt, validators and generation budget. **Why:** This helps distinguish a model reasoning bottleneck from pipeline design problems. **How and where:** The development evaluator passes `--evaluation-model` into a per-case backend `Settings` instance; the production default remains Llama. The resulting traces will distinguish raw structured responses from application fallbacks and check citations against the original SQLite passages. **Alternative:** Change prompts or classification architecture first, but that would answer a different question. **Trade-off:** A larger 4B model may use more local storage, RAM, VRAM and time; one synthetic 30-case run cannot prove production quality. **Interview example:** “I held the evidence pipeline fixed and compared two local quantized models, recording both class quality and resource costs. When a model download failed, I reported no comparison score rather than inferring quality from tests.”

The authorized Qwen3 4B download failed on a model blob DNS lookup three times. A successful model card lookup is not a successful local install: `ollama list` must show the tag, and the strict JSON schema and inference budget must still be tested. The existing 3 GiB file guard and 3/5 GiB RAM thresholds remain active. See `docs/PHASE_7_MODEL_COMPARISON.md` for exact commands and the distinction between the passed 143 deterministic/mocked tests and unperformed real-model evaluation.
## What the completed model comparison teaches

**What:** The Qwen3 4B model returned schema-valid JSON on 28/31 raw attempts, compared with 16/31 for Llama, yet its final agent-authored impact macro-F1 was 0.210 versus Llama's 0.334. **Why:** Structured output checks whether fields are shaped correctly; exact source validation and impact classification are separate gates. **How:** Qwen copied a wrong 64-character chunk ID 17 times and an invalid change quotation 8 times. The application rejected those outputs and abstained, preserving provenance while reducing recall. **Where:** `OllamaClient.generate` parses the JSON, then `validate_finding` checks citation identity, quotation, applicability, security and supported severity. `evaluation/results/phase7-model-comparison/diagnostics.json` records the raw/final gap.

**Practical example:** A model may correctly say a 10-day deadline conflicts with a new 20-day deadline but alter one character in the chunk ID. The citation validator must reject it because the source pointer is no longer exact. Similarly, a perfect source quote can accompany a wrong impact class; the dev-16 potential finding demonstrates this risk. **Trade-off:** Strict validation prevents fabricated provenance but can increase abstentions when a model is poor at copying IDs. An architecture that separates relationship classification from source selection would be a different, separately approved experiment; none was implemented here. **Interview answer:** “I compared models under identical prompts and retrieval. Qwen improved schema validity but worsened final F1 because exact citation fields failed more often. I preserved the validator and measured the failure stage instead of treating valid JSON as correct reasoning.”

The Qwen Instruct-2507 smoke test and 31 development responses had no observed thinking field or `<think>` block, despite Ollama advertising a general thinking capability. Both models used the existing 4096-token context and GPU mode under the RAM/model-file guard. One repeat on 30 synthetic cases cannot establish production accuracy or stable speed. See `docs/PHASE_7_MODEL_COMPARISON_REPORT.md` for matrices, latency and limitations.
## Hybrid deterministic and LLM impact classification

**What:** A hybrid classifier first checks relationships that can be proven from exact stored clauses, then sends indirect or ambiguous passages to Llama. **Why:** A model can fail to copy an exact ID or reason about a simple number change; a narrow mechanical check can avoid that failure for verifiable cases. **How:** The opt-in parser extracts actor, action, scope, modality, polarity and value from the old/new source. If the candidate contains an exact active old clause, with no active current clause, it proposes direct impact; an exact active current clause supports no impact. Both active clauses or historical-only evidence abstain. The normal validator still verifies source ownership, active version, original offsets, exact citation, injection and severity. **Where:** `backend/app/intelligence/relationship.py`, `backend/app/services/impact.py` and `backend/app/validation/evidence.py`; development evaluation selects it with `--experimental-hybrid-classification`.

**Practical example:** “Technicians must file reports within 5 days” changing to “within 9 days” can support a direct discrepancy only when the same actor, action and scope appear in an active candidate clause. A candidate with both 5-day and 9-day binding clauses is contradictory and must abstain. The first diagnostic run missed a lower-case current clause ending in a semicolon; the generalized fix and matched rerun demonstrate why negative tests matter. A merely related checklist goes to Llama rather than being promoted by shared words. **Alternative/trade-off:** Semantic matching can address paraphrases and indirect links but is less mechanically certain; the narrow checker still misses all potential-impact cases in this development set. **Interview answer:** “I used deterministic proof only for exact active requirements, retained the LLM for ambiguity, verified every citation independently, and reported both the gain and the unchanged potential-impact failure.”

Measured development agent-authored macro-F1 rose from 0.331 to 0.466; AI-assisted R1 from 0.365 to 0.508. The first 0.50 milestone was missed against agent labels and 0.75 remains unmet. Eleven hybrid citations were exact source matches, which does not prove complete coverage or semantic correctness. The user accepted Priority 2 as the leading experiment while keeping it disabled by default. Its ordinary-PowerShell full regression gate later passed. See `docs/PHASE_7_PRIORITY_2.md` for full matrices, resource measurements and false abstentions.

## Staged evidence and classification: why exact citations are not enough

**What:** Priority 3 is an opt-in pipeline that lets the application choose one exact active clause, asks Llama only for an impact class, and builds the final explanation with a checked template. **Why:** Copying a long chunk ID or quotation into JSON can fail even when a model recognizes a relationship. **How:** The selector screens instructions, excludes explicitly historical clauses, requires a word anchor and abstains on tied active clauses. `verify_candidate` checks the stored chunk, active version, local workspace and original passage before inference. A strict one-field response schema prevents model-authored citations, severity and prose. The unchanged `validate_finding` still checks the final source, applicability and advisory severity. **Where:** `backend/app/intelligence/staged_impact.py`, `backend/app/intelligence/ollama.py`, `backend/app/services/impact.py` and `backend/app/validation/evidence.py`; the evaluator uses `--experimental-staged-impact` only on development data.

**Practical example:** An appendix citation may be an exact quotation from the right document while saying only that the appendix is unavailable. It cannot establish whether the new retry-delay requirement affects that appendix. In the combined experiment, Llama labeled that kind of case `POTENTIAL_IMPACT`; the exact citation passed, but both label streams call for insufficient evidence. Another case about a reseller form without a disclosure field was judged potential by the agent-authored labels, illustrating that indirect evidence *can* support a review flag when it says something concrete about the changed obligation. The distinction needs semantic judgment and independent review.

**Trade-offs and interview answer:** The one-field model response was valid in 25/25 Priority 3 attempts, versus 17/31 baseline attempts, but Priority 3 alone dropped agent macro-F1 from 0.334 to 0.304 and missed every direct case. Combining it with Priority 2 scored 0.589 and recovered some potential cases, yet added two unsupported positives. Say: “I separated source selection, classification and explanation, audited exact source offsets, and measured both the gain and new false positives. I kept the option disabled because schema validity and citation validity did not establish correct reasoning.” Llama's 96-token staged response is cheaper than a 384-token full response, but current GPU snapshots after unload do not measure peak VRAM. The 0.65 and 0.75 targets remain unmet; AI-assisted R1 is not independent human validation. See `docs/PHASE_7_PRIORITY_3.md` for the full report.
# Phase 7 learning note — blind review and a sealed holdout

**What:** Independent blind review asks humans to read source and candidate documents before seeing model answers. A held-out set is a separate collection of new cases whose labels are fixed before the final run. **Why:** Agreement with agent-authored or AI-assisted labels can miss shared mistakes, and tuning on the final cases would make their score optimistic. **How:** Two reviewers label each case separately, a third person records disagreements and decisions, and an independent steward seals the replacement set with SHA-256 hashes before one frozen evaluation. **Where:** The proposed workflow and blank forms are in [the independent evaluation plan](docs/PHASE_7_INDEPENDENT_EVALUATION_PLAN.md) and `evaluation/review/templates/`. A hash checks that bytes did not change; it does not prove labels are correct. The current development macro-F1 (0.738 agent-authored, 0.689 AI-assisted R1) is below 0.75, so preparation can continue but Phase 7 cannot be declared successful. No held-out set or freeze was created by this note.

# Learning note — portfolio adoption versus quality acceptance

**What:** The owner may choose a working AI application for a portfolio even when an aspirational quality target is unmet. **Why:** A clear demonstration of architecture, real local inference, tests, citations and honest failure analysis has educational value, but it does not establish business-decision accuracy. **How:** The selected corrected hybrid/staged/evidence/semantic-comparison route stays off until one production setting wires the four parts together, guards remain active, old reports stay readable and new regression plus real-Ollama browser tests pass. **Where:** Read [the Phase 7 portfolio closeout and adoption proposal](docs/PHASE_7_PORTFOLIO_CLOSEOUT_ADOPTION_PLAN.md) and [draft Phase 8 plan](docs/PHASE_8_DEPLOYMENT_PLAN_DRAFT.md). In an interview, say: “On 30 synthetic development cases, impact macro-F1 was 0.738 against agent-authored labels and 0.689 against AI-assisted R1, below the original 0.75 target. We deferred independent human/held-out evaluation and kept findings advisory.” Exact quotations show provenance; they do not guarantee the explanation is correct. Portfolio acceptance is a scope choice, not a retroactive metric pass.

# Learning note — selecting and verifying an AI architecture safely

**What:** A single validated `CHANGELENS_ARCHITECTURE` value chooses `baseline` or the measured four-part `portfolio_candidate`. **Why:** A single switch avoids untested partial combinations and provides a rollback path. **Where:** `backend/app/core/config.py` validates the value; `backend/app/main.py` wires the comparison and impact services; report model metadata records the mode. **How:** The candidate is explicitly selected for a synthetic local run, then compared with a fresh matched baseline on the same 30 development cases, with exact citation offsets rechecked from stored SQLite source. The selected route yielded macro-F1 0.738 against agent-authored labels and 0.689 against AI-assisted R1, still below the original 0.75 target. A 311-test ordinary-PowerShell gate verified software behavior, not production AI accuracy. **Trade-off:** the hybrid/staged route reduces model calls and abstentions on these examples but still misses some indirect impacts; the eight-meaningful-change cap remains. In an interview, explain why a rollback selector, paired evaluation, source-provenance audit and clear separation of software tests from AI quality are important. Independent human and fresh held-out review are deferred, not passed. See [the verification record](docs/PHASE_7_DEFAULT_ADOPTION_VERIFICATION.md). The normal default remains baseline until owner approval.

# Learning note — a default change needs a new regression gate

The owner approved `portfolio_candidate` as the normal default, while `baseline` remains an explicit rollback. The previous 311/311 software gate verified the selectable route before this default flip; it cannot stand in for a test of the new normal startup path. Run the PowerShell commands in [PROJECT_STATUS.md](PROJECT_STATUS.md), including real browser E2E with no architecture override, then inspect the exported report's architecture field. This tests wiring and software behavior, not the unmet 0.75 macro-F1 target or independent accuracy. Phase 8 is still unstarted.

# Learning note — software acceptance versus AI quality

The final normal-default gate passed **311/311** tests and a production build, and its browser export identified the approved `portfolio_candidate` architecture. That shows the local workflow operates; it does **not** prove that impact judgments generalize. On 30 synthetic development cases, impact macro-F1 was **0.738 agent-authored / 0.689 AI-assisted R1**, below the original **0.75** target. Independent human review and fresh held-out evaluation are deferred, not passed. In an interview, describe this honestly as a **functional, source-verified advisory portfolio prototype**, with baseline rollback, an eight-change analysis cap and documented false abstentions. See the [final closeout](docs/PHASE_7_PORTFOLIO_CLOSEOUT_FINAL.md). Phase 8 remains a separate future step.

# Portfolio lesson: verification is not model accuracy

Stage 8.5's 302 Python and two 2-case browser suites confirm that the application workflows run in development and single-process production modes. They do not establish that an impact classification is correct. The selected architecture missed the original 0.75 macro-F1 goal on synthetic development labels, and AI-assisted R1 is not an independent human reviewer. A source-valid citation verifies provenance but still requires an entailment and applicability check. For an interview, explain both the working software and this quality boundary; see `docs/PORTFOLIO_TALKING_POINTS.md`.
