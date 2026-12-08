# Architecture decisions — Phase 0, 2026-12-01

## 2026-12-05 — Final candidate selected for review, not frozen

**Decision:** Record the user's selected corrected Priority 2 + 3 + evidence support + Priority 4 as the final **experimental** candidate. Keep the production default unchanged. Prepare only a draft freeze manifest; no held-out access, actual freeze, production enablement or Phase 8.

**Evidence:** Three fresh sequential repetitions on the same 30 development cases had 30/30 identical final case predictions, agent-authored macro-F1 0.737689 and AI-assisted R1 macro-F1 0.689458 in every run, 51/51 source-valid emitted citations, and zero observed unsupported positives. The user's ordinary-PowerShell Priority 4 software gate reported 306/306 passes, with Python JUnit and Playwright JSON independently verified. The original 0.75 impact target remains unmet. Repeatability on one synthetic set cannot replace independent human review or a sealed replacement held-out evaluation. Details and hashes are in `docs/PHASE_7_FINAL_CANDIDATE_READINESS.md`.

**Trade-off:** The candidate is stable in these repeated local conditions but still misses potential impacts and makes false abstentions. A zero observed positive-error count and exact citations do not prove general security or semantic faithfulness. An initial run stopped safely under the RAM guard; an eligible held-out dataset and independent reviewer are still unavailable. Explicit user approval is required before any freeze.

## 2026-12-05 — Priority 4 remains a comparison experiment

**Decision:** Keep the opt-in Priority 4 comparison and its combination with corrected Priority 2 + 3 disabled by default. Recommend the combination as the strongest measured development option for the user's approval gate, subject to a full ordinary-PowerShell regression run and the unchanged 0.75 acceptance target.

**Evidence:** In fresh matched 30-case runs, exact-pair comparison F1 improved from 0.825 to 0.918. Combined agent-authored impact macro-F1 was 0.738 versus 0.676 corrected alone; AI-assisted R1 was 0.689 versus 0.623. Two no-impact cases improved without a final-class regression in this comparison; potential recall remained unchanged; all 17 emitted citations matched stored original offsets and no unsupported positives were observed in the combined run. Priority 4 alone introduced one unsupported positive, and one genuine paraphrase remains marked meaningful. The small synthetic set, AI-assisted review, strict newline-sensitive event scorer and incomplete post-change manual regression prevent production adoption or an accuracy claim. See `docs/PHASE_7_PRIORITY_4.md`.

**Trade-off:** The guarded comparator avoids embedding-only semantic decisions but recognizes a narrow synonym set. Its CPU comparison median rose from about 13 ms to 36 ms, while one-run end-to-end median for the combined path rose from 2.158 to 2.425 seconds. It may miss other valid paraphrases or need human judgment for sequence-sensitive moves. No security, citation, workspace or resource guard was relaxed.

## 2026-12-04 — Evidence support remains a separate opt-in decision gate

**Decision:** Implement the user-authorized narrow correction for the combined Priority 2 + 3 experiment, but keep it disabled by default and stop at the evaluation gate. Preserve the accepted Priority 3 experiment without production adoption. Do not infer impact merely from an exact quotation or related topic.

**Reason and evidence:** In three fresh matched 30-case development runs, the original combination produced two unsupported potential findings. The new post-validation support rule removed both (dev-13 and dev-26) while retaining two agent-labeled potential findings. Agent-authored macro-F1 was 0.466 / 0.589 / 0.676 for Priority 2 / original combination / corrected combination; AI-assisted R1 was 0.508 / 0.567 / 0.623. All 18 corrected citations matched original stored offsets. The 0.65 agent progress milestone was reached, but the original 0.75 target and independent review requirements remain unmet. Full post-correction regression requires ordinary PowerShell because this sandbox denied pytest temporary-folder access and esbuild spawning. See `docs/PHASE_7_ENTAILMENT.md`.

