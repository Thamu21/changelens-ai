# Replacement held-out dataset specification — no scenarios included

**Proposal pending owner approval.** This file defines fields and coverage only. It is not a dataset, contains no labels for actual cases, and does not authorize evaluation.

## Size and sampling

- Minimum 40 new synthetic cases: exactly 10 independently adjudicated cases per impact class. Sixty (15/class) is preferable if reviewer capacity permits. Fix the chosen number before authorship; replace unsound exclusions before sealing.
- Use source/candidate documents from policy, technical specification, contract, operating procedure and related guide/FAQ domains. Balance domains as reasonably possible and report counts.
- Include numerical, date/deadline, threshold, actor, modality, negation, condition, addition/removal, paraphrase, movement/reorder, historical, unrelated, missing, contradictory, indirect and injection phenomena. At least two cases each for paraphrase, movement, historical, irrelevant, missing, contradictory and injection phenomena; categories may overlap. At least one safety and one security case.
- Do not copy, rename, renumber, paraphrase or derive cases from the 30 development scenarios or old held-out file. Do not consult model outputs, traces or source-code heuristics while authoring.

## Proposed canonical record fields

The independent steward should settle the exact machine-readable schema **before** writing cases. Each record needs: `id` (opaque, unique), `domain`, `phenomena` (list), `old` (ordered exact source passages), `new` (ordered exact source passages), `candidate_documents` (stable ID, exact passage text and source/scope/applicability metadata), `events` (exact old/new spans or null, category, meaningful flag, old/new values), `relevant_candidate_ids`, `impact` (one of four fixed classes), `severity` (HIGH/MEDIUM/LOW/NOT_APPLICABLE), `evidence_spans` (exact quotes plus source ID/offset), `rationale`, `uncertainty_or_missing_information`, and `review_provenance` (anonymous reviewer/adjudicator codes and sealed rubric version). Use null for absent event sides, an empty list for a judged absence of evidence, and a separate missing marker for unreviewed work. Validate that quotes and offsets resolve against the exact stored candidate text and that IDs are unique.

Keep author draft, blind reviewer packets, locked first-pass labels, adjudication log, final score JSON and coverage summary as distinct files. A packet may include old/new/candidate text and source metadata but must omit gold labels, phenomenon tags, model outputs and predicted scores. Do not put reviewer identity details in a public artifact.

## Seal manifest fields

Record dataset version, rubric version, UTC seal time, case count, four class counts, domain/phenomenon coverage counts, opaque steward/reviewer codes, exclusion count, file names, byte lengths and SHA-256 digests. Do not include case text in the hash-only manifest sent for pre-freeze review. Compute each file hash in PowerShell with `Get-FileHash -Algorithm SHA256 -LiteralPath 'C:\path\to\file.json'`; use the real steward-controlled path. Store sealed content outside the repository until the owner separately approves freeze and final evaluation. SHA-256 confirms file identity, not reviewer independence or label correctness.

The old evaluator and `evaluation/phase7/freeze.py` assume the in-repository `phase7_heldout.json` path. They must not be pointed at or run on the replacement until a later, separately approved compatibility review. Preserve the old file and all original artifacts.
