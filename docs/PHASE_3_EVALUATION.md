# Phase 3 acceptance review — 2026-12-01

Phase 3 accepted for the bounded local development scope. User reported successful completion of `verify_retrieval.py`. Its main path runs dependency checks, `verify_backend.py` (pytest then an asserted live HTTP/SQLite health response), and both real-model subprocess stages with `check=True` before printing that completion message. At that time 55 tests existed. Therefore the reported successful main run confirms those gates passed. The old script did not save pytest output or health-response JSON: this is user-run verification corroborated by code and saved artifacts, not an agent-observed 55-test transcript. Saved `.cache/verification/40351cd4911d4134978675443b2232bf/server.log` confirms Uvicorn startup. Future verification now saves JUnit and health JSON.

## Measured development retrieval

Reviewed all three saved retrieval JSON files. Latest: `evaluation/results/retrieval-d3bfb875817e4bb3829c76322126c541.json`. All three report Recall@5 1.0, Precision@5 0.2, MRR@5 1.0. Reconciled every latest per-query ranked document ID with the corresponding synthetic workspace document map and independently authored ground truth.

| Query topic | Labeled relevant documents | Returned unique documents | Relevant rank | Recall@5 | Precision@5 | RR@5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Planned leave | 1 | 5 | 1 | 1.0 | 0.2 | 1.0 |
| Travel reimbursement | 1 | 5 | 1 | 1.0 | 0.2 | 1.0 |
| Account authentication | 1 | 5 | 1 | 1.0 | 0.2 | 1.0 |
| Security incident reporting | 1 | 5 | 1 | 1.0 | 0.2 | 1.0 |
| Equipment return | 1 | 5 | 1 | 1.0 | 0.2 | 1.0 |
| Support escalation | 1 | 5 | 1 | 1.0 | 0.2 | 1.0 |
| Backup restoration | 1 | 5 | 1 | 1.0 | 0.2 | 1.0 |
| Visitor access | 1 | 5 | 1 | 1.0 | 0.2 | 1.0 |

Precision@5 divides relevant documents retrieved by five. With exactly one labeled relevant document, 1/5 is the maximum for each query. Recall divides by the number of relevant documents: 1/1. Reciprocal rank is 1/rank of the first relevant hit: 1/1. Thus the 0.2 score is expected, not a failure to retrieve the known source. It still means four candidates per query lack relevance labels; sending all five to an impact model is not evidence that all five are affected. Do not change labels or K retrospectively to inflate results. A separate Precision@1 analysis would be 1.0 on these same cases but is not an independent evaluation.

The script retrieves five chunks, then deduplicates document IDs for scoring and keeps the precision denominator at five. Here all five documents are unique; larger multi-chunk documents can produce fewer unique documents and make these metrics differ from a true top-five-document search. The leave source is updated to 30 days before evaluation; the relevant-document identity remains the same.

## Latency

| Existing run suffix | Mean search request | Median | First query | Mean queries 2–8 | Reopen stage duration |
| --- | ---: | ---: | ---: | ---: | ---: |
| 515e7984… | 64.30 ms | 54.42 ms | 135.12 ms | 54.18 ms | 7.186 s |
| 75d1e57c… | 75.25 ms | 64.50 ms | 160.89 ms | 63.01 ms | 7.247 s |
| d3bfb875… | 71.46 ms | 55.22 ms | 169.40 ms | 57.47 ms | 7.672 s |

Latest request range: 53.45–169.40 ms. Timers cover the in-process TestClient search request, including query embedding, vector search, SQL filtering and response handling; they are not isolated vector-query time or browser/network latency. The model is explicitly loaded before the query loop. The existing files incorrectly say the first query includes cold model loading. Preserve these original artifacts; this review corrects their interpretation and `verify_retrieval.py` corrects future output. Reopen stage duration includes model initialization and verification operations, but excludes some imports and is not full upload-to-report time. Original runs did not measure document embedding/indexing time separately.

Separate agent CPU probe in `evaluation/results/embedding-latency-phase3.json`: model load plus hash verification/imports 11.998 s; five sequential encodes of one short sentence 30.24, 20.76, 20.20, 19.09, 20.59 ms. One process, no throughput or memory benchmark. Cache state, input length and system load affect results; model loading and request timing should not be conflated.

## Integrity and compatibility

112 installed versions match the Phase 3 lock and resolver report; each lock artifact hash matches the resolver's hash. All 31 Phase 2 pins remain intact. `pip check` passed. `setup_retrieval.py check` verified PyTorch 2.15.0+cpu, Sentence Transformers 5.7.0 and Chroma 1.5.9; `torch.version.cuda is None`. Exact torch wheel URL is the official CPU CPython 3.13 Windows x64 wheel. No CUDA toolkit or drivers changed. All 11 model files match their SHA-256 manifest, pinned model ID, revision and file list. This confirms local integrity against the recorded manifest, not an independent cryptographic attestation of the publisher. No new dependencies for Phase 4.

See `DEPENDENCY_INVENTORY.json` and `DEPENDENCY_AUDIT.md` for installed metadata and redistribution caveats. No clean second-environment installation or complete binary redistribution compliance audit was performed.

## Limits and acceptance

Ten short synthetic English documents, eight positive queries, one intended source per query; development examples, no held-out set or statistical uncertainty estimate. No multi-relevance, no-answer, near-duplicate distractor, multilingual or adversarial retrieval benchmark. All three runs reuse the same dataset and are not independent evidence of generalization. Correct source offsets prove traceability, not business-impact correctness. The real script checks persistence across processes, active-version replacement, idempotence, long-text indexing and deletion. Recall target 0.80 is met on this development set only. No claims about production accuracy, classification F1, calibrated confidence or completeness of affected-document discovery follow.

The user's conditional approval authorizes Phase 4 after this review. Phase 5 remains unapproved.
