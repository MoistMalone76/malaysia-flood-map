# Start the JPS live-gauges proxy (port 8899).
# Run with: powershell -ExecutionPolicy Bypass -File .\start_jps_proxy.ps1
# Stop with Ctrl+C in the window it opens.

$ErrorActionPreference = 'Stop'
Set-Location -Path $PSScriptRoot

# Free port 8899 if an old proxy instance is still running.
$listeners = Get-NetTCPConnection -State Listen -LocalPort 8899 -ErrorAction SilentlyContinue
foreach ($listener in $listeners) {
    try {
        Stop-Process -Id $listener.OwningProcess -Force -ErrorAction Stop
        Write-Host "Stopped old proxy process $($listener.OwningProcess) on port 8899."
    } catch {
        Write-Warning "Could not stop process $($listener.OwningProcess): $_"
    }
}

Write-Host 'Starting JPS proxy on http://127.0.0.1:8899/jps (Ctrl+C to stop)'
python -u (Join-Path $PSScriptRoot 'jps_proxy.py')
