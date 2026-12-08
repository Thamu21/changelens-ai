# Phase 8 Stage 8.3 — offline backup and restore

**Status:** Closed on owner-reported ordinary non-admin PowerShell verification (2026-12-07): 4/4 targeted Python tests in 1.69 s; isolated startup, upload, backup, restore, document access, overwrite refusal and shutdown passed. The local backup manifest was independently validated (two files, 196650 bytes, schema 5, matching hashes; SHA-256 of manifest `A5ED1A67B34A082D7973A066F1FA557D44DB43543DB121CEDD5CC4D8EA1E69F6`). No new JUnit artifact was available, so the test count is owner-reported. Stage 8.4 has its own gate.

**Correction, 2026-12-07:** The owner reproduced WinError 5 during `stage.rename(destination)` in ordinary PowerShell. `sqlite3.Connection` used as a context manager commits or rolls back but **does not close** the database connection. Archive validation therefore kept a read-only handle open on the SQLite file inside the staging folder; Windows blocked its rename. `database_revision()` now uses `contextlib.closing` so the handle closes on success and on validation error. The same helper is used by backup and restore. The prior note blaming only managed-runner permissions was incorrect. No integrity, checksum, lock, compatibility or overwrite check was removed.

## What, why, where and how

[backup_changelens.ps1](../scripts/backup_changelens.ps1) and [restore_changelens.ps1](../scripts/restore_changelens.ps1) are the operator commands. They call the existing pinned Python environment and [storage_archive.py](../scripts/storage_archive.py), which uses only Python's standard library. The scripts copy the **entire configured data directory**: SQLite holds documents, versions, findings and stored report records; `uploads/` holds source files; `chroma/` holds vector indexes. Future metadata files under that directory are included automatically. Ollama weights, `.env`, dependencies and the built frontend are not data snapshots and are not copied.

Both operations require the managed application state to be absent and localhost application ports 8000, 4173 and 5173 to be free. A shared operation lock also prevents the supported startup script from racing with backup or restore. Ollama may remain running. The backup is copied into a unique staging directory, each file is checked with SHA-256, SQLite receives a read-only integrity and schema check, and a JSON manifest records file paths, sizes, hashes, application version, schema revision, embedding model, chunk settings, model name and local workspace marker. Only then is the staging directory renamed to the requested new backup path.

Restore validates every listed file, rejects unlisted or linked files and unsafe paths, checks current configuration compatibility, repeats the SQLite integrity check and copies into a unique staging directory. It renames that directory only to a **nonexistent** destination. There is no force/overwrite option. A failed operation leaves its partial staging directory for inspection and leaves existing data untouched. The manifest detects accidental damage; it is not a signed authenticity guarantee against an attacker who can alter both files and manifest.

This is a copy-based local snapshot rather than database migration or cloud backup. The lesson is that SQLite, Chroma and uploads form one logical dataset: preserving only the database would lose source files or embeddings. In an interview, explain why services must stop for a consistent snapshot and why both file hashes and schema compatibility are checked before restore.

## Ordinary non-admin PowerShell verification with synthetic data

Use a **new, unused** path under ignored `.cache`; these commands never target the existing `data/` directory. Keep the existing Ollama app running and ensure the normal application is stopped. If `.cache/stage83-manual` already exists, choose a different new name throughout. Run sequentially from the project root:

```powershell
Set-Location D:\Python\changelen-ai
.\scripts\stop_changelens.ps1
.\.venv\Scripts\python.exe -m pytest backend\tests\test_storage_archive.py -q -p no:cacheprovider
New-Item -ItemType Directory .cache\stage83-manual | Out-Null
$env:CHANGELENS_DATA_DIR = '.cache\stage83-manual\source'
.\scripts\start_changelens.ps1 -NoBrowser
.\.venv\Scripts\python.exe -c "import httpx; r=httpx.post('http://127.0.0.1:8000/api/documents/upload', files={'file':('stage83.txt', b'Staff must submit receipts within 10 days.', 'text/plain')}, data={'title':'Stage 8.3 synthetic'}); print(r.status_code); r.raise_for_status()"
.\scripts\stop_changelens.ps1
.\scripts\backup_changelens.ps1 -Destination .cache\stage83-manual\backup -DataDir .cache\stage83-manual\source
.\scripts\restore_changelens.ps1 -Backup .cache\stage83-manual\backup -TargetDataDir .cache\stage83-manual\restored
$env:CHANGELENS_DATA_DIR = '.cache\stage83-manual\restored'
.\scripts\start_changelens.ps1 -NoBrowser
Invoke-RestMethod http://127.0.0.1:8000/api/documents
.\scripts\stop_changelens.ps1
Remove-Item Env:CHANGELENS_DATA_DIR -ErrorAction SilentlyContinue
```

Expected: targeted tests pass; upload returns 201; backup and restore each report a verified file count; the restarted application lists `Stage 8.3 synthetic`; shutdown stops only its recorded process. The original `data/` directory is never selected. The backup manifest is `.cache/stage83-manual/backup/manifest.json`. A second restore to the same `restored` path must refuse to overwrite it.

If startup fails, run `stop_changelens.ps1` if state exists and inspect the printed backend log. If backup refuses, check that the app is stopped, ports are free, disk has room for a second copy, and `storage-operation.lock` is not left by an interrupted operation. Inspect a stale lock and running processes before removing that lock manually; never remove SQLite or Chroma files as a troubleshooting shortcut. If restore rejects a checksum or schema, preserve the original backup and report the error. To use a restored copy later, point `CHANGELENS_DATA_DIR` to the restored directory; the scripts do not replace an existing default workspace.

## Verification record and limits

Stage 8.2 production navigation, refresh, existing-document access, startup and shutdown passed by owner confirmation. No new Stage 8.2 JUnit or Playwright artifact was present in the available local verification directories, so no exact Stage 8.2 test count is claimed. For Stage 8.3, PowerShell/Python syntax checks, 12/12 focused process checks and an isolated-data startup/health/shutdown with no leftover operation lock passed. After the SQLite handle fix, an isolated synthetic upload, three-file backup, restore and app restart passed by direct test invocation. All four focused synthetic test functions passed by direct invocation, including explicit proof that SQLite connections close after successful and failed integrity probes. The actual PowerShell backup and restore entry points also completed a three-file isolated round trip. Formal pytest and the owner's ordinary-PowerShell verification remain the gate. Earlier failed partial copies remain only under ignored `.cache/`.

Phase 7 quality limits remain: development impact macro-F1 was 0.737689 against agent-authored labels and 0.689458 against AI-assisted R1, below the original 0.75 target. Independent human review and fresh held-out evaluation are deferred, not passed. This is a local portfolio prototype, not an independently validated production system.
