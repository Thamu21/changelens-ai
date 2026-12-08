# Phase 7 remediation Stage 2

Implemented after Stage 1 acceptance and explicit approval of the severity rubric. Stage 3 is not started and requires approval. R1 is an AI-assisted reviewer; existing annotations are preserved, not independent ground truth.

## Pre-implementation real diagnostic

Sequential six-case development pipeline, repeat 0, baseline prompt, 400/40 chunks and unchanged semantic retrieval: `phase7-dev-pipeline-55169a5c633e43f6b9bca853f8ba1ff6` completed. Startup available RAM 5.09 GiB; free disk 167.06 GiB. Trace events were audited: all six have ordered start/retrieval/report/end records and no trace failure. Five contain exact request payloads and raw responses; dev-14 is screened before inference and correctly has neither. Parsed citation selections, rejection codes and fallback reasons are distinguishable. Malformed schema content is retained in the raw response even when no parsed citation event exists.

In this NEW dev-04 response the model proposed DIRECT_IMPACT/HIGH but prepended `change_quote from old_text:` to the evidence quotation and `change_quote from new_text:` to its change quotation. The first prefix is not present in the stored chunk. The trace records `citation_quote_not_exact`; exact verification correctly rejected it. No prefix stripping or silent citation repair was introduced. This new response does not prove what the original untraced inference produced.

The new dev-15 response paired DIRECT_IMPACT with NOT_APPLICABLE, failing schema validation before historical validation. The original historical rejection remains separately documented; this diagnostic does not overwrite it.

## Changes: what, why, how, where

1. **Precise citation failures:** `EvidenceValidationError` in `backend/app/validation/evidence.py` carries a machine-readable code while retaining the existing human message and exact source checks. Findings expose optional `rejection_code` in `backend/app/schemas/impact.py`. Missing chunks, short/non-exact quotes, identity, metadata, ownership, source integrity, stale indexes and change-quote failures remain rejected. This explains a failure without treating fabricated text as evidence.
2. **Explicit polarity:** `explicit_polarity_reversal` in `backend/app/intelligence/comparison.py` recognizes one `must/shall` versus `must/shall not` change only when the remaining actor, action and conditions match after controlled normalization. Ambiguous exceptions, multiple obligations, conjunctions and double negation are excluded. Evidence validation can then retain DIRECT_IMPACT for a correctly cited reversal. It does not repair an invalid quotation or override model abstention. English paraphrases remain outside this narrow rule.
3. **Historical applicability:** `clauses`, `applicable_clauses`, `historical_quote` and `active_requirement` in evidence validation associate qualifiers with sentences/clauses and explicit historical headings. Historical headings remain effective until an explicit current heading. An adjacent current clause is no longer automatically tainted merely by proximity. A NO_IMPACT finding involving an archived old requirement must cite the exact current new requirement in an active clause. Archived-only evidence and ambiguous repeated quotes still fail. This conservative exact alignment does not establish equivalence of arbitrary paraphrases or infer document authority.
4. **Counts versus time:** `temporal_value_changed` checks changed number/time-unit pairs or dates, rather than treating any `after/before/within` as a deadline. Changing request counts within an unchanged time window remains a threshold. Comparison algorithm version is `source-diff-v2` so persisted comparisons are not silently reused under changed rules. Written-out quantities and complex temporal relations remain unsupported.
5. **Severity:** the approved advisory rubric is implemented in `backend/app/validation/severity.py`, used after source and relationship validation. HIGH requires an explicit serious-consequence or concrete security-control statement in the cited passage. LOW requires an explicitly limited administrative consequence. Financial rate changes without exposure evidence do not justify HIGH. Unsupported HIGH becomes provisional MEDIUM only with a mechanically established discrepancy; otherwise it abstains. Ordinary MEDIUM findings can retain a scoped possible-relationship assessment requiring review. NO_IMPACT/INSUFFICIENT_EVIDENCE remain NOT_APPLICABLE. Findings include `severity_basis` and `severity_support`; the basis is also included in visible limitations. Support text is a literal part of the already verified citation. No monetary thresholds or consequence facts are invented.

