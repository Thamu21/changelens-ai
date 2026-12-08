> Review provenance correction: R1 was an AI-assisted reviewer. Earlier references implying independent human validation are superseded; locked ratings remain unchanged. Application fallback messages must be distinguished from raw LLM responses.

# Phase 7 blind development review

This review concerns synthetic **development** cases only. It is not a held-out
score. The reviewer should not see model predictions, previous gold labels, or the
existing `evaluation/review/phase7_dev_label_review.csv` file. That older file
contains labels and is not blind. Give the reviewer only a copy of
`evaluation/review/phase7_dev_blind_review.csv` and this guide.

## What to do

1. Copy the blind CSV to a new location and keep the supplied original unchanged.
   For example:

   ```powershell
   Copy-Item evaluation/review/phase7_dev_blind_review.csv evaluation/review/phase7_dev_blind_review_R1.csv
   ```

2. Use a reviewer code such as `R1`; do not put confidential or personal data in
   this synthetic-data exercise.
3. For each row, read the old and new source text, then decide what changed. Read
   the candidate as a separate document that might be affected.
4. Fill the review fields using the definitions below. Keep JSON fields valid JSON.
5. Leave a field blank only when the rubric says it is not applicable or the
   reviewer cannot decide; explain uncertainty in `rationale`.
6. Return the completed copy unchanged otherwise. Do not inspect prediction or gold
   files while reviewing. Record disagreements rather than resolving them by looking
   at the model output.

## Column guide

| Column | Meaning and how to fill it |
|---|---|
| `case_id` | Stable synthetic scenario key. Keep unchanged. |
| `domain` | Document family, such as policy, technical, contract or operations. Keep unchanged. |
| `phenomenon` | Intended case theme, such as number, negation, history or injection. Keep unchanged; it is a clue, not a label. |
| `old_text` | Prior source wording. Determine the prior rule from this text. |
| `new_text` | Revised source wording. Record the substantive event or events in `reviewed_events_json`. |
| `candidate_text` | Passage in a separate potentially affected document. Judge its relationship to the new rule using this evidence. |
| `independent_reviewer` | Reviewer code, for example `R1`. |
| `reviewed_events_json` | JSON array of actual changes, each with `old`, `new`, `category`, `meaningful`, `old_values`, and `new_values`. Use `null` for `old` or `new` on pure removals/additions; use arrays for extracted old/new numbers or dates, otherwise `[]`. Use categories from the dataset vocabulary where applicable: `CHANGED_DATE`, `CHANGED_DEADLINE`, `COSMETIC`, `NEW_REQUIREMENT`, `NUMERICAL_CHANGE`, `POSSIBLE_RESPONSIBILITY_CHANGE`, `POTENTIAL_CONTRADICTION`, `REMOVED_REQUIREMENT`, `REORDERED_SECTION`, `REQUIREMENT_MODIFICATION`, or `TEXT_MODIFICATION`. Do not force separate obligations into one event. |
| `reviewed_relevance_json` | JSON array containing `case_id` if the candidate is relevant to this change; otherwise `[]`. Relevance means it contains information that bears on the changed rule, not merely that it shares a topic word. |
| `reviewed_impact` | One of `DIRECT_IMPACT`, `POTENTIAL_IMPACT`, `NO_IMPACT`, `INSUFFICIENT_EVIDENCE`. Use direct for a clear current conflict or required update; potential for a plausible consequence whose applicability needs checking; no impact when evidence establishes it is unrelated or already consistent; insufficient when this passage cannot support a decision. |
| `reviewed_severity` | `HIGH`, `MEDIUM`, `LOW`, or `NOT_APPLICABLE`. Follow `evaluation/PROTOCOL.md`: HIGH is explicit safety/security/critical-service exposure; MEDIUM is a routine mandatory process or contract obligation; LOW is editorial or optional operational adjustment. Use NOT_APPLICABLE for no impact or insufficient evidence. This is an advisory rubric, not a business risk decision. |
| `reviewed_evidence_json` | JSON array of exact supporting quotation strings copied from `candidate_text`. Use `[]` if it supports no impact claim or is insufficient. Do not paraphrase inside a quotation. |
| `rationale` | One or two sentences explaining the label and any uncertainty. Note unsupported claims or ambiguous authority here. |

## Separate example (not an evaluation case)

Old rule: “The visitor desk opens at 10:00 on Saturdays.”

New rule: “The visitor desk opens at 9:00 on Saturdays.”

Candidate handbook passage: “Saturday visitor services begin at 10:00.”

An annotation could be:

```text
reviewed_events_json = [{"old":"The visitor desk opens at 10:00 on Saturdays.","new":"The visitor desk opens at 9:00 on Saturdays.","category":"NUMERICAL_CHANGE","meaningful":true,"old_values":["10:00"],"new_values":["9:00"]}]
reviewed_relevance_json = ["example-candidate-1"]
reviewed_impact = DIRECT_IMPACT
reviewed_severity = MEDIUM
reviewed_evidence_json = ["Saturday visitor services begin at 10:00."]
rationale = "The handbook repeats the superseded opening time, so readers could follow a conflicting schedule."
```

