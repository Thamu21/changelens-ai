# Phase 7 Stage 4: separate model-output experiments

Status: Stage 4 development evaluation accepted by the user on 2026-12-03; Phase 7 acceptance and configuration freeze remain pending. All 30 authorized development cases were evaluated once per configuration with real local Ollama. These are synthetic cases, and R1 is an **AI-assisted reviewer**, not independent human validation. No held-out data was opened or scored. The full 228-test regression gate subsequently passed in ordinary PowerShell; see [Stage 5 closeout](PHASE_7_STAGE_5_CLOSEOUT.md). That later evidence supersedes this report's earlier restricted-runner blocker.

## What changed, and why

**A. Evidence-span IDs.** In `backend/app/validation/source_spans.py`, the application cuts a retrieved source chunk into at most 12 clauses occupying at most 2,400 UTF-8 bytes. Each ID binds the chunk ID, original character offsets and exact clause text. `backend/app/intelligence/ollama.py` asks the model to select an ID, then resolves it to stored text rather than trusting a model-copied quotation. The same workspace, version, historical applicability, injection and exact citation checks remain in `backend/app/services/impact.py` and the validators. The experimental prompt is capped at 3,000 bytes. This aims to prevent quotation-copying errors. It cannot establish that a selected clause is *relevant* or that the model's conclusion follows from it; dev-18 illustrates that limit. Unknown or inapplicable selections fail closed. The option is disabled in normal application operation.

**B. One schema-correction retry.** In `backend/app/intelligence/ollama.py`, an opt-in retry gives the same authorized source context and strict schema after an eligible schema-validation failure. The correction message is application-authored and describes only the schema defect; the invalid model output is not replayed as instructions. There is at most one retry and a bounded total inference budget of 120 seconds. Security, citation, policy, timeout and resource failures are ineligible. Both attempts are separate evaluation trace events. If the second answer is invalid, the existing insufficient-evidence fallback applies. This aims to recover useful answers from malformed JSON; it cannot make a valid but incorrect conclusion true. The option is disabled in normal application operation.

The evaluator's `--full-dev` selector and bounded `--case-start`/`--case-stop` ranges in `evaluation/phase7/run.py` and `evaluation/phase7/pipeline.py` cover exactly dev-01 through dev-30. The two experiments are mutually exclusive and require development-only local tracing. Original locked annotations and all prior result directories were preserved. Experimental mixed-injection recovery remained off, as did any changes to model, retrieval, 400/40 chunking or generation settings.

## Reproducible result artifacts

Nine sequential ten-case batches constitute the three matched configurations. `evaluation/phase7/stage4_summary.py` checks case coverage, settings, trace completeness and each emitted citation against the original stored SQLite chunk, version passage and offsets. It writes [summary.json](../evaluation/results/phase7-stage4-development/summary.json) and [cases.csv](../evaluation/results/phase7-stage4-development/cases.csv). The summary contains the SHA-256 of each source `results.json` and the locked R1 file. Summary SHA-256: `8bad3eef866795780ff3e3e72ed44b629515e36208e6ce2db1b7f090d0aceb58`.

| Configuration | Result directory suffixes |
|---|---|
| Stage 3 default baseline | `78bae7ef63fe47c78f4bb92a5409ff82`, `d134c7150be04dfe919a9f743fb96842`, `a0a93546d18a48e8abb6f476126e7daa` |
| Evidence-span IDs only, corrected experimental prompt | `014bf1896a504072b50038daaec27b66`, `3e3e04cdadff4894b8d38495aa860a18`, `d546814715a540e790a0323eb24c46b1` |
| Schema retry only | `a45e873f1a4e4f69b74e8e1bf376d1dc`, `339bc6ff5d464685934373c08c247ad4`, `c27987b3b1ee45feb7cd99f7992c5247` |

An earlier all-in-one baseline stopped at dev-23 when available RAM approached the existing 3 GiB guard; a second attempt was blocked before cases ran. They remain in their original result directories. Initial span-ID batches had a conflicting experimental instruction to copy quotations while returning IDs. Those results and their summary were preserved under `evaluation/results/phase7-stage4-development-superseded-span/`; the prompt was corrected and the span-only evaluation rerun before comparison. This correction did not alter the production prompt.

## Measured outcomes

Each column below has 30 distinct scenarios and one repeat. Accuracy is exact classification agreement. Fixed-four-class macro-F1 averages class F1 even when a class receives no predictions. Severity agreement counts exact severity labels. Citation validity is conditional on a citation being emitted and says nothing by itself about reasoning quality. The evidence relevance values are automatic *proxies*, not independent human ratings.

