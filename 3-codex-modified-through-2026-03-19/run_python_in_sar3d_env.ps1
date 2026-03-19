param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$PythonArgs
)

$ErrorActionPreference = "Stop"

$pythonExe = "C:\venvs\sar3d-py310\Scripts\python.exe"
$tempDir = "C:\t"
$mplDir = "C:\m"

if (-not (Test-Path $pythonExe)) {
    Write-Host "Python environment not found: $pythonExe" -ForegroundColor Red
    exit 1
}

New-Item -ItemType Directory -Force -Path $tempDir, $mplDir | Out-Null

$env:TEMP = $tempDir
$env:TMP = $tempDir
$env:MPLCONFIGDIR = $mplDir

if ($PythonArgs.Count -eq 0) {
    Write-Host "Usage examples:" -ForegroundColor Yellow
    Write-Host ".\run_python_in_sar3d_env.ps1 -c ""import torch, pytorch3d; print(torch.__version__)"""
    Write-Host ".\run_python_in_sar3d_env.ps1 gaofen.py"
    exit 0
}

& $pythonExe @PythonArgs
