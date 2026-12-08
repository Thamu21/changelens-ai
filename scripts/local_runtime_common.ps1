Set-StrictMode -Version Latest

function Test-ChangelensPortAvailable {
    param([Parameter(Mandatory=$true)][int]$Port)
    $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Parse('127.0.0.1'), $Port)
    try {
        $listener.Start()
        return $true
    } catch [System.Net.Sockets.SocketException] {
        return $false
    } finally {
        $listener.Stop()
    }
}

function Get-ChangelensProcessIdentity {
    param(
        [Parameter(Mandatory=$true)][int]$ProcessId,
        [ValidateRange(0,10)][int]$WaitForExecutableSeconds = 0
    )
    $deadline = (Get-Date).AddSeconds($WaitForExecutableSeconds)
    do {
        $process = Get-Process -Id $ProcessId -ErrorAction Stop
        if ($process.Path) {
            return [ordered]@{
                pid = $process.Id
                started_utc_ticks = $process.StartTime.ToUniversalTime().Ticks
                executable = $process.Path
            }
        }
        if ((Get-Date) -ge $deadline) { break }
        Start-Sleep -Milliseconds 100
    } while ($true)
    throw "Cannot verify executable path for process $ProcessId after $WaitForExecutableSeconds seconds."
}

function Get-ChangelensStartedProcessIdentity {
    param(
        [Parameter(Mandatory=$true)][System.Diagnostics.Process]$Process,
        [Parameter(Mandatory=$true)][string]$ExpectedExecutable
    )
    $identity = Get-ChangelensProcessIdentity -ProcessId $Process.Id -WaitForExecutableSeconds 5
    if (-not [string]::Equals([string]$identity.executable, $ExpectedExecutable,
            [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Launched process $($Process.Id) has an unexpected executable; it will not be managed or stopped automatically."
    }
    if ([long]$identity.started_utc_ticks -ne $Process.StartTime.ToUniversalTime().Ticks) {
        throw "Launched process $($Process.Id) changed identity during startup; it will not be managed or stopped automatically."
    }
    return $identity
}

function Test-ChangelensProcessIdentity {
    param([Parameter(Mandatory=$true)]$Identity)
    try {
        $actual = Get-ChangelensProcessIdentity -ProcessId ([int]$Identity.pid)
        return ($actual.started_utc_ticks -eq [long]$Identity.started_utc_ticks -and
            [string]::Equals($actual.executable, [string]$Identity.executable,
                [System.StringComparison]::OrdinalIgnoreCase))
    } catch {
        return $false
    }
}

function Stop-ChangelensManagedProcess {
    param([Parameter(Mandatory=$true)]$Identity)
    if (-not (Test-ChangelensProcessIdentity -Identity $Identity)) { return $false }
    Stop-Process -Id ([int]$Identity.pid) -ErrorAction Stop
    try { Wait-Process -Id ([int]$Identity.pid) -Timeout 10 -ErrorAction Stop } catch [Microsoft.PowerShell.Commands.ProcessCommandException] { }
    return $true
}
