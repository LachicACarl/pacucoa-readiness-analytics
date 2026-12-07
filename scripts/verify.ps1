$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root 'backend/.venv/Scripts/python.exe'
& $python -m pytest (Join-Path $root 'backend/tests')
if ($LASTEXITCODE -ne 0) { throw 'Backend tests failed.' }
Push-Location (Join-Path $root 'frontend')
try { & npm.cmd run check; if ($LASTEXITCODE -ne 0) { throw 'Frontend type check failed.' }; & npm.cmd run build; if ($LASTEXITCODE -ne 0) { throw 'Frontend production build failed.' } } finally { Pop-Location }
Write-Host 'Backend tests, frontend type check and production build passed.'