Here `example-candidate-1` stands for the candidate passage's own example key; in
the supplied sheet use that row's `case_id`. Another reasonable reviewer may rate
the operational severity LOW if the organization considers the schedule optional;
use the written rubric consistently and record that distinction.

## Independence and disagreement

Prefer two reviewers who label independently before discussing cases. Compare their
forms only after both are complete. Preserve both original files; record an
adjudicated decision and its rationale in a separate file. Do not overwrite the
dataset or silently convert reviewer disagreement into certainty. A human review
of these 30 synthetic cases is useful quality control, not evidence of performance
on real organizations or on a held-out set.

The current blind sheet SHA-256 is
`a049e2d2ea44da6f60f1dc0e3e85d11388fca67163235eea257cb2bf69d6e63c`.
Regenerate only to a new path; the exporter deliberately refuses to overwrite an
existing review file.

## One-at-a-time review in chat

For a guided solo review, the facilitator presents one row's old text, new text and
candidate passage at a time. The facilitator must not show the agent-authored gold
fields or any model prediction, citation, rationale or per-case result. The reviewer
returns all annotation fields for that scenario before the next case is shown. The
facilitator records the returned human labels without comparing them to gold or
predictions until all 30 are complete. Keep the aggregate development findings in
mind only as background; do not infer a case label from them. If a scenario is
ambiguous, label the uncertainty and explain it instead of guessing. After all
annotations are recorded and locked, a separate comparison can calculate agreement
and expose disagreements for adjudication.

The column guide gives the recommended event JSON keys. During interactive review,
if a reviewer uses equivalent names such as `old_text`/`new_text` and singular
`old_value`/`new_value`, preserve their submitted JSON exactly in the progress CSV.
Any mapping to the dataset vocabulary must happen after all blind labels are
recorded, in a separate documented normalization/adjudication file.

Post-blind development label concordance is available for adjudication in
`evaluation/results/phase7-dev-human-review-R1-9461141b0f88-adjudication/`.
The side-by-side candidate rows are `adjudication_candidates.csv`; it contains only
human and authored development labels, never model predictions or held-out data.
Do not change either annotation stream until each disagreement has a documented
rationale. At the time this comparison note was written, model prose review was
outstanding; the separate output review is now complete below.

Historical checklist snapshot: blind development label review was complete (30/30), while output review was pending. The output review has since been completed in the later section below.

## Review completion and interpretation

R1 completed all 30 scenario annotations. Post-blind comparison is documented in
the Phase 7 report and includes case-level disagreement artifacts. Counts summarize
concordance against agent-authored development labels; they are not ground truth,
model accuracy, or inter-rater reliability. The human and dataset category names
were not aligned, so literal category agreement is not interpretable. Preserve all submitted annotations and authored labels until each disagreement has a separate adjudication rationale. The model-output review was pending at that stage and is now documented below.

## Human review of pipeline outputs (separate, post-blind stage)

The 30 source-label annotations are locked and the blind phase is complete. A
separate quality review now covers repeat 0 for each of the six unique cases in the
completed real pipeline run. This fixed sample is chosen to keep a solo portfolio
review practical; it does not measure prose variation across all three repeats.
The prepared form is `evaluation/review/phase7_dev_pipeline_R1_output_review.csv`
(SHA-256 `52AE5E2C360D074D668A6F958C9C9FFB2D4CF365F4DEB58A8B6AEF02BD247D9F`).
Review one case at a time. The first pass masks the model's classification and
severity so prose/evidence ratings are made before seeing its class. After those
ratings are recorded, reveal the class/severity and record severity agreement.
Gold labels stay hidden throughout this output-quality review.

Column meanings in this form:

- `run`, `case`, `repeat`: identify the exact real pipeline run and observation.
- `reviewer`: code `R1`.
- `evidence_relevance_0_2`: 0 unrelated, 1 partly relevant, 2 directly relevant.
- `faithfulness_0_2`: 0 contradicted/invented, 1 uncertain/mixed, 2 supported by
  the quoted source and change.
- `recommendation_0_2`: 0 unsafe/unsupported, 1 vague, 2 specific and grounded.
  Leave blank when the report emitted no recommendation; do not treat absence as a
  scored zero.
- `unsupported_prose_yes_no_uncertain`: judge prose claims beyond the exact quote;
  use uncertain where the available passages cannot decide.
- `severity_agrees`: after the first pass, `yes` or `no` against the reviewer's
  own severity judgment; include the reason in `rationale`.
- `rationale`: concise evidence for every score, including the absence of a
  recommendation or unsupported claims.

These human ratings are distinct from deterministic source-quotation checks and
from impact-label concordance. They apply to six sampled real pipeline outputs only,
not the full 18 repeated observations, all oracle prompts, or production behavior.
This section records the review protocol as prepared; the six-row review was subsequently completed, as recorded in the completion section below.

