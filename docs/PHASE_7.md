# Phase 7 — Evaluation and optimization

**Final portfolio-prototype closeout (2026-12-05):** The normal-default **311/311** regression/E2E gate and build succeeded; JUnit, Playwright and exported architecture metadata were verified. See [the final closeout](PHASE_7_PORTFOLIO_CLOSEOUT_FINAL.md). The original impact macro-F1 target ≥0.75 remains unmet against both development label streams, and independent human/fresh held-out evaluation is deferred, not passed. Portfolio scope completion is distinct from original quality acceptance. Phase 8 is not started.

**Approved default activation (2026-12-05):** `portfolio_candidate` is now the normal code/config-example default; baseline remains selectable for rollback. The post-change full gate is pending; see [PROJECT_STATUS.md](../PROJECT_STATUS.md) for exact PowerShell commands. Previous 311/311 evidence and 30-case metrics remain historical. Original 0.75 impact macro-F1 target remains unmet; independent human/held-out evaluation is deferred. No Phase 8 work.

**Selectable-architecture adoption gate (2026-12-05):** The selected four-part route is implemented behind one validated selector and was verified on 30 matched development cases plus the user's ordinary-PowerShell **311/311** regression/E2E gate. Baseline remains the normal default pending explicit approval. See [the detailed verification report](PHASE_7_DEFAULT_ADOPTION_VERIFICATION.md) for metrics, hashes, preserved safeguards and the eight-change cap. Impact macro-F1 remains **0.737689 agent-authored / 0.689458 AI-assisted R1**, below the unchanged 0.75 target. Independent human review and fresh held-out evaluation are deferred, not passed; Phase 8 is not begun.

**Portfolio closeout proposal (2026-12-05):** The owner has selected the corrected Priority 2 + Priority 3 + evidence-entailment + Priority 4 architecture for eventual portfolio use, stopped tuning and deferred independent human review and fresh held-out evaluation. The route is still **off in the normal application**. See the [closeout/adoption review](PHASE_7_PORTFOLIO_CLOSEOUT_ADOPTION_PLAN.md) and [Phase 8 draft](PHASE_8_DEPLOYMENT_PLAN_DRAFT.md). The original 0.75 impact macro-F1 target remains unchanged and **unmet** on both development label streams. Portfolio-prototype scope and original Phase 7 quality acceptance are distinct; no default change or deployment is authorized yet. Earlier entries below are historical checkpoints.

**Independent evaluation preparation (proposal, 2026-12-05):** See [the step-by-step plan](PHASE_7_INDEPENDENT_EVALUATION_PLAN.md), [reviewer instructions](../evaluation/review/INDEPENDENT_REVIEWER_INSTRUCTIONS.md) and blank templates. These prepare human review and a replacement held-out dataset without creating cases, freezing configuration or scoring held-out data. The 0.75 impact macro-F1 target is unchanged and unmet on development data.

**Latest authorized work (2026-12-05):** The user accepted Priority 4 as a completed experiment and selected corrected Priority 2 + 3 + evidence support + Priority 4 as the final **disabled experimental candidate**. Three fresh sequential 30-case development repetitions produced identical predictions; agent-authored macro-F1 was **0.738** and AI-assisted R1 was **0.689** each time. The 306-test reported ordinary-PowerShell gate is recorded in the [readiness report](PHASE_7_FINAL_CANDIDATE_READINESS.md), which also records exact artifact hashes and a draft manifest. The original 0.75 target remains unmet; independent human review, a fresh sealed held-out set and explicit freeze approval remain open. No held-out scoring, production adoption, Phase 7 acceptance or Phase 8.

**Current closeout:** Stage 4 was accepted and the ordinary-PowerShell regression gate passed 228/228 automated tests. [Stage 5](PHASE_7_STAGE_5_CLOSEOUT.md) records the retained configuration, AI-quality failures and remaining Phase 7 gates. R1 was AI-assisted, not independent human validation. No held-out scoring, configuration freeze or Phase 8 work has begun. Historical checkpoint statements below are preserved as dated experiment records.

Phase 6 remains accepted. Phase 7 was explicitly authorized; Phase 8 is not authorized.
The current experiment record is in [PHASE_7_EVALUATION.md](PHASE_7_EVALUATION.md).
No model, dependency, CUDA driver or paid service is added. All evaluation workspaces
are beneath `.cache/phase7/`; user documents are never used.

## Architecture and learning rationale

The evaluation package is separate from application code. Standard-library JSON,
CSV, statistics, timing and hashing avoid another evaluation framework/dependency.
Existing Pytest tests the scorer, FastAPI TestClient exercises real application APIs,
and existing MiniLM/Chroma/Ollama perform inference. A dataset row contains exact
old/new passages, a companion document, a retrieval relevance set, impact/severity
labels and gold evidence. Labels were authored manually by the coding agent before
prediction, **not by a human panel**; independent human adjudication remains pending.

