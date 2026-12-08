# Phase 7 remediation: Stage 1 evaluation observability

Stage 1 only is implemented. Stage 2 requires user approval. No production reasoning, prompt, severity policy, retrieval setting, embedding model, RAM guard or citation acceptance rule was changed.

## What and why

Optional JSONL tracing records one JSON object per event. It lets an evaluator distinguish model output from the application's validated or fallback finding. Previously, a generic insufficient-evidence report concealed whether inference, citation validation or an earlier filter caused the result.

`backend/app/core/evaluation_trace.py` supplies a local writer and a ContextVar scoped to the analysis worker. The evaluator explicitly attaches the writer; normal application creation attaches none. There is no HTTP switch or production environment setting enabling it. The worker resets the context even after errors. Trace failures warn without printing document contents and do not change the analysis result. A failed trace must not be treated as complete evidence.

## Recorded events

- `analysis_start`: analysis identifier and full comparison records.
- `retrieval`: query, ranked returned hits, original text, identifiers, similarity and offsets.
- `candidate`: correlation between change and candidate before generation.
- `prompt_payload`: exact Ollama request, system/user messages, schema and generation options.
- `raw_llm_response`: decoded Ollama envelope, including raw message content before schema validation. Malformed structured message content is retained; transport failures or undecodable/oversized envelopes rejected earlier are not captured as raw responses.
- `citation_selection`: parsed model fields including evidence and change quotations.
- `validator_rejection`: diagnostic code for the existing rejection branch.
- `application_fallback`: application-generated reason, distinct from model text.
- `application_report`: final validated report, not raw LLM prose.
- `analysis_end`: worker trace context closure; this alone does not prove successful analysis.

Each event has schema version and sequence number. Reports remain unchanged. Existing citation checks still reject the same inputs and retain the same public messages. Diagnostic codes distinguish missing chunks, short quotations, non-exact quotations, unavailable sources, ownership, metadata, source integrity, inactive indexes, change integrity, invented IDs, change quotes, instruction content, historical applicability and unsupported numbers. These are tracing diagnostics, not Stage 2 policy changes.

## Usage and safety

Run from ordinary PowerShell at the project root, only with synthetic development data:

```powershell
Set-Location 'D:\Python\changelen-ai'
.\.venv\Scripts\python.exe -m evaluation.phase7.run pipeline --split dev --repeats 1 --chunk-tokens 400 --overlap 40 --trace
```

This is a real sequential pipeline experiment (not run during Stage 1). Allow roughly 1-3 minutes for six cases, subject to current model loading/hardware. Existing preflight guards require at least 3 GiB available RAM with qualifying GPU headroom or 5 GiB for CPU fallback; the existing evaluator resource check also applies. Close competing memory-intensive workloads. No downloads or dependency changes are required. Tracing adds local disk I/O and can slightly affect timings; compare trace-enabled latency only with equivalently traced runs.

Results use a fresh `evaluation/results/phase7-dev-pipeline-<uuid>/` directory. Trace files are under `.cache/phase7/<run>/<case>-<repeat>/evaluation-traces/trace-<uuid>.jsonl`. Each case's result records the trace path and failure flag. Omitting `--trace` disables tracing. The CLI restricts it to development pipeline evaluation.

Traces contain complete synthetic source text, prompts and raw model content. They are not redacted, encrypted, or independently trustworthy. Do not use confidential documents or upload traces externally. They are under the already git-ignored `.cache/` tree and are never served by a new API. Existing results and locked annotations are preserved. If a trace cannot be written, inspect the warning and `evaluation_trace.failed`; rerun to a new result directory after resolving disk permissions or space. Do not infer a clean validation outcome from an incomplete trace.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests/test_impact.py evaluation/tests/test_phase7.py -q -p no:cacheprovider --junitxml=.cache/verification/phase7-stage1-tracing.xml
```

Actual result: 75 passed in 2.07 seconds (54 impact tests, including nine new tracing cases, plus 21 evaluator tests). JUnit: `.cache/verification/phase7-stage1-tracing.xml`. Inference in these tests is mocked; this is not a model-quality measurement. Coverage includes disabled tracing, unchanged findings with enabled tracing, exact request/response capture, invalid structured content, distinct citation rejection codes, pre-inference injection exclusion, write failure, unique files, and worker-context cleanup. Initial run encountered Windows pytest temporary-directory setup permissions; trace tests now use fresh UUID workspace directories under `.cache/evaluation-trace-tests/` and retain artifacts. No permissions were relaxed.

## Review provenance and next gate

R1 was an AI-assisted reviewer. Earlier descriptions implying independent human validation are incorrect. Preserve the submitted ratings as AI-assisted development feedback, not independent ground truth. The reviewed generic fallback text was generated by the application; it cannot establish what the raw model originally said. Stage 1 tracing makes that distinction inspectable in future runs.

Stage 2 polarity, historical applicability, deadline and severity improvements remain unimplemented pending approval. Experimental injection recovery, real development comparison runs, configuration freeze, held-out scoring and Phase 8 have not been performed.
