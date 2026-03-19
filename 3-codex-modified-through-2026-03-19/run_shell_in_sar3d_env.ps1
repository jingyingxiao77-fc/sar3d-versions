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

Write-Host "sar3d environment prepared." -ForegroundColor Green
Write-Host "Python: $pythonExe"
Write-Host "TEMP:   $env:TEMP"
Write-Host "MPL:    $env:MPLCONFIGDIR"
Write-Host ""
Write-Host "Use this Python explicitly inside the new shell:" -ForegroundColor Cyan
Write-Host "C:\venvs\sar3d-py310\Scripts\python.exe gaofen.py"
Write-Host ""

powershell -NoExit