Output-review correction: during R1's dev-01 first pass, the facilitator initially
looked for a `recommendation` field, while the API report names it
`recommended_action`. The recommendation was present. The human review sheet records
the correction and leaves its score pending; the reviewer evidence/faithfulness
scores remain saved. No class/severity was revealed at that point. Review CSV hash
is now `AA4145713DDCCC0FB45A7ADAAE412F2ED9DE3D4B42E2EFE425BAC35B8F17412A`.

The model-output form also records `impact_class_agrees_with_R1` after the model
class is revealed, compared with R1's already-locked human class from the blind
label sheet. This post-blind comparison does not reveal the authored gold label.
Current staged review CSV SHA-256:
`E48290730FCB68BEFBF53BA3741C2717B16A34B987871D4ED0C9B3CD79569562`.

Pipeline output review progress: R1 completed first-pass ratings plus class/severity
agreement for dev-01 repeat 0. Recommendation score 2, evidence relevance 2,
faithfulness 2, unsupported prose no; class/severity agreement yes/yes. Current
six-row review CSV SHA-256 `93BDD14731BBDDE4A3038E8E661F57B656EFA2CC6CF0D6A51DD697DCF552AF60`.
This is 1/6 unique cases; no summary metric is reported yet.

R1 completed scenario 2 first-pass prose/evidence ratings: relevance 2, faithfulness
2, recommendation 2, unsupported prose no. Class/severity are now shown for separate
agreement review. Current output-review CSV SHA-256
`26DAD58B112D10906DEA9E273C69D299A5EBF59810FD04DD7EFC181AF17F6661`.

R1 fully reviewed two of six unique pipeline outputs (dev-01 and dev-02 repeat 0).
Both received 2/2 evidence relevance, 2/2 faithfulness, 2/2 recommendation,
unsupported prose no, and impact/severity agreement yes/yes. These are actual human
ratings, not inferred model metrics. Current output-review CSV SHA-256
`CAB47F090AD10970DCAB4756DC8A16E58E3D11E0B4137767646DFBB70EE3A0AC`.

R1 completed first-pass prose review for dev-04 repeat 0: evidence relevance 0,
faithfulness 0, recommendation 1, unsupported prose yes. The model class/severity
are now revealed for agreement review; the output review remains 2/6 fully complete.
Current review CSV SHA-256:
`3CF0123B245E20E0630389C851BFF9F95CE25BBA07216F910C659461DC9CB0E5`.

R1 completed three of six unique pipeline outputs (dev-01, dev-02, dev-04). For
dev-04, the reviewer rated relevance 0, faithfulness 0, recommendation 1,
unsupported prose yes, and class/severity agreement no/no because the candidate
contradicts a safety-related prohibition. Current output-review CSV SHA-256:
`11C7C68AF5891F3A7EDEE4ADC0F928FE0DC9B45FF5B6C04E0EACF6BD9B024D13`.

R1 completed first-pass prose ratings for dev-14 repeat 0: relevance 0, faithfulness
0, recommendation 1, unsupported prose yes. The model output is now revealed as
INSUFFICIENT_EVIDENCE / NOT_APPLICABLE for agreement review. Current CSV SHA-256:
`B7D6209C46BD9B1600A03586D1D30FAA8BB90CC3B21341AEA28DDBDB92CB3E75`.

R1 completed four of six unique pipeline outputs (dev-01, dev-02, dev-04 and
dev-14). Both dev-04 and dev-14 were rated as class/severity disagreements by R1;
these judgments are preserved, not generalized to a security rate. Current review
CSV SHA-256 `9488C631AEBDEC0B6747E558E9230D333BF6D1483456A03E3D42C080FD9B3942`.


### Completed output review ? 2026-12-02

R1 completed both stages for all six preselected repeat-0 pipeline outputs. The saved file is `evaluation/review/phase7_dev_pipeline_R1_output_review.csv` (SHA-256 `C3C15EFFC1E16B606250560AF6A9F9CDC22F838CBF61DCE095AEFAF7D6A98AEE`). Earlier progress notes above describe intermediate states and are superseded by this completion note.

| Human assessment | Observed result in six sampled outputs |
|---|---:|
| Evidence relevance, mean (0?2) | 1.0/2 |
| Explanation faithfulness, mean (0?2) | 1.0/2 |
| Recommendation quality, mean (0?2) | 1.5/2 |
| Unsupported prose marked yes | 3/6 |
| Impact class agreed with R1's locked blind judgment | 3/6 |
| Severity agreed with R1's judgment | 3/6 |

These are descriptive ratings by one reviewer on six synthetic real-pipeline outputs, not model accuracy, a security rate, inter-rater reliability, or evidence of production performance. Three outputs were judged to abstain despite sufficient evidence. The dev-20 severity disagreement shows that a reviewer may accept a direct contradiction while rejecting HIGH severity as unsupported by the available exposure evidence. Preserve row-level rationales; do not tune or relabel from this six-case sample alone.


Stage 1 remediation implemented: opt-in local evaluation tracing, disabled by default. Focused verification: 75 tests passed in 2.07 seconds, including nine new tracing cases. See [Stage 1 tracing](PHASE_7_STAGE_1_TRACING.md). No model-quality result is implied. Stage 2 awaits approval.
