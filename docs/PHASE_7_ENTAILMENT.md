# Phase 7 — opt-in evidence support correction

**Later acceptance update (2026-12-05):** The user accepted corrected Priority 2 + 3 as the leading experiment, still disabled by default. Their ordinary-PowerShell regression gate is verified by local JUnit (**273/273 Python**, zero errors/failures/skips) and Playwright JSON (**2/2 E2E**); they reported 13/13 frontend units and a successful build, for **288 reported passing automated tests**. This supersedes the post-change manual-gate warning below. The subsequent opt-in Priority 4 comparison is reported separately in [Priority 4](PHASE_7_PRIORITY_4.md); neither experiment is a production default.

**Pre-run protocol (2026-12-04):** Compare three fresh, matched, sequential real-Llama configurations on the same 30 authorized development cases: Priority 2 alone; the original Priority 2 + Priority 3 combination; and that combination with the new evidence support gate. All use one repeat, 400/40 chunks, semantic retrieval, the baseline prompt for full generations, llama3.2:3b, 4096 context, temperature 0, seed 42, unchanged validators and resource guards. The gate is permitted only when both experimental architecture flags are on. The production default and all earlier experimental defaults remain off. No held-out dataset is accessed.

## What, why, how and where

**What:** An opt-in clause-level support check distinguishes a passage that merely concerns the same topic from one that explicitly supports a potential impact review. **Why:** Exact citations for the earlier delegated-authority and unavailable-reference cases were valid, but those passages left essential facts unknown. Their `POTENTIAL_IMPACT` findings were unsupported against both label streams. **How:** After exact citation, workspace, active-version, historical and instruction checks, the gate permits a potential finding only for a verified active former requirement, an explicit omission of a changed feature, or a usable cross-reference to the changed obligation. Unidentified authority, unavailable content, conditional obligations and mere topic overlap abstain. It does not add a model call and it does not assert that lexical matching proves general semantic entailment. **Where:** `backend/app/validation/entailment.py` contains the narrow support rule; `backend/app/validation/evidence.py` invokes it only after all existing verification; `backend/app/services/impact.py` supplies the opt-in flag; `evaluation/phase7/run.py` restricts it to a traced full development run of the combined architecture.

**Alternative:** A second Llama entailment call might reason more broadly, but adds inference latency and another unverified model decision. A broad keyword threshold would be cheaper but could turn topical overlap into unsupported findings. **Trade-off:** The narrow rule may abstain on genuine indirect relationships expressed without an explicit omission or reference. Accepted potential findings still require human review; citations and rule matches are not calibrated probabilities or proof of all downstream consequences. **Learning/interview explanation:** “I kept exact provenance validation, then added a separate support gate. A valid quote that says a referenced appendix is unavailable cannot establish what the appendix requires. An explicit missing field in a relevant form can justify a potential review flag. I measured both false positives and lost true positives before recommending adoption.”

## Frozen development criteria

The primary comparison is fixed-four-class macro-F1 against **agent-authored** labels and separately against **AI-assisted R1**. Also report four-class matrices and per-class precision/recall/F1; potential recall; unsupported positives (a predicted direct/potential class where the reference is no impact/insufficient); false abstentions; exact citation validity and source offsets; quote-overlap relevance proxies; rejection codes; severity agreement; model attempts; median/p95 latency; RAM and available VRAM snapshots; and every changed case. A zero observed unsupported-positive count is the first safety aim. Retain or improve potential recall relative to the original combination. Aim for 0.65 macro-F1 while preserving the original 0.75 acceptance target. One synthetic 30-case repeat cannot prove general safety, production accuracy or independent human validation. No production adoption follows automatically from this experiment.

Run three ten-case process batches per configuration under the existing disk/RAM and Ollama model/VRAM guards. If a batch fails, retain its artifact and rerun the entire ten-case range in a fresh directory; never merge incomplete segments. `evaluation.phase7.entailment_summary` will reject incomplete coverage, mismatched flags, changed source hashes and invalid stored-source citation offsets before creating JSON and CSV summaries. Inference remains sequential and local. No model download, lock change, held-out scoring, configuration freeze, Priority 4 or Phase 8 is part of this work.

## Completed matched development evaluation (2026-12-04)

All nine sequential ten-case batches completed, covering each of the 30 development cases once per configuration. The audit checked identical dataset and evaluated source hashes, configuration flags, all 90 traces, and original stored-chunk quotation offsets. The machine-readable [summary](../evaluation/results/phase7-entailment-gate/summary.json), [per-case results](../evaluation/results/phase7-entailment-gate/cases.csv), and [case changes](../evaluation/results/phase7-entailment-gate/case_changes.csv) preserve source result paths and SHA-256 values. The original Priority 2 and Priority 3 results remain untouched. These are fresh matched runs; model output from older runs must not be attributed to this run.