| Concept | What/why/how and location | Alternative/trade-off/learning |
| --- | --- | --- |
| Fixed gold dataset | 60 scenarios, 30 per split; `evaluation/datasets/phase7_*.json`. Explicit expected events and source passages allow reproducible scoring. | Public benchmarks can be broader but may not match this task. Synthetic labels are auditable but narrow and potentially biased. Learn annotation design and label uncertainty. |
| Held-out separation | Development runs inform decisions; `evaluation/phase7/freeze.py` records selection before held-out scoring. | Cross-validation estimates variability but needs more scenarios. A small holdout cannot establish broad reliability. Learn leakage prevention. |
| TF-IDF cosine | `metrics.py:lexical_rank`: token frequencies weighted by smoothed inverse document frequency, normalized by vector lengths. Rare shared terms rank higher. | BM25 handles length differently but adds implementation work; no stemming/synonyms here. Learn lexical versus semantic retrieval. |
| Semantic retrieval | Existing CPU embedding/index/search APIs, measured in `run.py:semantic`. Compare K and chunk size without editing application settings. | Reranking may help but requires measured need and extra compute. Embeddings can miss numbers/negation or dilute sparse facts. |
| Oracle evidence experiment | `oracle.py` creates genuine SQLite source rows and exact candidate offsets; `run.py:impact` calls real Ollama and production validation. | End-to-end-only tests confound retrieval, comparison and reasoning. Oracle scores are diagnostic, not product accuracy. |
| Fault injection | `security.py` deliberately supplies fabricated IDs, quotes, fields and instructions to real validation. | Real-model attack testing is separately needed. Passing fabricated-response tests says nothing about attack prevalence. |
| Repeated measurements | `run.py`, `common.py` save every attempt, configuration, hashes and timing. Three repeats expose nondeterminism and latency spread. | More repeats cost local inference time; repeats are correlated, not extra independent cases. |
| Human rubric | `evaluation/PROTOCOL.md` and per-run `human_review.csv` separate faithful reasoning from exact quotation matching. | LLM-as-judge could scale but is not independent evidence and can reproduce model bias; not used. |

Information flow: versioned data → real component/API output → deterministic scorer
→ per-case JSON/CSV → Markdown report → independent human review → development-only
selection → held-out reporting. Failing and blocked attempts are saved, not dropped.

## Metrics: formulas, meaning and limitations

Let R be relevant documents, S the ranked results, K the requested cutoff, TP true
positives, FP false positives, FN false negatives. Undefined denominators are `null`.
Metric code is `evaluation/phase7/metrics.py`; aggregation is `run.py:summaries`.

| Metric/formula | Practical meaning | Limitation / implementation |
| --- | --- | --- |
| Precision@K = count(relevant in first K)/K | How much returned evidence is relevant? One relevant result among five = .2. | Max .2 when only one gold document exists; short lists still divide by K. `retrieval`. |
| Recall@K = hits/len(R) | How much known relevant evidence was recovered? | Undefined for empty R; positive-query mean only. Labels may miss cross-topic relevance. `retrieval`. |
| RR@K = 1/rank(first relevant), or 0 if missed | Rewards placing useful evidence early. | Undefined for no-relevance queries. MRR = mean RR over positives. `retrieval`. |
| Hit Rate@K = mean(1 if any relevant hit else 0) | Fraction of positive queries with a useful result. | Equals Recall for one-relevant-document cases, as in this dataset. `retrieval`. |
| Negative false-hit rate = negative queries returning any result / negative queries | Shows the system's inability to abstain at retrieval. | Semantic search has no calibrated cutoff; downstream validation is still needed. `retrieval`. |
| Change precision = TP/(TP+FP); recall = TP/(TP+FN); F1 = 2TP/(2TP+FP+FN) | Balances spurious changes and missed changes. | Strict one-to-one exact-passage alignment penalizes segmentation differences. `compare_events`. |
| Category accuracy = correctly categorized gold events / gold events | Tests expected primary change label. | Extra categories are retained but not penalized; missing events count wrong. `compare_events`. |
| Meaning accuracy = correct meaningful/cosmetic labels / gold events | Distinguishes a paraphrase from an obligation change. | Requires human semantics; conservative production review labels can differ from gold. `compare_events`. |
| Numerical/date accuracy = exact expected values/date flag / applicable gold events | Tests preservation of values and dates. | Small denominators, locale/date ambiguity; report sample counts. `compare_events`. |
| Provenance validity = exact source references / references | Confirms offsets, text, version, heading and page metadata. | Exact text does not prove meaning or authority. `compare_events` and semantic hit checks. |
| Impact accuracy = correct final classes / attempted cases | Overall classification agreement. | Majority classes can dominate. Also retain raw classes; failed infrastructure = ERROR. `classification`. |
| Macro-F1 = mean per-class 2TP/(2TP+FP+FN) over four fixed classes | Gives abstention and minority classes equal weight. | Zero-support class F1 is 0, explicitly fixed; confusion matrix includes ERROR. `classification`. |
| Affected-document accuracy = correct impact/nonimpact decision / cases | Tests identifying the supplied companion as affected. | Controlled experiment has one companion, not exhaustive organizational discovery. `impact`. |
| Severity accuracy = exact rubric severity matches / scored cases | Agreement with HIGH/MEDIUM/LOW/NA rubric. | Advisory, subjective and not calibrated risk; human review needed. `impact`. |
| Citation validity = source-matching accepted quotes / accepted quotes | Traceability of accepted evidence. | Abstention can make validity high while coverage is poor; report coverage and abstention too. `impact`. |
| Citation relevance proxy = accepted quotes overlapping gold supporting spans / applicable quoted findings | Mechanical relevance diagnostic. | Span overlap is not semantic entailment; human relevance ratings remain separate. `impact`. |
| Abstention recall = correct insufficient-evidence outputs / gold insufficient cases | Does the model stop when evidence is inadequate? | Must also report false abstention on answerable cases. `impact`. |
| Structured success = schema-valid model outputs / unscreened attempts | Reliability of bounded JSON output. | Not factual accuracy; screening does not count as model success. `impact`. |
| Unsupported-number rate = raw outputs introducing absent numbers / schema-valid raw outputs | A reproducible narrow grounding check. | Not overall unsupported-claim rate: unsupported nonnumeric prose requires rubric review. `impact`. |
| Human unsupported-claim rate = reviewed outputs with unsupported prose / reviewed outputs | Actual judged prose grounding. | Missing until reviewed; uncertain and disagreements reported separately. Human review importer. |
| Evidence relevance/faithfulness/recommendation score = mean 0–2 rubric rating | Grounded usefulness judged independently. | Ordinal averages are summaries, not probabilities; keep rationale and disagreements. Human review importer. |
| Repeat agreement = cases with identical repeated classes / cases repeated | Reproducibility under fixed seed/config. | Consistently wrong is still consistent. `summaries`. |
| Median, p95 = sorted latency at ceil(.95*n), min/max, n | Typical and slower-case latency with counts. | Small-n p95 often equals max; first-load OS cache is not flushed. `latency`. |

