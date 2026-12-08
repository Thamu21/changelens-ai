# Phase 4 — Document Version Comparison

Phase 4 accepted on 2026-12-01: 77 tests and live HTTP health passed, with real CPU comparison/provenance/persistence/deletion evidence. See [acceptance review and warning fix](PHASE_5.md). Phase 5 is now authorized and implemented pending its own final regression. The Phase 4 implementation below introduced no LLM invocation, new dependencies or model downloads.

## Concepts and design

Deterministic diffing compares ordered text sequences using Python's `difflib.SequenceMatcher` with `autojunk=False`, preserving repeated policy words. Exact normalized matches are aligned first. Remaining sentence/line units are matched greedily using lexical overlap (minimum 0.45) or optional semantic cosine (minimum 0.80), with a modest same-heading preference. These thresholds are engineering heuristics, not calibrated probabilities or measured optimal settings. Stable tie breaking makes identical inputs repeatable. Alternative edit-distance/global alignment algorithms can reduce greedy mismatches but need evaluation before adding complexity.

Section alignment uses parser-provided headings where available, alongside source order and text. A moved unchanged passage appears as REORDERED instead of a deletion/addition pair. Relative-order inversions detect moves: inserting a new first paragraph alone does not mark every subsequent paragraph moved. A swap can mark both participants; the result is not a minimal move script. Identical text under a different heading is SECTION_CONTEXT_CHANGE because context can change meaning. TXT/PDF extraction does not guarantee headings; no headings or pages are invented.

Semantic comparison reuses the local MiniLM encoder and bounded windows. It can align "Keep your credentials private" with "Protect account secrets" despite low word overlap. Similarity is not logical equivalence: "must" and "must not" can be close. Explicit numeric and negation checks take precedence, and even a high-similarity paraphrase remains POSSIBLE_REWORDING, meaningful=true and review_required=true. Only controlled whitespace/Unicode normalization is automatically cosmetic. No general natural-language equivalence claim is made.

Classification uses transparent rules. "15 days" to "30 days" yields NUMERICAL_CHANGE, CHANGED_DEADLINE and REQUIREMENT_MODIFICATION. ISO/slash/month-name date changes yield CHANGED_DATE. Changed leading subjects before modal verbs may flag POSSIBLE_RESPONSIBILITY_CHANGE. Added/removed modal-bearing text is NEW_REQUIREMENT/REMOVED_REQUIREMENT. These are advisory labels: numeric values can be identifiers rather than thresholds, negation can occur in subordinate clauses, and English modal rules miss implicit obligations. Written-out numbers are retained in source text but not converted to numeric values. Unresolved text edits stay meaningful for review.

Provenance: each old/new reference stores version_id, passage_id, exact text, nullable page/heading and half-open start/end character offsets into that passage's original_text. Inline edit offsets use the same passage coordinate system. For an insertion/deletion one reference is null. IDs use a deterministic UUID over algorithm version, source versions and exact references. Do not use normalized strings as citation excerpts. Case and punctuation changes remain reviewable.

Learning outcome/interview explanation: combine reproducible algorithms with learned similarity while keeping source evidence immutable, uncertainty explicit and model availability optional. Alternatives include full-document LLM diffing (context/cost/hallucination issues), pure line diffing (poor paraphrase/move handling), and global matching (more complexity). This hybrid remains small enough to inspect and test.

