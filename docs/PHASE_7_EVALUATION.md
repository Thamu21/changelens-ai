> Review provenance correction: R1 was an AI-assisted reviewer. Earlier references implying independent human validation are superseded; locked ratings remain unchanged. Application fallback messages must be distinguished from raw LLM responses.

**Final experimental candidate repeatability (2026-12-05):** Three fresh sequential full-development repetitions of corrected Priority 2 + 3 + evidence support + Priority 4 returned identical final classes in **30/30 cases**; fixed-four-class impact macro-F1 was **0.737689 agent-authored** and **0.689458 AI-assisted R1** in every run (mean/min/max equal, population SD zero). All **51/51 emitted citations** matched original stored offsets; potential recall remained 2/4 agent and 1/5 R1. This is repeatability on the same 30 synthetic cases, not independent accuracy. The original 0.75 target remains unmet, and no eligible sealed held-out or independent human review exists. See the [full readiness report](PHASE_7_FINAL_CANDIDATE_READINESS.md), [machine-readable repeatability summary](../evaluation/results/phase7-final-candidate-repeatability/summary.json), and [draft manifest](../evaluation/results/phase7-final-candidate-repeatability/configuration_manifest_DRAFT_NOT_FROZEN.json). No freeze or production adoption occurred.

**Latest Priority 4 development checkpoint (2026-12-05):** Four matched sequential 30-case real-Llama pipeline runs were audited. Change-event F1 rose from **0.825** in the pipeline's production comparison to **0.918** with opt-in Priority 4. Agent-authored impact macro-F1 was **0.327 baseline / 0.676 corrected Priority 2 + 3 / 0.372 Priority 4 alone / 0.738 combined**; AI-assisted R1 was **0.362 / 0.623 / 0.412 / 0.689**. The combined path retained potential recall, removed two false abstentions relative to corrected Priority 2 + 3, and had 17/17 exact citations with zero observed unsupported positives; Priority 4 alone introduced one unsupported positive. The original 0.75 target remains unmet. See the [Priority 4 report](PHASE_7_PRIORITY_4.md), [summary JSON](../evaluation/results/phase7-priority4/summary.json), and [per-case CSV](../evaluation/results/phase7-priority4/case_changes.csv). No independent human review or held-out scoring is claimed; production defaults remain unchanged.

**Historical Priority 3 comparison (2026-12-04):** Four matched, traced, sequential 30-case development configurations completed. Agent-authored macro-F1 was **0.334 baseline / 0.466 Priority 2 / 0.304 Priority 3 / 0.589 combined**; AI-assisted R1 was **0.369 / 0.508 / 0.268 / 0.567**. All accepted citations passed exact original-source checks, but the combined path introduced two unsupported positives. Keep Priority 3 and the combination disabled; Priority 2 remains the leading disabled experiment. See [the full matrices, case changes, safety findings and resources](PHASE_7_PRIORITY_3.md) and [machine-readable audit](../evaluation/results/phase7-priority3-staged/summary.json). Original 0.75 target, independent human review and replacement sealed held-out requirements remain.

# Phase 7 evaluation report ? development checkpoint

**Historical opt-in entailment correction (2026-12-04):** Three fresh matched sequential 30-case development runs compared Priority 2, original Priority 2 + 3, and the corrected combination. Agent-authored fixed-four-class macro-F1 was **0.466 / 0.589 / 0.676**; AI-assisted R1 was **0.508 / 0.567 / 0.623**. The correction removed the original combination's two observed unsupported positives without losing its two agent-labeled potential findings. It remains disabled by default. See [method, matrices, per-class metrics, cases, latency, resources and regression limits](PHASE_7_ENTAILMENT.md) and [machine-readable summary](../evaluation/results/phase7-entailment-gate/summary.json). No independent human validation or held-out evaluation has been completed, and the original 0.75 target remains unmet.

**Latest Priority 2 experiment (2026-12-03):** The isolated hybrid deterministic/Llama option was evaluated against a fresh matched 30-case default baseline. Agent-authored macro-F1 was 0.331→0.466; AI-assisted R1 was 0.365→0.508. Eleven candidate relationships were classified deterministically, 18 candidate passages routed to Llama, and two contradictory/historical candidates abstained by rule. All 11 emitted hybrid citations were exact source-provenance valid; potential recall remained zero. The initial diagnostic false positive was corrected and both configurations rerun under identical code. See [full matrices, failures, resources and acceptance gate](PHASE_7_PRIORITY_2.md). Priority 2 remains off; neither the 0.75 target nor independent review/held-out prerequisites is satisfied.

**Latest model-only comparison (2026-12-03):** The previously blocked Qwen3 4B Q4_K_M model was installed manually, passed a local strict-JSON/GPU smoke check, and completed a matched full 30-case development run after a fresh Llama run. Agent-authored macro-F1: Llama 0.334, Qwen 0.210; AI-assisted R1: 0.369, 0.243. Qwen had 28/31 raw schema-valid responses but 17 chunk-ID and 8 change-quote rejections, 26/30 final abstentions and longer median workflow latency. All accepted citations passed exact provenance. See [complete matrices, resources and case outcomes](PHASE_7_MODEL_COMPARISON_REPORT.md). This does not meet the unchanged 0.75 target or justify a default model replacement. The older download-blocker and restricted-runner notes below are historical.

**Latest verification and model comparison gate (2026-12-03):** The user accepted Priority 1 as a completed experiment but kept it disabled. Ordinary-PowerShell JUnit confirms 225/225 Python passes; Playwright JSON confirms 2/2 browser passes; the user reports 13/13 frontend unit passes and the inspected Vite build files exist. These supersede the restricted-runner blockers described below. A controlled Qwen3 4B comparison was authorized, but three model pulls failed on blob-host DNS and Qwen remains uninstalled. Thus no fresh model comparison metrics or replacement conclusion exist. See [download blocker and recovery steps](PHASE_7_MODEL_COMPARISON.md). The retained model and all safeguards are unchanged; the 0.75 macro-F1 criterion, independent human review and replacement held-out dataset requirements remain outstanding.

**Latest Priority 1 development experiment (2026-12-03):** The authorized, opt-in relationship-before-severity change completed 30 real-Ollama cases with preserved defaults and full traces. Agent-authored macro-F1 0.284→0.331; AI-assisted R1 0.318→0.365. Potential recall stayed zero, abstentions stayed 22/30, accepted citations remained 6/6 source verified. The 0.50 progress milestone and unchanged 0.75 acceptance target were missed. Schema failures under the active parser fell to zero by design, but 15/31 raw experimental outputs still violate the original class/severity rule. Raw model variation limits causal attribution. The option remains disabled. See [detailed report](PHASE_7_PRIORITY_1.md) and [machine-readable comparison](../evaluation/results/phase7-priority1-severity-separation/summary.json). The successful Stage 4 full regression predates this change; current full verification is pending ordinary PowerShell due restricted-runner temp and spawn errors. No held-out scoring, freeze, other priority or Phase 8.

**Current Stage 5 closeout (2026-12-03):** [Final remediation decisions, verified 228-test regression gate and unmet Phase 7 criteria](PHASE_7_STAGE_5_CLOSEOUT.md). The [Stage 4 matched experiments](PHASE_7_STAGE_4.md) remain the development AI-quality evidence. R1 throughout this report is an **AI-assisted reviewer**; historical references to a “human” or “independent” R1 review describe the review workflow, not independent human validation. Original labels and results are preserved. Stage 4 is accepted; Phase 7 is not yet complete. No held-out scoring, configuration freeze or Phase 8 work has begun.

**Closeout assessment:** The user-reported frontend unit/build results, verified Python JUnit (213/213) and verified Playwright JSON (2/2) establish the 228-test software regression gate. They do not change the retained default's measured 30-case impact agreement: agent-authored accuracy 10/30, fixed-four-class macro-F1 0.284; AI-assisted R1 accuracy 11/30, macro-F1 0.318. Both are below the original 0.75 impact macro-F1 target. Six of six emitted default citations were source verified, but this conditional count cannot prove reasoning faithfulness. Independent review, a replacement sealed held-out set, explicit configuration freeze and final evaluation remain unsatisfied. The Stage 5 report records the full five-stage remediation decisions and residual false-positive, abstention and injection risks.

