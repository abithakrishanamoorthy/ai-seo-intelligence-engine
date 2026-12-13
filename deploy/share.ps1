# Puts the demo online at a temporary https address. Stop it with: .\deploy\share.ps1 -Stop
param([switch]$Stop)
$root = Split-Path $PSScriptRoot
$work = "$env:LOCALAPPDATA\seo-demo"
$pidFile = "$work\pids.txt"
New-Item -ItemType Directory -Force $work | Out-Null

if (Test-Path $pidFile) {
    foreach ($id in Get-Content $pidFile) { taskkill /T /F /PID $id 2>$null | Out-Null }
    Remove-Item $pidFile
}
if ($Stop) { Write-Host 'Demo stopped.'; return }

$busy = Get-NetTCPConnection -LocalPort 8000, 8001, 8002, 8080, 8090 -State Listen -ErrorAction SilentlyContinue
if ($busy) { throw 'The app is already running. Close its windows first, then run this again.' }

$cloudflared = "$work\cloudflared.exe"
if (-not (Test-Path $cloudflared)) {
    Write-Host 'Downloading cloudflared...'
    $ProgressPreference = 'SilentlyContinue'
    Invoke-WebRequest 'https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe' -OutFile $cloudflared
}

Push-Location "$root\frontend"
npm run build | Out-Null
Pop-Location

$bytes = New-Object byte[] 12
[Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
$env:DEMO_PASSWORD = [Convert]::ToBase64String($bytes) -replace '[+/=]', 'x'
$env:SEO_ALLOW_PRIVATE = 'true'   # for the demo shops; share.py refuses every other address
$env:GEMINI_API_KEY = [Environment]::GetEnvironmentVariable('GEMINI_API_KEY', 'User')

function Start-Part($name, $dir, $file, $arguments) {
    $p = Start-Process $file -ArgumentList $arguments -WorkingDirectory $dir -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput "$work\$name.log" -RedirectStandardError "$work\$name.err"
    Add-Content $pidFile $p.Id
}

Start-Part 'sites' "$root\demo\sites" 'python' 'serve.py'
Start-Part 'ai' "$root\ai-engine" "$root\ai-engine\.venv\Scripts\python.exe" '-m uvicorn app.main:app --port 8000'
Start-Part 'backend' "$root\backend" "$root\backend\mvnw.cmd" '-q -B spring-boot:run'
Start-Part 'gate' $root 'python' 'deploy\share.py'
Start-Part 'tunnel' $work $cloudflared 'tunnel --url http://127.0.0.1:8090 --no-autoupdate'

Write-Host 'Starting (about a minute)...'
$url = $null
foreach ($i in 1..90) {
    Start-Sleep 2
    $match = Select-String -Path "$work\tunnel.err" -Pattern 'https://[a-z0-9-]+\.trycloudflare\.com' -ErrorAction SilentlyContinue | Select-Object -First 1
    $ready = Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue
    if ($match -and $ready) { $url = $match.Matches[0].Value; break }
}
if (-not $url) { throw "Did not start. See the logs in $work" }

Write-Host "`nLink:     $url`nUser:     demo`nPassword: $env:DEMO_PASSWORD`n"
Write-Host 'Analyse http://localhost:8001 with competitor http://localhost:8002.'
Write-Host 'Stop it with: .\deploy\share.ps1 -Stop'
