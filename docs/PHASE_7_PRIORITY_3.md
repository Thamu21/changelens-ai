# Phase 7 Priority 3 — staged evidence, classification and explanation

**Status (2026-12-04):** Opt-in implementation, targeted tests and four matched 30-case real-Llama development evaluations are complete. Priority 3 remains disabled. The combined experiment passed the 0.50 progress milestone but missed 0.65 and the original 0.75 target; two unsupported positive findings prevent recommending adoption. No production default changed.

## What, why, how and where

**What:** The experimental path separates three jobs that the default Llama prompt combines: picking evidence, classifying impact, and explaining the finding. **Why:** The default model can reach a sensible class but copy a quotation, chunk ID or explanatory field incorrectly, causing a conservative rejection. Separation measures whether those copying failures can be reduced without weakening source checks.

**How:** `backend/app/intelligence/staged_impact.py` screens instruction-like text, considers active clauses in the retrieved chunk, and selects one exact clause with a change-related word anchor. Historical-only, tied or oversized selections abstain. The anchor allows a clause to be reviewed; it is **not** proof of semantic relevance or impact. `backend/app/services/impact.py` checks the selected clause against the stored active chunk, original passage, workspace and version before inference. It passes the old and new source, candidate context and selected clause to Llama. The strict `RelationshipDecision` schema asks only for one of four impact classes: there are no model-authored citation IDs, quotations, severity or explanation fields. The application then builds an exact quotation and a conservative explanation template and passes the result through the unchanged citation, historical, injection, scope and severity validator. An explicit different actor with otherwise matching action/scope cannot support a positive finding. All findings still receive the final source recheck before report persistence.

**Where:** The isolated flag is `--experimental-staged-impact` in `evaluation/phase7/run.py`. It sets an instance attribute only inside the synthetic development evaluator. The app defaults to the existing path. `backend/app/intelligence/ollama.py` contains the bounded classification call; `backend/app/schemas/impact.py` contains its strict one-field response schema. Priority 2 can run with or without the staged path; every other experimental feature remains off.

**Alternatives:** The default single structured Llama response remains simplest but asks the model to copy source identifiers and prose. The previously rejected blanket evidence-span-ID selection would move a different selection burden to the model; it is not used here. A broad deterministic semantic classifier would be faster but could turn word overlap into false confidence. **Trade-offs:** One selected clause can omit context or abstain when clauses tie. Lexical anchoring can miss paraphrases. The new prompt and 96-token output budget differ from the baseline because it returns only a class; model, temperature, seed, 4096-token context, chunking, retrieval and resource guards remain matched. The application uses provisional MEDIUM severity for a supported positive unless the existing validator rejects it; it does not invent HIGH. Deterministic templates avoid unsupported generated prose but do not prove the underlying semantic class. Independent human review remains necessary.

**Learning/interview example:** For a changed deadline and a related checklist, the application first checks which active checklist clause is actually stored, then asks Llama whether that clause is direct, indirect, aligned or insufficient. It cites the verified clause and writes a bounded explanation. A valid citation proves traceability, while the relationship still needs separate evaluation and human review.

## Verification and resource status

The user reported the completed Priority 2 ordinary-PowerShell regression gate: 249 Python tests, 13 frontend unit tests, two Playwright E2E tests, and a successful Vite build, totaling 264 passing automated tests. The Python JUnit artifact was inspected and records 249 tests, zero failures/errors/skips. This evidence predates Priority 3.

**Later Priority 3 manual gate (2026-12-04):** The user reported passing Python tests, frontend units, build and E2E. Inspected `.cache/verification/phase7-priority3-manual.xml` confirms **259 Python tests**, zero failures/errors/skips, 7.844 seconds. Inspected Playwright `.cache/frontend-e2e/15e3b5be-e564-40c4-a396-afe045f553af/results.json` confirms **two expected passes**, zero unexpected/skipped/flaky, 38.087 seconds. The user reported 13 passing frontend units and a production build; `frontend/dist/index.html` and generated CSS/JS are present and dated immediately after the JUnit run. Thus **274 automated tests were reported passed** across Python, frontend unit and E2E suites; a separate build log was unavailable. This regression evidence validates software behavior, not impact classification accuracy. A newer opt-in evidence-support correction has its own [development report](PHASE_7_ENTAILMENT.md) and requires a new full regression gate.

After Priority 3 implementation, the focused backend and evaluator subset passed **176/176**; the new selection, adversarial, forged metadata, strict schema and context-budget tests passed. Frontend unit tests passed **13/13**. The sandboxed full Python run had **231 passes and 24 Windows pytest temporary-folder setup errors**; Vite build encountered `spawn EPERM` when starting esbuild. Those environment errors are not counted as regression passes; the later ordinary-PowerShell and E2E gate above resolved this verification gap for Priority 3.