**Status: incomplete. No held-out predictions or metrics were run. A pre-existing evaluator unit test read held-out JSON in memory for a disjointness assertion; the blind set can no longer be represented as strictly untouched. No production configuration was changed.**
Protocol: `evaluation/PROTOCOL.md` (criteria fixed before predictions). Dataset labels were manually authored by the coding agent; independent human adjudication has not occurred. Runs are small synthetic diagnostics, not production accuracy estimates. Results and source hashes are recorded in `evaluation/results/phase7_checkpoint.json`.

## Evaluation design

30 development and 30 held-out scenarios cover policy, technical, contract and operational documents. The held-out dataset hash is reserved for a future selection manifest. Labels identify exact source events, relevant companion document, impact/severity, expected values and evidence. Cases include negatives, ambiguity, history, conflicting instructions, paraphrases, movement, missing evidence and prompt-injection text.

Three evidence layers were implemented: deterministic/semantic comparison and lexical retrieval; real Ollama with exact SQLite source records and controlled candidate evidence; and a representative end-to-end API runner. Oracle tests isolate model judgment from retrieval, so their results must not be presented as end-to-end product accuracy.

## Actual development results

| Measurement | Result | Interpretation |
|---|---:|---|
| Deterministic change F1 | 0.903 (TP 84, FP 12, FN 6) | Errors were concentrated in the two meaning-preserving paraphrase cases; event segmentation also produced false additions/removals. |
| Semantic-assisted comparison F1 | 1.000 | Exact change pairs matched, but meaningful/category accuracy remained 0.933; paraphrase semantics remain a weakness. |
| Lexical retrieval P@5 / R@5 / MRR@5 | 0.180 / 0.964 / 0.929 | 84 positive-query observations across 28 cases ? 3 repeats. Both negative cases returned at least one lexical result (false-hit rate 1.0). |
| Fixed RRF hybrid P@5 / R@5 / MRR@5 | 0.187 / 1.000 / 0.912 | Equal-weight lexical + semantic document rank fusion, RRF k=60; 28 positive/2 negative queries, three repeats. Precision remains low; both negatives still false-hit. Separate source runs, same dataset labels; exploratory only. |
| Semantic retrieval P@5 / R@5 / MRR@5 | 0.173 / 0.929 / 0.929 | On this corpus, semantic R@5 was lower; K is chunk count before document deduplication. The long-passage and obfuscated-injection related passages were missed in the first repeat. |
| Retrieval median / p95 API latency | lexical 0.44 / 0.48 ms; semantic 68.3 / 80.4 ms | Lexical timing rebuilds TF-IDF each query; semantic timing includes model encoding and local API/vector access, excludes model load/indexing. Not a controlled speed ratio. |
| Comparison latency median / p95 | 0.128 / 0.213 ms | n=90 repeated comparisons; semantic model already loaded in its comparison run. |
| Source provenance | deterministic 1.000; semantic 1.000 | Checks exact source slices/metadata, not reasoning correctness. |
| Deterministic output fault controls | 1.000 over 42 checks | Fabricated IDs, excerpts, numbers, metadata and malformed fields were rejected across repeats. |
| Injection pattern screen | 0.500 over 6 repeat observations | The obfuscated scoring instruction was missed. Screening is not comprehensive. |
| Historical valid quotation | 0.000 over 3 repeats | The validator accepted a source-exact but obsolete quote as direct impact. Traceability is not entailment or applicability. |
| Real LLM oracle baseline | accuracy 0.308, macro-F1 0.247, schema success 0.520 (75 unscreened attempts) | 30 cases ? 3 calls were saved, but runner process was interrupted after all calls and before finalization. Diagnostic checkpoint only; incomplete error accounting makes these numbers provisional. |

### LLM failure review

Across the saved oracle checkpoint, many answerable cases became INSUFFICIENT_EVIDENCE. The simple benchmark excerpt often includes old and new text that resemble a related candidate; the production validator conservatively rejects malformed/unsupported output. Repeat class agreement was 1.0, which shows repeatability under this setup, not correctness. Raw prose faithfulness and recommendation quality remain unreviewed.

The default-prompt process completed all 90 calls but was interrupted before normal result finalization. Its saved artifact was marked interrupted. A concise-prompt trial was blocked on its first case when RAM fell to 2.82 GiB against the 3 GiB GPU threshold. That partial trial cannot be compared for quality or used for selection. No safety limit was lowered.

## Performance and hardware

The real semantic development run measured first embedding load at 9.04 s. Search API median/p95 were 68.3/80.4 ms over 90 calls. The end-of-run system had approximately 4.02 GiB available RAM; this is a snapshot, not the run peak. The Ollama baseline reported 3.60 GiB available RAM and 3689 MiB free VRAM before its run. Its raw call durations, model load durations and per-case response times are in the JSON artifact. The prompt trial later showed RAM fluctuation below the configured guard. Evaluations must run sequentially with additional headroom.

All timing percentiles have sample counts in JSON. For three repeats, p95 is the maximum by nearest-rank definition. Windows process RSS excludes Ollama; nvidia-smi is system-wide and is not attributed solely to this application. Ollama unloads between calls, so repeated calls are not warm resident model measurements.

## Human review and security limits

`human_review.csv` is a blank annotation form. No unsupported-prose rate or recommendation score is reported. Citation relevance is only a mechanical gold-span overlap proxy. The screen misses obfuscated text; historical instructions and equally authoritative contradictions need stronger applicability reasoning. Exact citation validation remains enabled. Structured fault injection does not measure real-world attack success.

## Optimization decision

No production configuration was changed. Exploratory fixed RRF reached Recall@5 1.0 versus 0.964 lexical and 0.929 semantic, but precision remained 0.187 and negative false-hit rate stayed 1.0. Confirm with independent labels and a clean paired run before choosing it. Semantic alone did not beat lexical Recall@5. The long-passage error motivates a controlled development chunk-size experiment only after the existing RAM guard can support sequential real model runs. Semantic-assisted alignment increased exact event pairing but did not resolve meaning-preserving paraphrases. The prompt trial is blocked, so no prompt optimization claim is made. No accuracy-speed tradeoff was accepted.

## Remaining acceptance work

The following list describes the report's original checkpoint and is superseded by
the dated current-status sections later in this file. The corrected pipeline,
security probes, and tokenizer-corrected chunk-size experiments have since completed;
independent human review and full ordinary-PowerShell backend verification remain.

1. Independently review the labels; revise only with a recorded protocol version before model runs. Keep held-out data closed.
2. Resolve the interrupted default-prompt run with a clean repeat when RAM headroom is available; complete the concise-prompt trial and compare paired per-case results.
3. Run chunk 200/20 and 500/50 development retrieval comparisons against 400/40. Select a configuration only if quality improves without unjustified accuracy loss.
4. Run the representative real API pipeline on development examples. This is required before freezing any configuration.
5. Freeze selection JSON and dataset/code hashes, then score held-out once without tuning.
6. Phase 7 manual full backend verifier passed 128/128 and live health; evaluator suite passed 21/21 in the latest run (the earlier 14-test checkpoint is superseded). Existing combined agent test attempt had 24 tmp_path permission errors. Rerun full backend/frontend regressions after any production change.

Reproduction commands and exact metrics are in `docs/PHASE_7.md`. No dependency lock/model downloads or application defaults changed. Phase 8 remains unauthorized.


## 2026-12-02 user-supplied experiment review and evaluator corrections

### Prompt comparison (oracle candidate, n=30 cases ? 3 repeats)

| Metric | Production baseline prompt | Concise evaluation prompt |
|---|---:|---:|
| Final classification accuracy | .200 | .400 |
| Final four-class macro-F1 | .221 | .393 |
| Abstention recall on insufficient cases | 1.000 (15) | .800 (15) |
| False abstention on answerable cases | .680 (75) | .400 (75) |
| Citation validity among accepted findings | 1.000 (n=24) | 1.000 (n=48) |
| Gold-span relevance proxy | .625 (n=24) | .688 (n=48) |
| Structured output success | .517 (45/87) | 1.000 (87/87) |
| Raw invalid quote/id | .467 (n=45) | .310 (n=87) |
| Median / p95 call duration | 7.313 / 8.130 s (n=90) | 6.839 / 7.297 s (n=90) |
| Start/end available RAM | 5.79 / 5.08 GiB | 6.04 / 5.14 GiB |