**Trade-off:** The rule is deliberately narrow. It can abstain on a genuine indirect relationship without an explicit omission or usable reference. A valid citation and matching words still cannot prove a downstream business consequence; manual review remains required. The new option introduces no extra LLM call, but the measured one-run p95 latency was higher and does not establish a stable performance effect. No retrieval/model setting, security check, lock or production default changed.

| Problem | Selected approach | Alternatives and trade-offs |
| --- | --- | --- |
| Limited resources | Modular monolith and sequential inference | Microservices add coordination and memory cost; monolith limits independent scaling |
| Python isolation | Existing 3.13 with venv, pending compatibility resolution | uv absent; new Python installation only if needed; compatibility remains unverified |
| Evidence authority | SQLite source text plus derived Chroma index | Vector-only storage weakens relational integrity; dual stores require reconciliation |
| PDF licensing | Plan pypdf, expressly permitted by specification | PyMuPDF offers different performance/extraction capabilities but AGPL/commercial terms need consideration |
| GPU capacity | CPU embeddings, installed Q4_K_M Llama 3.2 for evaluation | Larger models/downloads increase memory/storage cost; quality remains unmeasured |
| Long jobs | Persisted status and bounded in-process execution | Distributed queue deferred; interruption recovery must be explicit |

Detailed reasoning, sources and flow are in docs/PHASE_0.md. No major stack substitution is proposed.

## Phase 1 — 2026-12-01

- Existing Python 3.13 remains provisional until binary-wheel resolution and real tests pass. No interpreter installation needed yet.
- Standard venv and pip resolution reports generate exact-version/hash locks using stdlib tooling; pip-tools would add another dependency. Trade-off: initial lock is platform-specific and currently blocked.
- Minimal Uvicorn avoids unused websocket/watcher extras. FastAPI factory/lifespan owns resources rather than module-global database connections, enabling test isolation.
- Initialize one schema marker, not speculative domain tables. create_all is initialization, not migrations; future schema changes require a migration plan.
- Health checks backend/SQLite only; model readiness belongs to later work. Exact loopback CORS and body-free logs limit exposure but do not provide authentication or universal redaction.


## Phase 1 verification and Phase 2 decisions

- Phase 1 acceptance is satisfied by user-run 13/13 tests (1.88s), live HTTP/SQLite ok and agent audit of 27 lock entries/artifacts. Distinguish the restricted-agent temp-directory failures from normal-runtime results.
- Retain HTTPX 0.29.0 with Starlette 1.10.0. Its fallback is deprecated but working; installing httpx2 now adds unnecessary dependency churn. Review at deliberate lock maintenance, then run the full suite.
- Preserve requirements.lock as the Phase 1 snapshot; constrain its exact versions while resolving requirements-ingestion.lock. Phase 2 packages are not installed yet. A future Linux lock is separate.
- Revision 1 to 2 is an explicit additive migration; marker updates after new tables exist. Alternatives include Alembic, deferred until schema changes justify another dependency.
- Store source passages as version-owned JSON initially; chunk entities arrive in Phase 3. This preserves provenance without prematurely implementing indexing.
- One local workspace, synchronous worker-thread extraction and one process initially. No distributed jobs or tenant-authentication claims.
- Retain failed extraction versions, disclose unsupported structures and distinguish extracted from indexed. Reject blank/image-only PDF pages instead of silently omitting them.
- Keep generated file identifiers and hash uniqueness. Deletion is retryable after filesystem failure. Orphan cleanup after a process crash is deferred and documented.


## Phase 2 completion / Phase 3 implementation

