# Phase 7 local model comparison — development gate

**Latest outcome (2026-12-03):** Manual Qwen installation succeeded and the full matched 30-case development comparison completed. [Read the measured report](PHASE_7_MODEL_COMPARISON_REPORT.md) and [machine-readable summary](../evaluation/results/phase7-model-comparison/summary.json). Qwen yielded lower agent-authored macro-F1 (0.210 versus fresh Llama 0.334), more abstentions (26 versus 21), and longer median workflow time (15.448 versus 9.848 s). No default adoption is supported. The download blocker below is historical.

**Historical status (earlier 2026-12-03):** The assistant's Qwen download was blocked before inference. The user later installed the model and the full comparison above completed. No production model change is approved. Priority 1, span selection, schema retry and injection recovery remain disabled by default. No held-out data was opened or scored. The original 0.75 impact macro-F1 target remains in force.

## Why this experiment is isolated

**What:** Compare the installed `llama3.2:3b` against `qwen3:4b-instruct-2507-q4_K_M` through the same full 30-case development pipeline. **Why:** The retained Llama configuration has low impact macro-F1; model reasoning may be a bottleneck. **How:** `evaluation/phase7/run.py` exposes a development-only `--evaluation-model` choice, which `evaluation/phase7/pipeline.py` passes to a per-case `Settings` object. The production `Settings.ollama_model` default remains Llama. Chunking 400/40, CPU embeddings, semantic retrieval, baseline prompt, exact citation and applicability validators, security filtering, generation options, RAM guard, 3 GiB model-file cap and sequential execution are unchanged. **Where:** Local evaluation runner only.

The alternative is to keep Llama and change the impact pipeline architecture, but that would confound a model-only comparison. The trade-off of using a 4B model is greater model storage and possibly more RAM, VRAM or latency. This experiment teaches controlled variable isolation: if the output improves under matched inputs and validators, the model is a plausible contributor, though one run cannot establish general performance. In an interview, describe the matched run, both label streams, resource guards and unchanged acceptance target.

## Model selection and resources

