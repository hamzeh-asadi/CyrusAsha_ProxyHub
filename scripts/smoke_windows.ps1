param(
    [string]$Executable = ".\dist\CyrusAsha_ProxyHub-Windows-x64.exe"
)

$ErrorActionPreference = "Stop"
$resolvedExecutable = (Resolve-Path $Executable).Path

# The application must use only its bundled Python runtime, not the developer tools
# installed in the hosted runner. Keep only the Windows system directories on PATH.
$env:PATH = "$env:WINDIR\System32;$env:WINDIR"
Remove-Item Env:PYTHONHOME -ErrorAction SilentlyContinue
Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue

$process = Start-Process -FilePath $resolvedExecutable -ArgumentList "--no-browser" -PassThru
$ready = $false
try {
    for ($attempt = 0; $attempt -lt 30; $attempt++) {
        $process.Refresh()
        if ($process.HasExited) {
            throw "The portable executable exited before the local dashboard became ready (exit $($process.ExitCode))."
        }
        try {
            $page = Invoke-WebRequest -Uri "http://127.0.0.1:9090/" -UseBasicParsing -TimeoutSec 2
            if ($page.StatusCode -eq 200 -and $page.Content.Contains("CyrusAsha ProxyHub")) {
                $tokenMatch = [regex]::Match($page.Content, 'name="cyrusasha-session" content="([^"]+)"')
                if (-not $tokenMatch.Success) {
                    throw "The dashboard did not embed its local session token."
                }
                $headers = @{ "X-CyrusAsha-Token" = $tokenMatch.Groups[1].Value }
                $state = Invoke-RestMethod -Uri "http://127.0.0.1:9090/api/state" -Headers $headers -TimeoutSec 5
                if (-not $state.proxies.http.running -or -not $state.proxies.socks5.running) {
                    throw "The packaged app started without both expected loopback proxy listeners."
                }
                $ready = $true
                break
            }
        }
        catch {
            if ($attempt -eq 29) {
                throw
            }
        }
        Start-Sleep -Milliseconds 500
    }
    if (-not $ready) {
        throw "The packaged app did not start the dashboard and both proxy listeners within 15 seconds."
    }
}
finally {
    $process.Refresh()
    if (-not $process.HasExited) {
        Stop-Process -Id $process.Id -Force
        $process.WaitForExit(5000)
    }
}

Write-Host "Portable executable started the dashboard and both local proxies with no Python runtime on PATH."