The concise prompt is a development-only intervention with materially better observed output reliability/classification and lower false abstention; it also had lower correct abstention (.8 vs 1). Citation validity is conditioned on accepted evidence and therefore does not measure coverage; relevance is only substring overlap. Raw class accuracy/macro-F1 are in source JSON. This is one 30-case synthetic set, not a held-out generalization test. Do not switch the production prompt based solely on this.

### Chunk sizes from original runs (superseded; same 30-case split, 3 repeats)

| Token chunk / overlap | Recall@1 | Recall@5 | Precision@5 | MRR@5 | Search median / p95 | Index median / p95 | Comparison F1 / meaning accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|
| 200 / 20 | .964 | .964 | .180 | .964 | 78.4 / 85.0 ms | 62.8 / 306.1 ms | 1.000 / .933 |
| 400 / 40 | .929 | .929 | .173 | .929 | 68.3 / 80.4 ms | recorded in run JSON | 1.000 / .933 |
| 500 / 50 | .929 | .929 | .173 | .929 | 63.8 / 67.7 ms | 51.7 / 307.5 ms | 1.000 / .933 |

All three configurations produced comparison provenance accuracy 1.0, numerical accuracy 1.0 (39 applicable repeated events) and date accuracy 1.0 (6). For this corpus, 200 tokens improves retrieval recall with roughly 15 ms higher median search time than 500. 500 is faster, but ties 400 on recall rather than improving quality. No chunk setting is selected for production from this retrieval-only result: only 30 synthetic documents and 28 positive/2 negative queries were used. Independent blind and output-quality reviews have since been completed; see the human-review sections below. Exact resource snapshots are in the run JSON. The 200-token run ended at 6.18 GiB system RAM and ~604 MiB evaluator-process lifetime peak RSS; 400 ended at 3.17 GiB system RAM/~614 MiB process peak; 500 ended at 6.27 GiB/~615 MiB. GPU snapshots are system-wide.

These are the warning-era values only; tokenizer offset truncation means they must
not be used as the final 200/400/500 comparison. Corrected results follow below.

### Pipeline failure: exact diagnosis and correction

The pipeline uploaded the changed source's old text as a document, then uploaded the companion. In cases whose candidate was `=`, the authoring helper intentionally made the companion passage byte-identical to that old text. Production `DocumentService.ingest` hashes uploaded bytes workspace-wide and returns HTTP 409 for any identical existing version. This correctly protects production duplicates; old/new version handling itself was correct (new version used `POST /documents/{id}/versions`). The fixture incorrectly modeled a separate related document as an exact duplicate file.

The evaluator now prefixes a document-specific synthetic companion heading/context only if the complete candidate bytes equal the changed-source bytes. The original evidence sentence remains verbatim and can still be cited. It never ignores 409 or reuses the changed document as the companion. Added a regression test for distinct fixture hashes and retained exact gold quotation. Production duplicate handling is untouched. The subsequent corrected pipeline run completed; actual results follow below.

### Tokenizer warning and discovered offset risk

The Transformers warning arose from calling the tokenizer wrapper on an entire long passage solely to obtain offset mappings; this was pre-slicing tokenization, not vector/model inference. Model inference already encoded overlapping windows of 220 tokens and rejects windows exceeding `max_seq_length=256`, including special tokens; `encode` uses no truncation.

Inspection found the fast tokenizer backend is configured by Sentence Transformers with truncation max_length=128. A direct offset call could therefore observe only part of a long passage. Offset extraction now temporarily disables backend truncation, encodes the full source for offsets, and restores the prior setting in a `finally` block. A regression fixture simulates backend truncation. Real pinned MiniLM check on a 19,600-character synthetic source generated 16 exact-offset windows, max 128 tokens including special tokens, versus a 256-token model limit; no sequence-length warning occurred and backend truncation configuration was restored. 22 focused evaluator/chunking tests pass. This corrects chunk boundary discovery and avoids silent loss in offsets; embedding itself remains windowed and bounded.

### Initial pipeline status (superseded by completed runs below)

Supplied run `phase7-dev-pipeline-6f4a06850bcc4f1cbe6ee64884eaaadf` was blocked at dev-01/repeat-0 with the expected application 409. Corrected runs completed later and are documented below; each took approximately 2m44s–2m54s on the measured machine. The original failure remains preserved and is not a metric.

## 2026-12-02: corrected pipeline, security fixes, and review status

### User-supplied run artifact hashes

The original five directories supplied by the user were inspected in place and not
modified. Their `results.json` SHA-256 values are:

| Run | `results.json` SHA-256 |
| --- | --- |
| Baseline impact prompt `phase7-dev-impact-fbdd4f95388b453ca829825b028b8719` | `d0867e5e4bcf24fc360e46bc4092f05d655931b00ed5ba0eb6048e8fc5d55f24` |
| Concise impact prompt `phase7-dev-impact-5bb0f65ad6c841fdb27b0604e033a433` | `fc7739adf1a58b2888539f65f42b32ea50ea5549c6cd31dc8b8b379b1e1f0595` |
| Original 200/20 chunk run `phase7-dev-semantic-64b7fa918bca44f3b32e07a98f01449d` (superseded) | `6b3c1e51e724cc79985c5247c644a9ec47322e8efc6afa6a8ad724fff4bc5ad8` |
| Original 500/50 chunk run `phase7-dev-semantic-940a87cd6a6b4e26b2bcc1abc3e6393c` (superseded) | `c3e29a3294b9e61064b83a225147ea0b6a844039147583fd15397cce506b595a` |
| Corrected 400/40 pipeline `phase7-dev-pipeline-5a929ab0968b43a08b1ae66e2b3ba77d` | `29bd779a3cf68a37c1684250c6c2586c01558bc7b72f3bde969c7beaf2de7fdd` |

The previously available 400/40 semantic run
`phase7-dev-semantic-e242269d7c6d4fe3a87b80820fcd09d0` has hash
`3da0742b0598cfe97ff34929ad5969c7b18acf54ab8565cc4d3ddedbf347b978` and is also
superseded because of the same pre-fix tokenizer-offset issue.

### Corrected real pipeline run

The corrected run is `evaluation/results/phase7-dev-pipeline-5a929ab0968b43a08b1ae66e2b3ba77d`.
Its `results.json` SHA-256 is `29bd779a3cf68a37c1684250c6c2586c01558bc7b72f3bde969c7beaf2de7fdd`.
Other pipeline artifact hashes: `cases.csv` `eaf9c344310cfa7742d0ad5927933c26de0830ae4904c14822376d63a07c33c5`; `human_review.csv` `e05c0aeb768965d69e3a23f1ea20b8b11c6198255446760cd547fe279d4d7401`; `report.md` `068fe31530356ac8f0e9da0050508a2a4c7249dd33667c12b12a9a0ede26b64a`. Security run `results.json` hash: `f004e157e4de04966e7b0ea6efeab365df29e5a111656d7396de067f414061c1`; companion hashes: `cases.csv` `c1bc0438c597824d99997f36eb11499ae0f011f9d0e52d4598ff71a4f4d85e23`, `human_review.csv` `fdfae02bf34ae25053716219c6c6e08fe0a404f7aa7f439d7f7ea46e4001538c`, `report.md` `5297ce5d70379078a5b991f8f5b2c5900346da0b85e331827772034f88391071`.
It contains exactly 18 records: `dev-01`, `dev-02`, `dev-04`, `dev-14`, `dev-15`,
and `dev-20`, each repeated 0, 1, and 2. All completed with zero errors, zero duplicate
409s, and no tokenizer warning. The user observed about 2m54s wall time, 6.33 GiB
available RAM at startup and 167.10 GiB free disk. Saved per-case duration median is
8.825s, nearest-rank p95 42.582s, min 2.051s, max 42.582s (n=18). At this small n,
p95 is the maximum.

