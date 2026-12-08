# Phase 7 Priority 4 — opt-in comparison experiment

**Later acceptance/repeatability update (2026-12-05):** The user accepted Priority 4 as a completed experiment and selected the combined configuration as the final experimental candidate, still disabled by default. The ordinary-PowerShell gate passed **291 Python, 13 frontend unit and two E2E tests**, plus a successful build (306 reported automated passes); JUnit and Playwright artifacts were independently inspected and hashed. Three fresh sequential complete 30-case repetitions then produced identical impact macro-F1 **0.738 agent-authored** and **0.689 AI-assisted R1**, below the original 0.75 target. See the [final candidate readiness report](PHASE_7_FINAL_CANDIDATE_READINESS.md). The older pending-gate statement below is a historical pre-acceptance checkpoint.

## Frozen development protocol (before the four runs)

The user authorized four fresh, sequential, traced 30-case development configurations: production comparison and impact; corrected Priority 2 + 3; Priority 4 comparison alone; and Priority 4 with the corrected impact architecture. Keep Llama 3.2 3B, semantic retrieval, the CPU embedding model, 400/40 chunking, the baseline impact prompt, 4096 context, temperature 0 and seed 42. Every other experiment remains off. Use three ten-case process batches per configuration under the existing RAM, disk and Ollama guards. Preserve failed runs and all previous results. No held-out data, label changes, production defaults, configuration freeze or Phase 8.

Compare event detection by exact source-pair matching, with precision, recall and F1. Report meaningful flags on matched events and additionally source-pair false negatives for genuine changes. Report paraphrase and movement cases separately, including any moved procedure that remains meaningful. Compare downstream four-class impact accuracy and fixed-four-class macro-F1 against agent-authored labels and AI-assisted R1 separately, confusion matrices, potential recall, unsupported positives, false abstentions, citation provenance, severity agreement, latency and resource samples. Examine every case whose prediction changes. A small synthetic development set and AI-assisted R1 cannot establish general semantic equivalence or production accuracy. The original 0.75 impact macro-F1 target remains unchanged; no metric may be improved by hiding genuine changes or relaxing evidence validation.

## What, why, how and where

**What:** A development-only comparison mode proposes that some wording and clause movements are cosmetic. **Why:** The production comparator conservatively sends every non-whitespace rewording and every movement to impact analysis, including some unchanged meaning. **How:** Pair exact clauses even when their position changes. Use the existing local CPU embedding model only to propose a paraphrase; accept cosmetic meaning only when protected numbers, dates, modals, negation, conditions and actor scope remain stable and lexical content also overlaps. Leave uncertain cases meaningful. A moved clause remains meaningful when its order may affect a procedure or its heading changes scope. Exact source references, offsets and edits remain unchanged. **Where:** The opt-in comparator logic and `ComparisonService` select the algorithm version; the development evaluator passes the flag only for synthetic development pipeline runs.

**Alternative and trade-off:** An LLM could judge equivalence but would add inference, schema and resource risk before impact analysis. A pure embedding threshold is faster but can erase negations or changed numbers. The narrow rule may miss true paraphrases and can still make a semantic mistake; measured false negatives and manual review determine whether it is useful. **Learning/interview explanation:** “I combined local semantic similarity with independent invariant checks, kept provenance exact, and measured false negatives as carefully as reduced downstream workload.”

Results and the post-change regression gate will be added after execution.

## Verified prerequisite gate and implementation

The user reported the corrected Priority 2 + 3 ordinary-PowerShell gate as 273 Python, 13 frontend unit and two Playwright E2E passes, plus a successful production build: 288 reported automated passes. The local JUnit artifact `.cache/verification/phase7-priority3-manual.xml` independently records **273 tests, zero failures/errors/skips, 8.044 seconds**. The latest complete Playwright `results.json` under `.cache/frontend-e2e/1ea59840-b6a4-4ad8-bb1d-eb76db3abb1c` records **two expected passes**, zero unexpected/skipped/flaky, 35.751 seconds. The generated HTML, CSS and JS files were timestamped immediately after the JUnit run. A separate frontend unit or build log was not available for independent inspection. This prerequisite gate predates Priority 4.

