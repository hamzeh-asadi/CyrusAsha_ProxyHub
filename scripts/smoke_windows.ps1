param(
    [string]$Executable = ".\dist\CyrusAsha_ProxyHub-Windows-x64.exe"
)

$ErrorActionPreference = "Stop"
$resolvedExecutable = (Resolve-Path $Executable).Path
$processName = [IO.Path]::GetFileNameWithoutExtension($resolvedExecutable)

# Confirm the PE executable exposes the CyrusAsha application icon, not only a
# logo inside the window. Compare the icon Windows extracts from the EXE with
# the source multi-size ICO supplied to PyInstaller.
Add-Type -AssemblyName System.Drawing
$brandIconPath = (Resolve-Path (Join-Path $PSScriptRoot "..\assets\CyrusAsha-Icon.ico")).Path
$executableIcon = [System.Drawing.Icon]::ExtractAssociatedIcon($resolvedExecutable)
if ($null -eq $executableIcon) {
    throw "Windows could not extract an application icon from the executable."
}
$brandIcon = [System.Drawing.Icon]::new($brandIconPath, $executableIcon.Width, $executableIcon.Height)
$actualBitmap = $executableIcon.ToBitmap()
$brandBitmap = $brandIcon.ToBitmap()
try {
    $difference = 0
    $comparedChannels = 0
    for ($y = 0; $y -lt $actualBitmap.Height; $y++) {
        for ($x = 0; $x -lt $actualBitmap.Width; $x++) {
            $actualPixel = $actualBitmap.GetPixel($x, $y)
            $brandPixel = $brandBitmap.GetPixel($x, $y)
            if ($brandPixel.A -gt 8 -or $actualPixel.A -gt 8) {
                $difference += [Math]::Abs([int]$actualPixel.R - [int]$brandPixel.R)
                $difference += [Math]::Abs([int]$actualPixel.G - [int]$brandPixel.G)
                $difference += [Math]::Abs([int]$actualPixel.B - [int]$brandPixel.B)
                $comparedChannels += 3
            }
        }
    }
    if ($comparedChannels -eq 0 -or ($difference / [double]$comparedChannels) -gt 8) {
        throw "The executable's application icon does not match the CyrusAsha ICO."
    }
}
finally {
    $actualBitmap.Dispose()
    $brandBitmap.Dispose()
    $executableIcon.Dispose()
    $brandIcon.Dispose()
}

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

    # PyInstaller one-file builds can have a monitor process and a separate GUI child.
    # Find the actual titled window instead of assuming Start-Process returned that child.
    $launcher = Start-Process -FilePath $resolvedExecutable -PassThru
    $window = $null
    for ($attempt = 0; $attempt -lt 100; $attempt++) {
        $processes = Get-Process -Name $processName -ErrorAction SilentlyContinue
        foreach ($candidate in $processes) {
            $candidate.Refresh()
            if ($candidate.MainWindowHandle -ne 0 -and $candidate.MainWindowTitle -eq "CyrusAsha ProxyHub") {
                $window = $candidate
                break
            }
        }
        if ($null -ne $window) {
            break
        }
        $launcher.Refresh()
        if ($launcher.HasExited) {
            throw "The desktop app exited before showing its window (exit $($launcher.ExitCode))."
        }
        Start-Sleep -Milliseconds 300
    }
    if ($null -eq $window) {
        $remaining = (Get-Process -Name $processName -ErrorAction SilentlyContinue |
            ForEach-Object { "PID $($_.Id): '$($_.MainWindowTitle)'" }) -join "; "
        throw "The desktop app did not show its taskbar window within 30 seconds. Processes: $remaining"
    }

    try {
        [void]$window.CloseMainWindow()
        if (-not $window.WaitForExit(5000)) {
            Stop-Process -Id $window.Id -Force
            $window.WaitForExit(5000)
        }
    }
    finally {
        $launcher.Refresh()
        if (-not $launcher.HasExited -and -not $launcher.WaitForExit(5000)) {
            Stop-Process -Id $launcher.Id -Force
            $launcher.WaitForExit(5000)
        }
    }
}
finally {
    Remove-Item $smokeFolder -Recurse -Force -ErrorAction SilentlyContinue
}

Write-Host "Portable desktop app icon matched CyrusAsha, opened its taskbar window, and passed the bundled loopback proxy test without Python on PATH."