| Configuration | Agent accuracy / macro-F1 | AI-assisted R1 accuracy / macro-F1 | Agent potential recall | R1 potential recall | Unsupported positives, both streams | False abstentions, agent / R1 | Valid source citations |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Priority 2 | 0.600 / 0.466 | 0.633 / 0.508 | 0/4 | 0/5 | 0 | 12 / 11 | 11/11 |
| Original Priority 2 + 3 | 0.633 / 0.589 | 0.633 / 0.567 | 2/4 | 1/5 | 2 | 8 / 7 | 20/20 |
| Combined with support gate | **0.700 / 0.676** | **0.700 / 0.623** | **2/4** | **1/5** | **0 observed** | 8 / 7 | **18/18** |

The corrected combination clears the 0.65 **agent-authored** progress milestone, but misses 0.65 against AI-assisted R1 and the original 0.75 target against both. It does not establish general production accuracy. Zero unsupported positives is an observation on 30 synthetic cases, not a general security guarantee. R1 is AI-assisted, not independent human review.

### Four-class confusion matrices

Rows are reference classes; columns are predicted **DIRECT / POTENTIAL / NO / INSUFFICIENT**, in that order. Fixed-four-class macro-F1 counts a missing class as F1 zero.

| Configuration and label stream | Direct row | Potential row | No-impact row | Insufficient row |
| --- | --- | --- | --- | --- |
| Priority 2, agent | 10/0/0/2 | 0/0/0/4 | 0/0/3/6 | 0/0/0/5 |
| Original combined, agent | 10/0/0/2 | 0/2/1/1 | 0/0/4/5 | 0/2/0/3 |
| Corrected combined, agent | 10/0/0/2 | 0/2/1/1 | 0/0/4/5 | 0/0/0/5 |
| Priority 2, R1 | 10/0/0/2 | 0/0/0/5 | 0/0/3/4 | 0/0/0/6 |
| Original combined, R1 | 10/1/0/1 | 0/1/1/3 | 0/0/4/3 | 0/2/0/4 |
| Corrected combined, R1 | 10/1/0/1 | 0/1/1/3 | 0/0/4/3 | 0/0/0/6 |

### Per-class precision / recall / F1

`—` means the system made no predictions for the class, so precision is undefined; F1 is zero.

| Configuration and label stream | Direct | Potential | No impact | Insufficient |
| --- | --- | --- | --- | --- |
| Priority 2, agent | 1.000/.833/.909 | —/0/0 | 1.000/.333/.500 | .294/1.000/.455 |
| Original combined, agent | 1.000/.833/.909 | .500/.500/.500 | .800/.444/.571 | .273/.600/.375 |
| Corrected combined, agent | 1.000/.833/.909 | 1.000/.500/.667 | .800/.444/.571 | .385/1.000/.556 |
| Priority 2, R1 | 1.000/.833/.909 | —/0/0 | 1.000/.429/.600 | .353/1.000/.522 |
| Original combined, R1 | 1.000/.833/.909 | .250/.200/.222 | .800/.571/.667 | .364/.667/.471 |
| Corrected combined, R1 | 1.000/.833/.909 | .500/.200/.286 | .800/.571/.667 | .462/1.000/.632 |

The only final classifications changed by the gate were **dev-13 and dev-26**, from unsupported potential impact to insufficient evidence, agreeing with both existing label streams. No final case regressed relative to the original combined run. The staged combination's supported potential findings **dev-07 and dev-27** remained potential; dev-11 remains a potential-to-no-impact miss against both streams. The gate cannot repair other false abstentions or broader semantic reasoning. The validator issued `potential_entailment_unverified` twice. There were no citation or schema rejection codes in either staged combined run; the separate full-generation Priority 2 run had six `citation_quote_not_exact` rejections. Staged classification returned schema-valid responses on 13/13 attempts in each combined run; Priority 2 full generation was schema-valid on 6/18 attempts. This does not establish that the generated class was correct.

| Case | Priority 2 | Original combination | Corrected combination | Reading against existing labels |
| --- | --- | --- | --- | --- |
| dev-07 | Insufficient | Potential | Potential | Improved against agent label; R1 calls direct |
| dev-11 | Insufficient | No impact | No impact | Still wrong against both potential labels |
| dev-13 | Insufficient | Potential | Insufficient | Corrected unsupported positive against both |
| dev-19 | Insufficient | No impact | No impact | Improved against both no-impact labels |
| dev-26 | Insufficient | Potential | Insufficient | Corrected unsupported positive against both |
| dev-27 | Insufficient | Potential | Potential | Improved against both potential labels |