Ollama's [Qwen3 tag listing](https://ollama.com/library/qwen3/tags) identifies `qwen3:4b-instruct-2507-q4_K_M` as a 2.5 GB Q4_K_M tag, within the application's existing 3 GiB model-file guard. The [specific Ollama model card](https://ollama.com/library/qwen3%3A4b-instruct-2507-q4_K_M) states Apache 2.0. [Qwen's model card](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) says this Instruct-2507 variant supports non-thinking mode only, so no model-specific thinking setting is proposed; the local structured-output and `message.thinking` behavior still require a successful smoke check. Ollama [supports JSON-schema constrained output](https://ollama.com/blog/structured-outputs) and [separates thinking from final content](https://ollama.com/blog/thinking), but these features do not guarantee valid or correct findings.

At inspection, only `llama3.2:3b` was installed (2.0 GB); Qwen was not installed. Free disk was 166.94 GiB, available RAM 4.40 GiB and free VRAM 3,787 MiB on the RTX 3050 4 GB. The existing inference guard requires at least 3 GiB free RAM with at least 2,800 MiB free VRAM, otherwise 5 GiB free RAM for CPU fallback. An evaluator snapshot is not an inference peak. Qwen compatibility, actual model-file size, quantization, output compliance and loaded VRAM use cannot be asserted until installation and inference complete.

### Observed download blocker

The authorized `ollama pull qwen3:4b-instruct-2507-q4_K_M` was attempted three times sequentially. Each ended with a DNS error resolving `dd20bb891979d25aebc8bec07b2b3bbc.r2.cloudflarestorage.com` for the model blob. The first and later attempts transferred partial data but Ollama never completed model registration. Local `Resolve-DnsName` later returned A records, so the exact network cause is unconfirmed. Logs from attempts two and three are `.cache/verification/qwen3-pull-retry.log` and `.cache/verification/qwen3-pull-third.log`. `ollama list` afterward still showed only `llama3.2:3b`, and `ollama ps` showed no model loaded. No guard was bypassed and no alternate model was downloaded.

Because Qwen is unavailable, there are **no fresh Llama or Qwen 30-case inference results** and no model-comparison accuracy, latency, RAM or VRAM metrics to report. Running Llama alone would not establish a matched replacement comparison. `evaluation/phase7/model_comparison_summary.py` is prepared but has not produced a comparison result. The opt-in selector and model metadata fix passed 143 targeted backend/evaluator tests; these mocked and deterministic tests do not verify Qwen's real structured output or reasoning. Its model-file size and non-thinking behavior remain claims from the official model card until local inspection.

### Manual action required to resume

**Action:** In an ordinary PowerShell window with Ollama running, retry the same authorized tag and send back the final `ollama list` output. **Reason:** The assistant's three pulls failed on the model blob DNS path. **Safety:** About 2.5 GB of local model storage and network transfer; no paid service or external document upload. The existing Llama remains installed. Use a trusted network and the standard Ollama registry; do not disable RAM/model-size safeguards or install 8B. **Location:** Any PowerShell directory on the laptop.

```powershell
ollama pull qwen3:4b-instruct-2507-q4_K_M
ollama list
ollama show qwen3:4b-instruct-2507-q4_K_M
```

**Expected:** Pull finishes successfully; `ollama list` shows both Llama and Qwen, and `ollama show` reports Q4_K_M. **Troubleshooting:** If the same DNS lookup fails, retry later or on a stable trusted connection and capture the exact final error. Do not remove Llama or manually alter Ollama blobs. **Confirmation:** Supply the final command outputs, especially exact tag, size, digest if shown, quantization and any error. Once installed, run the local schema/thinking smoke check and both full development evaluations sequentially under the unchanged guards. Keep the result paths separate from all earlier runs.

## Verified regression gate

The ordinary-PowerShell JUnit `.cache/verification/phase7-priority1-manual.xml` contains 225 tests, zero failures, errors or skips and 7.559 seconds. SHA-256: `5e21025369e309c74b712af59c6e77a3d5e2421497d900d47922a532fe1f19d9`. Frontend unit 13/13 and Vite success are user-reported. The generated build files were inspected: `frontend/dist/index.html` SHA-256 `1be529518e43bd6a68f4177ae1f4511f941c9fd4a748b01652806f491d2bee44`; CSS `b6a530dc387a293c91c1fb57ab1506808465a46e2e61d52b8e6db9eee832e565`; JS `f3219b0f37bffe097d2e07ba5187adf0cd6483c56fbbccf7fa01cbe36c9a4161`. Playwright `.cache/frontend-e2e/df55d0ff-238d-454f-adde-6cfec3a938f2/results.json` records two expected passes, zero unexpected, 63.100 seconds; SHA-256 `a6aec91bbefe8344f726d06a4aa28700f33953a701ae17e3c1f988a1564da26c`.

## Evaluation protocol

Use one repeat per development case and three ten-case batches per model in original case order. Run all six batches sequentially, with the existing resource preflight. Enable local traces to inspect prompt, raw responses, application fallbacks and exact citation offsets. Match all settings except the model tag. Summarize 30 unique cases for each model using `evaluation/phase7/model_comparison_summary.py`; this verifies run status, case order, dataset hash, disabled experimental flags, trace sequence and emitted citations against read-only original SQLite passages and chunks. AI-assisted R1 is a second, locked label stream, **not** independent human review. The original Phase 7 results remain untouched.

Measure fixed-four-class macro-F1, accuracy, confusion matrices, per-class metrics, potential-impact recall, valid raw schema responses, false abstentions, unsupported positive findings, exact citation validity, advisory severity agreement, median/p95 workflow and analysis latency, case outcomes, and available RAM/process RSS/GPU snapshots. Resource snapshots do not measure inference peaks. A valid citation proves source identity, not semantic relevance. Thirty synthetic cases and one inference repeat do not establish production accuracy or statistical superiority.
