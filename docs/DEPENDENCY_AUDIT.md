# Phase 1 dependency audit

All 27 lock entries match installed versions and resolver artifact hashes. pip check: no broken requirements. Windows x64 CPython 3.13-specific lock; a second clean installation was not run in the restricted agent. User reports successful hash-checked setup and 13 tests passing in 1.88s, plus live HTTP health success.

Lock SHA-256: `fbf0ed1b1affd0a534026410d4580753194be13683fed3ea5573c85fe93dbba6`

| Package | Installed version | Declared license |
| --- | --- | --- |
| annotated-doc | 0.0.7 | MIT |
| annotated-types | 0.8.0 | MIT |
| anyio | 4.16.0 | MIT |
| certifi | 2026.11.20 | MPL-2.0 |
| click | 8.5.1 | BSD-3-Clause |
| colorama | 0.4.6 | BSD (classifier; see bundled LICENSE.txt) |
| fastapi | 0.165.0 | MIT |
| greenlet | 3.5.6 | MIT AND PSF-2.0 |
| h11 | 0.16.0 | MIT |
| httpcore | 1.0.9 | BSD-3-Clause |
| httpx | 0.29.0 | BSD-3-Clause |
| idna | 3.20 | BSD-3-Clause |
| iniconfig | 2.3.1 | MIT |
| opentelemetry-api | 1.45.2 | Apache-2.0 |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause |
| pluggy | 1.7.0 | MIT |
| pydantic-settings | 2.16.3 | MIT |
| pydantic | 2.14.4 | MIT |
| pydantic_core | 2.50.5 | MIT |
| Pygments | 2.21.0 | BSD-2-Clause |
| pytest | 9.2.0 | MIT |
| python-dotenv | 1.2.4 | BSD-3-Clause |
| SQLAlchemy | 2.0.58 | MIT |
| starlette | 1.10.0 | BSD-3-Clause |
| typing-inspection | 0.4.5 | MIT |
| typing_extensions | 4.16.0 | PSF-2.0 |
| uvicorn | 0.55.0 | BSD-3-Clause |

Metadata review is not a full distribution compliance audit. Preserve bundled copyright/license notices. certifi uses MPL-2.0: keep covered source/license availability when distributing; it does not automatically impose MPL on independent application files. greenlet declares MIT AND PSF-2.0; retain both notices. packaging offers Apache-2.0 OR BSD-2-Clause; preserve the chosen terms. opentelemetry-api declares Apache-2.0; preserve applicable notices. No telemetry exporter was configured. pip is bootstrap tooling (24.3.1, MIT), outside the application lock.

Sources: installed dist-info metadata/license files; https://www.mozilla.org/en-US/MPL/2.0/FAQ/

Additional artifact check: all 27 cached wheel bodies match the lock SHA-256 values. Offline dry-run against the installed environment exited 0 with no package changes; this is not a clean reinstallation. Colorama bundled text confirms BSD-3-Clause terms. Phase 2 dependency audit remains pending installation.

## Phase 2 final audit

User runtime: 27/27 tests in 4.24s; live HTTP application/database ok. Agent preflight and pip check pass. All 31 installed versions match requirements-ingestion.lock and resolver hashes; 31/31 cached wheel artifacts match lock hashes. Phase 1 pins unchanged.

- pypdf 6.21.4: BSD-3-Clause.
- python-docx 1.2.0: MIT.
- python-multipart 0.0.34: Apache-2.0.
- lxml 6.2.1: BSD-3-Clause.

lxml LICENSES.txt also lists bundled/component terms, including PSF/ElementTree resources and binary-wheel libraries (zlib, iconv LGPL-2.1, libxml2/libxslt notices). Its BSD metadata alone is not a complete redistribution notice inventory. Preserve the shipped LICENSE.txt/LICENSES.txt and review exact bundled-library/source obligations before distributing a commercial build; no such distribution occurs in this phase. https://lxml.de/licenses.html

Phase 3 packages are not installed; their exact license audit remains pending resolution/installation. MiniLM upstream metadata declares Apache-2.0; pinned revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41. Model files are not downloaded yet.
# Phase 3 installed dependency review — 2026-12-01

