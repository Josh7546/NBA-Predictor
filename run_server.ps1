<#
run_server.ps1

Creates a virtual environment, installs dependencies, optionally creates a demo model,
and launches the Streamlit app. Designed for PowerShell on Windows.

Usage examples:
  # create venv, install deps, create demo model and run
  .\run_server.ps1 -createDemoModel

  # install deps and run (will auto-create demo model if missing)
  .\run_server.ps1

  # install deps, train real model using your CSVs, then run
  .\run_server.ps1 -trainModel
#>

param(
    [switch]$createDemoModel,
    [switch]$trainModel
)

function Check-Python {
    $py = Get-Command python -ErrorAction SilentlyContinue
    if (-not $py) {
        Write-Host "Python was not found on PATH. Please install Python 3.10+ and re-run this script." -ForegroundColor Yellow
        Start-Process "https://www.python.org/downloads/"
        exit 1
    }
}

Check-Python

if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment .venv..."
    python -m venv .venv
}

Write-Host "Activating virtual environment..."
. .\.venv\Scripts\Activate.ps1

Write-Host "Upgrading pip and installing requirements..."
python -m pip install --upgrade pip
pip install -r requirements.txt

if ($createDemoModel) {
    Write-Host "Creating demo model artifact..."
    python -m src.create_demo_model --out models/model.pkl
}

if ($trainModel) {
    Write-Host "Training model from CSVs (this may take a while)..."
    python -m src.train --data-dir Data/archive --out-dir models
}

if (-not (Test-Path "models\model.pkl")) {
    Write-Host "No model found. Creating demo model so app can show predictions..."
    python -m src.create_demo_model --out models/model.pkl
}

Write-Host "Starting Streamlit app..."
streamlit run app/streamlit_app.py
