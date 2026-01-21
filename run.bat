@echo off
chcp 65001 >nul
echo ========================================
echo   Dashboard Thống Kê TEN_THUOC - XM2
echo ========================================
echo.
echo Đang khởi động ứng dụng...
echo.

REM Kiểm tra Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [LỖI] Python chưa được cài đặt!
    echo Vui lòng cài đặt Python từ https://www.python.org/
    pause
    exit /b 1
)

REM Kiểm tra Streamlit
python -c "import streamlit" >nul 2>&1
if errorlevel 1 (
    echo [THÔNG BÁO] Đang cài đặt các thư viện cần thiết...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [LỖI] Không thể cài đặt thư viện!
        pause
        exit /b 1
    )
)

echo Đang mở trình duyệt...
echo Ứng dụng sẽ chạy tại: http://localhost:8501
echo.
echo Nhấn Ctrl+C để dừng ứng dụng
echo.

streamlit run app.py

pause
