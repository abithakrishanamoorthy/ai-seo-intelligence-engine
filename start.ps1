# Starts everything, each service in its own window. Use -Memory to run without MongoDB.
param([switch]$Memory, [switch]$Demo)
$root = $PSScriptRoot
function Open-Service($dir, $command) {
    Start-Process powershell -ArgumentList '-NoExit', '-Command', "Set-Location '$root\$dir'; $command"
}
if ($Demo) { Open-Service 'demo/sites' 'python serve.py' }
Open-Service 'ai-engine' '.\.venv\Scripts\python -m uvicorn app.main:app --port 8000'
$run = '.\mvnw.cmd spring-boot:run'
if ($Memory) { $run += " '-Dspring-boot.run.profiles=memory'" }
if ($Demo) { $run = "`$env:SEO_ALLOW_PRIVATE='true'; " + $run }
Open-Service 'backend' $run
Open-Service 'frontend' 'npm run dev'
Write-Host 'Open http://localhost:5173 once the backend has started.'