| Metric | Default | Span IDs only | Retry only |
|---|---:|---:|---:|
| Agent-authored classification accuracy | 10/30 (33.3%) | 9/30 (30.0%) | 13/30 (43.3%) |
| Agent-authored fixed-four-class macro-F1 | 0.284 | 0.243 | 0.358 |
| AI-assisted R1 classification accuracy | 11/30 (36.7%) | 8/30 (26.7%) | 12/30 (40.0%) |
| AI-assisted R1 fixed-four-class macro-F1 | 0.318 | 0.205 | 0.343 |
| Agent-authored severity agreement | 17/30 (56.7%) | 15/30 (50.0%) | 19/30 (63.3%) |
| R1 severity agreement | 17/30 (56.7%) | 15/30 (50.0%) | 20/30 (66.7%) |
| Source-verified citations | 6/6 | 2/2 | 9/9 |
| Agent-authored evidence-span overlap proxy | 5/6 | 2/2 | 8/9 |
| R1 quotation overlap proxy | 6/6 | 2/2 | 9/9 |
| Insufficient-evidence outcomes | 22/30 | 26/30 | 19/30 |
| Schema-valid response attempts | 13/31 | 12/28 | 27/46 |
| Retried cases; schema-valid on retry | 0; 0 | 0; 0 | 12; 11 |
| Workflow latency, median / p95 | 10.53 / 27.52 s | 10.75 / 20.42 s | 13.89 / 32.31 s |
| Minimum available RAM snapshot across cases | 2.49 GiB | 2.78 GiB | 3.24 GiB |
| Maximum evaluator process lifetime peak RSS | 749.83 MiB | 746.25 MiB | 749.99 MiB |

The source-verified citation counts include exact document, version, chunk, passage and offset checks. The R1 overlap proxy merely checks string overlap with R1's recorded quotation, and the agent proxy checks annotated evidence spans; neither proves entailment, faithfulness or applicability. RAM values are snapshots and process RSS excludes Ollama and system-wide peak use, so these numbers do not establish a memory advantage. The single runs and order effects likewise do not establish stable latency percentiles or causal gains.

## Case-level findings and limitations

The span-ID experiment reduced quotation copying as designed, but it emitted only two accepted citations and abstained in 26 cases. It lost correct direct findings on dev-02 and dev-20 and produced a dev-18 direct-impact false positive against both label sets from contradictory evidence. An exact source span was selected; the unsupported interpretation is the problem. Recommendation: **reject span IDs for default use and keep the experiment off**. Its security invariant is valuable but its current prompt/selection quality does not justify adoption.

The retry experiment recovered schema-valid output in 11 of 12 retried cases. It gained correct direct findings on dev-22 and dev-30 against both label sets. Dev-08 and dev-28 changed to direct impact, agreeing with agent-authored labels but disagreeing with R1's potential-impact judgments. Dev-13 became a new potential-impact false positive against both. Dev-16 moved from an incorrect potential finding to an incorrect abstention. Dev-04's quotation rejection and dev-15's historical/schema failure remained unresolved. Dev-14 stayed screened under default injection protection, so its agent/R1 disagreement remains. Recommendation: **retain retry as an opt-in experiment only**; the modest agreement gain is accompanied by 3.36 seconds higher median workflow latency and a new unsupported impact. Do not combine it with span IDs or enable it by default from this evidence.

The original Phase 7 pipeline baseline had 18 observations of six cases repeated three times, under earlier code. Its agent agreement was 61.1% and macro-F1 0.332. It is a historical reference, not a matched 30-case control; comparing those percentages directly would be misleading. No production accuracy or general prompt-injection resistance is claimed. Locked agent and AI-assisted R1 labels remain separate, including the dev-14 disagreement. The trace records model responses separately from application-generated fallback wording.

## Verification and gate

Targeted backend impact tests: 109 passed. Combined focused backend/evaluator suite: 186 passed, artifact `.cache/verification/phase7-stage4-focused.xml`. The affected dashboard/impact/evaluator subset was rerun after the fixture correction: 133 passed. Frontend unit tests: 13 passed. The initial full backend/evaluator run in this restricted agent environment recorded 188 passes, one old HIGH-severity fixture assertion and 24 Windows temporary-directory permission setup errors. The fixture was updated to supply explicit serious-consequence evidence. A second full run, with a workspace-local pytest temp directory, collected 213 tests: **189 passed, zero assertion failures, 24 setup errors** (`.cache/verification/phase7-stage4-full-local.xml`). The same temporary-directory permission blocker remained. A full ordinary-PowerShell rerun is still required. The frontend build and Playwright launch were blocked by `spawn EPERM` in this restricted environment; neither is claimed as passed for Stage 4.

Run these from **ordinary PowerShell**, sequentially, with Ollama available for E2E:

```powershell
cd D:\Python\changelen-ai
.\.venv\Scripts\python.exe -m pytest backend/tests evaluation/tests -q -p no:cacheprovider --junitxml=.cache\verification\phase7-stage4-full.xml
cd frontend
npm test
npm run build
npm run test:e2e
```

The backend/evaluator suite is deterministic or mocked except explicitly marked real-model tests. Playwright starts a local backend and exercises the synthetic real-Ollama flow; keep at least 3 GiB available RAM for the existing guard, preferably more, and allow roughly a few minutes. A `spawn EPERM` in the agent sandbox is an environment blocker, not an application pass. Save complete output and any Playwright artifact path if a command fails. No dependencies, locks or defaults were changed. Stage 4 acceptance, independent human adjudication, configuration freeze, held-out evaluation and Phase 8 remain pending explicit user direction.