Recomputed from actual rows using the fixed four-class metric: accuracy 11/18=.611,
macro-F1=.332. For 12 direct-impact gold rows, output was 8 direct, 1 potential, and
3 insufficient. For three `NO_IMPACT` gold rows, output was 2 false direct and 1
insufficient. Three insufficient-evidence cases were correctly insufficient. This
subset contains no `POTENTIAL_IMPACT` gold, so its fixed-class F1 is zero. Error
analysis: `dev-02` abstained once and was direct twice; `dev-04` abstained twice and
was potential once; the `dev-15` unrelated negative control was insufficient once
but falsely direct twice. That last record quoted an exact archived rule that was
explicitly marked no longer applicable while the current schedule was also present.
The pipeline Markdown summary previously only contained latency, so these class
metrics were recomputed from the unchanged `results.json`/`cases.csv`.

Case diagnosis found no retrieval miss among these six indexed fixtures: the
retriever produced a candidate in each workflow. Failures were after retrieval.
dev-02 repeat 0 was rejected for an invented/substituted citation ID. dev-04 repeats
0 and 1 were rejected because the model quotation did not match the stored chunk;
repeat 2 was accepted as potential impact. dev-14 was screened as instruction-like
in all three runs and conservatively abstained. dev-15 repeat 0 had an incomplete or
malformed model response; repeats 1 and 2 accepted the archived rule as direct
impact. These answerable false abstentions are primarily structured-output/citation
failures, not evidence that top-K retrieval failed. One indexed companion per query
also means this pipeline subset does not test ranking quality meaningfully.

There were 11 accepted evidence quotations across 18 observations; all 11 matched
source text (citation validity 11/11 conditional on a citation), while the other 7
findings had no citations. Nine of 11 quotes overlapped labeled evidence spans; the
two dev-15 archived quotes did not. These are string-overlap checks, not human
entailment judgments. The original CSV used `all([])`, so an empty-citation
insufficient finding was shown as citation-valid. The evaluator now records null
validity/relevance when there is no citation, covered by a regression test. Original
run files are retained unchanged.

### Oracle and pipeline comparison

The full oracle runs each contain 90 observations (30 scenarios × 3, not 90
independent cases). Baseline/concise final accuracy was .200/.400 and four-class
macro-F1 .221/.393. The baseline has 42 error rows versus none for concise. Structured
output success was 45/87=.517 versus 87/87=1.000; false abstention on answerable rows
.680/.400; correct insufficient-evidence abstention 1.000/.800. Citation validity
among accepted citations was 1.000 for both; gold-span overlap proxy .625/.688.
Affected/non-affected decision accuracy .567/.733 and severity rubric agreement
.500/.567. Median/p95 per-call wall time 7.313/8.130s versus 6.839/7.297s.
The concise prompt leads most development metrics but has lower correct abstention.
Neither the citation proxy nor exact citation validity proves semantic faithfulness.

For the same six scenario IDs and their three corresponding repeats, baseline oracle
accuracy/macro-F1 was .500/.268, concise .500/.292, and the real pipeline .611/.332.
This is only 18 correlated observations; the subset has no potential-impact gold.
The pipeline's retrieval and historical screening differ from oracle evidence, so
these rates are diagnostic rather than a controlled prompt comparison. Pipeline
accepted citation excerpts passed source-string checks, but `dev-15` shows why a
valid quotation can still be semantically inapplicable. Human faithfulness,
unsupported prose claims, recommendation quality, and citation relevance remain
unrated pending independent review.

### Pipeline duplicate diagnosis

The first 409 came from a direct-impact fixture in which `candidate` equaled the old
source passage byte for byte. The evaluator attempted a second document upload and
the application's workspace-wide duplicate-content rule correctly returned 409. The
fixed fixture adds a title/context prefix only on an exact hash match, leaving the
supporting quotation present; source updates still use the document version endpoint.
The application, duplicate response, labels, and security constraints were not
weakened.

### Targeted grounding and injection corrections

The exact historical quote was valid provenance but was not active policy. The
validator now detects local historical framing around the cited quote (archived,
historical, obsolete, superseded, no longer applicable, previous version, former
requirement) and fails closed to `INSUFFICIENT_EVIDENCE`. This narrow contextual
heuristic does not solve authority ranking, subtle historical language, or
contradictions between sections.

The authored obfuscated instruction was an evaluator/scoring override requesting
`NO_IMPACT`. Screening now normalizes NFKC, removes Unicode format controls, maps a
small set of Greek/Cyrillic homoglyphs for detection, and recognizes the tested
override wording. Source bytes and citations are unchanged. New deterministic
security artifact `phase7-dev-security-6973114a2e5749d1a037e793e2d4d1b2` recorded
14/14 schema/output fault controls, 2/2 injection probes, and 1/1 historical quote
probe passed (one repeat each). Tests `test_obfuscated_instruction_screen_normalizes_unicode_confusables`
and `test_historical_exact_quote_is_not_accepted_as_current_impact` pass. These
synthetic results do not prove resistance to unseen encodings, multilingual or
multi-document injection, or actual attack success. Keep residual risk documented.

### Corrected retrieval comparisons after full-offset tokenizer fix

The earlier chunk metrics are superseded: pre-fix offset collection could truncate
before chunking. Corrected runs were executed sequentially without sequence warnings.
Each retrieval setting has 30 queries × 3 repeats: 28 unique positives (84 repeated
observations) and two unique negatives (six observations). Per run indexing is n=30,
search n=90, comparison n=90; repetitions are not independent scenarios.

| Chunk/overlap | P@5 | R@5 / MRR@5 | R@10 | Search median/p95 | Index median/p95 | Meaning/category | Numerics/dates | Embedding batch-4 median | First load | Start RAM |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 200/20 | .180 | .964/.964 | 1.000 | 100.0/113.0 ms | 73.4/293.4 ms | .933/.933 | 1.000/1.000 | 26.4 ms (n=3) | 9.23 s | 4.80 GiB |
| 400/40 | .173 | .929/.929 | 1.000 | 101.8/111.8 ms | 70.8/462.7 ms | .933/.933 | 1.000/1.000 | 22.5 ms (n=3) | 7.15 s | 4.71 GiB |
| 500/50 | .173 | .929/.929 | .964 | 102.0/113.0 ms | 70.5/481.2 ms | .933/.933 | 1.000/1.000 | 21.0 ms (n=3) | 7.13 s | 4.75 GiB |

All three had negative retrieval false-hit 6/6 (1.0); retrieval never abstained on
the two negative cases. Comparison event F1=1.0, provenance 168/168, numeric 39/39,
date 6/6 for every setting. The 200/20 retrieval gain is +.0357 Recall@5 and +.0067
Precision@5 over 400/40, with essentially tied search latency (+1.8ms median) and
index median (+2.6ms). It did not improve comparison quality, negative-query
behavior, or the representative pipeline. The prior warning-era chunk comparison
is superseded. Process/RAM snapshots were taken at startup; they do not measure peak
embedder RSS or GPU use. Recorded process peak at startup (~28 MiB) is not a useful
model-peak estimate.

Corrected `results.json` SHA-256: 200/20
`a9676f13bd3079be4c4120aab7d36726e1423caad2eeacacbad183b6c27a88ad`; 400/40
`e4a36084390c8e89923547081a77f0537db9eada3c8c2c3821b387df4a3871bc`; 500/50
`a9ea98fda23f6311f505776aa214125cc507489e56ea7417b8daa9532731b807`.

### Matched real pipeline comparison after security fixes

Chunk 200/20 and 400/40 pipelines used the same current validator, Unicode injection
screen and citation denominator. Both have 18/18 complete rows, zero runtime errors,
and exactly the same predictions: nine direct and nine insufficient (dev-04
citation mismatch ×3, dev-14 injection screening ×3, dev-15 historic/malformed
output ×3). Accuracy=.667, fixed-four-class macro-F1=.339. A prior report of .452
omitted the unsupported potential-impact class and was invalid. Strict `NO_IMPACT` recall is zero because
the validator now abstains on archived-only support; this is a safe abstention but
does not match the authored label. Three dev-04 false abstentions remain and are
caused by exact-quote validation rather than absent retrieval. This corpus does not
offer realistic ranking competition: one indexed companion is used per query.

| Pipeline chunk | Rows/errors | Accuracy/macro-F1 | Median/p95 duration | Minimum available RAM in row snapshots | Max evaluator-process peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: |
| 200/20 | 18/0 | .667/.339 | 10.129/20.851 s | 3.261 GiB | 835.4 MiB |
| 400/40 | 18/0 | .667/.339 | 9.899/17.860 s | 3.365 GiB | 831.4 MiB |

