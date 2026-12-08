# Phase 7 controlled local model comparison — development results

**Completed 2026-12-03. Decision gate:** Do **not** replace the production `llama3.2:3b` default with `qwen3:4b-instruct-2507-q4_K_M` on this evidence. No experimental feature was enabled. The original impact macro-F1 target of **0.75** remains unmet. These are development results from 30 synthetic cases and one repeat, not production accuracy or independent human validation. R1 is an **AI-assisted reviewer**.

## What, why, how and where

**What:** A model-only comparison of the installed Llama 3.2 3B Q4_K_M and Qwen3 4B Instruct-2507 Q4_K_M. **Why:** Test whether the model alone explains low impact classification quality. **How:** The evaluator selected each model for a separate full development run; cases, source fixtures, 400/40 chunking, CPU embedding model, semantic retrieval, baseline prompt, strict `ModelFinding` schema, `num_ctx=4096`, `num_predict=384`, temperature 0, seed 42, `keep_alive=0`, exact citation, applicability, injection and RAM guards were matched. All opt-in experiments were off. Three ten-case batches ran sequentially for Llama, then three for Qwen. **Where:** `evaluation/phase7/run.py` and `pipeline.py` have an evaluation-only model selector; production `Settings.ollama_model` is still Llama. The model card's Apache 2.0 license is recorded accurately in `backend/app/intelligence/ollama.py`.

**Alternative:** Change the prompt or classification/evidence architecture, but that would confound a model-only test and was not authorized here. **Trade-off:** Qwen's 2.5 GB file and inference took more time; output-schema compliance improved, while final accepted impact quality fell. **Learning:** A well-formed model response is distinct from an exact, authorized citation and a correct impact relationship. **Interview example:** “I held the pipeline fixed, compared two local quantized models on the same development cases, and rejected a model swap when higher schema compliance came with more citation rejections, abstentions and latency.”

## Compatibility and smoke check

`ollama list` showed both installed models. The Qwen digest was `0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0`, Q4_K_M, 4.0B, Apache 2.0; Llama's digest was `a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72`. The existing 3 GiB model-file preflight admitted Qwen. The synthetic [local smoke artifact](../.cache/verification/qwen3-model-smoke.json) records a strict-schema-valid, complete response with no `message.thinking` field or `<think>` block. This matches [Qwen's non-thinking Instruct-2507 model card](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507), although `ollama show` advertises the family-level “thinking” capability. No `think` option or other model-specific generation setting was needed. A single smoke response does not prove all outputs will be valid; it requested unsupported HIGH severity, which normal validation must assess.

The smoke request used GPU mode (`num_gpu=-1`); `ollama ps` observed Qwen loaded with 2,344,636,907 bytes in VRAM. Sampled GPU memory used peaked at 2,414 MiB and returned to 97 MiB after unloading. Wall latency was 10.657 s including 3.772 s Ollama load and 6.255 s generation. These are one-request observations, not sustained peaks or a speed benchmark. The application kept the 4096-token context despite the larger context advertised by the model.

## Provenance and matched design

Six result files are preserved and hashed in [summary.json](../evaluation/results/phase7-model-comparison/summary.json). All six have status `completed`, ten unique ordered cases each, no pipeline errors, identical development dataset SHA-256 `e3fe72f34df61981c4f4abbb6afd42a064361d67859006872f3e629dd9abf2a8`, identical evaluator and inference code hashes, and matched settings except model name. `evaluation/phase7/model_comparison_summary.py` checked 60 complete, sequence-numbered local traces and re-read every emitted citation from read-only original SQLite chunk and passage text, offsets and metadata. [Diagnostics](../evaluation/results/phase7-model-comparison/diagnostics.json) and [per-case changes](../evaluation/results/phase7-model-comparison/case_changes.csv) preserve failures and raw-versus-final distinctions. The locked R1 CSV SHA-256 was `9461141b0f88745b382184ec7c00501fbfad637092098276aee73a453a54c8a5`.

Six labels differ between agent-authored and AI-assisted R1 streams: dev-07, 08, 12, 14, 28 and 29. Neither stream was edited. Agent and R1 agreement below are reported separately. The earlier Phase 7 baseline and Priority 1 artifacts are historical comparisons, not substitutes for this fresh matched baseline.