The comparator uses a small generic word-family table plus exact protected-fact checks and the existing local semantic model. It is intentionally limited: for example, unknown synonyms stay meaningful. An instruction-like span anywhere in either compared source disables Priority 4 cosmetic judgments for that source pair. The production comparator remains `source-diff-v2`; the opt-in path has a distinct algorithm identifier and comparison ID, so cached production comparisons cannot be overwritten. Initial targeted comparison tests passed **39/39** before model evaluation. Two additional generalized synonym examples were added afterward without changing evaluated application or evaluator source; the final targeted set passed **41/41**. A development-only source-pair check over all 30 cases found no unmatched labeled events with Priority 4, one paraphrase changed to cosmetic, the second paraphrase paired as a meaningful modification, and the procedure reorder retained its meaningful status. This check is diagnostic, not the full pipeline result.

## Completed development evaluation (2026-12-05)

The four configurations each completed 30/30 cases in three sequential ten-case processes. Two interrupted Priority 4 dev-01–10 attempts are preserved separately and **excluded** from scoring; the complete replacement batch was rerun from the beginning. The [machine-readable summary](../evaluation/results/phase7-priority4/summary.json) (SHA-256 `44DE36D689AC476F2C6EF9F250AB8DAFAEE464FC20A09CE587B38614F15F9049`), [case metrics](../evaluation/results/phase7-priority4/cases.csv), and [case changes](../evaluation/results/phase7-priority4/case_changes.csv) retain all twelve source result paths and SHA-256 hashes. The audit checked identical development dataset and evaluated application/evaluator hashes, correct flags and range coverage, all **120 traces**, source offsets for every compared clause, and exact original-passage offsets for all **47 emitted citations**. All other experimental flags stayed off. The production defaults, locks, original results and labels were unchanged.

### Change comparison

Primary event matching requires exact old/new text pairs as authored in the development labels; precision = TP/(TP+FP), recall = TP/(TP+FN), and F1 = 2TP/(2TP+FP+FN). These are comparison event metrics, not impact classification metrics.

| Comparison mode | TP / FP / FN | Precision | Recall | F1 | Meaningful flag on matched events | Category on matched events | Meaningful records sent downstream |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Production comparison, used in baseline and corrected impact | 26 / 7 / 4 | 0.788 | 0.867 | 0.825 | 26/26 | 26/26 | 31 |
| Opt-in Priority 4 comparison, used alone and combined | 28 / 3 / 2 | 0.903 | 0.933 | 0.918 | 27/28 | 26/28 | 28 |

Both paraphrases were originally split into a removal and addition. Priority 4 paired **2/2** as modifications. It marked one meaning-preserving paraphrase cosmetic and left the other meaningful for review, yielding **1/2 correct meaningfulness flags** on those two; it did not falsely suppress a labeled genuine requirement change. The one procedural movement remained **2/2 source clauses paired**, with `REORDERED_SECTION` on both and both meaningful. It did not become an addition/removal. The primary exact-text evaluator nevertheless reports both movement events as false negatives because a line-ending newline travels with one clause when the order flips; those source slices and offsets were verified, and their original text differs from the label's trimmed sentence. The synthetic unchanged case contributes one cosmetic false positive because the evaluator uses a newline-distinct upload to preserve legitimate duplicate-content protection. These fixture effects explain part of the primary F1 shortfall; the table is preserved unchanged rather than silently rescored. The remaining meaningfulness error is the second paraphrase, which still goes downstream. Any sequence-sensitive movement remains conservative; the rule is not a general semantic-equivalence system.

### Impact classification

Scores use all four fixed classes, including zero F1 when a class is never predicted. R1 is **AI-assisted**, not independent human review.

| Configuration | Agent accuracy / macro-F1 | R1 accuracy / macro-F1 | Agent potential recall | R1 potential recall | False abstentions, agent / R1 | Unsupported positives, agent / R1 | Exact citations | Severity agreement, agent / R1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original production baseline | 0.400 / 0.327 | 0.433 / 0.362 | 0/4 | 0/5 | 18 / 17 | 0 / 0 | 5/5 | 18/30 / 18/30 |
| Corrected Priority 2 + 3 | 0.700 / 0.676 | 0.700 / 0.623 | 2/4 | 1/5 | 8 / 7 | 0 / 0 | 18/18 | 21/30 / 22/30 |
| Priority 4 alone | 0.433 / 0.372 | 0.467 / 0.412 | 0/4 | 0/5 | 15 / 14 | **1 / 1** | 7/7 | 18/30 / 18/30 |
| Corrected Priority 2 + 3 + Priority 4 | **0.767 / 0.738** | **0.767 / 0.689** | **2/4** | **1/5** | **6 / 5** | **0 / 0** | **17/17** | **21/30 / 22/30** |

