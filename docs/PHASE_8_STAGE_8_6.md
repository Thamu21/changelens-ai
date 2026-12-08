# Phase 8 Stage 8.6 — portfolio preparation

**Status:** Phase 8 local portfolio preparation complete on the working tree; final staging and publication remain owner-controlled. Nine genuine synthetic screenshots were visually reviewed, with no visible private content or PNG text/EXIF chunks. Four accurate README image links resolve. The pictured report shows zero candidate affected documents, and the caption says so. No repository has been published. Phase 8.5 is closed on the evidence below.

## Stage 8.5 verification record

The owner's ordinary PowerShell rerun passed 302/302 Python tests. The JUnit file `.cache/verification/stage85-python-rerun-manual.xml` records 302 tests, zero failures, errors or skips, 9.796 seconds; SHA-256 `5165792FECD4D2770F1F1421D8229FD40A930814167B21A9BB49A7B4034A8412`. The targeted routing JUnit records 2/2 in 1.610 seconds; SHA-256 `4583D4DFC75D519ADE2D74905CFA0DF969C110165A001EDD58BCC3F6B4BD4A54`.

The previous failed JUnit `.cache/verification/stage85-python-manual.xml` is preserved: 302 collected, one failure, SHA-256 `77596D2750A850BEF22FCBCA0EFF023D07E2C374056D9880C91DAA49F5296F08`. The failure was a test assumption about FastAPI's route objects; the corrected test verifies real HTTP behavior.

Development Playwright `.cache/frontend-e2e/8ac4fd5f-8cc0-4156-9f5d-027db66aeb09/results.json` records two expected passes, zero failures/skips/flaky results, 30.086 seconds; SHA-256 `FC13CF4641AF206944FECD7AC7A21264B32A3D0D9C31172629238BCB36BB7F13`. Production Playwright `.cache/frontend-e2e/d30d1624-c42f-4ec2-8a7e-9751734f0195/production-results.json` records the same two cases passing through the single-process FastAPI server in 23.613 seconds; SHA-256 `4C266B70E3724B28257B8669171E1F3CA1935D71B7AA369450CC62D6547BD9F1`. Both directories' exported `impact.json` reports record `portfolio_candidate`, `llama3.2:3b`, a direct finding and one exact source-verified citation. The production export SHA-256 is `391BC9955EA245E3E3C30799999FA713C5BDB6EF18A2A23C1312361B48888D9B`.

The owner reported 13/13 frontend unit tests and a successful 45-module Vite build. These terminal figures have no separate machine-readable artifacts. The two Playwright modes repeat the same two test scenarios, so the gate comprises 319 passing test **executions**, not 319 distinct scenarios. This proves software workflows, not AI accuracy.

## Portfolio contents and privacy audit

The README, [demo guide](PORTFOLIO_DEMO.md), and [interview notes](PORTFOLIO_TALKING_POINTS.md) describe the local application and its measured limitations. `.gitignore` excludes local data, uploads, databases, models, dependencies, builds, runtime caches, raw evaluation results, reviewer CSVs and held-out/sealed dataset filenames. The development dataset and synthetic sample documents are publishable examples. The quarantined held-out file was **not opened or scored** during this audit.

A filename inventory and limited source/config secret-pattern search found no credential candidate; this is not a guarantee that every future file is safe. `frontend/.npmrc` contains only package-install settings, and `.env.example` contains local example values. The owner confirmed `2026 — Thamu P` as copyright holder, and the standard MIT license was added for application source. Third-party packages and Llama retain separate terms; see `docs/DEPENDENCY_AUDIT.md`. A local Git repository was initialized without a remote. Ignore rules were checked for `.env`, local data, generated dependencies, build output, backups, private evaluation artifacts and the quarantined held-out filename; `AGENTS.md` is excluded because it contains personal project instructions. No files were deleted or uploaded here.

## Quality boundary

The selected 30-case development route measured impact macro-F1 0.737689 against agent-authored labels and 0.689458 against AI-assisted R1. Both miss the original 0.75 target. Exact citations were 17/17 valid in that matched run; exactness does not establish entailment. Independent human review and fresh held-out evaluation are deferred, not passed. Findings and severity require human review. One analysis is capped at eight meaningful changes. The portfolio prototype must not be described as enterprise secure or production accurate.

## Final verification gate

The owner staged 205 files in ordinary PowerShell. The actual index passed path screening, focused sensitive-content scanning and `git diff --cached --check`; no private or generated artifact was staged. Nine genuine synthetic screenshots were then visually inspected, and four suitable images were linked in README with verified local paths. The managed runner still cannot create `.git/index.lock`, so the latest README, this report, PROJECT_STATUS and selected images need to be staged manually. Keep the five unused screenshot files local. No remote or commit exists. Before any publication, stage only those reviewed additions, run `git diff --name-only` and `git diff --cached --check`, inspect the staged list and obtain explicit owner approval. No additional AI evaluation or deployment stage is implied.
