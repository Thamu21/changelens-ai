# Phase 7 final experimental candidate — repeatability and readiness

**Status, 2026-12-05:** Three sequential repetitions on the same 30 synthetic development scenarios are complete. This is **not** a configuration freeze, held-out evaluation, production adoption, independent human validation or Phase 7 acceptance. The user selected corrected Priority 2 + Priority 3 + evidence-entailment correction + Priority 4 as the final **experimental** candidate; the production default remains unchanged. The original impact macro-F1 target of **at least 0.75** remains unmet.

## Verified preceding software gate

The user's ordinary-PowerShell Priority 4 gate reported **291/291 Python**, **13/13 frontend unit** and **2/2 Playwright E2E** tests, for **306/306 automated tests**, plus a successful Vite production build of 45 transformed modules in 1.05 seconds. Local JUnit `.cache/verification/phase7-priority4-manual.xml` confirms **291 tests, zero failures/errors/skips, 8.245-second recorded suite time** (SHA-256 `75753659F53998FCE5FC16043CB1968EB4D1A54C72EB442CDBDA8375E7094230`). The terminal reported 8.29 seconds. The latest Playwright `results.json` in `.cache/frontend-e2e/0dec8b03-f883-4e01-a9cf-2b4a2e7dbef2` confirms **2 expected, zero unexpected/skipped/flaky, 31.696 seconds** (SHA-256 `D2B7530FD099FB0D1CD70269230F1E7CE2BEFFC077CDD88783405CA7C22C742D`). Generated build files were present after the gate: `index.html` SHA-256 `1BE529518E43BD6A68F4177AE1F4511F941C9FD4A748B01652806F491D2BEE44`, CSS `B6A530DC387A293C91C1FB57AB1506808465A46E2E61D52B8E6DB9EEE832E565`, JS `F3219B0F37BFFE097D2E07BA5187ADF0CD6483C56FBBCCF7FA01CBE36C9A4161`. The 13-unit result and build command output are user-reported; no separate machine-readable unit/build log was available. Passing regression tests establish software behavior, not AI answer quality.

## Repeatability method and provenance

Each repetition evaluated all 30 authorized development cases once, in three sequential ten-case processes under the unchanged local RAM/disk/model guards. All used the same installed `llama3.2:3b` Q4_K_M model, baseline prompt selector, 4096-token context, temperature 0, seed 42, 400-token chunks with 40 overlap, existing CPU embeddings and semantic retrieval. The selected opt-in hybrid classifier, staged impact path, evidence support gate and Priority 4 comparator were on **only in the evaluator**. Injection recovery, span IDs, schema retry and severity separation stayed off. No other model was loaded concurrently. The local model digest in all 27 used-model report records was `a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72`; all 30 raw model responses in traces identified `llama3.2:3b`.

An initial startup with only 3.19 GiB free RAM failed at dev-01 because inference had 2.72 GiB, below the existing 3 GiB GPU-mode guard. Its artifact `evaluation/results/phase7-dev-pipeline-7ed76fcccfd7418faad1f4719021a5b8` is preserved and **excluded**. After the user freed RAM, the full ten-case range was rerun in a fresh result directory. The audit required completed status, exact 0–10/10–20/20–30 coverage, all selected flags, identical development dataset and evaluated source hashes, complete prompt/response traces, and exact stored chunk/passage citation offsets. It accepted all nine complete batches: **90/90 traces and 51/51 emitted citations** source valid. Source paths and SHA-256 hashes for every batch and trace are in the [machine-readable summary](../evaluation/results/phase7-final-candidate-repeatability/summary.json) (SHA-256 `1AC6A944DC4FDBB1437C9155EB8E9D7D1423C7B15A3DA3B3AB9CB59623A25B52`); [case-level CSV](../evaluation/results/phase7-final-candidate-repeatability/cases.csv) SHA-256 `95C1C400DF83B5DAA6832A54F558D98A8D6D819750454A4E849553E5B0FEEA63`. The reproducible audit is `evaluation/phase7/repeatability.py`. No existing result or locked annotation was replaced.

