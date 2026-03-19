param(
    [string]$PythonExe = "C:\Users\学习兽\AppData\Local\Programs\Python\Python310\python.exe",
    [string]$VenvDir = ".venv"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $PythonExe)) {
    Write-Host "Python not found at: $PythonExe" -ForegroundColor Red
    Write-Host "Install Python 3.10 first, then rerun this script with:" -ForegroundColor Yellow
    Write-Host ".\setup_env.ps1 -PythonExe 'C:\path\to\python.exe'" -ForegroundColor Yellow
    exit 1
}

Write-Host "Using Python:" -ForegroundColor Cyan
Write-Host "  $PythonExe"

if (-not (Test-Path $VenvDir)) {
    Write-Host "Creating virtual environment at $VenvDir ..." -ForegroundColor Cyan
    & $PythonExe -m venv $VenvDir
} else {
    Write-Host "Virtual environment already exists at $VenvDir" -ForegroundColor Yellow
}

$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    Write-Host "Virtual environment python not found: $VenvPython" -ForegroundColor Red
    exit 1
}

Write-Host "Upgrading pip/setuptools/wheel ..." -ForegroundColor Cyan
& $VenvPython -m pip install --upgrade pip setuptools wheel

Write-Host "Installing common dependencies ..." -ForegroundColor Cyan
& $VenvPython -m pip install -r requirements-common.txt

Write-Host ""
Write-Host "Common packages are installed." -ForegroundColor Green
Write-Host "Next install PyTorch and PyTorch3D manually for your exact CPU/CUDA setup." -ForegroundColor Yellow
Write-Host ""
Write-Host "Recommended next steps:" -ForegroundColor Cyan
Write-Host "1. Install a supported Python version, preferably 3.10."
Write-Host "2. Activate the environment:"
Write-Host "   .\.venv\Scripts\Activate.ps1"
Write-Host "3. Install torch/torchvision from pytorch.org."
Write-Host "4. Install pytorch3d with a version matching your torch setup."
Write-Host "5. Test imports with:"
Write-Host "   .\.venv\Scripts\python.exe -c ""import torch, torchvision, pytorch3d; print('ok')"""