The first fresh baseline segment, dev-01 through dev-10, completed at `evaluation/results/phase7-dev-pipeline-8e9107da4ed342bca1da01e1532f4cd8`. A subsequent segment stopped **before any case** at the unchanged 3 GiB RAM guard (2.74 GiB available); diagnostic artifact `evaluation/results/phase7-dev-pipeline-9779ea697bd0487dbde126941bf084d0`. Two more attempts lost the Ollama connection during inference and were preserved separately; the user confirmed a manual Ollama restart during the dev-20 attempt, while the later interruption's exact cause remains uncertain. None of those incomplete attempts entered the aggregate. The corrected complete batches were rerun from the start of their ten-case ranges. Trace artifacts are local synthetic data and excluded from Git.

## Matched development protocol

Run each configuration sequentially in three ten-case process batches. Use `pipeline --split dev --full-dev --trace --repeats 1 --chunk-tokens 400 --overlap 40 --prompt baseline --evaluation-model llama3.2:3b`. Ranges are `0..10`, `10..20`, `20..30`. Flags are: none for the fresh baseline; `--experimental-hybrid-classification` for Priority 2; `--experimental-staged-impact` for Priority 3; both flags for the combination. Keep Priority 1, injection recovery, span IDs and schema retry off. Every process invokes the existing disk/RAM guard; every analysis invokes the existing Ollama model/VRAM guard. If a guard stops a batch, preserve that artifact and rerun the same range in a new output directory only after resources recover. Do not merge incomplete batches.

The comparison reports fixed-four-class macro-F1 against agent-authored and AI-assisted R1 labels separately, confusion matrices and per-class metrics, potential recall, false abstentions, unsupported positives, exact citations, quote-overlap relevance proxies, schema rejections, advisory severity agreement, median/p95 latency, RAM/VRAM snapshots, routes and per-case changes. Quote overlap and deterministic explanation templates are not independent semantic faithfulness judgments. No held-out data was scored, and no locked label or default was changed.

## Completed matched results

The audit in `evaluation/phase7/priority3_summary.py` accepted exactly **30 unique cases and 30 complete traces per configuration**. All twelve completed segments used the same 71 evaluated application/evaluator source hashes and development dataset hash; only the two authorized experiment flags differed. `evaluation/results/phase7-priority3-staged/summary.json` records every source result path and SHA-256 hash. `cases.csv` and `case_changes.csv` preserve individual predictions. All 52 emitted citations across the four configurations passed exact stored-chunk and original-passage offset checks. This proves provenance, not semantic relevance.

| Configuration | Agent accuracy / macro-F1 | AI-assisted R1 accuracy / macro-F1 | Agent potential recall | R1 potential recall | Agent false abstentions / unsupported positives | Exact citations |
| --- | --- | --- | --- | --- | --- | --- |
| Fresh default baseline | 0.400 / 0.334 | 0.433 / 0.369 | 0/4 | 0/5 | 16 / 1 | 7/7 |
| Priority 2 alone | 0.600 / 0.466 | 0.633 / 0.508 | 0/4 | 0/5 | 12 / 0 | 11/11 |
| Priority 3 alone | 0.300 / 0.304 | 0.300 / 0.268 | 2/4 | 1/5 | 14 / 2 | 14/14 |
| Priority 2 + Priority 3 | 0.633 / 0.589 | 0.633 / 0.567 | 2/4 | 1/5 | 8 / 2 | 20/20 |

Macro-F1 is the unweighted mean of the four class F1 values, with a class that receives no predictions scored as zero. The combined path crosses **0.50** on both label streams, but misses **0.65** and **0.75**. The dataset has only 30 synthetic cases and one run per case; small score differences are unstable and neither label stream is independent human ground truth.

The fresh baseline's agent macro-F1 **0.334** differs slightly from the earlier Priority 2 matched baseline **0.331** because this is a new real-model run. Both results remain preserved; comparisons in this report use only the new matched four-configuration set.

### Four-class confusion matrices

Rows are reference labels; columns are final predictions in order **D** direct, **P** potential, **N** no impact, **I** insufficient evidence. Each row is written as `D/P/N/I`. Full numeric matrices are in `summary.json`.