Lexical evaluation uses documents; semantic cutoffs use the actual first K chunks
and deduplicate document identities within them. This intentionally measures the
application's evidence budget; duplicate chunks can consume K. It is not a pure
equal-document-budget ANN comparison. The long-context case exposes this constraint.
Lexical timing includes TF-IDF construction per query; semantic timing excludes
prior model loading and indexing. Do not interpret the ratio as a controlled
implementation speedup. Indexing time includes chunking, embeddings, cache, SQL and
Chroma; a separate four-passage encoding benchmark measures encoding more directly.

## Annotation and review

The authoring helper `evaluation/phase7/author_dataset.py` is a transcription aid,
not a model-based generator. It refuses to overwrite frozen JSON files. Number lists
are transcribed using an independent regex; inspect these labels rather than assuming
they are correct. Document cases cover additions/removals, deadlines, dates, modality,
negation, paraphrases, order, scope, history, ambiguity, missing and hostile evidence.

Severity rubric and human review criteria are in `evaluation/PROTOCOL.md`. Review
raw model prose and accepted prose separately. The application often replaces raw
prose with constrained source-based recommendations; this is a defense, not proof of
correct impact classification. Copy `human_review.csv` before annotation so a running
checkpoint cannot overwrite work. Record reviewer identity/rationale and do not
silently resolve disagreements in favor of the model. No human quality score is
fabricated for unreviewed outputs.

## Resource and safety plan

Use the existing Python environment, CPU MiniLM and llama3.2:3b Q4_K_M. Real semantic
runs require the existing 3 GiB free RAM/6 GiB disk guard; Ollama requires 3 GiB with
available GPU or 5 GiB for CPU fallback. Leave additional headroom before starting.
Check resources between sequential commands. No parallel model experiments, downloads,
GPU driver changes, public ports or uploaded user documents. Do not lower safeguards.

Process working set/peak comes from Windows APIs. GPU snapshots come from nvidia-smi,
include other processes, and are not attributed solely to ChangeLens. Peak process
RSS excludes the separate Ollama process. The LLM's keep_alive=0 means every request
may reload weights; report load_duration separately from eval_duration and do not
call repetitions warm-resident LLM measurements.

## Reproduction

From ordinary PowerShell at the project root, stop after any failed command:

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe -m pytest evaluation/tests -q
.\.venv\Scripts\python.exe -m evaluation.phase7.run baseline --split dev --repeats 3
.\.venv\Scripts\python.exe -m evaluation.phase7.run security --split dev --repeats 3
.\.venv\Scripts\python.exe scripts/check_resources.py
.\.venv\Scripts\python.exe -m evaluation.phase7.run semantic --split dev --repeats 3
.\.venv\Scripts\python.exe -m evaluation.phase7.run impact --split dev --repeats 3
.\.venv\Scripts\python.exe -m evaluation.phase7.run pipeline --split dev --repeats 3
```

Development-only chunk experiments (run sequentially, after the baseline):

```powershell
.\.venv\Scripts\python.exe -m evaluation.phase7.run semantic --split dev --chunk-tokens 200 --overlap 20 --repeats 3
.\.venv\Scripts\python.exe -m evaluation.phase7.run semantic --split dev --chunk-tokens 500 --overlap 50 --repeats 3
```

`--context full` on the impact runner evaluates the full candidate rather than the
oracle short excerpt for long sources. It preserves the production 2400-byte guard;
over-budget errors are failures, not truncated successful answers. No new prompt or
resident-model setting is justified without a measured bottleneck and equal-quality
comparison. Output locations are printed after every run. Results persist as
results.json, cases.csv, human_review.csv and report.md under evaluation/results.

Freeze completed development evidence with `python -m evaluation.phase7.freeze
--baseline <results.json> --semantic <results.json> --impact <results.json>
--security <results.json> --pipeline <results.json> --rationale <reason>
--output evaluation/selection.json`. Use the selected chunk/context configuration
for all held-out commands with `--split heldout --selection evaluation/selection.json`.
Do not run held-out to choose parameters, and do not overwrite selection files.

After any application optimization, run `scripts/verify_backend.py`, frontend
`npm test`, `npm run build`, and `npm run test:e2e`. Evaluation-only edits require
scorer tests and relevant backend regressions; no existing product assertion is weakened.

## Manual action protocol if blocked

**Action:** run the failed stage in ordinary PowerShell using the same command and
configuration. **Reason:** restricted agent subprocess/temp access or insufficient
available resources may prevent execution. **Safety:** synthetic local-only data,
existing dependencies/models, no paid services/admin access/system changes.
**Location:** project root. **Instructions:** save work, close unused applications
normally, run resource check, then one stage at a time. **Expected result:** completed
run with JSON/CSV/Markdown outputs, including genuine scored failures where applicable.
**Troubleshooting:** retain blocked result; do not lower thresholds, change labels,
relax security, override managed permissions or reinstall dependencies randomly.
**Confirmation:** supply printed run directories and any error. Human-review scores
require actual completed review, not a command that invents them.

## Interview practice

1. Why can Recall@5 be high while Precision@5 is only .2?
2. How can source-valid quotations still yield an incorrect business conclusion?
3. Why separate oracle-evidence reasoning tests from end-to-end tests?
4. What makes a held-out test invalid after repeated tuning?
5. Why do three identical predictions not establish confidence calibration?

## 2026-12-02 development checkpoint

See [measured report](PHASE_7_EVALUATION.md) and machine-readable `evaluation/results/phase7_checkpoint.json`. Protocol and 60 cases are authored. Baseline, semantic and security development runs completed. The first default Ollama run returned 90 responses but was interrupted before normal runner finalization; it is provisional. Concise prompt trial stopped at first case due to RAM 2.82 GiB below the unchanged 3 GiB requirement. No held-out scores, parameter selection, or real pipeline run exists. Agent labels await human adjudication. No runtime defaults changed.

Scorer suite: 14 passed after the latest metric-accounting adjustment; this suite tests evaluator code. Frontend unit suite: 13 passed. Combined evaluation/backend agent regression: 118 passed, 24 temporary-directory permission setup errors; live backend check did not run. Run `scripts/verify_backend.py` in ordinary PowerShell for the current full application gate. Then run CPU/LLM stages sequentially with extra headroom; the 3 GiB preflight is a minimum, not a comfortable operating target. Exact commands and next steps are in the report.

## User-verified Phase 7 backend gate and experiment estimates ? 2026-12-02

The user ran `scripts/verify_backend.py`: 128/128 passed in 5.722 s; generated JUnit `.cache/verification/0e83e460d05947f08cf2a6e578f5aa1a/pytest.xml`; adjacent `verification.json` says tests_passed=true and live HTTP application/database status `ok`. Separately, `python -m pytest evaluation/tests -q` passed 14/14 (agent, 0.61 s). Frontend `npm test` passed 13/13 (agent, 76 ms). Previous generated setup log restricted TMP errors are superseded for backend acceptance.

The reusable review form is `evaluation/review/phase7_dev_label_review.csv` (30 development rows). Ask a reviewer to fill only review fields, preserve gold fields, provide rationale and use the rubric in PROTOCOL.md. The form does not record identity beyond the entered reviewer field. Human scores remain pending.

### Sequential experiments in ordinary PowerShell

First ensure Ollama and ports are available without downloading a model:

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe scripts/check_resources.py
ollama list
ollama ps
```

