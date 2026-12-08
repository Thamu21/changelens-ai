$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'local_runtime_common.ps1')
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$statePath = Join-Path $root '.cache\runtime\managed-processes.json'
if (-not (Test-Path -LiteralPath $statePath)) {
    Write-Host 'No script-managed ChangeLens AI process state exists. Nothing was stopped.'
    return
}
$state = Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json
if ($state.schema -ne 1 -or -not [string]::Equals([string]$state.root, $root, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw 'Managed process state is invalid or belongs to another project path. No process was stopped.'
}
$expectedPython = (Resolve-Path (Join-Path $root '.venv\Scripts\python.exe')).Path
$node = Get-Command node.exe -ErrorAction SilentlyContinue
if (-not $state.backend -or -not [string]::Equals([string]$state.backend.executable, $expectedPython, [System.StringComparison]::OrdinalIgnoreCase) -or
    ($state.frontend -and (-not $node -or -not [string]::Equals([string]$state.frontend.executable, $node.Source, [System.StringComparison]::OrdinalIgnoreCase)))) {
    throw 'Managed process state has unexpected executables. No process was stopped.'
}
$mismatch = $false
foreach ($entry in @($state.frontend, $state.backend)) {
    if ($null -eq $entry) { continue }
    $process = Get-Process -Id ([int]$entry.pid) -ErrorAction SilentlyContinue
    if (-not $process) { continue }
    if (-not (Test-ChangelensProcessIdentity -Identity $entry)) {
        Write-Warning "Process $($entry.pid) no longer matches the recorded start time and executable. It was not stopped."
        $mismatch = $true
        continue
    }
    Stop-ChangelensManagedProcess -Identity $entry | Out-Null
    Write-Host "Stopped managed application process $($entry.pid)."
}
if ($mismatch) { throw "One process identity differed; state retained at $statePath for inspection. No unrelated process was stopped." }
Remove-Item -LiteralPath $statePath -Force
Write-Host 'ChangeLens AI application processes stopped. Ollama and all stored documents, indexes, databases and reports were left untouched.'
