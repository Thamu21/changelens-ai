# Phase 7 Priority 1: relationship before advisory severity

**Subsequent decision and verification:** The user accepted this as a completed experiment but did not authorize default adoption. It remains off. Ordinary-PowerShell regression subsequently passed 225/225 Python tests (JUnit `.cache/verification/phase7-priority1-manual.xml`, SHA-256 `5e21025369e309c74b712af59c6e77a3d5e2421497d900d47922a532fe1f19d9`), 13/13 frontend unit tests (user-reported), successful Vite build (generated files inspected), and 2/2 Playwright tests (`.cache/frontend-e2e/df55d0ff-238d-454f-adde-6cfec3a938f2/results.json`, SHA-256 `a6aec91bbefe8344f726d06a4aa28700f33953a701ae17e3c1f988a1564da26c`). The earlier restricted-runner blockers below are historical. Software regression success does not establish model classification quality.

**Status (2026-12-03):** Implemented as an opt-in development experiment, evaluated on all 30 authorized development cases, and **disabled by default**. The user has not approved adoption. The original impact macro-F1 target remains 0.75; the first progress milestone is 0.50. Neither was reached. No held-out data was accessed, no locked labels or earlier results were changed, and Priorities 2–5 and Phase 8 were not started.

## What, why, how and where

**What:** The experimental output parser validates each model field without requiring the impact class and requested severity to agree immediately. **Why:** The baseline local model made 18 cross-field mistakes in 31 responses, and an otherwise cited relationship could be discarded before the evidence validator saw it. **How:** `ModelDraft` in `backend/app/schemas/impact.py` has the same strict fields and the same Ollama JSON schema as `ModelFinding`, but defers only their cross-field coherence rule. `backend/app/intelligence/ollama.py` selects this parser only under the experimental flag. The original schema SHA-256 remains `791b3ee9f6817746d2538855e8034cd43016f3b6d826135f6fb459f9f0df7006`. The prompt and generation options are unchanged. **Where:** The local Ollama response path; normal application calls still use `ModelFinding`.

**What:** An inconsistent severity field cannot itself justify a positive impact class. **Why:** A model can call an unrelated or ambiguous passage direct impact while also requesting `NOT_APPLICABLE`. **How:** The opt-in branch in `backend/app/validation/evidence.py` runs after the existing exact source, workspace, version, quotation, injection, historical and unsupported-number checks. For a positive class with inconsistent severity, it accepts only an exact active old requirement in the cited passage, a present changed counterpart, the existing narrow direct-change predicate, and no active matching new requirement in the candidate. Additions, removals, ambiguous, historical and conflicting-current cases abstain. Only after that supported relationship does the existing evidence-backed severity rubric assign advisory severity. No `HIGH` value is created automatically. **Where:** `validate_finding(..., severity_separation=True)`, called from `backend/app/services/impact.py` only when the evaluator's development-only flag is set.

**Alternative:** One schema retry was already tested separately in Stage 4: it increased agent macro-F1 to 0.358 but added latency and a false positive; it remains disabled. **Trade-off:** This narrow evidence gate protects against new unsupported positives, but it does not solve indirect relationships, modal/date direct checks, quotation errors, paraphrase comparison, or the model's lack of reliable `NO_IMPACT`/`POTENTIAL_IMPACT` reasoning. The learning point is that a valid JSON object, an exact citation and a correct relationship are three different properties. In an interview: “I deferred advisory severity until source relationship checks passed, and measured the extra abstentions and class quality rather than assuming schema compliance meant reasoning quality.”

## Matched real-Ollama evaluation

The experiment used the same installed `llama3.2:3b` Q4_K_M, baseline prompt, JSON format, generation options, semantic retrieval, 400-token chunks with 40 overlap, and injection recovery **off**. Three sequential ten-case batches completed with one repeat per development case. No case error or resource guard failure occurred. The [machine-readable summary](../evaluation/results/phase7-priority1-severity-separation/summary.json), [per-case CSV](../evaluation/results/phase7-priority1-severity-separation/cases.csv) and `evaluation/phase7/priority1_summary.py` verify exact case order, settings, complete traces, source-result hashes and every emitted citation against original stored SQLite chunks, passage offsets and metadata. Baseline source hashes are preserved in that summary.

