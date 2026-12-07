$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$pidFile = Join-Path $root '.dev-processes.json'
if (-not (Test-Path $pidFile)) { Write-Host 'No saved development process IDs found.'; exit 0 }
$processes = Get-Content $pidFile -Raw | ConvertFrom-Json
foreach ($id in @($processes.backendPid, $processes.frontendPid)) { if (Get-Process -Id $id -ErrorAction SilentlyContinue) { Stop-Process -Id $id -Force } }
Remove-Item $pidFile
Write-Host 'Stopped saved development processes.'