- Phase 2 accepted on user evidence (27/27 tests, 4.24s, live HTTP/DB ok) plus independent 31-package lock/hash/license audit. lxml metadata is BSD-3-Clause, but bundled notices include additional terms; retain these for distribution review.
- Existing Python 3.13 retained. Official CPU torch CPython 3.13 wheels exist; whole-stack resolution is pending. Preserve every Phase 2 pin in phase2-constraints.txt, use a separate hash lock and exact official CPU wheel link. Reject CUDA/vision/audio packages. No speculative interpreter changes.
- Use the approved MiniLM model pinned to upstream revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41. Explicit download selects safetensors and tokenizer/config only; runtime loads verified local files with no remote code or downloads.
- Source chunk target remains 400 tokens/40 overlap. To respect MiniLM's 256-piece input limit, encode 220-piece windows/20 overlap in batches, then average/normalize. Alternative: reduce source chunk sizes; choose between these using future evaluation rather than silent truncation.
- Chroma PersistentClient uses cosine HNSW with no default embedding function. SQLite stores source text and index states; candidates are filtered by latest successfully extracted version before search and rechecked afterward.
- Keep explicit POST index endpoint instead of implicit model downloads/work during upload. A newly extracted unindexed version hides old results until indexed. This favors correctness over recall during updates.
- Schema revision 3 adds chunks, version index state and embedding cache. Failed/interrupted index writes are never ready; idempotence verifies vector IDs. Cache is cleared on document deletion to avoid retaining removed source-derived vectors.
- Share the document service's lock for indexing/search/deletion. One Uvicorn process only. A durable multi-worker design is deferred.
- Memory guard requires 3 GiB available RAM and 6 GiB disk for setup/real verification; observed RAM below this threshold blocked setup. No automatic process termination or system changes.
- Real-model evaluation must run in two processes with a persistent index. The 14 deterministic passing tests are software checks only; eight labeled development queries are not held-out benchmarks. Phase 4 remains gated.
# Phase 3 acceptance and Phase 4 decisions — 2026-12-01

Phase 3 review accepted the user-run gated verification and saved development artifacts; see [evaluation review](docs/PHASE_3_EVALUATION.md). Preserve 112 Phase 3 pins and all 31 Phase 2 pins. No Phase 4 dependencies added. Precision@5=0.2 is mathematically expected with one relevant source per query and K=5; retain original labels and raw reports. Correct future timing metadata instead of rewriting historical measurements.

Problem: useful version comparison must remain auditable without overclaiming semantic equivalence. Chosen: bounded source-slice diffing, exact/lexical matching with optional existing CPU MiniLM assistance, deterministic numerical/date/requirement labels, conservative review flags. Alternatives: pure line diff (weak paraphrase/move handling), full-document LLM (context and evidence risks), global matching (additional complexity). Trade-offs: greedy alignment and English rules miss split/merged or ambiguous relationships; high cosine only suggests rewording and never makes it automatically cosmetic. Keep semantic mode explicit and errors visible.

Problem: retain comparison evidence consistently across restarts/deletion. Chosen: additive revision 4, comparison/version foreign keys and atomic immutable JSON-backed typed change records. Stable source-based change IDs and algorithm/model-specific comparison IDs. Alternative: transient responses would lose review history. Trade-offs: comparison records add local storage; currently repeated requests recompute before returning the stored snapshot. No separate job infrastructure introduced. Document operations share the existing lock; bounded work can still block other document operations temporarily.

Problem: prior terminal verification lacked durable test evidence. Chosen: future backend verification writes JUnit and health JSON. Do not fabricate a transcript for the earlier 55-test run. Full Phase 4 regression requires ordinary PowerShell due to restricted agent temp-directory access. Phase 5 remains unapproved.

# Phase 5 decisions — 2026-12-01

Phase 4 accepted from the user's saved 77-test JUnit, successful live-health JSON and real comparison artifact. Conditional approval therefore authorized Phase 5. Phase 6 remains unapproved. Installed Sentence Transformers source confirms the renamed dimension method is the direct target of the old alias; update call sites, preserve all 112 dependency pins and the 31-pin baseline.

Problem: local inference must fit the laptop without new downloads. Chosen: existing llama3.2:3b Q4_K_M via existing Ollama, bounded 4096 context/384 output tokens, sequential generation and resource preflight. Alternatives: a downloaded smaller model or hosted API would introduce unnecessary downloads or violate local-first constraints. Trade-off: the existing model misquotes some candidates; memory-saving keep_alive=0 reloads it each time. CPU fallback is explicit and requires additional free RAM; real CPU-only Llama performance remains unmeasured.

