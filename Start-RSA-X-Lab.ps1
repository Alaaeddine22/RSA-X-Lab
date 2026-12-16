param(
    [ValidateSet("Docker", "Python")]
    [string]$Mode = "Docker",
    [ValidateRange(1024,65535)]
    [int]$Port = 8501,
    [switch]$SkipSmoke
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

function Invoke-Checked {
    param([string]$Program, [string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$Program $($Arguments -join ' ') a echoue (code $LASTEXITCODE)."
    }
}

if ($Mode -eq "Docker") {
    if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
        throw "Docker Desktop est absent. Installez-le ou utilisez -Mode Python."
    }
    $env:RSA_X_LAB_PORT = "$Port"
    Invoke-Checked -Program "docker" -Arguments @("info", "--format", "{{.ServerVersion}}")
    Invoke-Checked -Program "docker" -Arguments @("compose", "config", "--quiet")
    Invoke-Checked -Program "docker" -Arguments @("compose", "up", "-d", "--build", "--wait", "--wait-timeout", "120")
    Invoke-Checked -Program "docker" -Arguments @("compose", "ps")
    $health = Invoke-WebRequest -Uri "http://localhost:$Port/_stcore/health" -UseBasicParsing -TimeoutSec 15
    if ($health.StatusCode -ne 200) { throw "Service HTTP non valide." }
    if (-not $SkipSmoke) {
        Invoke-Checked -Program "docker" -Arguments @("compose","exec","-T","lab","python","-m","src.runtime_smoke","--http")
    }
    Write-Host "RSA-X-Lab est accessible sur http://localhost:$Port" -ForegroundColor Green
    Write-Host "Pour arreter le service sans effacer les donnees : docker compose down"
} else {
    if (-not (Test-Path ".venv\Scripts\python.exe")) {
        Invoke-Checked -Program "py" -Arguments @("-3.12","-m","venv",".venv")
    }
    $python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
    Invoke-Checked -Program $python -Arguments @("-m","pip","install","-r","requirements.txt")
    if (-not $SkipSmoke) {
        Invoke-Checked -Program $python -Arguments @("-m","src.runtime_smoke")
    }
    Write-Host "RSA-X-Lab : http://localhost:$Port (Ctrl+C pour arreter)" -ForegroundColor Green
    Invoke-Checked -Program $python -Arguments @("-m","streamlit","run","streamlit_app.py","--server.port","$Port")
}