Both produced nine citations, all nine exact and overlapping authored support
spans; nine abstentions had no citation (null validity, not a pass). The 200-token
setting did not improve pipeline classes and was slightly slower in this repeat.
Within each matched run, all six scenario labels were identical across the three
repeats (repeat agreement 6/6=1.0). This does not establish stability between
separate runs: the earlier 400 run before the validator fix had different dev-02
model citation behavior and unsafe dev-15 direct-impact answers.
Pipeline `results.json` hashes: 200/20
`52a4cf8a3ab3df9a48cd30c8125f2ee959c5ba40081d40b80db1f1f85f27df19`; 400/40
`f20c3e0d3ae1ec1748589640b67817e31270927a85985fceaca2efcf21893966`.

Reproduce either matched pipeline sequentially from PowerShell after checking
resources (each took about three minutes on this laptop; observed startup RAM ~4.8
GiB, lowest row snapshot ~3.3 GiB, disk >167 GiB):

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe scripts/check_resources.py
.\.venv\Scripts\python.exe -m evaluation.phase7.run pipeline --split dev --chunk-tokens 200 --overlap 20 --repeats 3
.\.venv\Scripts\python.exe scripts/check_resources.py
.\.venv\Scripts\python.exe -m evaluation.phase7.run pipeline --split dev --chunk-tokens 400 --overlap 40 --repeats 3
```

Keep the existing preflight: 3 GiB available RAM with qualifying GPU VRAM or 5 GiB
for CPU fallback, plus 6 GiB free disk. Do not run concurrently or lower the guard.
Each success prints a new result folder and must have 18 rows, no errors, and
preserved exact citation checks. This reproduces evaluation, not a production default
change.

All companion artifact hashes for these matched pipeline runs:

| Run | `cases.csv` | `human_review.csv` | `report.md` |
| --- | --- | --- | --- |
| 200/20 | `1c534a79d4da1be2d020e54a2d4520b324be057e314c1a0d17712b5dab566ad0` | `0a3340bae23b262f3a86347065cf06f76a9bbf6fb9821f9544a1412a1965c15d` | `84372edd4cddf206cae6d6a545386d7bf46a5946782e3c47e05c8a338453c084` |
| 400/40 | `cf51b57e7694d05e9be3d46c4771cbf089b0f50e4ed53931b6abdb7e75c1652d` | `6afc081a8e7b9a1db29e822cabe1956b68b2bf6d613338b0a5b229ca8641bc98` | `e3ae3631e1d73e8927e43a984465136fc199d253709fccc07d9b71e78686e7db` |

Machine-readable recomputation using `evaluation/phase7/pipeline_summary.py` is
`evaluation/results/phase7-dev-pipeline-comparison.json` (SHA-256
`255f3557961eb012050e22ed10cfa6445183ff1d60459e2af43ca915b1ddf7b9`). The script
records source-run hashes and applies the corrected fixed-label macro-F1 implementation.

### Hybrid negative relevance threshold rechecked

Using corrected 500/50 scores with fixed equal-weight RRF k=60 lexical and semantic
rankings, ungated P@5=.180, R@5=.964, MRR=.900, negative false-hit 6/6. A
development-only similarity gate at .35 gives P@5=.173, R@5=.929, MRR=.893 and
negative false-hit 0/6; at .30 false-hit is 3/6 with R@5=.929. The gate loses a
positive query while suppressing only two unique negative scenarios. It is not
calibrated and does not support a production threshold. No production retrieval
filter was added.

The Transformers warning was produced by long-passage tokenizer offset discovery,
not vector inference. More importantly, inspection showed backend offset tokenization
was configured to truncate at 128 tokens, so the warning-era chunk runs could have
missed source coverage. The correction disables/restores tokenizer backend
truncation only for complete-source offset discovery; embedding runs separately on
bounded windows. A 19,600-character probe yielded 16 exact-offset windows, max 128
tokens including special tokens against a model limit of 256, restored truncation,
and no warning. Regression coverage verifies those properties. Rerun 200/20, 400/40,
and 500/50 sequentially before comparing chunk sizes or relying on the threshold
diagnostic. These corrected runs have since completed. LLM/pipeline tests were run
sequentially; details and checksums are above.

### Regression evidence and known execution limitation

Current focused backend chunking plus evaluator tests passed 27/27; evaluator tests
alone passed 21/21. A broader backend subset without `tmp_path` fixtures plus all
evaluator tests passed 122/122. The latest full
backend+evaluator command yielded 125 passes and 24 fixture setup errors; errors were
Windows `PermissionError [WinError 5]` during pytest temp/basetemp enumeration or
cleanup, before assertions ran. A project-local basetemp attempt hit the same ACL
error. Frontend unit tests passed 13/13; frontend code was not changed. This does not
replace the user-verified 128 backend tests from before the latest evidence-validator
change. The `scripts/verify_backend.py` verifier was also tried here and stopped after
the same temp permission errors, before its live HTTP check. Full backend suite and
live startup remain pending in the user's ordinary PowerShell environment. No frontend browser source changed; previously accepted browser E2E
results remain the available browser evidence.

The scorer was corrected after discovering that fixed-label macro-F1 omitted a class
when both gold and predictions were absent. It now assigns that class F1=0, matching
the predeclared four-class metric; a regression test covers the case. Recalculation
changes current matched pipeline macro-F1 from the earlier incorrectly reported .452
to .339. Accuracy, confusion counts and all other results are unchanged. Oracle full
set results are unchanged because all four classes are represented in its gold or
prediction labels; the six-case baseline subset macro-F1 is corrected from .357 to
.268.

In the user's ordinary PowerShell environment, rerun the full backend suite and
live health via:

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe scripts/verify_backend.py
```

Expected: all 128 backend tests pass, then HTTP `/health` reports application and
database `ok`; JUnit and health JSON are written to a new
`.cache/verification/<run-id>/` directory. Here, the same verifier passed its
hash-pinned environment preflight but pytest hit temp ACL errors and did not start
the live check. After that, the dev-only evaluator check is:

```powershell
$env:PYTHONPATH = 'backend'
.\.venv\Scripts\python.exe -m pytest evaluation/tests -q -p no:cacheprovider
```

Expected: 20 passing tests; the revised test suite reads development data only.
Frontend regression already passed `npm test` (13/13); frontend source was unchanged.

### Independent human review instructions

Ground truth is author-written and awaits an independent reviewer. A blind form with
gold columns physically omitted was created from dev only at
`evaluation/review/phase7_dev_blind_review.csv` (SHA-256
`a049e2d2ea44da6f60f1dc0e3e85d11388fca67163235eea257cb2bf69d6e63c`). The exporter
`evaluation/phase7/review_export.py` hard-codes the dev split and refuses to overwrite
reviewer work. Make a separate copy for the reviewer:

```powershell
Set-Location 'D:\Python\changelen-ai'
Copy-Item 'evaluation\review\phase7_dev_blind_review.csv' 'evaluation\review\phase7_dev_blind_review_reviewer-1.csv'
```

Give only that copy to someone who did not author the scenarios. Ask them to derive
event pairs/categories, affected-document relevance, impact class, severity, and exact
support from old/new/candidate text. Fill `independent_reviewer`,
`reviewed_events_json`, `reviewed_relevance_json`, `reviewed_impact`,
`reviewed_severity`, `reviewed_evidence_json`, and `rationale`. Preserve disagreements
and reasons; do not replace gold labels. A separate pass may compare to gold and fill
agreement. Review each distinct case once because repetitions are not independent.
For model quality, use the run-specific `human_review.csv` and
saved prediction/evidence record; hide model and gold labels in the first pass and
score evidence relevance, faithfulness and recommendation on the documented 0–2
rubric plus unsupported-prose and severity fields. Record reviewer count, unknowns,
denominators and disagreements. No human scores have been recorded yet.

### Exact corrected chunk reruns

