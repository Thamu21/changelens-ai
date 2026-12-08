# Phase 2 ? Document Ingestion (completed)

## Final acceptance review

All Phase 2 acceptance criteria satisfied. User verified Python 3.13.1, 27/27 tests in 4.24 seconds (13 foundation + 14 ingestion), live HTTP startup, application ok and database ok. The known Starlette/HTTPX deprecation warning remains non-blocking. Agent verified 31 installed versions, resolver hashes and cached wheel hashes, preflight and pip check. Phase 1 pins are unchanged. See DEPENDENCY_AUDIT.md for exact licenses and lxml bundled-library qualifications.

The original missing python-multipart problem is resolved: python-multipart 0.0.34, pypdf 6.21.4, python-docx 1.2.0 and lxml 6.2.1 are installed. requirements-ingestion.lock exists and is verified. The user's conditional approval therefore authorizes Phase 3. Phase 4 requires confirmation.

Pipeline: bound multipart/file bytes, sanitize display filename, validate file signature/encoding/archive, hash bytes, reject exact duplicates, write generated UUID file, commit processing version, extract source passages and commit extracted or extraction_failed. Original text and normalized text are stored separately. Hashes identify bytes, not semantic equivalence. One document has many uniquely numbered versions; version rows reference the parent through a foreign key. Workspace/hash uniqueness prevents duplicate content, while deletion cascades metadata after generated-file cleanup. UTF-8 TXT retains line breaks; PDF retains real page numbers; DOCX preserves top-level paragraphs/headings/tables without invented pagination. Limitations are reported explicitly.

Interview questions: Why keep immutable versions? Why are hashes not semantic similarity? Why retain failed extraction records? Why cannot SQLite and file storage commit atomically?

The planning/blocked-state notes below are historical evidence; the successful results above supersede their pending status.

Phase 1 acceptance passed through user runtime evidence plus agent artifact review. Phase 2 was conditionally authorized; Phase 3 is not authorized.

## Objective and technology explanations

Support safe local uploads, versions and traceable TXT/PDF/DOCX extraction. Acceptance requires successful valid uploads, accurate source text, persistent versions and safe invalid-file rejection in runtime tests.

| What | Why / where | How | Alternatives / limitations | Learning / interview relevance |
| --- | --- | --- | --- | --- |
| python-multipart | Browser file transport at API boundary | Decode multipart fields into UploadFile | Raw-body upload is simpler but lacks standard form/file conventions; body limits still needed | Separate transport validation from content validation |
| pypdf | Text PDF extraction in ingestion/parsers.py | Parse page objects and preserve page identifiers | Approved alternative to PyMuPDF; no OCR, imperfect layout/order | Explain why visual PDF layout differs from extracted text |
| python-docx | DOCX extraction in ingestion/parsers.py | Read OOXML ZIP and iterate paragraphs/tables | Direct XML parsing adds maintenance; some document parts are omitted and disclosed | Explain format-aware parsing |
| Python UTF-8 decoding | TXT extraction | Strict decoding, preserve original line breaks | Encoding guessing risks silent corruption | Preserve evidence before normalization |
| SHA-256 | Exact duplicates in services/documents.py | Hash original file bytes and enforce uniqueness | Different bytes with identical meaning are not detected | Content identity is not semantic similarity |
| UUID files and SQLAlchemy | Safe storage and version metadata | Generated file IDs, transactions, constraints and statuses | Filesystem and SQLite have no shared transaction | Explain partial-failure recovery |

References: https://github.com/py-pdf/pypdf/blob/main/docs/user/extract-text.md ; https://python-docx.readthedocs.io/en/develop/api/document.html ; https://github.com/python-openxml/python-docx/blob/master/LICENSE . python-docx declares MIT. pypdf is the approved BSD alternative; PyMuPDF is not installed. Exact Phase 2 installed/transitive license metadata awaits installation.

## Information flow

```mermaid
flowchart LR
 A[Multipart request] --> B[Request and file limits]
 B --> C[Signature and archive checks]
 C --> D[SHA-256 duplicate check]
 D --> E[UUID file and processing version]
 E --> F[Format parser]
 F --> G[Original and normalized passages]
 G --> H[extracted or extraction_failed]
 H --> I[Typed response]
```