## Measured final classification quality

Fixed-four-class macro-F1 is the mean of the four class F1 scores, including zero for a missed class. Classification agreement is exact matches / 30. “False abstention” means a final `INSUFFICIENT_EVIDENCE` when that label stream expected another class. “Unsupported positive” means a final direct/potential finding where that label stream expected no impact/insufficient evidence; it is a label-based screen, not a full human faithfulness judgment.

| Measure | Fresh Llama | Qwen3 4B |
|---|---:|---:|
| Agent-authored accuracy / macro-F1 | 12/30 / **0.334** | 8/30 / **0.210** |
| AI-assisted R1 accuracy / macro-F1 | 13/30 / **0.369** | 9/30 / **0.243** |
| Agent / R1 potential-impact recall | 0/4 / 0/5 | 0/4 / 0/5 |
| Final insufficient-evidence findings | 21/30 | 26/30 |
| False abstentions, agent / R1 | 16 / 15 | 21 / 20 |
| Unsupported positives, agent / R1 | 1 / 1 | 1 / 1 |
| Raw strict-schema-valid attempts | 16/31 (51.6%) | 28/31 (90.3%) |
| Exact source-provenance-valid accepted citations | 7/7 | 2/2 |
| Agent / R1 severity agreement | 18/30 / 18/30 | 13/30 / 13/30 |
| Workflow median / p95, 30 cases | 9.848 / 24.004 s | 15.448 / 34.078 s |
| Analysis median / p95, 30 cases | 9.058 / 16.840 s | 14.616 / 26.457 s |
| Lowest case-end available RAM snapshot | 3.135 GiB | 2.764 GiB |
| Minimum model-preflight available RAM | 3.984 GiB | 4.231 GiB |
| Highest evaluator-process lifetime RSS | 746.5 MiB | 750.4 MiB |
| Sampled GPU memory used peak | 2,422 MiB / 255 samples | 2,424 MiB / 425 samples |

Qwen's workflow median was **56.9% longer** and p95 **42.0% longer** in this single sequential run. Background memory load and order differ; do not interpret this as a stable model-only latency ratio. Case-end RAM can dip below the preflight threshold after inference without bypassing the preflight: every model-used case passed the unchanged 3 GiB GPU RAM guard at admission. All 26 model-used cases per model selected GPU mode (`num_gpu=-1`); four cases had no model call. GPU sampling at roughly one-second intervals is not a continuous peak, and process RSS excludes Ollama's separate process. No CPU fallback was exercised.

### Four-class confusion matrices

Rows are reference labels; columns are final predictions in order **D** direct, **P** potential, **N** no impact, **I** insufficient. No case ended as `ERROR`.

| Agent-authored, Llama | D | P | N | I |
|---|---:|---:|---:|---:|
| D | 5 | 1 | 0 | 6 |
| P | 0 | 0 | 0 | 4 |
| N | 0 | 1 | 2 | 6 |
| I | 0 | 0 | 0 | 5 |

| Agent-authored, Qwen | D | P | N | I |
|---|---:|---:|---:|---:|
| D | 1 | 0 | 0 | 11 |
| P | 0 | 0 | 0 | 4 |
| N | 0 | 1 | 2 | 6 |
| I | 0 | 0 | 0 | 5 |

| AI-assisted R1, Llama | D | P | N | I |
|---|---:|---:|---:|---:|
| D | 5 | 1 | 0 | 6 |
| P | 0 | 0 | 0 | 5 |
| N | 0 | 1 | 2 | 4 |
| I | 0 | 0 | 0 | 6 |

| AI-assisted R1, Qwen | D | P | N | I |
|---|---:|---:|---:|---:|
| D | 1 | 0 | 0 | 11 |
| P | 0 | 0 | 0 | 5 |
| N | 0 | 1 | 2 | 4 |
| I | 0 | 0 | 0 | 6 |