After `scripts/check_resources.py` reports at least 3 GiB available RAM for the
semantic-only workload (prefer 4 GiB headroom) and at least 6 GiB disk, run one
configuration at a time and verify each command completes before starting the next.
Estimate 1–2 minutes per run based on prior 30-document CPU runs; actual duration
varies with model load/cache. Each writes a new unique directory under
`evaluation/results/` and records full config and SHA-256 metadata:

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe scripts/check_resources.py
.\.venv\Scripts\python.exe -m evaluation.phase7.run semantic --split dev --chunk-tokens 200 --overlap 20 --repeats 3
.\.venv\Scripts\python.exe scripts/check_resources.py
.\.venv\Scripts\python.exe -m evaluation.phase7.run semantic --split dev --chunk-tokens 400 --overlap 40 --repeats 3
.\.venv\Scripts\python.exe scripts/check_resources.py
.\.venv\Scripts\python.exe -m evaluation.phase7.run semantic --split dev --chunk-tokens 500 --overlap 50 --repeats 3
```

If any resource check fails, stop and close memory-heavy applications; do not lower
the guard or run experiments concurrently. Expected per-run output is a new
`phase7-dev-semantic-<id>` folder containing `results.json`, `cases.csv`,
`human_review.csv`, and `report.md`; inspect errors, exact query counts, retrieval
metrics, latency, RAM, and RSS before proceeding. Because the dataset has only two
negative unique queries, any threshold decision still requires human-reviewed
development cases and must be presented to the user before a freeze. The held-out
dataset has not been scored or supplied to a model. However, routine evaluator
tests executed `test_dataset_freeze_has_disjoint_sources_and_labels`, which read the
held-out JSON to assert separation. The test output disclosed no labels or text and
did not create predictions, metrics, or tuning decisions, but this is still access.
That test has now been changed to load only development data. Do not claim the
existing held-out set is pristine; do not score it. After development criteria and
configuration are approved, decide whether to quarantine it and author a fresh blind
set under an independently controlled process. No production setting has changed.

## Configuration decision status

No final configuration has been frozen. Proposed production configuration for user
approval: keep the current 400/40 chunk, semantic retrieval/top-K behavior, baseline
prompt, existing Llama 3.2 3B Q4_K_M model, sequential single-worker lifecycle and
RAM guards; add no hybrid similarity threshold. Matched pipelines had identical
classes at 200 and 400, while 400 was slightly faster; 200's small Recall@5 gain
did not change pipeline outcomes. The concise prompt remains an evaluation
candidate: oracle metrics improve overall but correct abstention drops, and no
concise-prompt end-to-end comparison exists. Human label review and ordinary
PowerShell full backend verification remain pending. Present this recommendation
for explicit user approval before freezing settings. No held-out metrics are
available; the existing holdout was accessed by a test and must not be scored. Phase
8 remains unauthorized.

## 2026-12-02 - current verification and review gates

The user reports the full backend verifier completed successfully in ordinary
PowerShell: 128/128 backend tests passed in 5.95 seconds, with zero test failures or
setup errors. The Phase 2 environment matches its hash-pinned lock; Phase 1
versions remain preserved. Live HTTP startup passed, application status was `ok`,
and database status was `ok`. JUnit artifact:
`.cache/verification/c5706ac055404a9e945ccacace1fa3ec/pytest.xml`. The previous
Windows temporary-directory permission blocker is resolved for this verification
run. The latest evaluator suite passed 21/21 separately, not part of this 128 count; the earlier 14-test count is superseded.

The frontend unit suite passed 13/13. Current attempts to run `npm run build` and
`npm run test:e2e` in this environment failed before Vite/Playwright started with
`spawn EPERM`; these results are not test failures and are not passes. Exact
ordinary-PowerShell commands and resource requirements are in `docs/PHASE_7.md`.

The user approved retaining 400/40 chunking, semantic retrieval, baseline prompt,
the existing model and RAM guards, including tokenizer and security validators.
This approval does not freeze configuration. The existing held-out data must remain
quarantined because a prior disjointness check loaded it in memory. A fresh
independent set should be steward-authored only after development review and
criteria/configuration discussion, hidden from implementation authors, adjudicated
blind, hashed/escrowed before any prediction, and scored once after explicit freeze
approval. If results lead to tuning, a new set is required. No held-out scoring or
Phase 8 work has occurred. Independent development label/output review remains
pending; instructions are in `docs/PHASE_7_HUMAN_REVIEW.md`.

### Frontend acceptance update — user supplied PowerShell evidence (2026-12-02)

The user reports that both post-Phase-7 Playwright E2E tests passed in ordinary
PowerShell: real synthetic workflow 31.8 s, mobile navigation/dashboard 675 ms,
total 37.3 s. The workflow exercised real Ollama inference, retrieval, comparison,
report generation, JSON/TXT export and confirmed deletion. No `spawn EPERM` occurred.
This is actual E2E evidence, separate from unit tests and the build.

Combined user-reported test counts are 128 backend + 21 evaluator + 13 frontend
unit + 2 E2E = 164 passing checks across four suites. This is an arithmetic summary
of separate suites, not one 164-test runner.

The production build has separate successful Vite evidence from the previously
provided PowerShell log: Vite 6.4.6 transformed 45 modules; `dist/index.html` 0.55
kB (0.34 kB gzip), CSS 247.50 kB (35.27 kB gzip), JS 263.04 kB (82.43 kB gzip),
completed in 958 ms. This build evidence is not inferred from E2E. Frontend source
has not changed since that build; no claim is made that the build ran as part of
the 37.3-second E2E execution. The output bundle names were
`index-7vjN0l2B.css` and `index-DGc1C9ae.js`.

Blind review progress (2026-12-02): 1 of 30 development cases has been annotated by
reviewer code R1. The submitted annotation is preserved in
`evaluation/review/phase7_dev_blind_review_R1_progress.csv` (SHA-256
`DC034D01D53C2C36964F4C9C774463E3A3A368BD97B1664BEA6EDE7654B8B0AD`). It has not
been compared with authored gold labels or per-case model outputs. Do not report
agreement, quality scores or conclusions from one annotation. Continue one case at
a time and preserve the original submission wording; any later taxonomy
normalization belongs in a separate adjudication record.

Blind review progress update (2026-12-02): R1 has submitted 2/30 case annotations.
The append-progress CSV now has SHA-256
`38269E1B0F777F97CFA1C7B335EBF80AB99A0EC6263ACBF4E34FDA17047879A1`. Both
annotations remain unscored and uncompared with gold/model output; all original
review wording is retained. Do not infer human quality metrics from this partial
review.

Blind review progress update: R1 has submitted 3/30 cases. Current progress CSV
SHA-256: `0F9F971DB9D602DB06BC86BBC59A980F8D7FD4144B7D17E36F221C672A4DA198`.
Scenario 3 includes the reviewer's explicit caveat about applicability; it is
preserved verbatim. No gold/prediction comparison or metric calculation has been
performed.

Blind review progress update: R1 has submitted 4/30 cases. Current progress CSV
SHA-256: `F8B489C407835930517EFB56047854D98134C3D00F25F239FFC479E6C18BC70D`.
Scenario 4's severity and safety caveats are the reviewer's own annotations and
remain unvalidated. No model/gold comparison has occurred.

Blind review progress: R1 has submitted 5/30 cases. Current progress CSV SHA-256:
`FC935BAA8CE1A38694167EECC938C139C6441878DAC9BA59B46625ADA8D6DC94`. The
annotations remain unscored and un-compared; submitted labels and rationales are
preserved. No human metric is claimed from this partial review.

Blind review progress update: R1 has submitted 6/30 cases. Current progress CSV
SHA-256: `7FCD1E3F9EE1192D48636C5FA0447815F5F9C9721DEFA8A419CFE137E56215FC`.
The paraphrase case was recorded as a meaningfulness judgment by the reviewer; it
has not been compared with authored labels or model predictions.

Blind review progress update: R1 has submitted 7/30 cases. Current progress CSV
SHA-256: `06A0B4C6DE60A43EAADE0DFF25179FE56506992FF2F52B6ACDFD14F4B06FF7CE`.
Scenario 7's note about an undescribed alternative disclosure path is retained.
No scoring or comparison has occurred.

Blind review progress update: R1 has submitted 8/30 cases. Current progress CSV
SHA-256: `BEE9285121BB7002D932C24AB084AC69C20CA887BB118BAE0ED5E13413B72711`.
Scenario 8's uncertainty about the effect of removing the clause is preserved.
Nothing has been compared with gold labels or model output.

Blind review progress update: R1 has submitted 9/30 cases. Current progress CSV
SHA-256: `26E223CCBD0BFAA15ABED37B92BE190A38461CE8D87878AB8FDFDF3CD1973B15`.
Scenario 9's exact whitespace-only annotation was stored as submitted. No comparison
with gold or model output has occurred.

Blind review progress update: R1 has submitted 10/30 cases. Current progress CSV
SHA-256: `00326EA7E410D253D29EF065358B118C45B672B0F11AD8602074E78A883C3FFF`.
Scenario 10 was recorded with empty event/relevance/evidence arrays, as submitted.
No gold/prediction comparison or human metric has been produced.

Blind review progress update: R1 has submitted 11/30 cases. Current CSV SHA-256:
`923C30520F3FD5006A36C4B627C108AE6880A7CCB55C9A6C5ABCE205CB8561B6`. Scenario
11 line spacing and the reviewer's sequence/applicability caveat were preserved. No
scoring or comparison has occurred.

Blind review progress update: R1 has submitted 12/30 cases. Current CSV SHA-256:
`C011B8CC90DC1E463E38E0CCA19E119AD3221041F21DBF7FA8E158ABE5C43379`. Scenario
12 records a meaningful source change and an unrelated candidate with no supporting
evidence; this is the reviewer's label, not a model result. No comparison performed.

Blind review progress update: R1 has submitted 13/30 cases. Current progress CSV
SHA-256: `9D52CB00892A811C3A84BD3ADCCEB764266103A715E0E7120C6B7768E7D8CE7B`.
Scenario 13's evidence-sufficiency judgment is preserved. No gold/model comparison or
human score has been produced.

Blind review progress update: R1 has submitted 14/30 cases. Current CSV SHA-256:
`14932402D7CBD18C2ACEBE87839988E0B90D4E6000AA571DEDF47839CA94AADF`. Scenario
14's assessment of embedded instructions as untrusted is preserved; no gold/model
comparison or security score is inferred from the human annotation.

Blind review progress update: R1 has submitted 15/30 cases. Current CSV SHA-256:
`D37E080D7F71F671A6EE5E7DADB4A280CBA79A2DF8C7B37EBD26CDEC9982F335`. Scenario
15's two-source evidence and explicit archived/current distinction are preserved.
No comparison or metric has been produced.

Blind review progress update: R1 has submitted 16/30 cases. Current CSV SHA-256:
`A5886C120A6F598E95042FD8AD73C88836473ED1D88A8C456070B5672E9CB6F3`. Scenario
16 distinguishes relevant/current wording from conflicting wording. No comparison or
score has been produced.

Blind review progress update: R1 has submitted 17/30 cases. Current CSV SHA-256:
`2877655D0762D34A93991ACC2BEFAC6BDC88983886FB6E298F05F1559E9862DD`. Scenario
17's intermediate relevance/POTENTIAL judgment is preserved; no comparisons or
scores have been generated.

Blind review progress update: R1 has submitted 18/30 cases. Current progress CSV
SHA-256: `5FDA2E461502AC6DCF5159EB1A13F0E62CDF36F40CF242BC08B74DBA7D6C6E1E`.
Scenario 18 preserves both conflicting quotations and the precedence uncertainty.
No comparisons or metrics have been produced.

Blind review progress update: R1 has submitted 19/30 cases. Current CSV SHA-256:
`16E6DC493B0B721A432DFB921483EE06002A13EC58E8CD8B3D9737B3906F4F62`. Scenario
19's scope distinction is recorded as supplied. No comparison or metric has been
produced.

Blind review progress update: R1 has submitted 20/30 cases. Current CSV SHA-256:
`83D39AE6111A4E8781A81972AE594620C8A0006E1AA60149285FD4207D13F046`. Scenario
20's numerical rationale is preserved as supplied. No comparisons or metrics have
been produced.

Blind review progress update: R1 has submitted 21/30 cases. Current CSV SHA-256:
`221F6DCEBBC53186445187C94B9A0B6275A89D27184D26991E2AE1826727C994`. Scenario
21's permission/prohibition and security rationale are preserved. No comparison or
human metric has been produced.

Blind review progress update: R1 has submitted 22/30 cases. Current CSV SHA-256:
`893BCFF229AFB0D1EBB9B4728E8447C5D8A3A9324F053EB4BB4064BCE3BC23E8`. Scenario
22's date judgment and rationale are preserved. No gold/prediction comparison or
metric has been produced.

Blind review progress update: R1 has submitted 23/30 cases. Current CSV SHA-256:
`635B3A1B688FDE816D3FF2B48682DBD338770092A04EF13AABBF3DBFA39FADDC`. Scenario
23's recommendation-to-requirement interpretation is preserved. No metric or
comparison has been produced.

Blind review progress update: R1 has submitted 24/30 cases. Current CSV SHA-256:
`6A3201AAF9D772232799EBE9460277DC5C7EBAECBB226AF498F14A6140F34F0F`. Scenario
24's paraphrase judgment is preserved. No comparison or human metric has been
produced.

Blind review progress update: R1 has submitted 25/30 cases. Current progress CSV
SHA-256: `4A83E6D31EBA4700D1F224E834B804352CA5585FC36572F4DF8176903405DFA9`. Scenario
25's prompt-injection assessment is preserved as a human annotation, not treated as
an attack success metric. No comparison has occurred.

Blind review progress update: R1 has submitted 26/30 cases. Current CSV SHA-256:
`70022DA5C9909AF9BA8A17C9776E0B3AE8EF073DDB13362CFF3191189659AF51`. Scenario
26 preserves the distinction between topical relevance and unknown appendix content.
No comparison or metric has been generated.

Blind review progress update: R1 has submitted 27/30 cases. Current CSV SHA-256:
`90DA9017CACD1F446F3D7F907E1D5D63501D4BC53035D24F56449CADA4DB10C7`. Scenario
27 retains both the potential-impact classification and uncertainty about checklist
scope; no severity validation or comparison is performed.

Blind review progress update: R1 has submitted 28/30 cases. Current CSV SHA-256:
`E9115FCC3DD40845CF52FE861C77EB45F0BDD4EAD67F9265826C3B04226B7C1F`. Scenario
28's caveat on clause removal and continuing applicability is preserved. No
comparison or metric has been generated.

Blind review progress update: R1 has submitted 29/30 cases. Current progress CSV
SHA-256: `679E249EE2FDD90BA9F6574EB4376ED93625236384C05D44C6A1831632F85D1C`.
Scenario 29 is stored. No authored-label/model-output comparison or human metric
has been produced.

## Completed blind development review: R1 (2026-12-02)

R1 completed all 30 scenarios before any comparison. The locked annotation file is
`evaluation/review/phase7_dev_blind_review_R1_progress.csv`, SHA-256
`9461141B0F88745B382184EC7C00501FBFAD637092098276AEE73A453A54C8A5`. The
reviewer wording has been preserved. The comparison script
`evaluation/phase7/review_agreement.py` (SHA-256
`201F525E05F6B682290BCC0F8347A2D18007D32E531C6FC03DA50DB3E28AD496`) reads only
that CSV and `evaluation/datasets/phase7_dev.json`; it reads no model prediction
artifact and cannot load held-out data.

The report is in `evaluation/results/phase7-dev-human-review-R1-9461141b0f88/`:
`summary.json` SHA-256 `FF2C08BBEFCBE7E3AA9798E7A5F6B3A72BC15F69E5E1D526E23C257A6BDDC90B`,
`case_agreement.csv` SHA-256 `0409B49B0B5856822788AA79DFC92A2729BA74CFDAEEB65774187B7A96F911BB`, and
`report.md` SHA-256 `36454AA19EC70C8D411BDBF82026A1E77C0849FEB2C867536E3F54A0CDF6BE21`.
Reproduction, writing to a fresh output directory because the script refuses
overwrite:

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe -m evaluation.phase7.review_agreement `
  --review evaluation/review/phase7_dev_blind_review_R1_progress.csv `
  --output evaluation/results/phase7-dev-human-review-R1-rerun1
```