The combined option is the strongest measured development configuration. It passes the 0.65 progress milestone against both label streams but **misses the original 0.75 macro-F1 target** against both. Zero observed unsupported positives in 30 synthetic cases is not a general safety guarantee. Priority 4 alone had an unsupported potential finding on dev-16: its exact citation already stated the new 30-day deadline; citation validity did not establish the claimed impact. The corrected architecture returned no impact for this case. Agent-authored and AI-assisted R1 disagree on some case labels (for example, dev-07), so their scores must remain separate.

#### Four-class confusion matrices

Rows are reference **DIRECT / POTENTIAL / NO / INSUFFICIENT**; each cell row lists predictions in that same column order.

| Configuration and stream | Direct row | Potential row | No-impact row | Insufficient row |
| --- | --- | --- | --- | --- |
| Baseline, agent | 5/0/0/7 | 0/0/0/4 | 0/0/2/7 | 0/0/0/5 |
| Corrected, agent | 10/0/0/2 | 0/2/1/1 | 0/0/4/5 | 0/0/0/5 |
| Priority 4, agent | 5/1/0/6 | 0/0/0/4 | 0/1/3/5 | 0/0/0/5 |
| Combined, agent | 10/0/0/2 | 0/2/1/1 | 0/0/6/3 | 0/0/0/5 |
| Baseline, R1 | 5/0/0/7 | 0/0/0/5 | 0/0/2/5 | 0/0/0/6 |
| Corrected, R1 | 10/1/0/1 | 0/1/1/3 | 0/0/4/3 | 0/0/0/6 |
| Priority 4, R1 | 5/1/0/6 | 0/0/0/5 | 0/1/3/3 | 0/0/0/6 |
| Combined, R1 | 10/1/0/1 | 0/1/1/3 | 0/0/6/1 | 0/0/0/6 |

#### Per-class precision / recall / F1

`—` denotes undefined precision because no case was predicted in that class; its F1 is zero.

| Configuration and stream | Direct | Potential | No impact | Insufficient |
| --- | --- | --- | --- | --- |
| Baseline, agent | 1.000/.417/.588 | —/0/0 | 1.000/.222/.364 | .217/1.000/.357 |
| Corrected, agent | 1.000/.833/.909 | 1.000/.500/.667 | .800/.444/.571 | .385/1.000/.556 |
| Priority 4, agent | 1.000/.417/.588 | 0/0/0 | 1.000/.333/.500 | .250/1.000/.400 |
| Combined, agent | 1.000/.833/.909 | 1.000/.500/.667 | .857/.667/.750 | .455/1.000/.625 |
| Baseline, R1 | 1.000/.417/.588 | —/0/0 | 1.000/.286/.444 | .261/1.000/.414 |
| Corrected, R1 | 1.000/.833/.909 | .500/.200/.286 | .800/.571/.667 | .462/1.000/.632 |
| Priority 4, R1 | 1.000/.417/.588 | 0/0/0 | 1.000/.429/.600 | .300/1.000/.462 |
| Combined, R1 | 1.000/.833/.909 | .500/.200/.286 | .857/.857/.857 | .545/1.000/.706 |

### Individual case changes and failure analysis

Relative to the corrected Priority 2 + 3 configuration, Priority 4 changed the final impact class of **only dev-06 and dev-24**: both moved from insufficient evidence to no impact, agreeing with both label streams. No case regressed in that direct comparison. The first paraphrase became cosmetic, so impact analysis was unnecessary; the second was paired as a single meaningful modification, and the corrected impact route produced no impact. It is still a meaningfulness false positive and still incurs downstream work. Potential findings dev-07 and dev-27 remained recovered; dev-11 still misses potential impact. Priority 4 alone changed dev-03 to potential (still not the labeled direct class) and dev-16 to the unsupported positive described above, while leaving many baseline false abstentions. The [case-change CSV](../evaluation/results/phase7-priority4/case_changes.csv) lists all 30 cases and all four predictions.