Sources: [Python difflib](https://docs.python.org/3/library/difflib.html), [Sentence Transformers similarity](https://www.sbert.net/docs/sentence_transformer/usage/semantic_textual_similarity.html).

## Architecture and database

```mermaid
flowchart LR
 API[POST compare] --> VALID[Validate document and ordered versions]
 VALID --> SQL[(SQLite source passages)]
 SQL --> UNITS[Bounded exact source slices]
 UNITS --> ALIGN[Exact and lexical alignment]
 UNITS --> EMB[Optional local CPU MiniLM]
 EMB --> ALIGN
 ALIGN --> RULES[Diff spans and conservative labels]
 RULES --> SAVE[Atomic comparison and changes persistence]
 SAVE --> RESPONSE[Typed response with provenance and limitations]
```

```mermaid
erDiagram
 Documents ||--o{ DocumentVersions : contains
 Documents ||--o{ Comparisons : owns
 DocumentVersions ||--o{ Comparisons : old_version
 DocumentVersions ||--o{ Comparisons : new_version
 Comparisons ||--o{ DetectedChanges : contains
```

Schema revision 4 adds comparisons and detected_changes without altering source rows or the retrieval index. Document/version foreign keys cascade comparison deletion; detected changes use a composite comparison_id/id primary key so the same source change can occur in deterministic and semantic comparisons. Source version IDs and document IDs are indexed. JSON records are validated with Pydantic before persistence; created timestamps are stored. Records are immutable snapshots, so no mutable update state/timestamp is needed. Transaction failure cannot leave a completed half-report. Repeated same-version/algorithm/model requests return the stored result (including its original processing time); currently they recompute before detecting the existing record. Comparisons are retained until document deletion.

## API and resource bounds

`POST /documents/{document_id}/compare`:

```json
{"old_version_id":"<UUID>","new_version_id":"<UUID>","semantic":false}
```

Returns 200 with comparison ID, source versions, algorithm/model fingerprint, total/meaningful/cosmetic counts, duration, limitations and changes. `GET /comparisons/{comparison_id}` returns the saved result. No browser UI yet; use `/docs` or an HTTP client. Unexpected fields and invalid UUIDs return 422. Same/reversed version order is 422; missing/cross-document/nonlocal source is 404; extraction not complete is 409; comparison size limit is 413; unavailable semantic model is 503. Existing consistent error envelope applies. Default deterministic mode needs neither model loading nor vector indexing. `semantic=true` never downloads a model or silently falls back after inference failure.

Default max 300 units per version (`CHANGELENS_MAX_COMPARISON_UNITS`, maximum configurable 500), 4000 characters per unit, batched semantic inference of eight units and shared single-process lock. Pairwise matching is quadratic; bounds reject oversized documents rather than truncate evidence. Synchronous endpoint executes in FastAPI's worker thread; it does not create a background job. Other document operations can wait on the shared lock during comparison. No multi-worker support.

## Validation and remaining limitations

22 new deterministic/in-memory HTTP/service tests passed initially. Real local integration additionally uploaded two synthetic TXT versions, ran deterministic and CPU-semantic comparison, verified exact excerpts and numerical labels, reopened the app/database and verified saved responses, then deleted only its synthetic document and checked cascades. Result: `evaluation/results/comparison-db907febd9974ea58cbcd8776b263d85.json`. This is one scenario, not a classification benchmark; reopening was within one process.

Final focused regression after edits: 50 passed in 1.89 s across comparison, chunking, manifest and retrieval; 48 Python files passed syntax parsing. Real deterministic comparison took 3.62 ms; semantic mode 13.25 s including model initialization. The changed 15-to-30-day requirement scored cosine 0.97746 but remained meaningful, an actual example of similarity failing to establish equivalence.

Full regression attempt: 53 passed, 24 fixture setup errors from restricted Windows temporary-directory access; live HTTP gate consequently did not run for Phase 4. This does not undo the user's successful Phase 3 run. Subsequent user-run evidence now confirms all 77 tests and live HTTP passed; Phase 4 is accepted. The comparison report is comparison-5f72a1b553374c52843e0b69517679c4.json and JUnit/health evidence is in .cache/verification/1b955626c517491e8cbf5cb7e88012da. The verification script now preserves JUnit and live-health JSON for review.

Known limits: one-to-one greedy matching, sentence-splitting abbreviations, repeated text ambiguity, split/merged passages, missing headings, incomplete English rule coverage, no logical entailment validation, no held-out change-detection F1 and no claim of model classification accuracy. Inline spans and exact excerpts are tested independently of semantic scores. The embedding-dimension getter warning was resolved using the supported get_embedding_dimension() method without changing pins.

## Original Phase 4 verification instructions (completed)

Action/location: run in ordinary PowerShell at the project root. Reason: agent temporary-directory access prevents the full regression/live HTTP gate; no permissions should be changed. Safety: no installs, external uploads, administrator rights or real document deletion. Uses existing local model, writes isolated synthetic data and deletes only the synthetic document it creates.

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe scripts/verify_comparison.py
if ($LASTEXITCODE -ne 0) { throw 'Verification failed; stop and share the complete error.' }
```

Expected: complete automated suite, live localhost HTTP/SQLite health, real CPU comparison, persistence and deletion checks pass; new comparison JSON is written in evaluation/results. Test/health evidence appears in the new .cache/verification run directory. Troubleshooting: stop on failure, share the error and report paths; do not loosen dependency pins or modify access controls. Confirmation: provide terminal completion and generated results. The user subsequently approved Phase 5 conditionally and its acceptance prerequisite was met. Phase 6 requires explicit approval.

Interview questions: Why use deterministic diffing before semantic analysis? Why can high cosine similarity hide a contradiction? How do exact offsets make a change auditable? How does an insertion differ from a section move? Why does a successful unit test not establish model accuracy?
