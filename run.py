#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script để chạy ứng dụng Dashboard Thống Kê TEN_THUOC - XM2
"""

import sys
import subprocess
import os

def check_python():
    """Kiểm tra phiên bản Python"""
    if sys.version_info < (3, 7):
        print("[LỖI] Cần Python 3.7 trở lên!")
        print(f"Phiên bản hiện tại: {sys.version}")
        return False
    print(f"✓ Python: {sys.version.split()[0]}")
    return True

def check_dependencies():
    """Kiểm tra và cài đặt dependencies"""
    try:
        import streamlit
        import pandas
        import plotly
        print("✓ Tất cả thư viện đã được cài đặt")
        return True
    except ImportError as e:
        print(f"[THÔNG BÁO] Đang cài đặt các thư viện cần thiết...")
        print(f"Thiếu: {e.name}")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("✓ Đã cài đặt xong các thư viện")
            return True
        except subprocess.CalledProcessError:
            print("[LỖI] Không thể cài đặt thư viện!")
            return False

def main():
    """Hàm chính"""
    print("=" * 50)
    print("  Dashboard Thống Kê TEN_THUOC - XM2")
    print("=" * 50)
    print()
    
    # Kiểm tra Python
    if not check_python():
        input("Nhấn Enter để thoát...")
        sys.exit(1)
    
    # Kiểm tra dependencies
    if not check_dependencies():
        input("Nhấn Enter để thoát...")
        sys.exit(1)
    
    print()
    print("Đang khởi động ứng dụng...")
    print("Ứng dụng sẽ chạy tại: http://localhost:8501")
    print("Nhấn Ctrl+C để dừng ứng dụng")
    print()
    
    # Chạy Streamlit
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
    except KeyboardInterrupt:
        print("\n\nỨng dụng đã được dừng.")
    except Exception as e:
        print(f"\n[LỖI] {str(e)}")
        input("Nhấn Enter để thoát...")

if __name__ == "__main__":
    main()