## Classification stability

The four-class macro-F1 is the unweighted mean of the four class F1 values, with a missing predicted class scored as F1 zero. For each stream, the population standard deviation below is `sqrt(sum((run score - mean)^2) / 3)`. Three repeated predictions on the **same** cases are correlated; a zero standard deviation is not a confidence interval or evidence of performance on new documents.

| Repetition | Agent-authored accuracy / macro-F1 | AI-assisted R1 accuracy / macro-F1 | Agent potential recall | R1 potential recall | Unsupported positives, agent / R1 | False abstentions, agent / R1 | Exact citations | Severity agreement, agent / R1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 23/30 / **0.737689** | 23/30 / **0.689458** | 2/4 | 1/5 | 0 / 0 | 6 / 5 | 17/17 | 21/30 / 22/30 |
| 2 | 23/30 / **0.737689** | 23/30 / **0.689458** | 2/4 | 1/5 | 0 / 0 | 6 / 5 | 17/17 | 21/30 / 22/30 |
| 3 | 23/30 / **0.737689** | 23/30 / **0.689458** | 2/4 | 1/5 | 0 / 0 | 6 / 5 | 17/17 | 21/30 / 22/30 |
| Mean / min / max / population SD | **0.737689 / 0.737689 / 0.737689 / 0** macro-F1 | **0.689458 / 0.689458 / 0.689458 / 0** macro-F1 | — | — | — | — | **51/51 total** | — |

All **30/30 cases** received the same final classification in each repetition. That is 100% within-case prediction consistency on this fixed set; it does not imply 100% correctness. The unchanged predictions include unresolved false abstentions and potential-impact misses. The agent-authored and AI-assisted R1 labels are separate streams; R1 was AI-assisted, not independent human validation.

### Per-class precision / recall / F1 (identical in all three repetitions)

| Label stream | Direct impact | Potential impact | No impact | Insufficient evidence |
| --- | --- | --- | --- | --- |
| Agent-authored | 1.000 / .833 / .909 | 1.000 / .500 / .667 | .857 / .667 / .750 | .455 / 1.000 / .625 |
| AI-assisted R1 | 1.000 / .833 / .909 | .500 / .200 / .286 | .857 / .857 / .857 | .545 / 1.000 / .706 |

Rows are reference classes and columns are predicted **DIRECT / POTENTIAL / NO / INSUFFICIENT**:

| Stream | Direct row | Potential row | No-impact row | Insufficient row |
| --- | --- | --- | --- | --- |
| Agent-authored | 10/0/0/2 | 0/2/1/1 | 0/0/6/3 | 0/0/0/5 |
| AI-assisted R1 | 10/1/0/1 | 0/1/1/3 | 0/0/6/1 | 0/0/0/6 |

Exact citation validity is conditional on the 17 emitted citations per run; it says nothing about missing evidence, relevance, entailment or explanation faithfulness. Zero observed unsupported positives on these cases is not a general security or accuracy guarantee. Potential-impact recall remains only **2/4 agent** and **1/5 R1**.

## Latency and measured resources

| Repetition | Median / p95 workflow latency (30 cases, seconds) | Median / p95 analysis latency (seconds) | Median / p95 comparison latency (seconds) | Minimum sampled free RAM | Evaluator peak RSS | End-of-case GPU memory in use |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.368 / 10.268 | 1.496 / 8.106 | .0344 / .0394 | 4.02 GiB | 742 MiB | 335 MiB |
| 2 | 2.343 / 10.275 | 1.473 / 6.421 | .0347 / .0376 | 3.72 GiB | 760 MiB | 335 MiB |
| 3 | 2.378 / 10.331 | 1.482 / 6.144 | .0347 / .0416 | 3.44 GiB | 755 MiB | 335 MiB |