Problem: schema-valid output can hallucinate facts. Chosen: Pydantic validation plus independent exact SQLite provenance, conservative support rules, source-based report explanations/recommendations and withheld unverified generated prose. Alternatives: trust the model's citations or use another LLM to judge it; neither establishes deterministic source validity. Trade-off: useful paraphrases may be rejected, and semantic conclusions remain tentative. Direct numerical support is a literal rule, not a proof of business applicability.

Problem: document instructions can manipulate a model. Chosen: isolated system/data messages, strict local transport, no model tools, obvious instruction screening and bounded inputs. Trade-off: false positives and unknown attacks remain; do not advertise complete prompt-injection protection. No documents are sent to cloud endpoints.

Problem: analysis latency must not block the frontend request lifecycle. Chosen: one in-process worker with persisted status, no queued concurrency, restart failure recovery and atomic final report commit. Alternatives: Celery/Redis add unnecessary local infrastructure. Trade-offs: one process only; current request timeout bounds shutdown waiting, but HTTP cancellation does not guarantee immediate server-side model cancellation. Embedding operations pause during LLM generation to avoid unnecessary concurrent model residency.

Problem: deleted evidence must not survive in exported reports. Chosen: record considered source associations and invalidate derived analyses when a source is deleted, plus revalidate report citations at read/export. Alternative: retain reports with quoted deleted data would conflict with local deletion expectations. Trade-offs: deleting even a rejected candidate invalidates that analysis; reindexing can require a fresh report. Historical reports remain explicitly version snapshots.

Real evaluation is deliberately small and transparently reported: one supported handbook conflict, one screened instruction attack and one unrelated candidate rejected for an invalid quote in two runs. Do not change labels or relax validators to improve apparent results. Broader held-out evaluation remains later work. Llama Community License obligations are tracked separately from permissive Python dependencies.


## Phase 6 decisions ? 2026-12-01

Use React 18, Vite 6 and Bootstrap 5 CSS with React Router, exactly pinned; keep Node 22/npm 10 compatibility and all Python pins. Vite proxies /api to the existing loopback backend. No UI framework, Redux, cloud assets or model downloads. The full npm dependency graph is not yet resolved: the agent offline cache is incomplete. Generate a genuine v3 lock via the setup helper; never manufacture integrity values. Review generated license inventory before distribution.

Use local component state plus a shared health context and cancellable Fetch hook. Server state is authoritative; avoid optimistic deletion/automatic mutation retries. Poll persisted job status until terminal, with bounded retries for GET errors. Add narrowly scoped read-only summary APIs rather than making the browser reconstruct aggregate counts across paginated records. Existing contracts/schema remain unchanged. Library version metadata uses bounded per-row reads; optimize only if measured.

Keep exact quotations and validated provenance visibly separate from advisory AI recommendations. Highlight backend edit offsets, converting Unicode code points explicitly instead of recomputing text diffs. Native dialogs and accessible semantic controls reduce dependencies but still require real browser/keyboard review.

Node's built-in tests cover transport/presentation logic without another framework. Playwright is a development-only browser runner using installed Edge and an isolated real backend, embedding model and Ollama. Mocked transport unit tests do not establish real model or browser quality. Phase 6 is not accepted until build/E2E artifacts are reviewed; Phase 7 requires explicit approval. See docs/PHASE_6.md for alternatives, trade-offs and scope.

## 2026-12-02 ? Phase 7 evaluation isolation

Problem: a successful synthetic demo does not establish retrieval/semantic reasoning accuracy or robust security. Decision: freeze development/held-out labels and protocol, measure components separately and then representative real API workflows. Oracle evidence controls candidate selection only; source storage, model output and validation are real. Alternatives: end-to-end-only measurements hide where errors originate; LLM-as-judge is not independent and is not used.

