# Knowledge Pilot — sobe a API usando sempre o Python do venv (evita ModuleNotFoundError).
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$Py = Join-Path $Root "venv\Scripts\python.exe"
if (-not (Test-Path $Py)) {
    Write-Host "Crie o ambiente virtual primeiro:" -ForegroundColor Yellow
    Write-Host "  python -m venv venv" -ForegroundColor Cyan
    exit 1
}

Write-Host "Instalando dependencias (requirements.txt)..." -ForegroundColor DarkGray
& $Py -m pip install -r (Join-Path $Root "requirements.txt")

Write-Host "Iniciando http://127.0.0.1:8000 ..." -ForegroundColor Green
& $Py -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