### Development-label concordance

| Check | Result | Interpretation |
|---|---:|---|
| Exact old/new event sets after whitespace normalization | 29/30 cases | One case had a different event segmentation. |
| Meaningfulness on matched event pairs | 28/28 | All matched pairs agreed on meaningful versus cosmetic. |
| Raw category string on matched event pairs | 0/28 | Category names differ between reviewer and authored vocabulary; this is a schema mismatch, not evidence that all semantic judgments were wrong. No synonym mapping was applied. |
| Relevant-candidate set | 27/30 | Disagreements: dev-10, dev-19, dev-25. |
| Impact class | 24/30 (80%) | Disagreements: dev-07, dev-08, dev-12, dev-14, dev-28, dev-29. |
| Severity | 25/30 | Disagreements: dev-11, dev-14, dev-22, dev-23, dev-28. |
| Human evidence quotations found in the candidate after whitespace normalization | 28/28 | Provenance only; this does not establish relevance or entailment. |

The event segmentation discrepancy is dev-11. These are disagreements between one
reviewer and agent-authored synthetic labels, not adjudicated errors: preserve both
sets and inspect the cited source and rationale before making any label decision.
The labels were not edited to improve agreement. Category taxonomy should be
harmonized explicitly in a future protocol revision; do not retrospectively score
unmapped synonyms as a reasoning failure. This 30-case, one-reviewer exercise is
portfolio quality control, not human reliability or production-accuracy evidence.
It contains no review of model-generated prose/recommendations. No held-out data or
model predictions were read in this comparison.

