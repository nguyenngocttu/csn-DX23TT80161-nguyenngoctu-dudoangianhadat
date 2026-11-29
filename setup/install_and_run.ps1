# Script tự động cài đặt môi trường và chạy ứng dụng Streamlit (Windows PowerShell)
# Chạy từ thư mục gốc của repository: .\setup\install_and_run.ps1

$ErrorActionPreference = "Stop"
$RootDir = Split-Path -Parent $PSScriptRoot
Set-Location $RootDir

Write-Host "=== Đề tài 8: Hồi quy tuyến tính dự đoán giá nhà đất ===" -ForegroundColor Cyan

if (-not (Test-Path ".venv")) {
    Write-Host "[1/3] Đang tạo môi trường ảo .venv..." -ForegroundColor Yellow
    python -m venv .venv
}

Write-Host "[2/3] Đang cài đặt thư viện từ setup/requirements.txt..." -ForegroundColor Yellow
& ".\.venv\Scripts\pip.exe" install -r "setup\requirements.txt"

if (-not (Test-Path "scr\data\nha_dat_tra_vinh.csv")) {
    Write-Host "[*] Đang tạo bộ dữ liệu nhà đất Trà Vinh..." -ForegroundColor Yellow
    & ".\.venv\Scripts\python.exe" "scr\data\generate_dataset.py"
}

Write-Host "[3/3] Khởi chạy ứng dụng Streamlit (http://localhost:8501)..." -ForegroundColor Green
& ".\.venv\Scripts\streamlit.exe" run "scr\app.py"