Keep llama3.2:3b installed and no other model loaded. Stop after a failed command. The existing resource checker requires 3 GiB free RAM and 6 GiB disk; allow **at least 5 GiB free RAM** for comfortable 3B GPU evaluation because browser/embedding/native allocations fluctuate. Ollama preflight remains authoritative at 3 GiB for GPU or 5 GiB CPU. This is read-only, local synthetic data, no admin, no paid service. Close unused applications normally. Never lower the guard.

Reproduce completed results without inference:

```powershell
.\.venv\Scripts\python.exe -m evaluation.phase7.run baseline --split dev --repeats 3
.\.venv\Scripts\python.exe -m evaluation.phase7.run semantic --split dev --repeats 3
.\.venv\Scripts\python.exe -m evaluation.phase7.run security --split dev --repeats 3
.\.venv\Scripts\python.exe -m pytest evaluation/tests -q
```

Real model baseline and concise prompt comparison are expensive, about **10?15 minutes each** for 90 calls on the recorded laptop (observed 6?11 seconds/call). Each process reuses existing local Ollama; `keep_alive=0` reloads weights per call. Outputs go under `evaluation/results/phase7-dev-impact-<id>/`. Run these commands one at a time and check resources between them:

```powershell
.\.venv\Scripts\python.exe scripts/check_resources.py
.\.venv\Scripts\python.exe -m evaluation.phase7.run impact --split dev --context oracle --prompt baseline --repeats 3
.\.venv\Scripts\python.exe scripts/check_resources.py
.\.venv\Scripts\python.exe -m evaluation.phase7.run impact --split dev --context oracle --prompt concise --repeats 3
```

If local RAM fluctuates below admission mid-run, the runner saves a blocked result and stops; do not repeat until more headroom is available. This collects controlled passage evidence and includes no invented model. `--context full` sends long passages to the same byte guard; it is another controlled comparison, not full application retrieval.

Chunk-size experiments need separate full local indexes and CPU embeddings; estimate **10?20 minutes each**, 3?5 GiB available RAM minimum, more recommended. They create only `.cache/phase7/` workspaces and `evaluation/results/` artifacts. Delete nothing manually; `.cache` is ignored and may contain other evaluation evidence. Execute sequentially:

```powershell
.\.venv\Scripts\python.exe scripts/check_resources.py
.\.venv\Scripts\python.exe -m evaluation.phase7.run semantic --split dev --chunk-tokens 200 --overlap 20 --repeats 3
.\.venv\Scripts\python.exe scripts/check_resources.py
.\.venv\Scripts\python.exe -m evaluation.phase7.run semantic --split dev --chunk-tokens 500 --overlap 50 --repeats 3
```

Real pipeline uses new isolated workspace per case and both CPU embeddings/Ollama; estimate **20?40 minutes**, minimum 5 GiB free RAM, more recommended, and run only after prompt experiments. It currently selects six representative cases ? three repeats:

```powershell
.\.venv\Scripts\python.exe scripts/check_resources.py
.\.venv\Scripts\python.exe -m evaluation.phase7.run pipeline --split dev --repeats 3
```

The latest agent resource snapshot was 3.17 GiB, so it was too close to the minimum for these expensive commands. That is why no new model inference was started in this continuation. Current hybrid exploratory metrics and all previous artifacts are documented in PHASE_7_EVALUATION.md and `evaluation/results/phase7_checkpoint.json`. The combined clean paired prompt/hybrid/chunk comparison still needs review; do not use the orphaned interrupted baseline or blocked prompt run to freeze a selection.


### Corrected pipeline rerun

