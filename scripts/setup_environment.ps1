# Idempotent Windows PowerShell setup script for Global News Intelligence Platform
$ErrorActionPreference = "Stop"

Write-Host "=== 1. Checking Python ==="
python --version

Write-Host "=== 2. Checking Java ==="
java -version

Write-Host "=== 3. Creating/Verifying .venv ==="
if (-not (Test-Path ".venv")) {
    python -m venv .venv
    Write-Host "Created .venv"
} else {
    Write-Host ".venv already exists"
}

Write-Host "=== 4. Activating .venv & Installing Dependencies ==="
& .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt

Write-Host "=== 5. Running Spark Verification Tests ==="
python -m pytest tests/test_spark_session.py -v

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n[SUCCESS] Environment setup and Spark verification passed!" -ForegroundColor Green
} else {
    Write-Host "`n[FAILURE] Spark verification tests failed." -ForegroundColor Red
    exit $LASTEXITCODE
}