The combined route classified 11 candidate decisions deterministically, sent 15 to Llama, selected 10 staged clauses for model classification, and issued two evidence-support rejections. The corrected architecture without Priority 4 sent 18 to Llama and selected 13 staged clauses; route counts are candidate events and can overlap within a case. Both staged configurations had schema-valid one-field responses on all attempts (10/10 combined, 13/13 corrected). Baseline full-generation output was schema-valid on 15/31 attempts; Priority 4 alone was 13/28. The baseline logged six exact-quote and four unsupported-HIGH rejections; Priority 4 alone logged three of each. The combined and corrected staged runs had no citation rejection codes. No model-output or citation validator was relaxed.

### Timing, memory and evidence limits

| Configuration | Median / p95 end-to-end seconds (n=30) | Median / p95 comparison seconds | Minimum sampled free RAM | Maximum evaluator-process peak RSS | End-of-case GPU memory in use |
| --- | --- | --- | --- | --- | --- |
| Baseline | 10.304 / 25.631 | .0129 / .0153 | 3.54 GiB | 746 MiB | 218–281 MiB |
| Corrected | 2.158 / 10.296 | .0124 / .0147 | 3.61 GiB | 747 MiB | 218–281 MiB |
| Priority 4 alone | 9.839 / 26.445 | .0353 / .0426 | 3.68 GiB | 757 MiB | 190–271 MiB |
| Combined | 2.425 / 10.870 | .0358 / .0445 | 3.62 GiB | 756 MiB | 271–277 MiB |

The experimental comparison adds about 23 ms to median comparison time here because it invokes the existing CPU embedder. The combined median workflow was 0.267 seconds slower than corrected alone in one sequential run, despite three fewer Llama-routed candidates. Background load and model lifecycle prevent a stable speed claim. All twelve process startups passed the existing resource guard with at least 4.64 GiB free RAM. GPU samples were taken after each case, often after unloading the model; they **do not measure peak inference VRAM**. The RSS figure covers the evaluator process, not Ollama plus the operating system. All emitted citations matched exact original stored text and offsets, but mechanical quote overlap with agent evidence was 14/17 in the combined run and does not prove semantic relevance or explanation faithfulness. Independent human semantic review remains required.

### Regression gate and recommendation

The final targeted comparator tests passed **41/41**. The restricted-runner full Python attempt collected **291 tests**: **267 passed**, zero assertion failures, and **24 pytest temporary-folder setup errors** from `WinError 5` at the user's temp root. Frontend unit tests passed **13/13**. Vite build and Playwright E2E each stopped at sandbox `spawn EPERM`; these are **not** passing post-Priority-4 full regression results. The earlier 288/288 manual gate predates Priority 4. An ordinary-PowerShell post-change gate is required:

```powershell
cd D:\Python\changelen-ai
.\.venv\Scripts\python.exe -m pytest backend/tests evaluation/tests -q -p no:cacheprovider --junitxml .cache/verification/phase7-priority4-manual.xml
cd frontend
npm test
npm run build
npm run test:e2e
```

Expected counts are **291 Python, 13 frontend unit, two E2E** tests, plus a successful production build (306 automated tests total). Run sequentially with the installed Llama model and embedding files, working local Ollama, at least 3 GiB free RAM (4 GiB preferred), and adequate local disk. Playwright starts its local backend/frontend servers. Use only synthetic documents; no data is sent to paid services. If a test fails, retain its JUnit, Playwright and terminal output. If `WinError 5` or `spawn EPERM` occurs only in a restricted runner, use ordinary PowerShell and report the actual result; do not count the restricted attempt as a pass.

**Recommendation for approval gate:** The corrected Priority 2 + 3 + Priority 4 combination is the strongest **experimental** configuration in this development comparison: higher change-event F1, two fewer impact false abstentions, no new missed labeled genuine requirement change, retained potential recall, zero observed unsupported positives, valid citations and feasible measured resources. Its remaining second-paraphrase meaningfulness error, movement newline scoring caveat, dev-11 potential miss, limited synthetic data, AI-assisted R1 and unmet 0.75 target prohibit calling Phase 7 complete or claiming production accuracy. Keep every option disabled by default pending the user's explicit decision and full ordinary-PowerShell regression. No held-out data was opened or scored, no labels or dependency locks changed, and no configuration freeze, production adoption, Priority 5 or Phase 8 occurred.