Every other case had the same final class in all three fresh runs. The staged path uses a strict one-field model response and a 96-token output bound, while the full-generation Priority 2 path uses the existing 384-token bound; these are architecture-specific compatible settings rather than identical output schemas. Both combined configurations use exactly the same staged settings, so the two gate-driven changes are directly comparable.

### Timing, resources and evidence quality

| Configuration | Median / p95 workflow seconds (n=30) | Median / p95 analysis seconds | Minimum sampled available RAM | Maximum process peak RSS | Agent quote-overlap proxy | R1 quote-overlap proxy |
| --- | --- | --- | --- | --- | --- | --- |
| Priority 2 | 9.243 / 19.239 | 1.429 / 18.214 | 2.71 GiB | 745 MiB | 10/11 | 11/11 |
| Original combined | 2.198 / 11.494 | 1.388 / 9.846 | 2.81 GiB | 747 MiB | 14/20 | 20/20 |
| Corrected combined | 2.254 / 12.961 | 1.402 / 10.019 | 3.00 GiB | 748 MiB | 14/18 | 18/18 |

The corrected median workflow time was 0.056 seconds higher and p95 1.466 seconds higher than the original combination in this single sequential run. Background load and model lifecycle vary, so this is **not** a stable latency estimate or evidence of a material slowdown. The check adds no LLM call. All 90 case-end GPU snapshots reported about 203 MiB in use on a 4 GiB RTX 3050 after unloading; they do **not** measure peak inference VRAM. Startup RAM passed the existing guard for every batch; later sampled free RAM may be lower. Peak RSS is the evaluator process, not total Ollama plus OS memory. Exact citation validity was 100% for emitted citations, but quote overlap is only a mechanical relevance proxy and template wording is not proof of explanation faithfulness. Independent semantic review remains required.

Severity agreement across all 30 cases was **20/30 agent and 21/30 R1** for Priority 2; **19/30 agent and 20/30 R1** for the original combination; and **21/30 agent and 22/30 R1** for the corrected combination. This includes `NOT_APPLICABLE` abstentions, so it must not be read as severity accuracy among only positive findings. In each run, Priority 2 routed **11** candidate decisions deterministically, **18** to Llama, and **2** to rule-based insufficiency; these route events can overlap per case. Each combined run selected **13** clauses for staged classification and abstained at that selection stage on **5**. The correction reviewed four potential findings, supported two and rejected two. No extra model inference was introduced by the gate.

### Regression evidence and decision gate

The new generalized positive, negative, boundary, adversarial and service tests passed in the focused **190/190** backend/evaluator run. Frontend units passed **13/13** in this workspace. The attempted full Python run recorded **249 passes and 24 pytest temporary-directory setup errors** caused by sandbox access denial, not assertion failures. The attempted Vite build and Playwright E2E each stopped at process `spawn EPERM` under the sandbox; neither is a successful new gate. Before this correction, the user's ordinary PowerShell Priority 3 gate passed: the inspected JUnit artifact `.cache/verification/phase7-priority3-manual.xml` has **259 tests, zero errors/failures/skips, 7.844 seconds**; inspected Playwright `results.json` has **2 expected, zero unexpected**, 38.087 seconds. The user's 13/13 frontend and successful build report is consistent with built files timestamped 2026-12-04 16:14, but no separate build log was found. These earlier artifacts do not verify the new backend correction.

For an ordinary PowerShell regression gate after this correction, run from the repository root:

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests evaluation/tests -q -p no:cacheprovider --junitxml .cache/verification/phase7-entailment-manual.xml
cd frontend
npm test
npm run build
npm run test:e2e
```

Expected Python count is **273** (prior 259 plus 14 new tests). The E2E test exercises the unchanged production defaults and real Ollama, and requires the existing localhost services, synthetic fixtures, model and RAM guards as configured by Playwright. Run the commands sequentially with at least 3 GiB available RAM (4 GiB preferred), free local disk, and `ollama list` working. If pytest reports temp-folder access denial or esbuild reports `spawn EPERM` in a restricted runner, rerun in ordinary PowerShell; do not count the restricted attempt as a pass. Keep results local and do not use confidential documents.

**Current recommendation:** The opt-in correction has promising development evidence and preserves the two recovered potential findings. Keep it disabled until the user reviews this comparison and the post-change full regression gate. Production defaults, locks, labels and all prior artifacts are unchanged. The original 0.75 impact macro-F1 target, independent human review and replacement held-out dataset remain open; no held-out data was accessed or scored, and no configuration was frozen.
