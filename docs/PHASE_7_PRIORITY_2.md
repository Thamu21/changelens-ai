# Phase 7 Priority 2 — opt-in hybrid impact classification

**Status (2026-12-04):** The user accepted Priority 2 as a completed experiment and the leading experimental configuration. **It remains disabled by default.** Agent-authored macro-F1 reached 0.466, below the 0.50 first milestone; AI-assisted R1 reached 0.508, above that milestone but not independently human validated. The original 0.75 target remains unmet. No held-out data, locked annotations, retrieval/embedding settings, production model default or dependency locks were changed.

## What, why, how and where

**What:** A narrow relationship checker proves a small set of explicit source/candidate relationships before asking Llama. **Why:** Exact, active old requirements and exact current requirements can sometimes be classified from stored text without relying on a model to copy IDs or quotations. **How:** `backend/app/intelligence/relationship.py` parses source clauses into actor, action, scope, modality, polarity and numeric/date value. It accepts a direct discrepancy only when old and new have the same actor, action and scope, a supported value/modality/polarity change, and the candidate has a clean active exact old clause without an active new clause. An exact active new clause supports `NO_IMPACT`. Contradictory or historical-only evidence abstains; indirect, ambiguous, added or removed requirements route to the existing Llama. Keyword overlap alone never authorizes a positive finding. **Where:** `ImpactService.run` invokes it only under the development-only `--experimental-hybrid-classification` flag; the production default path is unchanged.

**What:** Deterministic findings still pass source validation. **Why:** A correct string comparison is not proof that a citation belongs to the active indexed document, correct workspace and original passage. **How:** The experiment creates a structured finding from the stored exact clause, then `validate_finding` checks original change references, exact chunk ID, exact quotation, original passage offsets/metadata, active version, workspace, instruction filtering, historical applicability and advisory severity. For direct findings it recomputes the structural proof before accepting it. The final analysis rechecks emitted citations against active sources. **Where:** `backend/app/validation/evidence.py` and the existing report persistence path.

**Alternative:** Let Llama classify all retrieved passages, which remains the default and is essential for indirect semantics. A broader rule-based parser could cover more wording but increases false-positive risk. **Trade-offs:** The narrow checker will miss paraphrases and potential impacts; exact current-clause matching is a local judgment, not proof that the entire document is unaffected. It assigns provisional MEDIUM to supported direct discrepancies and never invents HIGH. It still uses the existing resource preflight, even for cases that ultimately avoid generation. **Learning/interview explanation:** describe the checked fields, why active applicability and source provenance matter, then show both the recovered direct cases and any new false positives or abstentions.

## Tests and first diagnostic finding

Generalized tests cover numeric, date, deadline, count-threshold, modality and polarity changes; exact current clauses; actor/action/scope mismatches; indirect and conditioned wording; contradictory and historical clauses; obfuscated injection; opt-in/default service behavior; and forged deterministic-proof rejection. The affected backend/evaluator subset passed **166/166** after correction. A restricted-runner full suite collected 249 tests: **225 passed, zero assertion failures, 24 Windows pytest temporary-directory setup errors**; JUnit `.cache/verification/priority2-full.xml` (SHA-256 `b04fc3ac2245dd02f1d670159b84158d00b0d9adcfe2f585983fad5146b4c330d`). This environment failure is not counted as a full regression pass. Frontend unit tests passed **13/13**. Vite build was blocked at esbuild process launch with `spawn EPERM` in this restricted runner; Playwright E2E was not rerun after that build block. No frontend source changed. The earlier user-reported ordinary-PowerShell gate predates Priority 2 and does not verify these changes.

For a complete ordinary-PowerShell regression gate, run sequentially from the project directory after ensuring at least **6 GiB disk**, **3 GiB free RAM with GPU/2,800 MiB free VRAM** (or **5 GiB RAM for CPU fallback**) and local Ollama available for E2E:

```powershell
cd D:\Python\changelen-ai
.\.venv\Scripts\python.exe -m pytest backend/tests evaluation/tests -q -p no:cacheprovider --junitxml=.cache\verification\priority2-manual.xml
cd frontend
npm test
npm run build
npm run test:e2e
```

Expected after this change: **249 Python passes**, 13 frontend unit passes, a successful Vite build and two Playwright browser passes. If Python shows temporary-directory permission errors or Node shows `spawn EPERM`, rerun from ordinary PowerShell and retain the exact output; do not install dependencies, weaken guards or count blocked steps as passes. The real E2E uses synthetic documents and local Ollama, so budget several minutes and avoid other memory-heavy work. This manual gate was completed; its results are recorded below.

The first diagnostic pair of 30-case runs exposed a **confirmed false positive**: a current contradictory clause differed in case and ended with a semicolon, so the initial exact-active check missed it. The rule was corrected to compare active requirement text case-insensitively while ignoring terminal sentence punctuation, and a generalized regression test now requires abstention when both old and new requirements appear active. The first result directories and their summary were preserved at `evaluation/results/phase7-priority2-diagnostic-precorrection`; they must **not** be reported as the final matched result. The corrected code requires a fresh baseline and experiment pair because the initial baseline used the prior code hash.

