$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path (Join-Path $root '.env'))) { Copy-Item (Join-Path $root '.env.example') (Join-Path $root '.env') }
Write-Host 'Created .env from .env.example. Set a secure APP_SECRET_KEY and local DATABASE_URL before starting the API.'
$pythonVersion = & python --version 2>&1
if ($pythonVersion -notmatch 'Python 3\.(12|13)\.') { throw "Install Python 3.12 or 3.13 before setup. Found: $pythonVersion" }
& python -m venv (Join-Path $root 'backend/.venv')
if ($LASTEXITCODE -ne 0) { throw 'Could not create virtual environment. Install Python 3.12 or 3.13 and retry.' }
& (Join-Path $root 'backend/.venv/Scripts/python.exe') -m pip install --upgrade pip
& (Join-Path $root 'backend/.venv/Scripts/python.exe') -m pip install -e (Join-Path $root 'backend[dev]')
if ($LASTEXITCODE -ne 0) { throw 'Backend dependency installation failed.' }
Push-Location (Join-Path $root 'frontend')
try { & npm.cmd install; if ($LASTEXITCODE -ne 0) { throw 'Frontend dependency installation failed.' } } finally { Pop-Location }
Write-Host 'Setup complete. Ensure MySQL database/user exist, then run scripts/start.ps1.'