Use dependency-free metric code and existing model packages, preserving all locks. Record null for undefined/unreviewed metrics, retain failed cases and blocked runs, use nearest-rank p95 with counts. Chunk configurations are evaluation settings, not automatic changes to product defaults. Historical-quote and obfuscated-instruction failures are recorded rather than relabeled. Human faithfulness/recommendation scoring requires actual review. Three repeats test consistency, not extra independent accuracy samples.

### 2026-12-02 — Phase 7 updates after real pipeline evaluation

Keep production defaults unchanged pending corrected chunk experiments and independent development label review. The user-supplied pipeline completed 18/18 observations with .611 accuracy/.332 macro-F1, but dev-15 yielded false DIRECT_IMPACT twice from an archived quote while dev-02/dev-04 produced false abstentions. Oracle concise prompt leads the full synthetic set on accuracy/macro-F1, schema success and latency but has lower correct abstention; its six-case oracle subset does not beat baseline. This is not sufficient evidence to change defaults.

Add a conservative historical-quote fail-closed rule for the explicitly observed archived quote pattern and Unicode normalization/limited confusable detection for the authored override injection. Keep these as mitigations, not general prompt-injection guarantees; authority ordering, contradictions and novel encodings remain open. Preserve exact citation verification and the workspace-wide duplicate-content 409 behavior.

Keep production chunking at 400/40 pending review. Corrected 200/20 raises retrieval Recall@5 by .0357 versus 400/40 but matched real pipeline accuracy/fixed-four-class macro-F1 was tied (.667/.339) and 400 was modestly faster (9.899/17.860s versus 10.129/20.851s). 500/50 did not improve retrieval over 400. Do not select a hybrid relevance threshold: corrected .35 gating reduced false hits on only two negative dev scenarios but also reduced Recall@5. No held-out predictions or metrics were generated, but a pre-existing test read held-out JSON in memory for a no-output disjointness assertion. Do not score that file; discuss how to re-establish a blind set after development review and explicit user approval. Phase 8 is not authorized.

### 2026-12-02 - user verification and frontend gate

The user reports ordinary PowerShell full backend verification: 128/128 passed in
5.95 s, no failures/setup errors, environment lock hashes matched, Phase 1 pins
preserved, live HTTP startup succeeded, and app/database health were `ok`.
Artifact `.cache/verification/c5706ac055404a9e945ccacace1fa3ec/pytest.xml`.
This resolves the prior temporary-directory blocker for that run; evaluator tests
are separately counted. Frontend unit tests passed 13/13, while current build and
E2E attempts were blocked before startup by `spawn EPERM`; see `docs/PHASE_7.md` for
manual rerun commands.

The user approved retaining the proposed Phase 7 settings (400/40, semantic,
baseline prompt, existing model and RAM guards, corrected tokenizer/security
validators), without freezing them. Existing held-out data remains quarantined
after its earlier in-memory disjointness read. Human review, successful current
frontend build/E2E and a fresh independently stewarded blind set remain acceptance
gates. No held-out metrics or Phase 8 work are authorized.

### 2026-12-02 — browser acceptance evidence

The user reports both real-browser E2Es passing in ordinary PowerShell: full
synthetic workflow 31.8 s, mobile layout/dashboard 675 ms, total 37.3 s. Ollama,
retrieval, comparison, report/export and confirmed deletion ran successfully. The
reported suite total is 164 across independent runners (128 backend, 21 evaluator,
13 frontend unit, 2 E2E); this arithmetic is not a single runner result.

The successful production build is recorded separately from actual Vite 6.4.6
PowerShell output: 45 transformed modules, 958 ms, index 0.55 kB/0.34 gzip, CSS
247.50 kB/35.27 gzip and JS 263.04 kB/82.43 gzip. Since frontend source is
unchanged, this is the applicable build evidence; E2E completion alone is not
build verification. No configuration freeze, held-out scoring, or Phase 8 is
approved.