## Resource gate and rerun

The first corrected-baseline attempt stopped at dev-01 because RAM fell to **2.76 GiB** after indexing, below the unchanged 3 GiB GPU guard. Its failed result remains `evaluation/results/phase7-dev-pipeline-7a92aaed4a9c4e429722533d0b662983`. The user freed RAM; the next check found 4.90 GiB available. A complete corrected baseline and hybrid run then executed sequentially, with no case skipped or resource guard bypassed. The failed attempt and the first diagnostic pair are excluded from final scoring.

## Final matched evaluation

The [machine-readable summary](../evaluation/results/phase7-priority2-hybrid/summary.json) checks six completed ten-case runs, case order, identical development dataset SHA-256 `e3fe72f34df61981c4f4abbb6afd42a064361d67859006872f3e629dd9abf2a8`, identical source code hashes and settings except the opt-in flag, complete traces, and every emitted citation against read-only original SQLite chunk and passage offsets. The locked AI-assisted R1 SHA-256 is `9461141b0f88745b382184ec7c00501fbfad637092098276aee73a453a54c8a5`. Summary SHA-256 is `8d5cdb9939d32e4b58fd21000bde22bd59a3673914bf910b3df55a763542632d`. The [per-case CSV](../evaluation/results/phase7-priority2-hybrid/case_changes.csv) lists all 30 outcomes; source result hashes are in `summary.json`. Both runs used `llama3.2:3b` Q4_K_M, 400/40 chunks, CPU embeddings, semantic retrieval, baseline prompt, strict schema, `num_ctx=4096`, `num_predict=384`, temperature 0, seed 42 and unchanged validators. All earlier experimental flags were off.

| Measure, 30 cases, one repeat | Fresh default baseline | Priority 2 opt-in |
|---|---:|---:|
| Agent-authored accuracy / fixed-four-class macro-F1 | 12/30 / **0.331** | 18/30 / **0.466** |
| AI-assisted R1 accuracy / macro-F1 | 13/30 / **0.365** | 19/30 / **0.508** |
| Potential-impact recall, agent / R1 | 0/4 / 0/5 | 0/4 / 0/5 |
| Final insufficient-evidence findings | 22/30 | 17/30 |
| False abstentions, agent / R1 | 17 / 16 | 12 / 11 |
| Unsupported positive findings against labels, agent / R1 | 1 / 1 | 0 / 0 |
| Exact source-provenance-valid accepted citations | 6/6 | 11/11 |
| Advisory severity agreement, agent / R1 | 17/30 / 17/30 | 20/30 / 21/30 |
| Raw schema-valid LLM attempts | 15/31 | 4/18 |
| Workflow median / p95 (30 cases) | 9.927 / 25.049 s | 8.671 / 18.545 s |
| Analysis median / p95 (30 cases) | 9.189 / 17.827 s | 1.398 / 17.008 s |
| Lowest case-end available RAM snapshot | 3.45 GiB | 3.90 GiB |
| Minimum recorded model-used preflight RAM | 4.37 GiB / 26 cases | 4.85 GiB / 14 cases |
| Highest evaluator-process lifetime peak RSS | 748.5 MiB | 751.8 MiB |
| Sampled GPU memory-used peak | 2,408 MiB / 268 samples | 2,408 MiB / 176 samples |

Schema-validity denominators are **LLM attempts**, not 30 cases. The opt-in route avoided generation for many mechanically provable cases, leaving a harder routed subset; 4/18 versus 15/31 does not show that the option changed the model's intrinsic formatting ability. The median workflow time improved in this one sequential run, but background load and route mix differ; the GPU values are approximately one-second samples, not continuous peaks, and evaluator RSS excludes Ollama's separate process. No CPU fallback was exercised. Preflight and disk guards remained active.

### Route counts and safety

The opt-in trace records **11 deterministic candidate decisions** across 11 cases (ten direct, one no impact); **18 candidate passages routed to Llama** across 14 cases; and **two explicit applicability abstentions** (historical-only dev-15 and contradictory dev-18). Dev-30 had both a deterministic passage and Llama-routed passages, so case counts overlap. The existing fail-closed instruction screen excluded dev-14 and dev-25 before either entered model context. Dev-09 and dev-10 had no meaningful change to analyze. The final 17 insufficient findings also include Llama/parser/validator fallbacks, not just the two deterministic abstentions. No general injection-resistance claim follows from two screened examples.

The corrected relation rule did not invent an exact citation: all 11 emitted citations resolve to stored active chunks and original passage offsets. Exact validity does not establish semantic relevance or complete discovery. Agent-authored evidence-overlap proxy is 10/11, but the one apparent miss is dev-16: the agent-authored `NO_IMPACT` case has **no gold evidence span**, while AI-assisted R1 did record the exact current passage. R1 quote overlap is 11/11; neither proxy is an independent faithfulness review. No unsupported positive against either class-label stream remained in this run. The historical dev-15 alignment still abstained, and potential-impact recall remained zero.