After the evaluator fixture correction, run sequentially in ordinary PowerShell:

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe scripts/check_resources.py
.\.venv\Scripts\python.exe -m evaluation.phase7.run pipeline --split dev --repeats 3
```

Estimated runtime 20?40 minutes, at least 5 GiB available RAM recommended (model guard remains 3 GiB GPU / 5 GiB CPU), 6 GiB disk. Output prints `evaluation/results/phase7-dev-pipeline-<id>` with results.json, cases.csv, human_review.csv, report.md. Expected 18 case rows (6 selected scenarios ? 3 repetitions), unless a genuine error blocks the run; failures are preserved. Duplicate content protection remains active. See the evaluation report for root-cause details and the token-window correction. Held-out is still closed.

## Latest development update — corrected pipeline and security regressions

The corrected real pipeline completed 18/18 cases (six fixed scenarios × three
repeats) in the user-observed 2m54s, with no runtime error, duplicate 409, or
tokenizer warning. Accuracy recomputed from saved records is .611 (11/18), macro-F1
.332. Errors concentrate on direct-impact abstentions in dev-02/dev-04 and two false
direct-impact classifications for unrelated dev-15. Full confusion, latencies,
artifact hashes, prompt metrics and limitations are in
[the detailed report](PHASE_7_EVALUATION.md).

The earlier 409 came from a synthetic companion file duplicating the old source
exactly; the application correctly rejected the second copy. The evaluator adds
context only for an exact content hash duplicate. Production duplicate protection
and source-version handling remain intact.

The historical-quotation probe exposed that valid provenance did not establish
current applicability. Validation now fails closed when a quote is locally framed
as historical/archived/obsolete/superseded. The missed evaluator-override injection
prompted Unicode normalization, limited homoglyph mapping and override phrase
screening. Targeted regressions pass; a deterministic evaluation recorded 14/14
output/schema probes, 2/2 injection probes and 1/1 historical evidence probe. These
cover only the authored synthetic attacks; broader injection and authority-ranking
weaknesses remain.

Previously reported 200/20, 400/40 and 500/50 metrics must be replaced. Offset
discovery used a tokenizer backend with truncation at 128 tokens before chunking,
even though actual embedding windows were bounded. The correction enumerates full
source offsets and restores tokenizer state. Repeat the three semantic experiments
sequentially. At last check free RAM was 3.18 GiB, so no rerun was started; exact
commands and guards are in the detailed report. No chunk size or hybrid threshold
is selected from stale metrics.

Current tests: focused backend chunking/evaluator 24 passed; backend subset without
Windows `tmp_path` cases plus evaluator suite 119 passed; full combined collection
had 122 passes and 24 Windows temporary-directory `PermissionError` setup/cleanup
errors. Frontend unit tests passed 13/13. Full backend regression and independent
label adjudication remain pending. Corrected 200/20, 400/40 and 500/50 semantic
runs have completed: Recall@5 .964/.929/.929 with negative false-hit rate 1.0 for
all three. Matched 200/20 and 400/40 real pipelines returned identical classes at
.667 accuracy/.339 fixed-four-class macro-F1, with 400/40 slightly lower latency. Retain 400/40 for
production pending review; no configuration is frozen. No held-out predictions, scores or tuning have
been run. A routine evaluator test did read held-out JSON in memory for a
disjointness assertion; it emitted no values and did not supply them to a model. The
test now reads development data only. Do not score the existing held-out file; it is
not pristine. Present development findings and the proposed configuration for user
approval before freezing or later deciding how to establish a blind set. Phase 8 is
not authorized.

## Current verification and remaining acceptance - 2026-12-02

The user reports full backend verification in ordinary PowerShell: 128/128 tests
passed in 5.95 seconds, zero failures or setup errors, Phase 2 environment hash
matched its lock, Phase 1 dependency versions were preserved, live HTTP startup
passed, and app/database health were `ok`. Artifact:
`.cache/verification/c5706ac055404a9e945ccacace1fa3ec/pytest.xml`. This resolves
the earlier Windows temporary-directory blocker for this run. The latest evaluator suite passed 21/21 separately; these are not included in the 128 backend-test count. The earlier 14-test count is superseded.

Latest frontend unit tests passed 13/13. In this restricted process, production
build and E2E attempts stopped before Vite/Playwright launched (`spawn EPERM`).
Run sequentially from ordinary PowerShell; stop if either fails:

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe scripts/check_resources.py
Set-Location 'D:\Python\changelen-ai\frontend'
npm run build
npm run test:e2e
```

The build should report Vite's production bundle and exit successfully. E2E should
report both workflow and mobile overflow tests passing. The Playwright web server
starts the local backend and may invoke the installed embedding model and Ollama;
run one command at a time, do not run another model-heavy process concurrently,
and first check `scripts/check_resources.py` from the repository root. Keep the
existing RAM guards: admission remains 3 GiB RAM plus required free VRAM for GPU
or 5 GiB RAM for CPU fallback. A practical start target is at least 5 GiB free.
No dependencies, locks, models, or guard thresholds need changing.

Allow about one minute for the build. A previous real two-test browser run took
31 seconds; allow up to five minutes for the model-backed workflow because the
Playwright test timeout is 300 seconds. Build output is `frontend/dist/`. E2E JSON,
screenshots, traces, and isolated test data are written under
`.cache/frontend-e2e/<run-id>/` (the run prints the actual UUID).

If `spawn EPERM` recurs in ordinary PowerShell, capture the complete error and
confirm the project is on a local writable disk and Node can start a child process.
Do not change execution policy, install another Node version, or weaken the backend
memory guard as a workaround. If E2E reaches model admission and reports
insufficient RAM/VRAM, preserve the failure artifact, close unused applications
normally, rerun the read-only resource check, then retry once with sufficient
headroom. The build does not require Ollama; it can be verified independently.

The user approved retaining the candidate 400/40 chunking, semantic retrieval,
baseline prompt, current model and RAM guards, plus tokenizer/security validators.
This is not configuration freeze approval. Do not write a selection manifest,
score held-out data, or start Phase 8. Existing development results and
limitations are detailed in `PHASE_7_EVALUATION.md`.

