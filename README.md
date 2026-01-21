# Dashboard Thống Kê TEN_THUOC tại XM2

Ứng dụng Streamlit để thống kê và phân tích dữ liệu TEN_THUOC từ sheet XML2 trong file Excel.

## Cài Đặt

1. Cài đặt các thư viện cần thiết:
```bash
pip install -r requirements.txt
```

## Chạy Ứng Dụng

```bash
streamlit run app.py
```

Ứng dụng sẽ mở tự động trong trình duyệt tại địa chỉ `http://localhost:8501`

## Tính Năng

- 📊 **Thống kê tổng quan**: Tổng số bản ghi, số loại thuốc, tổng số lượng, tổng thành tiền
- 📈 **Biểu đồ phân bố**: Top 20 thuốc được sử dụng nhiều nhất
- 📋 **Top thuốc**: Xem top N thuốc với các chỉ số chi tiết
- 🔍 **Tìm kiếm**: Tìm kiếm thuốc theo tên
- 📥 **Xuất dữ liệu**: Tải xuống kết quả dưới dạng CSV

## Cấu Trúc

- `app.py`: File chính chứa ứng dụng Streamlit
- `requirements.txt`: Danh sách các thư viện cần thiết
- `XML_20260101000000-20260118235959.xlsx`: File dữ liệu Excel (mặc định)

## Sử Dụng

1. Mở ứng dụng trong trình duyệt
2. Upload file Excel mới (hoặc sử dụng file mặc định)
3. Sử dụng các tab để xem thống kê khác nhau
4. Sử dụng sidebar để lọc dữ liệu theo thuốc hoặc khoa
5. Tìm kiếm thuốc cụ thể trong tab "Tìm Kiếm"
6. Tải xuống kết quả nếu cần