New result directories:

- `evaluation/results/phase7-dev-pipeline-d0e728f0d5564bff83ac4e4f9c13f87d` — dev-01..10; `results.json` SHA-256 `fb547d2aa6cfe836cf87d2b646e1a27b5ed8c639e1b757cf33792c2120481ae7`.
- `evaluation/results/phase7-dev-pipeline-214ee8f70af143a18c021dd901c0da8a` — dev-11..20; SHA-256 `e4e0005fc8aa8b1cc2b5dcef48c9c26d3d1b214ff72986c893326b29a473c970`.
- `evaluation/results/phase7-dev-pipeline-a48bdd7224c74e76b361639bdc8a579c` — dev-21..30; SHA-256 `a122a8ddb050785349e7ce086e2ef781fa97d1b4ceb2c68b017a6ed592b9319b`.

| Metric, 30 distinct cases | Existing default | Priority 1 experiment |
|---|---:|---:|
| Agent-authored accuracy / fixed-four-class macro-F1 | 10/30 / **0.284** | 12/30 / **0.331** |
| AI-assisted R1 accuracy / macro-F1 | 11/30 / **0.318** | 13/30 / **0.365** |
| Direct recall (both label streams) | 3/12 | 5/12 |
| Potential recall (agent / R1) | 0/4 / 0/5 | 0/4 / 0/5 |
| Abstentions; false abstentions against agent / R1 | 22; 17 / 16 | 22; 17 / 16 |
| Positive predictions unsupported by agent / R1 class labels | dev-16 / dev-16 | dev-16 / dev-16 |
| Source-verified citations | 6/6 | 6/6 |
| Exact severity agreement, agent / R1 | 17/30 / 17/30 | 17/30 / 17/30 |
| Active parser schema failures / 31 attempts | 18 | 0 |
| Responses that would fail original class/severity rule | 18/31 | 15/31 |
| Workflow median / p95 (one repeat) | 10.529 / 27.524 s | 10.286 / 26.082 s |
| Lowest available RAM case snapshot | 2.485 GiB | 3.101 GiB |
| Highest evaluator-process lifetime peak RSS | 749.83 MiB | 746.29 MiB |

The apparent schema improvement is **parser behavior, not improved model compliance**: 15 experimental responses still paired class and severity in a way the original schema would reject. The same 22 final abstentions and zero potential recall show the primary quality gap remains. Resource figures are snapshots or process-only peaks; they do not include a continuous system/Ollama peak. GPU snapshots show roughly 327–342 MiB used after cases, not inference peaks. A single repeat and different background load do not establish a speed or memory advantage.

### Four-class results

Order in every matrix row and column: `DIRECT_IMPACT`, `POTENTIAL_IMPACT`, `NO_IMPACT`, `INSUFFICIENT_EVIDENCE`. Rows are reference labels; columns are final predictions. The complete precision/recall/F1 values for both streams are in `summary.json`.

| Agent-authored row | Direct | Potential | No impact | Insufficient |
|---|---:|---:|---:|---:|
| Direct | 5 | 0 | 0 | 7 |
| Potential | 0 | 0 | 0 | 4 |
| No impact | 0 | 1 | 2 | 6 |
| Insufficient | 0 | 0 | 0 | 5 |

| AI-assisted R1 row | Direct | Potential | No impact | Insufficient |
|---|---:|---:|---:|---:|
| Direct | 5 | 0 | 0 | 7 |
| Potential | 0 | 0 | 0 | 5 |
| No impact | 0 | 1 | 2 | 4 |
| Insufficient | 0 | 0 | 0 | 6 |

Per-class agent precision / recall / F1: direct 1.000 / 0.417 / 0.588; potential 0 / 0 / 0; no impact 1.000 / 0.222 / 0.364; insufficient 0.227 / 1.000 / 0.370. Per-class R1: direct 1.000 / 0.417 / 0.588; potential 0 / 0 / 0; no impact 1.000 / 0.286 / 0.444; insufficient 0.273 / 1.000 / 0.429.