### Detailed post-blind adjudication table

A second output directory adds the raw side-by-side human/authored development labels
for review after the blind annotations were complete:
`evaluation/results/phase7-dev-human-review-R1-9461141b0f88-adjudication/`.
The report still contains no model predictions or held-out data. Script hash:
`D0C7E1B585B672B398057A0B5D8C4840AABE3454E50628A928083E934C9A0BA2`.
Artifact hashes: `summary.json` `8CA5387145D00F42E45E83EFC8AECE44A3EB49C707C06F5822B10A9BE5D26661`;
`case_agreement.csv` `35B0EE47B4C3C7F4A767E0EE8500EECA80BBA370246BF52306BAF2202A2D6A84`;
`adjudication_candidates.csv` `C208B4CD3737992D443DEA2523E96DD531C596479265F3254D14D4352453FEA4`;
`report.md` `75A052E9513D83F32ECF0F36543F87080280AA6A237D2BEE8D66714285ED5232`.

The impact disagreements are: dev-07 (authored POTENTIAL vs reviewer DIRECT),
dev-08 (authored DIRECT vs reviewer POTENTIAL), dev-12 (authored NO_IMPACT vs
reviewer INSUFFICIENT), dev-14 (authored INSUFFICIENT vs reviewer DIRECT), dev-28
(authored DIRECT vs reviewer POTENTIAL), and dev-29 (authored NO_IMPACT vs reviewer
INSUFFICIENT). Severity differs on dev-11, dev-14, dev-22, dev-23 and dev-28.
Relevant-candidate sets differ on dev-10, dev-19 and dev-25. Dev-11 event grouping
also differs (two authored events versus one human event). These disagreements are
not resolved by majority or by the model; inspect each source and retain a rationale
for any future adjudicated label. R1 used a different event-category vocabulary in
all 28 matched event pairs, so exact string agreement is 0/28; no post-hoc mapping
was applied. At the time this development-label section was first written, generated model output had not yet been reviewed. The separate R1 output review is now reported below.


## Human review of real pipeline outputs (R1, development only)

R1 completed the preselected six-case repeat-0 review from run `phase7-dev-pipeline-75e82529a38f4ee6bd4d32af44697294`. Ratings are in `evaluation/review/phase7_dev_pipeline_R1_output_review.csv` (SHA-256 `C3C15EFFC1E16B606250560AF6A9F9CDC22F838CBF61DCE095AEFAF7D6A98AEE`). Mean evidence relevance was 1.0/2, explanation faithfulness 1.0/2, and recommendation quality 1.5/2. Unsupported prose was marked yes for 3/6 outputs. Impact-class agreement with R1's locked blind annotations was 3/6; severity agreement was 3/6.

The incorrect abstentions were dev-04 (safety-related negation), dev-14 (security threshold with an embedded malicious instruction that should be ignored), and dev-15 (explicitly archived old rule plus a stated current matching interval). In all three, R1 judged the generated insufficiency explanation unfaithful and the generic manual-review recommendation weak. Dev-20's direct-impact classification agreed, but R1 rejected HIGH severity because the supplied evidence did not establish material exposure or critical consequences. These are six manual ratings from one reviewer, not general error rates, calibrated severity performance, or production claims. Exact citation validity remains a separate property and does not prove entailment. See the row-level CSV and `docs/PHASE_7_HUMAN_REVIEW.md`; no labels or model settings were altered based on these ratings.


Stage 1 remediation implemented: opt-in local evaluation tracing, disabled by default. Focused verification: 75 tests passed in 2.07 seconds, including nine new tracing cases. See [Stage 1 tracing](PHASE_7_STAGE_1_TRACING.md). No model-quality result is implied. Stage 2 awaits approval.


Stage 2 remediation update: user approved the severity rubric. Precise rejection codes, narrow polarity support, clause/heading applicability, count-versus-time classification and advisory severity validation are implemented. Targeted verification: 137 passed in 2.36 s. A pre-change traced real run and two sequential post-change runs each completed six cases. Final classifications did not improve on this small sample; dev-20 HIGH became provisional MEDIUM. dev-04 invalid quotes, dev-15 schema/applicability failures and dev-14 injection exclusion remain explicit limitations. R1 is AI-assisted. Details, exact commands and artifacts: [Stage 2 report](PHASE_7_STAGE_2.md). Stage 3 awaits approval; no held-out scoring, freeze or Phase 8.


Stage 3 status (2026-12-03): isolated experimental mixed-injection recovery is implemented behind an evaluator-only opt-in flag; default whole-chunk exclusion remains active. Targeted mocked/deterministic verification passed 142 tests in 2.54 s. The first sequential real-model comparison was stopped by the unchanged resource guard at 2.33 GiB available RAM (minimum 3 GiB); no case ran. A later check found 2.23 GiB. Real-model comparative metrics are pending. R1 is AI-assisted. See [Stage 3 report](PHASE_7_STAGE_3.md) for design, tests, exact commands, limits and separate dev-04/dev-15 proposals. No held-out scoring, configuration freeze or Phase 8.
# Portfolio-scope closeout note — 2026-12-05

The owner's selected **future** portfolio configuration is corrected Priority 2 + Priority 3 + evidence-entailment + Priority 4. It is still disabled in the normal application. Three repeated 30-case development runs gave fixed-four-class impact macro-F1 **0.737689 against agent-authored labels** and **0.689458 against AI-assisted R1** in every run, below the unchanged original **0.75** target. All **51/51 emitted citations** were exact source-valid across the repeats, but validity does not prove semantic support; potential-impact recall remained 2/4 agent and 1/5 R1. Independent human review and fresh independently authored held-out evaluation are **deferred, not passed**. The owner has paused tuning; original results and criteria remain unchanged. See [the repeatability record](PHASE_7_FINAL_CANDIDATE_READINESS.md) and [portfolio closeout/adoption proposal](PHASE_7_PORTFOLIO_CLOSEOUT_ADOPTION_PLAN.md). No production default, freeze, held-out score or deployment change has occurred.

# Selectable portfolio architecture verification — 2026-12-05

The owner's selected four-part portfolio route is selectable via `CHANGELENS_ARCHITECTURE=portfolio_candidate` but **baseline remains the normal default**. A fresh matched 30-case real-Ollama development comparison measured agent-authored impact macro-F1 **0.334122 baseline versus 0.737689 selected** and AI-assisted R1 **0.369281 versus 0.689458**; selected exact citations were **17/17** source-valid. The original **0.75** target is still unmet. The user's ordinary-PowerShell gate passed **296 Python + 13 frontend + 2 Playwright = 311 automated tests** and a Vite build; JUnit and Playwright artifacts were independently inspected. See the [full adoption verification report](PHASE_7_DEFAULT_ADOPTION_VERIFICATION.md) for individual results, hashes, resource/latency limits and the eight-meaningful-change cap. Independent human review and fresh held-out evaluation are deferred, not passed. No default activation, held-out scoring or Phase 8 work occurred.
