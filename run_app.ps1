# run_app.ps1 — Windows convenience launcher for the Retail Profitability Platform
# Usage: .\run_app.ps1

$ErrorActionPreference = "Stop"

Write-Host "Retail Profitability Intelligence Platform" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

# Check that the dataset exists; offer to generate demo data if not
$dataPath = Join-Path $PSScriptRoot "data\raw\superstore.csv"
if (-not (Test-Path $dataPath)) {
    Write-Host ""
    Write-Warning "Dataset not found at data\raw\superstore.csv"
    Write-Host "Options:" -ForegroundColor Yellow
    Write-Host "  1. Download the Kaggle Superstore dataset and place it at data\raw\superstore.csv"
    Write-Host "  2. Generate synthetic demo data by running:  py -3 generate_data.py"
    Write-Host ""
    $choice = Read-Host "Generate synthetic demo data now? (y/n)"
    if ($choice -eq 'y' -or $choice -eq 'Y') {
        Write-Host "Generating demo data..." -ForegroundColor Green
        py -3 generate_data.py
    } else {
        Write-Host "Please add the dataset and re-run this script." -ForegroundColor Yellow
        exit 1
    }
}

# Find streamlit executable
$streamlitCandidates = @(
    (Get-Command streamlit -ErrorAction SilentlyContinue)?.Source,
    "$env:APPDATA\Python\Python314\Scripts\streamlit.exe",
    "$env:APPDATA\Python\Python313\Scripts\streamlit.exe",
    "$env:APPDATA\Python\Python312\Scripts\streamlit.exe",
    "$env:APPDATA\Python\Python311\Scripts\streamlit.exe",
    "$env:APPDATA\Python\Python310\Scripts\streamlit.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python312\Scripts\streamlit.exe"
)

$streamlit = $null
foreach ($candidate in $streamlitCandidates) {
    if ($candidate -and (Test-Path $candidate)) {
        $streamlit = $candidate
        break
    }
}

if (-not $streamlit) {
    Write-Host ""
    Write-Warning "streamlit.exe not found in common locations."
    Write-Host "Run:  pip install streamlit  and try again." -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "Starting Streamlit app..." -ForegroundColor Green
Write-Host "URL: http://localhost:8501" -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop." -ForegroundColor Gray
Write-Host ""

$env:PYTHONIOENCODING = "utf-8"
& $streamlit run "$PSScriptRoot\app\main.py" --server.port 8501