Decision record: retain the 30 R1 blind annotations unchanged. Report concordance
against author-written development labels, but do not call it ground-truth accuracy
or inter-rater reliability. Do not resolve mismatches automatically: dev-11 has an
event-segmentation difference; relevance differs on dev-10/dev-19/dev-25; impact
differs on dev-07/dev-08/dev-12/dev-14/dev-28/dev-29; severity differs on
dev-11/dev-14/dev-22/dev-23/dev-28. Raw category agreement is not meaningful yet
because label vocabularies diverge. Preserve the source labels and require a future
versioned rubric/mapping before any normalized category score. This is development
review only; no held-out scoring, configuration freeze, or Phase 8.
## 2026-12-03 — Stage 4 experimental output controls

Keep both evidence-span-ID selection and one schema-correction retry disabled by default. The user authorized them as isolated experiments, not production changes. Exact source IDs retain provenance and citation validation, but a selected exact clause can still support an incorrect inference. In matched 30-case development runs, span IDs reduced both agent-authored and AI-assisted R1 agreement and citations. Reject adoption from current evidence. One retry improved agreement and recovered schema-valid output in 11/12 retried cases, but increased latency and introduced a false positive. Keep it opt-in pending the Stage 4 acceptance gate. Preserve existing 400/40 semantic retrieval, baseline prompt, model, RAM guards, fail-closed injection screening and locked annotations. R1 is AI-assisted; neither label set is independent human ground truth. See [Stage 4 report](docs/PHASE_7_STAGE_4.md). No held-out scoring, freeze or Phase 8.

## 2026-12-03 — Stage 5 accepted remediation decisions

The user accepted Stage 4 and its 228/228 local software regression gate. Retain evaluation observability, precise deterministic validators and evidence-backed advisory severity. Keep mixed-injection recovery disabled by default. Reject evidence-span-ID adoption based on lower matched development agreement and citation coverage. Keep the one-schema-correction retry opt-in and disabled by default because higher agreement came with latency and a new false positive. Preserve 400/40 chunking, CPU embeddings, semantic retrieval, baseline prompt, existing Ollama model and RAM guards. These are **proposed retained defaults**, not a configuration freeze. No new optimization experiment is authorized. R1 is AI-assisted, not independent validation; the retained default's impact macro-F1 is far below the original 0.75 aspirational target. Independent review, replacement sealed held-out evaluation and explicit acceptance remain required. See [Stage 5 closeout](docs/PHASE_7_STAGE_5_CLOSEOUT.md). Phase 8 remains unauthorized.

## 2026-12-03 — Priority 1 result awaiting approval

The later user authorization permits only the isolated relationship-before-severity experiment, superseding Stage 5's then-current no-new-experiment state. Keep it **disabled by default** pending user review. It removes class/severity rejection only when a narrow independent active-old/changed-new source check supports the positive relationship; all existing citation, applicability, injection, provenance and RAM guards remain. The full 30-case one-repeat development run reached agent macro-F1 0.331 and AI-assisted R1 macro-F1 0.365, below the 0.50 milestone and unchanged 0.75 target. Abstentions, potential recall, false positive count and severity agreement did not improve. The two newly correct final cases also had changed raw model responses, so a causal gain is not established from the matched run alone. Original raw-response replay establishes a narrow two-case recovery opportunity without accepting 16 other invalid responses. Do not adopt from this evidence alone or begin Priorities 2–5. See [Priority 1 report](docs/PHASE_7_PRIORITY_1.md). Independent human review, replacement held-out set, configuration freeze and Phase 8 remain pending or unauthorized.
## 2026-12-03 — Priority 1 remains experimental; model comparison pending

