# Launch CAUSAL Phase 1 MVP locally (Backend + Frontend)
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot

$BackendPython = Join-Path $Root 'backend\.venv\Scripts\python.exe'
$NpmCmd = 'C:\Program Files\nodejs\npm.cmd'

Write-Host "Starting CAUSAL Backend on http://127.0.0.1:8765 ..." -ForegroundColor Cyan
Start-Process -FilePath $BackendPython -ArgumentList '-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', '8765' -WorkingDirectory (Join-Path $Root 'backend')

Write-Host "Starting CAUSAL Frontend on http://localhost:5173 ..." -ForegroundColor Cyan
Start-Process -FilePath $NpmCmd -ArgumentList 'run', 'dev' -WorkingDirectory (Join-Path $Root 'frontend')
