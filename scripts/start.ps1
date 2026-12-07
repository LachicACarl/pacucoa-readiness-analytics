$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path (Join-Path $root '.env'))) { throw 'Run scripts/setup.ps1 and configure .env first.' }
$backend = Start-Process -FilePath (Join-Path $root 'backend/.venv/Scripts/python.exe') -ArgumentList '-m','uvicorn','app.main:app','--app-dir',(Join-Path $root 'backend'),'--reload','--host','127.0.0.1','--port','8000' -WorkingDirectory $root -PassThru -WindowStyle Hidden
$frontend = Start-Process -FilePath 'npm.cmd' -ArgumentList 'run','dev','--','--host','127.0.0.1' -WorkingDirectory (Join-Path $root 'frontend') -PassThru -WindowStyle Hidden
@{ backendPid = $backend.Id; frontendPid = $frontend.Id } | ConvertTo-Json | Set-Content (Join-Path $root '.dev-processes.json')
Write-Host "API PID $($backend.Id); web PID $($frontend.Id). Open http://localhost:5173."