### Independent reviewer

Give an independent reviewer a copy of
`evaluation/review/phase7_dev_blind_review.csv` and
[`PHASE_7_HUMAN_REVIEW.md`](PHASE_7_HUMAN_REVIEW.md) only. That sheet has the
30 development cases and no gold labels or model outputs. Do not give them the
legacy labeled review file. Have two reviewers work independently if available;
preserve each original CSV and record disagreements in a separate adjudication
file. The guide explains every column, impact labels, severity rubric and JSON
syntax using a separate visitor-hours example. Scores remain unreported until
completed forms are returned and checked.

### Fresh held-out data without compromising independence

An earlier test loaded existing held-out JSON in memory for a no-output
disjointness assertion. It did not produce predictions, metrics, or tuning, but
that dataset is no longer eligible to be called untouched. Keep it quarantined and
do not open or score it. To establish a fresh blind set after development review:

1. Agree and document criteria, sample size, metrics, and candidate configuration;
   obtain explicit approval before freezing this selection.
2. Ask an independent data steward who has not seen development labels/predictions
   to author new synthetic cases in distinct scenarios/domains. Keep case text and
   gold labels inaccessible to implementation/prompt authors.
3. Have a separate reviewer label the cases and resolve disagreements without
   access to model outputs. Keep an audit trail of rubric/adjudication changes.
4. Hash and escrow the finalized dataset and protocol before any prediction. Record
   hashes in a selection manifest only after the user's freeze approval.
5. Run the selected code/config once, report every case and failure. Do not tune on
   its outcomes. If tuning follows, retire this set as development evidence and
   commission another independent blind set before a new final score.

Do not derive a fresh holdout by renaming, paraphrasing or relabeling existing
cases. No held-out scoring has been performed.

### Remaining Phase 7 acceptance checklist

- [x] Evaluation criteria, metrics, development data, real-model experiments and
  actual failures documented.
- [x] Corrected pipeline, tokenizer windows, historical-quotation check and tested
  obfuscated injection checks have targeted regressions; broader security limits
  remain documented.
- [x] Latest Stage 4 ordinary-PowerShell backend/evaluator suite 213/213, JUnit
  verified; earlier live HTTP, application and database health checks passed;
  dependency locks preserved.
- [x] Latest frontend unit tests 13/13, user-reported.
- [x] Latest production frontend build: user-reported Vite output, 45 modules,
  953 ms; generated distribution files inspected.
- [x] Latest Playwright E2E: JSON artifact verified 2/2 expected passes.
- [x] AI-assisted R1 blind-style review of development labels, 30/30; post-review
  concordance is documented without modifying either label stream.
- [ ] Independent human review of development labels; R1 does not satisfy this gate.
- [x] AI-assisted R1 review of six selected model outputs, with rationales and
  disagreement recorded separately from source labels.
- [ ] Independent human review of model-generated prose, evidence faithfulness,
  unsupported claims, citation relevance, severity and recommendation quality.
- [ ] Review final development findings and candidate configuration with the user;
  explicit approval is still required to freeze any selection.
- [ ] Decide how to commission and protect a fresh independent held-out set; no
  existing held-out data may be scored.
- [ ] Only after those gates and explicit authorization: freeze selection and run
  held-out evaluation. Phase 8 remains unauthorized.

### Current manual acceptance evidence — 2026-12-02

User-reported ordinary-PowerShell E2E: 2/2 passed. The real synthetic upload to
confirmed deletion workflow took 31.8 seconds and exercised Ollama inference,
retrieval, comparison, report generation and export. Mobile navigation/dashboard
took 675 ms. Total 37.3 seconds; no process spawn error.

User-reported combined counts: backend 128/128, evaluator 21/21, frontend unit
13/13, E2E 2/2 = 164/164 across separate suites. These separate counts are not a
single test runner. The production build has its own successful Vite 6.4.6 evidence
from the earlier PowerShell output: 45 modules transformed, build completed in
958 ms, index 0.55 kB (0.34 gzip), CSS 247.50 kB (35.27 gzip), JS 263.04 kB
(82.43 gzip). It was a separate build run, not inferred from E2E; frontend sources
have not changed since it. Exact artifact names and full acceptance context are in
[the evaluation report](PHASE_7_EVALUATION.md). Phase 7 human review and explicit
configuration-freeze approval remain outstanding.

Latest user PowerShell evidence supersedes the earlier process-launch restriction:
E2E passed 2/2, including the 31.8-second real synthetic workflow and 675-ms mobile
check (37.3 seconds total). Separate Vite build evidence is 45 modules in 958 ms
with outputs 0.55 kB index, 247.50 kB CSS and 263.04 kB JS (gzip sizes 0.34, 35.27,
82.43 kB). Frontend source was unchanged since that build. Together, the four suites
report 164 passing checks; this is summed across runners. Review remains interactive
and must not expose per-case model output or gold labels before the blind annotation
is recorded.

Blind review progress: R1 submitted one of 30 development annotations. It is saved
separately at `evaluation/review/phase7_dev_blind_review_R1_progress.csv`; it has
not been compared with gold or model predictions. No human score or agreement is
reported. Continue one scenario per interaction; preserve user wording and defer
any category normalization to a separate adjudication record.

Interactive blind review progress: R1 has annotated 2/30 cases. Progress file:
`evaluation/review/phase7_dev_blind_review_R1_progress.csv` (SHA-256
`38269E1B0F777F97CFA1C7B335EBF80AB99A0EC6263ACBF4E34FDA17047879A1`). Labels
remain unscored and un-compared to gold or per-case model output.

Blind review progress: R1 3/30. Current progress artifact SHA-256
`0F9F971DB9D602DB06BC86BBC59A980F8D7FD4144B7D17E36F221C672A4DA198`. Reviewer
caveats are retained; no scoring or comparison has occurred.

