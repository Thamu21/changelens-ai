param(
    [Parameter(Mandatory=$true)][string]$Backup,
    [string]$TargetDataDir
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw 'Existing Python virtual environment is missing; no restore was started.' }
$arguments = @((Join-Path $PSScriptRoot 'storage_archive.py'), 'restore', '--backup', $Backup)
if ($TargetDataDir) { $arguments += @('--target-data-dir', $TargetDataDir) }
& $python @arguments
if ($LASTEXITCODE -ne 0) { throw 'Restore failed. Existing application data was not overwritten; read the preceding error.' }