```mermaid
erDiagram
 Documents ||--o{ DocumentVersions : contains
 Documents {
  string id PK
  string workspace_id
  string title
  string status
  datetime created_at
  datetime updated_at
 }
 DocumentVersions {
  string id PK
  string document_id FK
  int number
  string content_hash
  string status
  text extraction_error
  text original_text
  text normalized_text
  json passages
  json limitations
 }
```

Versions also store workspace, filename, type, byte size and UTC timestamps. Unique document/number and workspace/hash constraints prevent duplicate versions/content. Foreign keys cascade metadata deletion. Indexed relations and statuses support listing. Passage identifiers are source IDs, not Phase 3 chunk IDs. One local workspace exists; no tenant authentication or selectable demo workspace yet.

Migration 1 to 2 is additive: new tables are created before advancing the schema marker. It retains prior data and can be retried after interrupted DDL. Future destructive changes need explicit migrations.

API controllers call DocumentService, which coordinates storage, parsing and sessions. Uploads are read within limits and extraction runs in a worker thread. Single-process locking plus unique constraints protects version allocation. Use one Uvicorn process for this MVP.

Generated filenames prevent traversal. DOCX ZIP size/member/path/encryption/macro checks precede parsing. TXT requires UTF-8; PDF requires a signature. MIME labels are not trusted. The total request is bounded even without Content-Length. Failed extraction is persisted with a safe error and is never indexed/ready. Startup marks interrupted processing as failed.

Deletion hides the record, removes its generated files, then deletes metadata. A cleanup error returns 503 and supports repeated DELETE. No vectors exist yet. A process crash between file creation and database commit can leave an orphan file; automatic orphan deletion is deferred rather than deleting speculatively.

Limitations: PDFs with blank/image-only pages fail explicitly; OCR is absent. Other PDF reading-order/image limitations are disclosed. DOCX headers, footers, comments, revisions, text boxes and nested tables may be omitted; limitations are returned. Limits are not process isolation and cannot eliminate all malicious resource-exhaustion risks. No production-security claim.

## Actual checks

24 Python files passed AST parsing; six direct parser assertions passed; in-memory SQLite initialization, readiness, tables and idempotence passed. 14 expected ingestion cases were added to 13 foundation cases. Full suite/PDF/DOCX runtime verification is pending. Parser packages are absent. Dependency resolution failed under disabled index lookup; its constraint message does not prove an actual incompatible version. About 185.17 GiB free disk was verified.

## MANUAL ACTION REQUIRED

Collection-failure diagnosis: all new parser packages are missing from the project venv, while declarations are correct. The ingestion lock and resolver report are absent. Normal-terminal setup must complete before tests. The verifier now performs an explicit package/lock preflight; it does not bypass or suppress application tests.

Action: install Phase 2 additions and verify in ordinary PowerShell outside the restricted agent.
Reason: package lookup is disabled/restricted here; current multipart routes require the new packages before launch.
Safety: project venv/cache only, no admin rights or system changes, no model downloads or document uploads. Phase 1 pins remain fixed. Tests use synthetic files/isolated databases; startup probe is localhost and stops its own process. Do not alter security/proxy controls.

Location and commands:

```powershell
Set-Location 'D:\Python\changelen-ai'
py -3.13 scripts/setup_backend.py --phase 2 --resolve
```

Expected: requirements-ingestion.lock generated, installation and pip check succeed. Then:

```powershell
py -3.13 scripts/verify_backend.py
```

Expected: all foundation/ingestion tests pass and live HTTP health returns ok. These outcomes are not yet observed.
Troubleshooting: preserve constraints on resolution failure and share the error. Do not loosen pins, change permissions or install another Python blindly. Share pytest output or the indicated server log on failure; exclude credentials/.env.
Confirmation: send setup/verification output. The agent will inspect the new lock/licenses and fix defects before marking Phase 2 complete. No additional approval is needed for Phase 2 fixes; Phase 3 still requires confirmation.

Additional agent verification: direct TXT service integration passed for upload, version 2, preserved historical text, metadata deletion and cleanup of only its newly generated synthetic files. This used in-memory SQLite and does not establish HTTP/PDF/DOCX correctness. Final AST check passed for all 24 Python files.