| Class | Llama agent P/R/F1 | Qwen agent P/R/F1 | Llama R1 P/R/F1 | Qwen R1 P/R/F1 |
|---|---|---|---|---|
| Direct | 1.000 / 0.417 / 0.588 | 1.000 / 0.083 / 0.154 | 1.000 / 0.417 / 0.588 | 1.000 / 0.083 / 0.154 |
| Potential | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| No impact | 1.000 / 0.222 / 0.364 | 1.000 / 0.222 / 0.364 | 1.000 / 0.286 / 0.444 | 1.000 / 0.286 / 0.444 |
| Insufficient | 0.238 / 1.000 / 0.385 | 0.192 / 1.000 / 0.323 | 0.286 / 1.000 / 0.444 | 0.231 / 1.000 / 0.375 |

Precision 1.000 for direct/no-impact reflects very few accepted predictions, **not** broad reliability. Potential-impact recall remains zero for both models.

## Failure and security analysis

Qwen's 31 raw attempts included 18 `DIRECT_IMPACT`, 11 `NO_IMPACT`, one `INSUFFICIENT_EVIDENCE` and one malformed JSON response. Yet only one direct and one potential finding survived final validation. Qwen received **17 `citation_id` rejections** and **8 `change_quote` rejections** across candidate attempts, plus one `no_impact_conflict` fallback. In dev-01 the raw class was correct but the copied 64-character chunk ID differed from the retrieved ID, so the validator correctly abstained. The three Qwen structured-output failures were two class/severity conflicts (`DIRECT_IMPACT/NOT_APPLICABLE`, dev-03 and dev-15) and one response truncated at the generation limit (dev-13); the truncated JSON was not passed to schema validation. Llama had six `citation_quote_not_exact` and three `severity_high_unsupported` rejections; many other Llama fallbacks came from schema-invalid responses. Rejection counts are candidate attempts and must not be added directly to 30 case outcomes.

The default fail-closed injection screen excluded instruction-like candidate passages in dev-14 and dev-25 **before a prompt was sent**, for both models. Dev-14 remains a disagreement: agent-authored label is insufficient evidence under the conservative security rule; AI-assisted R1 labeled direct impact after ignoring the injection. Neither label was changed. This two-case observation does not establish general prompt-injection resistance. No retrieval query with a meaningful change had zero hits, so an empty retrieval result does not explain the observed abstentions. Retrieval relevance and completeness remain bounded by top-K and are not proven by these runs.

Every emitted citation passed exact stored-source and offset validation, but this is conditional on only 7 Llama and 2 Qwen citations. The agent-authored evidence-overlap proxy was 6/7 for Llama and 1/2 for Qwen; the shared dev-16 potential finding is source-valid yet conflicts with both streams' `NO_IMPACT` label. AI-assisted R1 quote-overlap was 7/7 and 2/2, which also does **not** prove the impact classification. No independent human faithfulness review was performed for this comparison.

Against **both** label streams, Qwen improved **zero** cases and regressed on dev-01, dev-02, dev-20 and dev-30: all four were correct Llama direct findings but Qwen abstained. Dev-03 changed from wrong Llama potential to wrong Qwen insufficient. The other 25 final predictions were unchanged. The [case changes CSV](../evaluation/results/phase7-model-comparison/case_changes.csv) records all 30, raw classes and rejection codes. Qwen's higher schema compliance therefore did not translate into more accepted, supported relationships. Exact citation validation and conservative security behavior were preserved.

## Decision and limits

The measured evidence **does not support Qwen replacement** under the unchanged architecture. It supports retaining Llama while treating model output formatting, source-ID selection, change quotation and impact relationship reasoning as separate bottlenecks for future approval decisions. This experiment alone cannot prove that architectural changes will meet 0.75; no such changes are implemented or authorized here. The result is sensitive to one run, 30 synthetic cases, label disagreement, evaluation-fixture wording and background load. Independent human review and a replacement sealed held-out dataset remain required. No default adoption, held-out scoring, configuration freeze, other priority or Phase 8 work occurred.

Targeted backend/evaluator regression after these evaluation changes: **143/143 passed**. The earlier ordinary-PowerShell 225 Python, 13 frontend unit, successful Vite build and 2 Playwright passes remain the available full regression evidence; no frontend or production behavior was changed in this comparison.