| Configuration and reference | D row | P row | N row | I row |
| --- | --- | --- | --- | --- |
| Baseline, agent | 5/1/0/6 | 0/0/0/4 | 0/1/2/6 | 0/0/0/5 |
| Priority 2, agent | 10/0/0/2 | 0/0/0/4 | 0/0/3/6 | 0/0/0/5 |
| Priority 3, agent | 0/0/4/8 | 0/2/1/1 | 0/0/4/5 | 0/2/0/3 |
| Combined, agent | 10/0/0/2 | 0/2/1/1 | 0/0/4/5 | 0/2/0/3 |
| Baseline, AI-assisted R1 | 5/1/0/6 | 0/0/0/5 | 0/1/2/4 | 0/0/0/6 |
| Priority 2, AI-assisted R1 | 10/0/0/2 | 0/0/0/5 | 0/0/3/4 | 0/0/0/6 |
| Priority 3, AI-assisted R1 | 0/1/4/7 | 0/1/1/3 | 0/0/4/3 | 0/2/0/4 |
| Combined, AI-assisted R1 | 10/1/0/1 | 0/1/1/3 | 0/0/4/3 | 0/2/0/4 |

### Per-class precision / recall / F1

Each cell is `precision / recall / F1`; `—` means precision is undefined because the class was never predicted. Its F1 still counts as zero.

| Configuration and reference | Direct | Potential | No impact | Insufficient |
| --- | --- | --- | --- | --- |
| Baseline, agent | 1.000/.417/.588 | 0/0/0 | 1.000/.222/.364 | .238/1.000/.385 |
| Priority 2, agent | 1.000/.833/.909 | —/0/0 | 1.000/.333/.500 | .294/1.000/.455 |
| Priority 3, agent | —/0/0 | .500/.500/.500 | .444/.444/.444 | .176/.600/.273 |
| Combined, agent | 1.000/.833/.909 | .500/.500/.500 | .800/.444/.571 | .273/.600/.375 |
| Baseline, AI-assisted R1 | 1.000/.417/.588 | 0/0/0 | 1.000/.286/.444 | .286/1.000/.444 |
| Priority 2, AI-assisted R1 | 1.000/.833/.909 | —/0/0 | 1.000/.429/.600 | .353/1.000/.522 |
| Priority 3, AI-assisted R1 | —/0/0 | .250/.200/.222 | .444/.571/.500 | .235/.667/.348 |
| Combined, AI-assisted R1 | 1.000/.833/.909 | .250/.200/.222 | .800/.571/.667 | .364/.667/.471 |

### Failure-stage and evidence findings

| Configuration | Llama attempts valid / total | Exact-quote rejections | Other validator rejections | Agent / R1 quote-overlap proxy | Agent / R1 severity agreement |
| --- | --- | --- | --- | --- | --- |
| Baseline | 17/31 | 6 | 3 unsupported HIGH, 1 historical | 6/7, 7/7 | .600 / .600 |
| Priority 2 | 6/18 | 6 | 0 | 10/11, 11/11 | .667 / .700 |
| Priority 3 | 25/25 | 0 | 1 current-alignment rejection | 8/14, 10/10 assessable R1 quotes | .433 / .400 |
| Combined | 13/13 | 0 | 0 | 14/20, 16/16 assessable R1 quotes | .633 / .667 |

The AI-assisted R1 overlap excludes cited cases where R1 supplied no evidence quotation. The agent-authored overlap counts missing gold evidence as a miss; it is a rough string-overlap proxy, not a human relevance judgment. The model-only schema is simpler, so its 100% valid attempt rate cannot be credited as improved reasoning. In the inspected explicit requirement-change cases, staged Llama repeatedly chose `NO_IMPACT`, sometimes rejected by the existing no-impact conflict rule and otherwise accepted incorrectly. Priority 2's exact structural route rescued ten direct cases in the combination. The default validator already replaced model prose with templates in final reports; Priority 3 removed the unused generated prose from the Llama prompt and schema, rather than introducing a new final prose policy.

The combined path newly classified dev-07 and dev-27 as potential impact against agent-authored labels. Dev-07's AI-assisted R1 label is direct, so it is still wrong against R1. It also resolved dev-19 as no impact on the separately named Warehouse B. Against Priority 2 alone, the combined path regressed on **dev-13 and dev-26** in *both* label streams: it promoted delegated training authority and an unavailable throttling appendix from insufficient evidence to potential impact. Exact citations for those statements were valid, but neither statement establishes whether the changed requirement affects the candidate. These are the two unsupported positives. Dev-11 was classified no impact although the ordering question remains uncertain; dev-17 still abstained after clause selection missed the `banks`/`bank-change` relation. Dev-15's archived/current mix still abstained. Trace inspection confirmed that the instruction-like dev-14 and dev-25 passages were excluded **before any prompt** in both staged configurations (zero prompt payloads for those cases). This is observed behavior on two synthetic attacks, not a general injection-resistance guarantee. No injection-recovery experiment was enabled.