Severity checks use a narrow English pattern vocabulary. They cannot prove causal entailment, establish actual hazard/exposure, or calibrate risk. Negated, historical, hypothetical and contradictory consequence signals are conservatively restricted. A true severe consequence expressed differently can be missed; subject/scope relationships in complex passages still require review. Safety/security words by themselves do not establish HIGH. No production accuracy claim is made.

## Verification and results

Final targeted command:

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe -m pytest backend/tests/test_impact.py backend/tests/test_comparison.py backend/tests/test_chunking.py evaluation/tests/test_phase7.py -q -p no:cacheprovider --junitxml=.cache/verification/phase7-stage2-targeted.xml
```

Actual: **137 passed in 2.36 seconds**, including 33 new Stage 2 generalized cases. These are deterministic/mocked checks, not real-model accuracy. They include changed actors/conditions, double negation, multi-action scope, counts within unchanged time windows, clause/heading history, exact citation offsets, unsupported HIGH and consequence counterexamples. Existing injection and citation tests pass.

Two sequential post-change diagnostic runs were preserved: `phase7-dev-pipeline-b27e8ffb55f74e2ea5943cf3bd26a573` (before the final heading safeguard) and final-source run `phase7-dev-pipeline-72666de014864f229b5e22e69104205e`. Each completed 6/6 cases with tracing. The final run's recorded hashes match the current comparison, evidence and severity modules.

| Case | Pre-change traced run | Final-source traced run |
|---|---|---|
| dev-01 | DIRECT / MEDIUM | DIRECT / MEDIUM |
| dev-02 | DIRECT / MEDIUM | DIRECT / MEDIUM |
| dev-04 | INSUFFICIENT / NA; non-exact quote | INSUFFICIENT / NA; non-exact quote |
| dev-14 | INSUFFICIENT / NA; injection screen | INSUFFICIENT / NA; injection screen |
| dev-15 | INSUFFICIENT / NA; schema rejection | INSUFFICIENT / NA; schema rejection |
| dev-20 | DIRECT / HIGH | DIRECT / MEDIUM; provisional basis |

All six final classifications stayed the same; the observed severity adjustment is dev-20. This is not a demonstrated classification-accuracy improvement. The intermediate dev-15 run instead reached historical rejection, illustrating response variability. No raw response is attributed retrospectively to the old baseline. Per-case workflow median was 9.793 s before changes, 9.774 s intermediate, 9.727 s final (n=6 each, heterogeneous cases, one repeat). This small difference is not a speedup claim.

Audit JSON with trace paths, trace hashes, result hashes and case outcomes: `.cache/verification/phase7-stage2-audit.json`. Raw traces stay under git-ignored `.cache/phase7/<run>/<case>-0/evaluation-traces/`. Original result directories and locked annotations were not rewritten.

Reproduce a NEW diagnostic run with:

```powershell
.\.venv\Scripts\python.exe -m evaluation.phase7.run pipeline --split dev --repeats 1 --chunk-tokens 400 --overlap 40 --trace
```

Allow about 1-3 minutes; all six cases run sequentially. Keep existing RAM guards (at least 3 GiB available for qualifying GPU mode, 5 GiB for CPU fallback) and evaluator disk checks. Use synthetic data only: traces contain source text and raw model content. Do not upload them. Check `status=completed`, six records, `evaluation_trace.failed=false` and expected end events. If blocked, retain the new failed artifacts and address the reported resource/permission issue; do not relax guards.

## Remaining limitations and next approval

The polarity and historical improvements work for their bounded supported patterns; real dev-04 still fails because of invalid generated quotations, and dev-15 can fail before applicability checks. Injection recovery remains disabled/unimplemented. No prompt, retrieval setting, embedding model, dependency lock, or RAM guard changed. No held-out file was accessed or scored. Configuration is not frozen; Phase 8 is not started. Stage 3 needs explicit user approval.