112 installed versions match requirements-retrieval.lock and its resolver report; recorded wheel hashes match the lock. All 31 ingestion pins preserved; pip check and CPU imports pass. All 11 model files match the pinned manifest. See [installed metadata/file inventory](DEPENDENCY_INVENTORY.json). This review did not re-download artifacts or perform a clean installation. No dependency changes in Phase 4.

PyTorch 2.15.0+cpu declares Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND ISC AND MIT AND Zlib. Inspected bundled root and third-party license texts; retain the whole notice bundle rather than labeling the wheel simply BSD. Sentence Transformers, Transformers, Hugging Face Hub, safetensors and Chroma use Apache terms in installed metadata/classifiers; MiniLM's pinned model card declares Apache-2.0. NumPy declares BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0. SciPy's bundled LICENSE.txt contains third-party runtime terms including GPL text with runtime exceptions; top-level BSD alone is insufficient for a binary distribution audit. Existing lxml caveats still apply.

Additional mixed terms: orjson MPL-2.0 AND (Apache-2.0 OR MIT); tqdm MPL-2.0 AND MIT; certifi MPL-2.0; regex Apache-2.0 AND CNRI-Python. Preserve corresponding source/license availability and notices where distribution triggers them. MPL-covered files do not automatically relicense independent application files; see [Mozilla's FAQ](https://www.mozilla.org/en-US/MPL/2.0/FAQ/). Review the exact shipped binaries and exceptions before commercial redistribution. This local development audit is not blanket commercial/legal clearance.

Chroma brings a kubernetes Python client, ONNX runtime and telemetry-related packages transitively. The app starts no Kubernetes cluster, uses no ONNX embedding backend, disables Chroma anonymized telemetry and supplies embeddings explicitly. Existing constraints remain unchanged. No CUDA wheel/runtime tooling is introduced; presence of a CUDA-related third-party license text in a CPU wheel is not proof of an installed CUDA runtime.

Earlier audit sections below describe historical states, superseded by this installed review.

# Phase 5 model and compatibility review — 2026-12-01

No new Python packages or changed pins. Rechecked all 112 installed Phase 3 versions and resolver hashes, all 31 baseline versions, environment preflight and pip check. The renamed Sentence Transformers dimension getter was verified in installed source and updated without a dependency upgrade.

Existing Ollama 0.40.19 supplies local llama3.2:3b (3.2B, Q4_K_M, digest a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72). No model download. Built with Llama. Model terms are the [Llama 3.2 Community License](https://dev.meta.ai/llama/llama3_2/license), not the Python dependency licenses. Product/service distribution can require model agreement/notice inclusion and Built with Llama attribution; acceptable-use and additional commercial terms also apply. Review exact obligations before shipping. This phase neither redistributes weights nor claims blanket commercial clearance.

Local inference requires no paid API. The model is given no tools and the transport rejects remote/cloud endpoints and cloud-model metadata. CPU-only PyTorch remains the embedding runtime; Ollama independently manages LLM acceleration. No CUDA toolkit or GPU driver changes were made.


# Phase 6 dependency review ? 2026-12-01

The 112 Python pins, CPU-only embedding stack, model manifest requirements and three backend lock files are unchanged. Frontend direct versions are exact in frontend/package.json; Node 22.14.0/npm 10.9.2 match its engines. The first npm resolution failed ENOTCACHED under managed offline settings. There is no completed frontend transitive lock or license audit yet.

scripts/setup_frontend.mjs resolves a real v3 lock in an ordinary package-enabled terminal, checks registry URLs/integrity/direct pins, installs via npm ci without lifecycle scripts or browser download, protects Python lock hashes and records resolved license metadata in docs/FRONTEND_DEPENDENCY_INVENTORY.json. Review that inventory and package license files before accepting redistribution. Metadata is not blanket commercial clearance. No dependency upgrade, public service or paid API was introduced. See PHASE_6.md for exact verification commands and limitations.

## Phase 6 lock verification ? 2026-12-02

Supersedes the missing-lock state above: npm v3 lock and installed dependencies are present. All 125 inventory records match lock versions/integrities; direct pins and installed package versions match. Declared license counts: 114 MIT, 4 Apache-2.0, 1 CC-BY-4.0, 5 ISC, 1 BSD-3-Clause. This is metadata consistency verification, not a new license-file/legal/security audit. No packages or Python locks changed. Browser acceptance remains pending; see PHASE_6.md.