### Individual changes and causal limit

Final predictions changed in four cases; 26 were unchanged. Dev-22 and dev-30 changed from insufficient to correct direct impact against both label sets. Dev-03 and dev-23 changed from incorrect potential impact to incorrect insufficient evidence; they remain errors, so there are no correct-to-incorrect class regressions in this single run. The unchanged cases were dev-01, 02, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28 and 29; their individual predictions and labels are in `cases.csv`. The existing unsupported positive on dev-16 remains, and no new positive was emitted. All four potential-impact cases against agent labels still abstained.

**Do not attribute both gains to the new validator from one inference run.** Seven cases had different raw model class/severity/quotation tuples despite identical model, prompt, schema and generation settings. In the experiment dev-22's model returned a coherent `DIRECT/MEDIUM`, which the original validator could have accepted. In dev-30 the correct first chunk instead received a coherent `DIRECT/HIGH` response; its provisional medium severity would also pass the original policy. Dev-03 and dev-23 received unsupported `HIGH` rather than their baseline `MEDIUM`, so the existing severity guard rejected them. Those changes are run variation, not proof of a Priority 1 effect.

To isolate the deterministic mechanism, `priority1_summary.py` replays the **18 originally invalid raw responses** against their original read-only SQLite workspaces using the experimental validator. Two exact old-value findings (dev-22 and dev-30) become source-verified direct findings; the other 16 still abstain: nine fail the new relationship gate, five fail exact citation verification, and two fail change-quote verification. This is a controlled validator replay, **not** a second model evaluation or evidence that the observed run's two gains were caused by the option.

## Regression and safety checks

New generalized tests cover opt-in/default schema parity, exact active old evidence, no automatic high severity, unrelated/current/conflicting/historical passages, removal ambiguity, fabricated citations, instruction-like passages, and an end-to-end mocked service path. `backend/tests/test_impact.py` plus `evaluation/tests` passed **142/142**. A full restricted-runner attempt collected **225 tests: 201 passed, zero assertion failures, 24 temporary-directory setup errors** (`.cache/verification/phase7-priority1-full.xml`). Those errors were Windows `PermissionError` at pytest's temporary root and occurred in foundation/ingestion setup before test logic; they are not counted as passes. Frontend unit tests passed **13/13**. Vite build and Playwright launch were blocked by `spawn EPERM` in the same restricted runner. No dependencies, model, retrieval or embedding settings changed.

**Manual verification still required in ordinary PowerShell**, where the prior Stage 4 full gate succeeded:

```powershell
cd D:\Python\changelen-ai
.\.venv\Scripts\python.exe -m pytest backend/tests evaluation/tests -q -p no:cacheprovider --junitxml=.cache\verification\phase7-priority1-manual.xml
cd frontend
npm test
npm run build
npm run test:e2e
```

Expect 225 Python passes, 13 frontend unit passes, a 45-module Vite build and two Playwright passes if the environment is otherwise unchanged. Run sequentially with Ollama available for E2E, at least 3 GiB RAM free for GPU inference (5 GiB for CPU fallback) and at least 6 GiB disk free. Preserve command output and artifacts if any step fails. The actual current run result must be reported rather than assumed from Stage 4.

## Recommendation and approval gate

Keep Priority 1 **experimental and disabled by default**. It safely demonstrates that a mismatch can be separated from severity after strong evidence checks, but the matched one-repeat result is **0.331** agent macro-F1 and **0.365** R1 macro-F1, below the 0.50 progress milestone and far below the unchanged 0.75 acceptance target. It neither reduces abstentions nor recovers potential-impact findings; a prior unsupported positive remains. The single-run improvements are confounded by raw model variation. Do not adopt this option or implement Priorities 2–5 without the user's review and approval. Independent human review, a replacement sealed held-out set, configuration freeze and Phase 8 remain pending or unauthorized.
