# Sams Logistic AI Tool Hub - one-click demo launcher
Write-Host "Starting Sams Logistic AI Tool Hub..." -ForegroundColor Cyan
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Start-Process python -ArgumentList "-m", "uvicorn", "backend.main:app", "--port", "8000" -WorkingDirectory $root
Start-Process npm.cmd -ArgumentList "run", "dev" -WorkingDirectory (Join-Path $root "frontend")
Start-Sleep -Seconds 6
Start-Process "http://localhost:5173"
Write-Host "Backend : http://localhost:8000 (docs at /docs)" -ForegroundColor Green
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Green
