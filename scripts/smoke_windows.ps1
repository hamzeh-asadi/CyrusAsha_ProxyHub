param(
    [string]$Executable = ".\dist\CyrusAsha_ProxyHub-Windows-x64.exe"
)

$ErrorActionPreference = "Stop"
$resolvedExecutable = (Resolve-Path $Executable).Path

# The application must use only its bundled Python/Tk runtime, not developer tools
# installed in the hosted runner. Keep only Windows system directories on PATH.
$env:PATH = "$env:WINDIR\System32;$env:WINDIR"
Remove-Item Env:PYTHONHOME -ErrorAction SilentlyContinue
Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue

$smokeFolder = Join-Path $env:TEMP ("CyrusAsha-smoke-" + [guid]::NewGuid().ToString("N"))
$configPath = Join-Path $smokeFolder "config.json"
New-Item -ItemType Directory -Path $smokeFolder | Out-Null
try {
    $selfTest = Start-Process -FilePath $resolvedExecutable -ArgumentList @("--self-test", "--config", $configPath) -PassThru -Wait
    if ($selfTest.ExitCode -ne 0) {
        throw "The bundled proxy runtime self-test failed with exit $($selfTest.ExitCode)."
    }

    # Launch the actual window separately to verify the packaged Tk GUI and taskbar window.
    $window = Start-Process -FilePath $resolvedExecutable -PassThru
    $windowReady = $false
    try {
        for ($attempt = 0; $attempt -lt 30; $attempt++) {
            $window.Refresh()
            if ($window.HasExited) {
                throw "The desktop app exited before showing its window (exit $($window.ExitCode))."
            }
            if ($window.MainWindowHandle -ne 0 -and $window.MainWindowTitle -eq "CyrusAsha ProxyHub") {
                $windowReady = $true
                break
            }
            Start-Sleep -Milliseconds 300
        }
        if (-not $windowReady) {
            throw "The desktop app did not show its CyrusAsha ProxyHub taskbar window within 9 seconds."
        }
    }
    finally {
        $window.Refresh()
        if (-not $window.HasExited) {
            [void]$window.CloseMainWindow()
            if (-not $window.WaitForExit(5000)) {
                Stop-Process -Id $window.Id -Force
                $window.WaitForExit(5000)
            }
        }
    }
}
finally {
    Remove-Item $smokeFolder -Recurse -Force -ErrorAction SilentlyContinue
}

Write-Host "Portable desktop app opened its taskbar window and passed the bundled loopback proxy test without Python on PATH."
