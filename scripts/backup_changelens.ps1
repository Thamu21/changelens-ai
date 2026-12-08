param(
    [Parameter(Mandatory=$true)][string]$Destination,
    [string]$DataDir
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw 'Existing Python virtual environment is missing; no backup was started.' }
$arguments = @((Join-Path $PSScriptRoot 'storage_archive.py'), 'backup', '--destination', $Destination)
if ($DataDir) { $arguments += @('--data-dir', $DataDir) }
& $python @arguments
if ($LASTEXITCODE -ne 0) { throw 'Backup failed. Existing application data was not changed; read the preceding error.' }
