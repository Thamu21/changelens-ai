param(
    [ValidateSet('portfolio_candidate','baseline')][string]$Architecture = 'portfolio_candidate',
    [switch]$NoBrowser
)

$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'local_runtime_common.ps1')
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$runtime = Join-Path $root '.cache\runtime'
$statePath = Join-Path $runtime 'managed-processes.json'
$python = Join-Path $root '.venv\Scripts\python.exe'
$build = Join-Path $root 'frontend\dist\index.html'
$embedding = Join-Path $root '.cache\models\all-MiniLM-L6-v2'

if (Test-Path -LiteralPath $statePath) {
    throw "Managed startup state already exists: $statePath. Run .\scripts\stop_changelens.ps1 first; this script will not overwrite it."
}
if (-not (Test-Path -LiteralPath $python)) { throw 'Python virtual environment is missing. Follow the existing pinned setup instructions.' }
if (-not (Test-Path -LiteralPath $build)) { throw 'Production frontend build is missing. Run npm run build from frontend, then retry.' }
if (-not (Test-Path -LiteralPath $embedding)) { throw 'Local CPU embedding model is missing. Restore the existing pinned model files; this script does not download them.' }
foreach ($port in @(8000)) {
    if (-not (Test-ChangelensPortAvailable -Port $port)) { throw "Port $port is occupied. Stop the conflicting local process normally and retry; no existing process was stopped." }
}

& $python (Join-Path $root 'scripts\check_resources.py')
if ($LASTEXITCODE -ne 0) { throw 'Resource check failed. Keep at least 6 GiB free disk and 3 GiB available RAM (4 GiB preferred). Do not lower the analysis guard.' }
try {
    $tags = Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/tags' -TimeoutSec 5
} catch {
    throw 'Ollama is unavailable on 127.0.0.1:11434. Start the existing Ollama Windows app or ollama serve, then retry.'
}
if (@($tags.models | ForEach-Object { $_.name }) -notcontains 'llama3.2:3b') {
    throw 'The required llama3.2:3b model is not installed in local Ollama. This script will not download or substitute a model.'
}

New-Item -ItemType Directory -Path $runtime -Force | Out-Null
$runId = [guid]::NewGuid().ToString('N')
$logs = Join-Path $runtime $runId
New-Item -ItemType Directory -Path $logs -ErrorAction Stop | Out-Null
$operationLockPath = Join-Path $runtime 'storage-operation.lock'
$operationLock = $null
$backend = $null
$backendIdentity = $null
$ready = $false
$previousArchitecture = [Environment]::GetEnvironmentVariable('CHANGELENS_ARCHITECTURE','Process')
try {
    try {
        $operationLock = [System.IO.File]::Open($operationLockPath, [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
    } catch [System.IO.IOException] {
        throw "A startup, backup or restore operation is already in progress ($operationLockPath). Inspect the lock before retrying."
    }
    if (Test-Path -LiteralPath $statePath) { throw "Managed startup state already exists: $statePath" }
    if (-not (Test-ChangelensPortAvailable -Port 8000)) { throw 'Port 8000 became occupied before startup; no other process was stopped.' }
    $env:CHANGELENS_ARCHITECTURE = $Architecture
    $backend = Start-Process -FilePath $python -ArgumentList @('-m','uvicorn','app.main:create_local_app','--factory','--app-dir','backend','--host','127.0.0.1','--port','8000','--no-access-log') -WorkingDirectory $root -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $logs 'backend.out.log') -RedirectStandardError (Join-Path $logs 'backend.err.log')
    $backendIdentity = Get-ChangelensStartedProcessIdentity -Process $backend -ExpectedExecutable $python
    $state = [ordered]@{ schema = 1; root = $root; architecture = $Architecture; backend = $backendIdentity; frontend = $null; logs = $logs }
    $state | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $statePath -Encoding UTF8

    $deadline = (Get-Date).AddSeconds(45)
    $healthy = $false
    while ((Get-Date) -lt $deadline) {
        if (-not (Test-ChangelensProcessIdentity -Identity $backendIdentity)) { throw "Backend exited before health check. Inspect $logs\backend.err.log." }
        try {
            $health = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/health' -TimeoutSec 2
            if ($health.status -eq 'ok' -and $health.database -eq 'ok') { $healthy = $true; break }
        } catch { }
        Start-Sleep -Milliseconds 500
    }
    if (-not $healthy) { throw "Backend health did not become ready within 45 seconds. Inspect $logs\backend.err.log and database permissions." }
    $model = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/api/models/status' -TimeoutSec 5
    if (-not $model.available -or $model.selected_model -ne 'llama3.2:3b') {
        throw "Backend selected model is unavailable or differs from llama3.2:3b. Inspect .env and $logs\backend.err.log."
    }

    $deadline = (Get-Date).AddSeconds(45)
    $frontendReady = $false
    while ((Get-Date) -lt $deadline) {
        if (-not (Test-ChangelensProcessIdentity -Identity $backendIdentity)) { throw "Application exited before frontend readiness. Inspect $logs\backend.err.log." }
        try {
            $page = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8000/' -TimeoutSec 2
            if ($page.StatusCode -eq 200 -and $page.Content -match 'ChangeLens AI') { $frontendReady = $true; break }
        } catch { }
        Start-Sleep -Milliseconds 500
    }
    if (-not $frontendReady) { throw "Frontend page did not become ready within 45 seconds. Inspect $logs\backend.err.log." }
    $ready = $true
    Write-Host "ChangeLens AI ready at http://127.0.0.1:8000/ ($Architecture)."
    Write-Host "Logs: $logs"
    Write-Host 'Stop this managed application process with .\scripts\stop_changelens.ps1.'
    if (-not $NoBrowser) {
        try { Start-Process 'http://127.0.0.1:8000/' | Out-Null }
        catch { Write-Warning 'Browser did not open automatically. Visit http://127.0.0.1:8000/ manually.' }
    }
} finally {
    if ($null -eq $previousArchitecture) { Remove-Item Env:CHANGELENS_ARCHITECTURE -ErrorAction SilentlyContinue }
    else { $env:CHANGELENS_ARCHITECTURE = $previousArchitecture }
    if (-not $ready) {
        if ($backend -and -not $backendIdentity) {
            try { $backendIdentity = Get-ChangelensStartedProcessIdentity -Process $backend -ExpectedExecutable $python }
            catch { Write-Warning "Backend process $($backend.Id) could not be verified for automatic cleanup: $_" }
        }
        if ($backendIdentity) { try { Stop-ChangelensManagedProcess -Identity $backendIdentity | Out-Null } catch { } }
        $stillManaged = $backendIdentity -and (Test-ChangelensProcessIdentity -Identity $backendIdentity)
        if (-not $stillManaged -and (Test-Path -LiteralPath $statePath)) { Remove-Item -LiteralPath $statePath -Force }
        Write-Warning "Startup failed. Logs, if created, remain at $logs. No database, upload or index files were deleted."
    }
    if ($operationLock) {
        $operationLock.Dispose()
        Remove-Item -LiteralPath $operationLockPath -Force
    }
}