Against the fresh baseline, the combined path improved agent-label correctness on dev-03, 04, 05, 07, 16, 19, 21, 23 and 27, regressed on dev-13 and 26, and left the other 19 cases' correctness unchanged. Against R1 it improved dev-03, 04, 05, 16, 19, 21, 23 and 27, regressed on dev-13 and 26, and left the other 20 unchanged. `case_changes.csv` gives every class transition. The original two label streams also disagree on impact for dev-07, 08, 12, 14, 28 and 29; neither was altered. Severity disagreements remain, including safety/security cases where the application conservatively assigns MEDIUM rather than inventing HIGH from unsupported consequence evidence.

### Latency and resources

| Configuration | Workflow median / p95, seconds (n=30) | Analysis median / p95, seconds (n=30) | Llama calls | Lowest case-end available RAM | Python process lifetime RSS peak |
| --- | --- | --- | ---:| ---:| ---:|
| Baseline | 10.245 / 27.197 | 9.478 / 18.923 | 31 | 2.38 GiB | 747 MiB |
| Priority 2 | 9.187 / 19.830 | 1.460 / 17.696 | 18 | 4.31 GiB | 746 MiB |
| Priority 3 | 6.592 / 14.889 | 5.870 / 10.251 | 25 | 4.17 GiB | 747 MiB |
| Combined | 2.265 / 10.836 | 1.341 / 10.101 | 13 | 4.13 GiB | 746 MiB |

The end-of-case GPU snapshots were **88–172 MiB baseline, 101 MiB Priority 2, 101–105 MiB Priority 3, and 101 MiB combined**. Ollama unloads the model after calls, so these snapshots **do not measure peak inference VRAM**; the 3.8 GiB free-VRAM preflight and GPU allocation passed, but current-run peak VRAM is unknown. Python RSS excludes Ollama's separate process. Available RAM was also sampled **after** each case, so the 2.38 GiB baseline minimum is not a bypass of the 3 GiB **pre-inference** guard. The baseline started with less free RAM and included interrupted diagnostic attempts that were excluded from scoring; background load and route mix differ. One run cannot establish a stable speed advantage. The staged path uses `num_predict=96` for a one-field answer versus the baseline's 384-token structured response; all use 4096 context, temperature 0, seed 42, the same Llama model and existing hardware guards.

### Recommendation and approval gate

**Retain Priority 2 as the leading experimental configuration, disabled by default. Keep Priority 3 and the combination disabled.** The combination's 0.589 agent macro-F1 and nonzero potential recall are useful diagnostic progress, but dev-13/dev-26 show that exact, active citations plus a model `POTENTIAL_IMPACT` answer can still produce unsupported findings. Priority 3 alone loses every direct case. The 0.65 and original 0.75 targets remain unmet. Independent human semantic review is needed for evidence relevance and explanation faithfulness, followed by a replacement sealed held-out evaluation only after an approved configuration freeze. No production adoption, Priority 4, new model, held-out scoring or Phase 8 is authorized by this record.

### Remaining ordinary-PowerShell regression gate

The local restricted runner cannot complete pytest's Windows temporary fixtures or spawn esbuild (`WinError 5` and `spawn EPERM`). These are execution-environment errors, not application assertions. The user can run the complete post-Priority-3 gate in ordinary PowerShell. Allow roughly 1–3 minutes plus Ollama model startup; E2E needs at least **3 GiB available RAM and 2,800 MiB free VRAM** for GPU inference (or **5 GiB RAM** for CPU fallback), and at least **6 GiB free project disk**. Keep Ollama running throughout the tests. The E2E creates only synthetic documents in an isolated local workspace, exports a report, and confirms deletion; it does not upload documents externally. Run sequentially:

```powershell
cd D:\Python\changelen-ai
.\.venv\Scripts\python.exe -m pytest backend/tests evaluation/tests -q -p no:cacheprovider --junitxml=.cache\verification\phase7-priority3-manual.xml
cd frontend
npm test
npm run build
npm run test:e2e
```

Expected with the current tree: **259 collected Python tests**, 13 frontend unit passes, a successful 45-module Vite build, and two Playwright E2E passes. Stop and share the exact output if a step fails; do not count an environment setup error as a pass. If Ollama disappears, restart it normally and rerun the affected test from the start after RAM recovers. The earlier verified Priority 2 264/264 gate predates Priority 3 and does not substitute for this one.