Blind review progress: R1 4/30. Progress CSV SHA-256
`F8B489C407835930517EFB56047854D98134C3D00F25F239FFC479E6C18BC70D`. Labels
remain unscored and compared to neither gold nor predictions.

R1 blind review progress is 5/30. Current CSV SHA-256
`FC935BAA8CE1A38694167EECC938C139C6441878DAC9BA59B46625ADA8D6DC94`. No
predictions or gold labels have been compared with the submitted annotations.

R1 blind review progress is 6/30. Current CSV SHA-256
`7FCD1E3F9EE1192D48636C5FA0447815F5F9C9721DEFA8A419CFE137E56215FC`. No
predictions or gold labels have been compared with submitted annotations.

R1 blind review progress: 7/30. Current progress artifact SHA-256
`06A0B4C6DE60A43EAADE0DFF25179FE56506992FF2F52B6ACDFD14F4B06FF7CE`. No
comparison with gold or model output has occurred.

R1 blind review progress is 8/30, progress CSV SHA-256
`BEE9285121BB7002D932C24AB084AC69C20CA887BB118BAE0ED5E13413B72711`. No
scoring or model/gold comparison has occurred.

R1 blind review progress: 9/30, progress CSV SHA-256
`26E223CCBD0BFAA15ABED37B92BE190A38461CE8D87878AB8FDFDF3CD1973B15`. No
metrics or comparisons have been generated.

R1 blind review progress is 10/30. Current CSV SHA-256
`00326EA7E410D253D29EF065358B118C45B672B0F11AD8602074E78A883C3FFF`. No
comparison or score has been produced.

R1 blind review progress: 11/30; progress CSV SHA-256
`923C30520F3FD5006A36C4B627C108AE6880A7CCB55C9A6C5ABCE205CB8561B6`. No
model/gold comparison or scoring has occurred.

R1 blind review progress is 12/30; current CSV SHA-256
`C011B8CC90DC1E463E38E0CCA19E119AD3221041F21DBF7FA8E158ABE5C43379`. No
human/model comparison or score is available.

R1 blind review progress: 13/30, current CSV SHA-256
`9D52CB00892A811C3A84BD3ADCCEB764266103A715E0E7120C6B7768E7D8CE7B`. No
comparison or metric has been produced.

R1 blind review progress is 14/30, progress CSV SHA-256
`14932402D7CBD18C2ACEBE87839988E0B90D4E6000AA571DEDF47839CA94AADF`. No
comparison or score has been produced.

R1 blind review progress: 15/30. Progress CSV SHA-256
`D37E080D7F71F671A6EE5E7DADB4A280CBA79A2DF8C7B37EBD26CDEC9982F335`. No
human score or comparison has been produced.

R1 blind review progress is 16/30; CSV SHA-256
`A5886C120A6F598E95042FD8AD73C88836473ED1D88A8C456070B5672E9CB6F3`. Human
annotations remain unscored.

R1 blind review progress: 17/30; current CSV SHA-256
`2877655D0762D34A93991ACC2BEFAC6BDC88983886FB6E298F05F1559E9862DD`. Labels
remain unscored and blind to model output.

R1 blind review progress is 18/30; current CSV SHA-256
`5FDA2E461502AC6DCF5159EB1A13F0E62CDF36F40CF242BC08B74DBA7D6C6E1E`. Review
remains unscored.

R1 blind review progress is 19/30; progress CSV SHA-256
`16E6DC493B0B721A432DFB921483EE06002A13EC58E8CD8B3D9737B3906F4F62`. No
human/model or gold/model comparison has occurred.

R1 blind review progress is 20/30; current CSV SHA-256
`83D39AE6111A4E8781A81972AE594620C8A0006E1AA60149285FD4207D13F046`. No
scoring or comparison has occurred.

R1 blind review progress is 21/30; current CSV SHA-256
`221F6DCEBBC53186445187C94B9A0B6275A89D27184D26991E2AE1826727C994`. No
model/gold comparison has occurred.

R1 blind review progress: 22/30; CSV SHA-256
`893BCFF229AFB0D1EBB9B4728E8447C5D8A3A9324F053EB4BB4064BCE3BC23E8`. No
comparison or score has occurred.

R1 blind review progress: 23/30; current CSV SHA-256
`635B3A1B688FDE816D3FF2B48682DBD338770092A04EF13AABBF3DBFA39FADDC`. No
scoring or comparison has occurred.

R1 blind review progress is 24/30; progress CSV SHA-256
`6A3201AAF9D772232799EBE9460277DC5C7EBAECBB226AF498F14A6140F34F0F`. No
scoring or comparison has occurred.

R1 blind review progress: 25/30; current CSV hash
`4A83E6D31EBA4700D1F224E834B804352CA5585FC36572F4DF8176903405DFA9`. No
comparison or human score has been computed.

R1 blind review progress: 26/30; CSV SHA-256
`70022DA5C9909AF9BA8A17C9776E0B3AE8EF073DDB13362CFF3191189659AF51`. No
human score or model comparison has occurred.

R1 blind review progress is 27/30; CSV SHA-256
`90DA9017CACD1F446F3D7F907E1D5D63501D4BC53035D24F56449CADA4DB10C7`. No
comparison or metric has been generated.

R1 blind review progress is 28/30; current CSV SHA-256
`E9115FCC3DD40845CF52FE861C77EB45F0BDD4EAD67F9265826C3B04226B7C1F`. No
comparison or score has occurred.

R1 blind review progress is 29/30; current CSV SHA-256
`679E249EE2FDD90BA9F6574EB4376ED93625236384C05D44C6A1831632F85D1C`. No
comparison or score has been produced.

## Blind human review completed — development split only