### Confusion matrices and per-class metrics

Rows are reference labels; columns are final predictions in order **D** direct, **P** potential, **N** no impact, **I** insufficient. No case ended as `ERROR`.

| Agent baseline | D | P | N | I | Agent Priority 2 | D | P | N | I |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| D | 5 | 0 | 0 | 7 | D | 10 | 0 | 0 | 2 |
| P | 0 | 0 | 0 | 4 | P | 0 | 0 | 0 | 4 |
| N | 0 | 1 | 2 | 6 | N | 0 | 0 | 3 | 6 |
| I | 0 | 0 | 0 | 5 | I | 0 | 0 | 0 | 5 |

| AI-assisted R1 baseline | D | P | N | I | AI-assisted R1 Priority 2 | D | P | N | I |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| D | 5 | 0 | 0 | 7 | D | 10 | 0 | 0 | 2 |
| P | 0 | 0 | 0 | 5 | P | 0 | 0 | 0 | 5 |
| N | 0 | 1 | 2 | 4 | N | 0 | 0 | 3 | 4 |
| I | 0 | 0 | 0 | 6 | I | 0 | 0 | 0 | 6 |

| Class | Agent baseline P/R/F1 | Agent Priority 2 P/R/F1 | R1 baseline P/R/F1 | R1 Priority 2 P/R/F1 |
|---|---|---|---|---|
| Direct | 1.000 / 0.417 / 0.588 | 1.000 / 0.833 / 0.909 | 1.000 / 0.417 / 0.588 | 1.000 / 0.833 / 0.909 |
| Potential | 0 / 0 / 0 | undefined / 0 / 0 | 0 / 0 / 0 | undefined / 0 / 0 |
| No impact | 1.000 / 0.222 / 0.364 | 1.000 / 0.333 / 0.500 | 1.000 / 0.286 / 0.444 | 1.000 / 0.429 / 0.600 |
| Insufficient | 0.227 / 1.000 / 0.370 | 0.294 / 1.000 / 0.455 | 0.273 / 1.000 / 0.429 | 0.353 / 1.000 / 0.522 |

Undefined potential precision means the opt-in run predicted no potential findings; its F1 is scored as zero. High direct precision reflects only ten accepted direct cases in this synthetic set, not a production guarantee.

### Individual changes and interpretation

Against **both** label streams, dev-03, 04, 05, 16, 21 and 23 changed from incorrect to correct. There were **no correct-to-incorrect final class regressions** in the corrected single run. The other 24 cases retained their correctness state; their exact predictions and labels are in `case_changes.csv`. Dev-16 changed from an unsupported potential finding to a cited `NO_IMPACT` because the candidate exactly contained the current requirement. Dev-18 stayed insufficient after the corrected contradiction check. Dev-15 still abstained because the archived former clause is present but the current clause is paraphrased, outside the narrow rule. All agent-authored potential cases (dev-07, 11, 17, 27) still abstained, as did all five R1 potential cases. The gain is therefore concentrated in mechanically explicit direct and current-clause examples.

The first diagnostic run's dev-18 false positive demonstrates a real rule-design hazard. The generalized case-insensitive, terminal-punctuation-aware applicability correction was tested, and **both** baseline and experiment were rerun after it. Do not attribute the final gain to a post-hoc relabeling: neither label stream was modified. One repeat does not prove stability; independent human adjudication and a replacement sealed held-out set remain required.

## Manual regression gate and acceptance

The user ran the full gate in ordinary PowerShell on 2026-12-03 and reported **249/249 Python backend/evaluator tests in 7.30 seconds, 13/13 frontend unit tests, a successful 45-module Vite build in 1.03 seconds, and 2/2 Playwright E2E tests in 32.5 seconds**: 264/264 automated tests. I inspected `.cache/verification/phase7-priority2-manual.xml`: its pytest suite records 249 tests, zero errors, zero failures, zero skips and 7.293 seconds (SHA-256 `4c4457bf971ecc9a713449404ec2e33c7f0909147ae9c1fa14c0dde614799cef`). The frontend, build and browser results are user-reported terminal evidence; no separate machine-readable artifacts were supplied for those steps. This ordinary-PowerShell pass resolves the earlier restricted-runner temporary-directory and esbuild permission blockers for that verification run.

## Acceptance gate

**Decision:** The user accepted Priority 2 as the leading experimental configuration while keeping it disabled by default. The six corrected development improvements, 11/11 exact citations and absence of new label-based unsupported positives support further consideration, but agent-authored **0.466** misses even the 0.50 first milestone, potential recall is zero and the original **0.75** target is unmet. The AI-assisted R1 0.508 does not substitute for independent human validation. The user subsequently authorized Priority 3 only; no additional model download, held-out scoring, configuration freeze or Phase 8 work is authorized.
