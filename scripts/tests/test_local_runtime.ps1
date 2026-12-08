$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
foreach ($name in @('local_runtime_common.ps1','start_changelens.ps1','stop_changelens.ps1')) {
    $tokens = $null
    $parseErrors = $null
    [System.Management.Automation.Language.Parser]::ParseFile((Join-Path $root "scripts\$name"), [ref]$tokens, [ref]$parseErrors) | Out-Null
    if ($parseErrors.Count -gt 0) { throw "PowerShell syntax error in $name`: $($parseErrors[0])" }
}
. (Join-Path $root 'scripts\local_runtime_common.ps1')
$self = Get-ChangelensProcessIdentity -ProcessId $PID
if (-not (Test-ChangelensProcessIdentity -Identity $self)) { throw 'Current process identity was not recognized.' }
$script:pathReadCount = 0
function Get-Process {
    param([int]$Id, [string]$ErrorAction)
    $script:pathReadCount++
    if ($script:pathReadCount -le 2) {
        return [pscustomobject]@{ Id = $Id; Path = $null; StartTime = (Microsoft.PowerShell.Management\Get-Process -Id $Id).StartTime }
    }
    return Microsoft.PowerShell.Management\Get-Process -Id $Id
}
try {
    $retried = Get-ChangelensProcessIdentity -ProcessId $PID -WaitForExecutableSeconds 2
    if ($script:pathReadCount -ne 3 -or $retried.executable -ne $self.executable) {
        throw 'Transient missing executable path was not retried and verified.'
    }
} finally { Remove-Item Function:Get-Process }
$currentProcess = Get-Process -Id $PID
if (-not (Get-ChangelensStartedProcessIdentity -Process $currentProcess -ExpectedExecutable $self.executable)) {
    throw 'A launched process with the expected executable was not verified.'
}
$wrongLauncherAccepted = $false
try { Get-ChangelensStartedProcessIdentity -Process $currentProcess -ExpectedExecutable 'C:\wrong-launcher.exe' | Out-Null; $wrongLauncherAccepted = $true } catch { }
if ($wrongLauncherAccepted) { throw 'A process with an unexpected launcher executable was accepted.' }
$wrongStart = [pscustomobject]@{ pid = $self.pid; started_utc_ticks = ([long]$self.started_utc_ticks + 1); executable = $self.executable }
if (Test-ChangelensProcessIdentity -Identity $wrongStart) { throw 'Reused PID with wrong start time was accepted.' }
$wrongExecutable = [pscustomobject]@{ pid = $self.pid; started_utc_ticks = $self.started_utc_ticks; executable = 'C:\not-the-managed-program.exe' }
if (Test-ChangelensProcessIdentity -Identity $wrongExecutable) { throw 'Wrong executable was accepted.' }
if (Test-ChangelensProcessIdentity -Identity ([pscustomobject]@{ pid = 2147483647; started_utc_ticks = 0; executable = 'missing' })) { throw 'Missing process was accepted.' }
$listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Parse('127.0.0.1'), 0)
$listener.Start()
$port = ([System.Net.IPEndPoint]$listener.LocalEndpoint).Port
try {
    if (Test-ChangelensPortAvailable -Port $port) { throw 'Occupied localhost port was accepted.' }
} finally { $listener.Stop() }
if (-not (Test-ChangelensPortAvailable -Port $port)) { throw 'Released localhost port remained blocked.' }
Write-Host 'Stage 8.1 PowerShell syntax, startup race, process identity and occupied-port checks: 12 passed.'
