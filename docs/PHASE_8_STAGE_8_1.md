# Phase 8 Stage 8.1 — local startup and shutdown

**Status:** Closed on owner-reported ordinary non-admin PowerShell verification (2026-12-07): backend and database `ok`, Ollama available with `llama3.2:3b`, frontend HTTP 200, managed PIDs 32076 and 1824 stopped, and Ollama/data retained. Earlier failure details below are historical. Stage 8.2 has separate verification.

**Manual failure and correction, 2026-12-07:** The backend passed health/model checks, but the launched frontend Node process briefly had no readable `Get-Process.Path`, so initial identity capture failed. Its PID 17592 later exposed the expected Node executable and was confirmed listening on port 4173. The launcher now retries this transient state and confirms both actual executable and launch-time start timestamp; failed-start cleanup also retries identity capture before stopping only its own child. The restricted runner cannot stop the already orphaned owner process due Windows access denial. Before retrying, verify and stop PID 17592 in ordinary PowerShell using the commands below. This is a one-time cleanup of the failed Stage 8.1 launch, not an instruction to stop arbitrary Node processes.

## What, why, where and how

The [startup script](../scripts/start_changelens.ps1) runs the existing FastAPI factory and serves the existing Vite production build. It checks the pinned local Python environment, frontend build, embedding files, Node, free ports, at least 3 GiB available RAM and 6 GiB free project disk, Ollama, and `llama3.2:3b`. It waits for `/health`, `/models/status`, and the frontend page before opening the browser. This replaces several manual terminals with one checked command. Everything binds to `127.0.0.1`; there are no installs or downloads.

The [shared helper](../scripts/local_runtime_common.ps1) records each child process's PID, start time and executable. The [shutdown script](../scripts/stop_changelens.ps1) checks that identity before stopping it. The state file and logs are under ignored `.cache/runtime/`. The script leaves Ollama, SQLite, uploaded files, Chroma indexes and reports alone. If a PID has been reused, shutdown refuses to stop it. An interrupted launch attempts to stop only its recorded children and keeps its logs. The normal architecture is `portfolio_candidate`; `-Architecture baseline` is the rollback for a new run. This selector does not change application defaults or existing stored reports.

The alternative is manually managing three terminal sessions. These scripts reduce startup mistakes but depend on the already installed Python, Node, Ollama and production build. The application still has an eight-meaningful-change analysis limit; the launcher does not change it or any citation, security, workspace or AI resource guard.

**Learning/interview example:** process identity is more than a PID. A PID can be reused, so shutdown checks the recorded start time and executable before stopping a process.

## Start and stop in ordinary PowerShell

For the **current failed run only**, first confirm that PID 17592 is the Node process started at `2026-12-07 15:51:33` and owns port 4173. If either check differs, do not stop it; report the output instead.

```powershell
Set-Location D:\Python\changelen-ai
Get-Process -Id 17592 | Select-Object Id,ProcessName,Path,StartTime
netstat -ano -p tcp | Select-String ':4173'
$oldPreview = Get-Process -Id 17592 -ErrorAction Stop
$portOwner = netstat -ano -p tcp | Select-String '^\s*TCP\s+127\.0\.0\.1:4173\s+\S+\s+LISTENING\s+17592\s*$'
if ($oldPreview.Path -ne 'C:\Program Files\nodejs\node.exe' -or $oldPreview.StartTime.ToString('yyyy-MM-dd HH:mm:ss') -ne '2026-12-07 15:51:33' -or -not $portOwner) { throw 'Identity or port changed; do not stop this process.' }
Stop-Process -Id 17592
```

`Stop-Process` needs no administrator rights for your own process. The shutdown script cannot stop this particular Node process because the earlier failure happened before its state was recorded. It does not stop Ollama or delete data.

Open PowerShell without administrator rights. Use synthetic documents for the demo. Close memory-heavy programs normally if available RAM is below 3 GiB; 4 GiB or more is preferred for inference. Start the existing Ollama Windows app first, or run `ollama serve` in a separate terminal if it is not already running.

```powershell
Set-Location D:\Python\changelen-ai
.\.venv\Scripts\python.exe scripts\check_resources.py
ollama list
Test-Path .\frontend\dist\index.html
.\scripts\start_changelens.ps1
```

Expected: resource values above the guard, `llama3.2:3b` in the model list, `True` for the build, then `ChangeLens AI ready at http://127.0.0.1:4173/`. The browser opens only after the backend and preview pass health checks. This uses ports 8000 and 4173. To start the rollback architecture instead, use `-Architecture baseline` after stopping the current run. For terminal-only verification, add `-NoBrowser`.

Check and stop from the project directory:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8000/models/status
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:4173/
.\scripts\stop_changelens.ps1
```

Expected health: `status: ok`, `database: ok`; model status: `available: true`, `selected_model: llama3.2:3b`; frontend HTTP 200. After shutdown, only the two launcher-managed application processes stop. Ollama stays available. A second shutdown reports that nothing is managed.

## Troubleshooting and safety

- Missing build: from `frontend`, run the existing `npm run build`, then return to the project root. This does not install packages.
- Ollama unavailable: start its existing Windows app and check `ollama list`; the script never pulls a model.
- Insufficient RAM/disk: close memory-heavy apps or free disk space normally; do not lower application safeguards.
- Occupied port: stop the conflicting program normally. The launcher never kills a port occupant.
- Startup failure: inspect the reported `.cache/runtime/<run-id>/backend.err.log` or `frontend.err.log`. If a managed state remains, run `stop_changelens.ps1`. Do not delete databases or indexes to resolve startup failures.
- Stale or altered process identity: shutdown refuses to stop it and retains the state file for inspection. Check the recorded PID, start time and executable before any manual cleanup.
- The managed development runner hit Windows `spawn EPERM` while Vite loaded its configuration. Backend health/model checks passed and the launcher cleaned up its managed backend. The same repository's earlier Vite/Playwright work succeeded in ordinary PowerShell. The full Stage 8.1 lifecycle is therefore **not yet verified**; the owner must run the above commands in ordinary PowerShell.

The app is a local portfolio prototype, not an independently validated production system. On 30 synthetic development cases, impact macro-F1 was **0.737689** against agent-authored labels and **0.689458** against AI-assisted R1. The original **0.75** target remains unmet. Independent human review and a fresh held-out evaluation are deferred, not passed. Treat findings and severity as advisory.

## Stage 8.1 verification gate

Focused PowerShell syntax, startup-race, PID identity and port checks passed **12/12**. A real managed-child shutdown test passed, including refusal to stop a child with an altered recorded start time. The managed runner could not complete its own frontend startup because Vite's esbuild child process returned `spawn EPERM`; the owner's subsequent ordinary-PowerShell run exposed the separate transient path-reading race described above. To close this gate, run one successful normal start, health/model/frontend checks and managed shutdown in ordinary PowerShell after the confirmed one-time PID cleanup; report the outputs and any error logs. Do not proceed to Stage 8.2 without owner approval.