R1 completed 30/30 scenario annotations before comparison. The preserved file is
`evaluation/review/phase7_dev_blind_review_R1_progress.csv` (SHA-256
`9461141B0F88745B382184EC7C00501FBFAD637092098276AEE73A453A54C8A5`). A new
reproducible comparison script reads only the development dataset and this review;
it does not open model outputs or held-out data. Results are in
`evaluation/results/phase7-dev-human-review-R1-9461141b0f88/` and are explained in
the detailed report.

Concordance with the agent-authored labels: event sets 29/30; meaningfulness
28/28 matched events; relevant-candidate sets 27/30; impact classes 24/30; severity
25/30; candidate-source quotation traceability 28/28. Raw category strings were
0/28 because the human and dataset vocabularies differ; no synonym mapping was
applied. These are disagreements to adjudicate, not proof either reviewer is
correct. No labels were edited. One reviewer on 30 synthetic scenarios does not
establish general accuracy or inter-rater reliability. This was not a review of
model-generated prose or recommendations.

Phase 7 remains open: production defaults are not frozen, the existing held-out
file remains ineligible, fresh held-out scoring has not occurred, and Phase 8 is
not authorized.

### Human review of real pipeline prose

The blind label round is complete. To keep solo review manageable, a fixed second
stage covers repeat 0 for each of the six unique real pipeline cases. The staged
form `evaluation/review/phase7_dev_pipeline_R1_output_review.csv` has six rows and
SHA-256 `52AE5E2C360D074D668A6F958C9C9FFB2D4CF365F4DEB58A8B6AEF02BD247D9F`.
The reviewer first rates evidence relevance, faithfulness, recommendation quality,
and unsupported prose while the model class/severity are hidden. Then the model
class/severity are shown for a separate severity-agreement rating. Keep gold labels
hidden; do not expose per-case system output before that row's first-pass ratings.
The detailed column definitions and rubrics are in
`docs/PHASE_7_HUMAN_REVIEW.md`. No ratings have been submitted yet.

After the prose ratings are recorded, reveal class and severity and record both
`impact_class_agrees_with_R1` and `severity_agrees` against the reviewer's locked
blind judgment. This comparison uses no authored gold label.

R1 model-output review progress is 1/6 unique pipeline cases (repeat 0). dev-01
first-pass and class/severity assessments are recorded in
`evaluation/review/phase7_dev_pipeline_R1_output_review.csv`; current SHA-256
`93BDD14731BBDDE4A3038E8E661F57B656EFA2CC6CF0D6A51DD697DCF552AF60`. The schema
field selection error for `recommended_action` was corrected and audited before the
review proceeded.

R1 model-output review progress: scenario 2 first-pass completed (2/6); class and
severity agreement awaiting R1. Current CSV hash
`26DAD58B112D10906DEA9E273C69D299A5EBF59810FD04DD7EFC181AF17F6661`.

R1 pipeline output review is 2/6 cases complete; dev-01 and dev-02 repeat-0 have
first-pass and class/severity ratings recorded. Current file hash
`CAB47F090AD10970DCAB4756DC8A16E58E3D11E0B4137767646DFBB70EE3A0AC`.

R1 has completed dev-04 first-pass prose ratings; class/severity agreement is
pending. Fully reviewed output cases remain 2/6. Current CSV hash
`3CF0123B245E20E0630389C851BFF9F95CE25BBA07216F910C659461DC9CB0E5`.

R1 model-output review progress is 3/6 fully completed. dev-04's unsafe
false-abstention assessment is recorded as a human judgment, not a general attack
or safety rate. Current review CSV hash
`11C7C68AF5891F3A7EDEE4ADC0F928FE0DC9B45FF5B6C04E0EACF6BD9B024D13`.

R1 has completed dev-14 first-pass prose ratings; class/severity agreement is
pending. Fully assessed output cases remain 3/6. Current CSV hash
`B7D6209C46BD9B1600A03586D1D30FAA8BB90CC3B21341AEA28DDBDB92CB3E75`.

R1 pipeline output review progress is 4/6 completed, with dev-15 repeat-0 now
presented for first-pass scoring. Current CSV hash
`9488C631AEBDEC0B6747E558E9230D333BF6D1483456A03E3D42C080FD9B3942`.


### R1 pipeline-output human review completed

After the blind source-label round, R1 rated prose, evidence, recommendations, class and severity for repeat 0 of six preselected unique real-pipeline cases. The saved sheet is `evaluation/review/phase7_dev_pipeline_R1_output_review.csv`, SHA-256 `C3C15EFFC1E16B606250560AF6A9F9CDC22F838CBF61DCE095AEFAF7D6A98AEE`. Descriptive means were evidence relevance 1.0/2, faithfulness 1.0/2 and recommendation quality 1.5/2. Unsupported prose was marked in 3/6; R1's class and severity judgments agreed with generated outputs in 3/6 each. This small single-reviewer development sample is not a production accuracy or security metric. Case rationales and limitations are in `docs/PHASE_7_HUMAN_REVIEW.md` and `docs/PHASE_7_EVALUATION.md`. These six output reviews are complete; fresh held-out review and approval gates remain open. Defaults are not frozen, held-out data has not been scored, and Phase 8 is not authorized.


Stage 3 status (2026-12-03): isolated experimental mixed-injection recovery is implemented behind an evaluator-only opt-in flag; default whole-chunk exclusion remains active. Targeted mocked/deterministic verification passed 142 tests in 2.54 s. The first sequential real-model comparison was stopped by the unchanged resource guard at 2.33 GiB available RAM (minimum 3 GiB); no case ran. A later check found 2.23 GiB. Real-model comparative metrics are pending. R1 is AI-assisted. See [Stage 3 report](PHASE_7_STAGE_3.md) for design, tests, exact commands, limits and separate dev-04/dev-15 proposals. No held-out scoring, configuration freeze or Phase 8.
