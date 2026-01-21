# PowerShell script để chạy ứng dụng Streamlit
# Dashboard Thống Kê TEN_THUOC - XM2

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Dashboard Thống Kê TEN_THUOC - XM2" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Kiểm tra Python
Write-Host "Đang kiểm tra Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[LỖI] Python chưa được cài đặt!" -ForegroundColor Red
    Write-Host "Vui lòng cài đặt Python từ https://www.python.org/" -ForegroundColor Yellow
    Read-Host "Nhấn Enter để thoát"
    exit 1
}

# Kiểm tra Streamlit
Write-Host "Đang kiểm tra Streamlit..." -ForegroundColor Yellow
try {
    python -c "import streamlit" 2>&1 | Out-Null
    Write-Host "✓ Streamlit đã được cài đặt" -ForegroundColor Green
} catch {
    Write-Host "[THÔNG BÁO] Đang cài đặt các thư viện cần thiết..." -ForegroundColor Yellow
    pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[LỖI] Không thể cài đặt thư viện!" -ForegroundColor Red
        Read-Host "Nhấn Enter để thoát"
        exit 1
    }
}

Write-Host ""
Write-Host "Đang khởi động ứng dụng..." -ForegroundColor Green
Write-Host "Ứng dụng sẽ chạy tại: http://localhost:8501" -ForegroundColor Cyan
Write-Host "Nhấn Ctrl+C để dừng ứng dụng" -ForegroundColor Yellow
Write-Host ""

# Chạy Streamlit
streamlit run app.py
