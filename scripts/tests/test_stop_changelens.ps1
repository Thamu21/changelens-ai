$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
. (Join-Path $root 'scripts\local_runtime_common.ps1')
$statePath = Join-Path $root '.cache\runtime\managed-processes.json'
if (Test-Path -LiteralPath $statePath) { throw 'A managed application is already recorded; refusing to run the shutdown test.' }
$python = (Resolve-Path (Join-Path $root '.venv\Scripts\python.exe')).Path
$child = $null
$identity = $null
try {
    $child = Start-Process -FilePath $python -ArgumentList '-c "import time; time.sleep(60)"' -WindowStyle Hidden -PassThru
    $identity = Get-ChangelensProcessIdentity -ProcessId $child.Id
    New-Item -ItemType Directory -Path (Split-Path $statePath) -Force | Out-Null
    [ordered]@{ schema = 1; root = $root; architecture = 'portfolio_candidate'; backend = $identity; frontend = $null; logs = $null } |
        ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $statePath -Encoding UTF8
    $altered = [ordered]@{ pid = $identity.pid; started_utc_ticks = ([long]$identity.started_utc_ticks + 1); executable = $identity.executable }
    [ordered]@{ schema = 1; root = $root; architecture = 'portfolio_candidate'; backend = $altered; frontend = $null; logs = $null } |
        ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $statePath -Encoding UTF8
    $refused = $false
    try { & (Join-Path $root 'scripts\stop_changelens.ps1') } catch { $refused = $true }
    if (-not $refused -or -not (Test-ChangelensProcessIdentity -Identity $identity)) {
        throw 'Shutdown did not refuse a mismatched process identity.'
    }
    [ordered]@{ schema = 1; root = $root; architecture = 'portfolio_candidate'; backend = $identity; frontend = $null; logs = $null } |
        ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $statePath -Encoding UTF8
    & (Join-Path $root 'scripts\stop_changelens.ps1')
    if (Test-Path -LiteralPath $statePath) { throw 'Shutdown left the managed state file behind.' }
    if (Test-ChangelensProcessIdentity -Identity $identity) { throw 'Shutdown did not stop the recorded child process.' }
    Write-Host 'Stage 8.1 managed-child shutdown integration check: passed.'
} finally {
    if ($identity -and (Test-ChangelensProcessIdentity -Identity $identity)) {
        Stop-ChangelensManagedProcess -Identity $identity | Out-Null
    }
    if (Test-Path -LiteralPath $statePath) { Remove-Item -LiteralPath $statePath -Force }
}