The user accepted completion of Priority 1 but did not approve enabling it by default. Retain the original Llama production configuration and unchanged 0.75 impact macro-F1 acceptance target. Before architectural Priorities 2–4, compare Llama with only the authorized Qwen3 4B Instruct-2507 Q4_K_M tag on the same 30 development cases, with every other setting and safeguard matched. The evaluation model selector is limited to the local development runner. Qwen's official 2.5 GB tag is under the existing 3 GiB model-file limit; actual compatibility must be checked locally. Three Ollama pulls failed on blob-host DNS, so no replacement recommendation can be made. Do not adopt Qwen, lower guards, run an unmatched baseline, access held-out data or freeze configuration on this evidence.
## 2026-12-03 — Model replacement decision gate

The full matched development comparison does **not** support replacing `llama3.2:3b` with the installed `qwen3:4b-instruct-2507-q4_K_M` under the unchanged pipeline. Qwen's agent-authored macro-F1 was 0.210 versus fresh Llama 0.334; AI-assisted R1 was 0.243 versus 0.369. Qwen produced more schema-valid raw outputs but fewer accepted direct findings, more false abstentions and higher latency; strict citation and security controls worked as designed. Retain the Llama production default and keep Priority 1, span IDs, schema retry and injection recovery disabled. No model adoption is authorized by this record. The original 0.75 target, independent human review and replacement held-out evaluation remain prerequisites. See `docs/PHASE_7_MODEL_COMPARISON_REPORT.md`.
## 2026-12-03 — Priority 2 acceptance gate

The user authorized an **opt-in experiment**, not production adoption. Keep the structural relationship classifier disabled by default while the user reviews the matched results. It improved development agent-authored macro-F1 from 0.331 to 0.466 and AI-assisted R1 from 0.365 to 0.508, with 11/11 exact citations and no new label-based unsupported positive after correcting a contradictory-clause defect. Potential-impact recall remains zero, the agent 0.50 progress milestone is missed and the original 0.75 target is unmet. Do not relax citation, applicability, injection or RAM guards; do not treat R1 as independent human adjudication. No change to Llama, retrieval, embeddings, locked labels or production defaults is approved. See `docs/PHASE_7_PRIORITY_2.md`.

## 2026-12-04 — Priority 2 accepted experimentally; Priority 3 decision pending

The user accepted Priority 2's completed experiment and ordinary-PowerShell 264/264 regression gate, but **did not authorize default adoption**. A separately authorized Priority 3 path removed model-authored citation fields and prose from the relationship response while keeping the application-selected exact source clause and unchanged validator. Four matched 30-case development runs found that Priority 3 alone reduced agent macro-F1 to 0.304 and direct recall to zero. Combining it with Priority 2 raised agent macro-F1 to 0.589 and potential recall to 2/4, but introduced two unsupported positive findings on insufficient-evidence cases; AI-assisted R1 macro-F1 was 0.567 with potential recall 1/5. All accepted citations had exact provenance, demonstrating why valid citations alone do not prove a relationship. **Recommendation for the user's gate:** retain Priority 2 only as the leading disabled experiment; keep Priority 3 and the combination disabled. The original 0.75 target, independent human review and replacement held-out set remain prerequisites. No production default change, Priority 4, configuration freeze or Phase 8 is authorized. See `docs/PHASE_7_PRIORITY_3.md`.
# Proposed Phase 7 independent evaluation protocol — not approved or frozen

The selected corrected Priority 2 + Priority 3 + evidence-entailment + Priority 4 route remains the leading **experimental**, production-disabled candidate. [The proposed review plan](docs/PHASE_7_INDEPENDENT_EVALUATION_PLAN.md) asks for two blind human labelers, a third adjudicator for disagreements, an independent steward and at least 40 fresh balanced held-out scenarios. This is a **proposal**, not a change to locked labels or original targets. AI-assisted R1 is not independent human review. The old hardcoded held-out path in `evaluation/phase7/freeze.py` makes that command unsuitable for the replacement without separately approved tooling review. The owner has not approved the protocol or freeze, and the 0.75 impact macro-F1 target remains unchanged and unmet on development data.

# Proposed portfolio adoption decision — 2026-12-05, awaiting approval