All nine successful batch startups had at least **5.03 GiB free RAM**; the Llama preflight records for actual used-model reports had at least **4.47 GiB** available. The initial failed attempt demonstrates that available RAM can fall between startup and inference. The GPU readings were taken after each case, often after model unload, and **do not measure peak inference VRAM**. Evaluator RSS excludes Ollama and other system processes. Thirty workflow samples per repetition support the displayed median and nearest-rank p95; one laptop and three correlated repeats do not establish a stable deployment service level.

## Draft configuration freeze manifest — not executed

The [draft manifest](../evaluation/results/phase7-final-candidate-repeatability/configuration_manifest_DRAFT_NOT_FROZEN.json) (SHA-256 `B35062F43F8CB3A9D5C02B3D945E4F90B2D10D4B8F58CA8ADAEDA3D713C23C81`) is explicitly marked `DRAFT_NOT_FROZEN`. It records the model tag, full digest, 3.2B parameters and Q4_K_M quantization; Ollama 0.40.19; Python/Node/npm and key package versions; six dependency-lock hashes; 91 application/evaluator/frontend source hashes; development dataset and AI-assisted R1 hashes; prompt source hash and baseline selector; 400/40 chunking; semantic retrieval top-K 3; selected and disabled flags; 4096 context, temperature 0, seed 42 and staged 96-token output bound; exact citation, workspace, version, historical, fail-closed injection, one-analysis, model-file and RAM/VRAM guards; and the original targets. It contains **no replacement held-out identity/hash**, creates no `selection.json`, and does not execute `evaluation.phase7.freeze`. The manifest must be reviewed again after independent review and a sealed replacement set exist; any source or dependency change requires a new draft and validation.

## Remaining Phase 7 acceptance work

1. **Independent blind human review:** A reviewer who did not author the application, development labels or AI-assisted R1 should receive only source old/new text and candidate passages, with the rubric fixed first and no gold labels or model predictions visible. They should label change events and meaningfulness, relevant evidence, four-class impact, severity, exact supporting excerpts and rationale. Separately, on a prespecified stratified sample of raw and accepted model outputs, they should rate citation relevance, evidence faithfulness, unsupported claims, severity and recommendation quality. Preserve unknowns, disagreements and rationales in a new review artifact; do not edit the locked agent or R1 originals. If such a reviewer is unavailable, report independent validation as unmet.
2. **Fresh independently authored sealed held-out set:** The pre-existing held-out file was read by an earlier test and is ineligible as pristine independent evidence. A separate person or steward should author genuinely new synthetic scenarios, not paraphrases or relabels of the existing cases, with class coverage, sources, exact labels, evidence and rubric decided before model access. They should seal the files and SHA-256 hashes outside the development team's access until after explicit freeze approval. The agent must not inspect or score them during drafting. If no independent steward is available, the independence requirement remains unmet.
3. **Freeze prerequisites:** Resolve and document independent review disagreements without silently rewriting locked labels; confirm the final rubric, acceptance criteria, model/configuration/source/lock/prompt hashes and sealed replacement-set identity; inspect and approve a revised selection manifest. The user must explicitly authorize the actual freeze. The present draft is not that authorization.
4. **Final evaluation:** After a valid freeze and separate explicit authorization, run the frozen candidate once on the sealed replacement set. Preserve errors and every case. Report fixed-four-class macro-F1 and per-class/matrix results, change F1, retrieval Recall@5, citation source validity and relevance, unsupported claims, severity, security probes, latency and resource limits. Do not tune on its predictions; tuning retires that set into development evidence.
5. **Acceptance decision:** The original development targets remain change F1 ≥0.85, retrieval Recall@5 ≥0.80, impact macro-F1 ≥0.75 and 100% source validity for emitted accepted citations. Earlier development evidence reached change F1 0.918 with Priority 4 and retrieval Recall@5 0.929; repeated candidate impact macro-F1 is **0.738 agent** and **0.689 AI-assisted R1**, below 0.75. Source-valid citations are 51/51 conditional on emitted citations. Independent review and an eligible held-out score remain absent. Therefore **Phase 7 cannot currently be accepted as meeting all original criteria**, regardless of the 306 passing software tests. No production option is enabled and Phase 8 remains unauthorized.
