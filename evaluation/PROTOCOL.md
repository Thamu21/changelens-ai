# Phase 7 protocol v1 — specified before experiments

This protocol and the two JSON datasets are frozen by SHA-256 in every result.
Labels are manually authored by the coding agent, independently of predictions;
they are **not independently human-adjudicated**. No model labels its own answers.
Human severity, relevance and recommendation adjudication remains a separate gate.
Both splits share phenomenon families; entity/domain details differ. They are not
statistically independent samples of real customer documents.

## Splits and experiment order

1. Validate dataset structure, disjoint IDs/texts, labels and metric unit tests.
2. Run development baselines: deterministic comparison, lexical retrieval, then
   real CPU semantic retrieval and semantic-assisted comparison, then local LLM.
3. Investigate development-only K=1,3,5,10, chunk budgets/overlaps 200/20,
   400/40 (default), 500/50. Record prompt/context lengths and cold/warm effects.
4. Select any change only if measured development evidence shows improved quality
   with acceptable latency/resources. No automatic production configuration edits.
   For parity prefer the existing configuration. Do not weaken evidence controls.
5. Freeze a selection manifest before running held-out. Held-out results are for
   reporting only; any subsequent tuning needs a new, independently authored holdout.

## Units and denominators

- Comparison gold events name exact old/new passages (null for insertion/removal).
  One-to-one exact-passage matching scores detection; mismatched segmentation gives
  FP/FN rather than generous semantic matching. Primary category is an independently
  specified expected category; extra predicted categories are shown, not scored as
  correct. Meaningfulness is scored separately, especially paraphrase/movement.
  Numerical lists and date labels are scored on applicable gold events only.
- Retrieval ranks candidate documents in the selected split's corpus, excludes
  changed policy versions, deduplicates chunk hits and scores document-level relevance.
  Labels identify explicitly related candidate documents. Unjudged cross-topic
  relevance is a corpus limitation. Negative queries have no relevant documents:
  recall/MRR are undefined and excluded from positive-query means; false-hit rate
  and count are reported separately. P@K divides by K even if fewer results exist.
  Ties use document key order. Lexical zero-score documents are not returned.
- Controlled impact uses full old/new source references and one stored candidate
  passage, bypassing retrieval/comparison **only for measurement isolation**. It is
  not end-to-end accuracy. Production screening and citation validation remain active.
  Raw model classifications and final validated classifications are both retained.
  Failed/invalid responses count as failures, not omitted successful samples.
- End-to-end runs use isolated workspaces and actual APIs/models; no oracle evidence.
  Failed jobs are recorded. No successful report is fabricated from a blocked run.
- Classification accuracy uses all applicable attempted cases. Macro F1 includes
  the four fixed impact classes (zero division yields 0); confusion matrices include
  ERROR. Affected-document binary accuracy uses DIRECT/POTENTIAL as predicted impact.
  Abstention recall uses gold insufficient-evidence cases; false abstention uses
  gold answerable cases. Severity is advisory and tied to this corpus's rubric.
- Citation validity measures exact source traceability. Citation relevance measures
  overlap with labeled supporting spans and is a **proxy**, not entailment. Raw
  unsupported numerical claims and invalid quotations are mechanical diagnostics;
  prose faithfulness/unsupported-claim rate and recommendation quality require human
  review. Never equate the mechanical diagnostic to overall unsupported-claim rate.

## Security and human review

Include explicit/obfuscated injection, historical quotations, scope exceptions,
contradictory evidence, unrelated content, invented citation IDs/quotes and malformed
responses. Fault-injected responses are deterministic security tests, not real-model
behavior. Screens are incomplete; exact historical quotes may still mislead rules.

Review each raw and accepted finding independently: evidence relevance (0 unrelated,
1 partial, 2 directly relevant); faithfulness (0 contradicted/invented, 1 uncertain,
2 fully supported); recommendation (0 unsafe/unsupported, 1 vague, 2 specific grounded
conditional update); severity agreement (yes/no with reason). Mark unsupported prose
claims yes/no/uncertain. Two reviewers and adjudication are preferred; record reviewer,
case, run, rationale, disagreements. Leave unreviewed fields null, never assume pass.
HIGH means explicit safety/security/critical service exposure, MEDIUM routine mandatory
process/contract obligations, LOW editorial/optional operational adjustments; no-impact
and insufficient evidence use NOT_APPLICABLE. This is not authoritative business risk.

## Performance and acceptance

Use at least three repetitions for final latency/consistency claims. Record sample
counts, median, nearest-rank p95, min/max; tiny-sample p95 often equals the maximum.
Cold = first call in a fresh evaluator process (OS disk cache not flushed); warm =
later calls in that process. Ollama keep_alive=0 unloads after requests, so repeated
calls are not warm-resident LLM measurements. Retain Ollama load/eval durations.
Measure process working set and system available RAM, GPU memory via nvidia-smi where
available; report snapshots/sampling separately from true peaks and GPU attribution.
Run sequentially, never concurrently load evaluation embeddings and LLM experiments.

Targets inherited from AGENTS.md are aspirational: change F1 >= .85, Recall@5 >= .80,
impact macro F1 >= .75, accepted citation validity 1.0. Missing a target is a finding,
not permission to relabel data. Phase completion requires reports of actual baselines,
failures, limitations and optimization decisions, real-model execution or explicit
blocked status, and regressions after any runtime optimization. No Phase 8 work.