For the owner's **portfolio-prototype scope**, select corrected Priority 2 + Priority 3 + evidence-entailment + Priority 4 for future default adoption; retain Llama 3.2 3B, CPU embeddings, 400/40 chunking and semantic retrieval. Keep rejected/unrelated experiments disabled. This selection does not itself enable the route: normal application startup still lacks production settings/lifecycle wiring. The [adoption plan](docs/PHASE_7_PORTFOLIO_CLOSEOUT_ADOPTION_PLAN.md) specifies narrow wiring, preserved validators/guards, persisted-data checks and fresh full regressions before activation. The [Phase 8 local deployment plan](docs/PHASE_8_DEPLOYMENT_PLAN_DRAFT.md) is review only. Original 0.75 impact macro-F1 target remains unmet (0.737689 agent-authored, 0.689458 AI-assisted R1); independent human review and fresh held-out evaluation are deferred, **not satisfied**. Portfolio scope satisfaction must not be reported as original Phase 7 quality acceptance or production accuracy. No default, freeze, held-out score or deployment changed.

# Phase 7 selectable portfolio architecture — verified, activation awaiting approval

The owner authorized implementing and verifying, but **not activating by default**, a single `baseline`/`portfolio_candidate` selector. The selected route wires Priority 2, Priority 3, evidence-entailment and Priority 4 together; rejected experiments remain disabled. Existing reports persisted, selected-route real synthetic E2E passed, and the fresh ordinary-PowerShell software gate passed **311/311** tests plus a build. Measured development impact macro-F1 remains **0.737689 agent-authored / 0.689458 AI-assisted R1**, below the unchanged original 0.75 target; independent human review and fresh held-out evaluation are deferred, not passed. The current cap is eight meaningful changes per analysis. Review [the verified adoption record](docs/PHASE_7_DEFAULT_ADOPTION_VERIFICATION.md) before approving the later default flip and its post-change test gate. Native Windows localhost is approved only as a Phase 8 strategy in principle; deployment is not started.

# Approved portfolio default activation — post-change verification pending

The owner approved making `portfolio_candidate` the normal default. `baseline` remains the explicit rollback. The selector default and `.env.example` changed; no model, retrieval, embedding, security, citation, workspace or resource setting changed, and rejected experiments remain off. The 30-case AI evaluations were **not rerun**. Targeted checks passed; the full ordinary-PowerShell gate is pending and its exact commands are in [PROJECT_STATUS.md](PROJECT_STATUS.md). The original 0.75 impact macro-F1 target remains unmet; independent human and fresh held-out evaluation are deferred, not passed. Phase 8 remains unstarted.

# Phase 7 portfolio-prototype closeout — final scope decision

The owner accepted the functional portfolio prototype scope and approved `portfolio_candidate` as the normal default. The final ordinary-PowerShell gate passed **311/311** automated tests plus a build; local JUnit, Playwright and exported architecture metadata were verified. `baseline` remains rollback and all safeguards/limits remain. The **original 0.75 impact macro-F1 target remains unmet** (0.737689 agent-authored, 0.689458 AI-assisted R1); independent human review and fresh held-out evaluation are **deferred, not passed**. This is **portfolio scope closure, not original Phase 7 quality acceptance or production validation**. [Final record](docs/PHASE_7_PORTFOLIO_CLOSEOUT_FINAL.md). Phase 8 has not begun and needs separate authorization.

# Stage 8.6 portfolio preparation decision (2026-12-08)

Stage 8.5 is closed on the preserved Python and two Playwright result files. Keep `portfolio_candidate` as the normal local configuration with `baseline` rollback. Publish neither raw local evaluation artifacts nor the quarantined held-out dataset; `.gitignore` excludes them. The README discloses both development label streams, the unmet original 0.75 macro-F1 target, deferred independent review and the eight-change limit. Publication and license choice remain owner decisions. No AI architecture or production setting changed in Stage 8.6.
