import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter

# Cấu hình trang
st.set_page_config(
    page_title="Dashboard Thống Kê - XM2 & XM3",
    page_icon="📊",
    layout="wide"
)

# Tiêu đề
st.title("📊 Dashboard Thống Kê Dữ Liệu Y Tế")
st.markdown("---")

# Upload file hoặc sử dụng file mặc định
uploaded_file = st.file_uploader(
    "Chọn file Excel để phân tích",
    type=['xlsx', 'xls'],
    help="Nếu không chọn file, sẽ sử dụng file mặc định trong thư mục"
)

# Đường dẫn file mặc định
default_file = "XML_20260101000000-20260118235959.xlsx"

@st.cache_data
def load_data(file_path, sheet_name):
    """Load dữ liệu từ file Excel"""
    try:
        df = pd.read_excel(file_path, sheet_name=sheet_name)
        return df
    except Exception as e:
        st.error(f"Lỗi khi đọc file: {str(e)}")
        return None

# Chọn loại dữ liệu
data_type = st.sidebar.radio(
    "Chọn loại dữ liệu",
    ["XM1 - Chi Phí", "XM2 - Thuốc (TEN_THUOC)", "XM3 - Dịch Vụ (TEN_DICH_VU)"],
    help="Chọn sheet dữ liệu để phân tích"
)

# Load dữ liệu
if uploaded_file is not None:
    file_name = uploaded_file.name
    file_path = uploaded_file
else:
    file_name = default_file
    file_path = default_file

# Load dữ liệu theo loại đã chọn
if data_type == "XM1 - Chi Phí":
    df = load_data(file_path, 'XML1')
    sheet_name = 'XML1'
    main_column = None  # XML1 không có cột chính như TEN_THUOC
elif data_type == "XM2 - Thuốc (TEN_THUOC)":
    df = load_data(file_path, 'XML2')
    sheet_name = 'XML2'
    main_column = 'TEN_THUOC'
else:
    df = load_data(file_path, 'XML3')
    sheet_name = 'XML3'
    main_column = 'TEN_DICH_VU'

if df is None:
    try:
        if uploaded_file is None:
            st.error(f"Không tìm thấy file: {default_file}")
            st.info("Vui lòng upload file Excel để tiếp tục")
            st.stop()
    except FileNotFoundError:
        st.error(f"Không tìm thấy file: {default_file}")
        st.info("Vui lòng upload file Excel để tiếp tục")
        st.stop()

if df is not None and not df.empty:
    # Kiểm tra cột chính (chỉ cho XM2 và XM3)
    if data_type != "XM1 - Chi Phí" and main_column not in df.columns:
        st.error(f"Không tìm thấy cột {main_column} trong dữ liệu!")
        st.info(f"Các cột có sẵn: {', '.join(df.columns)}")
        st.stop()
    
    # Xử lý riêng cho XML1
    if data_type == "XM1 - Chi Phí":
        # Sidebar filters cho XML1
        st.sidebar.header("🔍 Bộ Lọc")
        
        total_records = len(df)
        st.sidebar.metric("Tổng số bản ghi", f"{total_records:,}")
        
        # Kiểm tra các cột chi phí
        cost_columns = ['T_TONGCHI_BH', 'T_BNCCT', 'T_BHTT']
        missing_cols = [col for col in cost_columns if col not in df.columns]
        if missing_cols:
            st.error(f"Không tìm thấy các cột: {', '.join(missing_cols)}")
            st.info(f"Các cột có sẵn: {', '.join(df.columns)}")
            st.stop()
        
        # Tính tổng chi phí
        total_tongchi_bh = df['T_TONGCHI_BH'].sum()
        total_bncct = df['T_BNCCT'].sum()
        total_bhtt = df['T_BHTT'].sum()
        
        st.sidebar.metric("Tổng T_TONGCHI_BH", f"{total_tongchi_bh:,.0f} VNĐ")
        st.sidebar.metric("Tổng T_BNCCT", f"{total_bncct:,.0f} VNĐ")
        st.sidebar.metric("Tổng T_BHTT", f"{total_bhtt:,.0f} VNĐ")
        
        # Lọc dữ liệu
        df_filtered = df.copy()
        
        # Lọc theo khoa (nếu có cột MA_KHOA)
        if 'MA_KHOA' in df.columns:
            khoa_list = ['Tất cả'] + sorted(df['MA_KHOA'].dropna().unique().tolist())
            selected_khoa = st.sidebar.selectbox(
                "Chọn khoa",
                khoa_list[:50] if len(khoa_list) > 50 else khoa_list
            )
            if selected_khoa != 'Tất cả':
                df_filtered = df_filtered[df_filtered['MA_KHOA'] == selected_khoa]
        
        # Main content cho XML1
        tab1, tab2, tab3 = st.tabs(["💰 Tổng Quan Chi Phí", "📊 Chi Phí Theo Khoa", "📋 Chi Tiết"])
        
        with tab1:
            st.header("Thống Kê Tổng Quan Chi Phí")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Tổng số bản ghi", f"{len(df_filtered):,}")
            
            with col2:
                st.metric(
                    "Tổng T_TONGCHI_BH",
                    f"{df_filtered['T_TONGCHI_BH'].sum():,.0f} VNĐ"
                )
            
            with col3:
                st.metric(
                    "Tổng T_BNCCT",
                    f"{df_filtered['T_BNCCT'].sum():,.0f} VNĐ"
                )
            
            with col4:
                st.metric(
                    "Tổng T_BHTT",
                    f"{df_filtered['T_BHTT'].sum():,.0f} VNĐ"
                )
            
            # Biểu đồ so sánh chi phí
            st.subheader("📊 So Sánh Các Loại Chi Phí")
            
            cost_summary = pd.DataFrame({
                'Loại Chi Phí': ['T_TONGCHI_BH', 'T_BNCCT', 'T_BHTT'],
                'Tổng Tiền': [
                    df_filtered['T_TONGCHI_BH'].sum(),
                    df_filtered['T_BNCCT'].sum(),
                    df_filtered['T_BHTT'].sum()
                ]
            })
            
            col_chart1, col_chart2 = st.columns(2)
            
            with col_chart1:
                fig_bar_cost = px.bar(
                    cost_summary,
                    x='Loại Chi Phí',
                    y='Tổng Tiền',
                    labels={'Tổng Tiền': 'Tổng Tiền (VNĐ)', 'Loại Chi Phí': 'Loại Chi Phí'},
                    title="Tổng Chi Phí Theo Loại",
                    color='Loại Chi Phí',
                    color_discrete_map={
                        'T_TONGCHI_BH': '#1f77b4',
                        'T_BNCCT': '#ff7f0e',
                        'T_BHTT': '#2ca02c'
                    }
                )
                st.plotly_chart(fig_bar_cost, use_container_width=True)
            
            with col_chart2:
                fig_pie_cost = px.pie(
                    cost_summary,
                    values='Tổng Tiền',
                    names='Loại Chi Phí',
                    title="Phân Bố Chi Phí"
                )
                st.plotly_chart(fig_pie_cost, use_container_width=True)
        
        with tab2:
            st.header("Thống Kê Chi Phí Theo Mã Khoa")
            
            if 'MA_KHOA' not in df_filtered.columns:
                st.warning("⚠️ Không tìm thấy cột MA_KHOA trong dữ liệu!")
            else:
                # Thống kê theo khoa
                khoa_cost_stats = df_filtered.groupby('MA_KHOA').agg({
                    'STT': 'count',
                    'T_TONGCHI_BH': ['sum', 'mean'],
                    'T_BNCCT': 'sum',
                    'T_BHTT': 'sum'
                }).reset_index()
                
                # Flatten column names
                khoa_cost_stats.columns = ['Mã Khoa', 'Số Bản Ghi', 'Tổng T_TONGCHI_BH', 'Chi Phí Bình Quân', 'Tổng T_BNCCT', 'Tổng T_BHTT']
                
                # Sắp xếp theo tổng chi phí
                khoa_cost_stats = khoa_cost_stats.sort_values('Tổng T_TONGCHI_BH', ascending=False)
                
                # Hiển thị metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Số Khoa", len(khoa_cost_stats))
                with col2:
                    avg_cost_all = df_filtered['T_TONGCHI_BH'].mean()
                    st.metric("Chi Phí Bình Quân Tổng", f"{avg_cost_all:,.0f} VNĐ")
                with col3:
                    total_cost_all = df_filtered['T_TONGCHI_BH'].sum()
                    st.metric("Tổng Chi Phí", f"{total_cost_all:,.0f} VNĐ")
                
                # Bảng thống kê
                st.subheader("📋 Bảng Thống Kê Chi Phí Theo Khoa")
                st.dataframe(
                    khoa_cost_stats.style.format({
                        'Số Bản Ghi': '{:,.0f}',
                        'Tổng T_TONGCHI_BH': '{:,.0f}',
                        'Chi Phí Bình Quân': '{:,.0f}',
                        'Tổng T_BNCCT': '{:,.0f}',
                        'Tổng T_BHTT': '{:,.0f}'
                    }),
                    use_container_width=True,
                    height=400
                )
                
                # Biểu đồ chi phí bình quân theo khoa
                st.subheader("📈 Chi Phí Bình Quân Theo Khoa")
                
                col_chart1, col_chart2 = st.columns(2)
                
                with col_chart1:
                    fig_avg_cost = px.bar(
                        khoa_cost_stats.head(20),
                        x='Mã Khoa',
                        y='Chi Phí Bình Quân',
                        labels={'Mã Khoa': 'Mã Khoa', 'Chi Phí Bình Quân': 'Chi Phí Bình Quân (VNĐ)'},
                        title="Top 20 Khoa Theo Chi Phí Bình Quân",
                        color='Chi Phí Bình Quân',
                        color_continuous_scale='Blues'
                    )
                    fig_avg_cost.update_layout(height=400, xaxis_tickangle=-45)
                    st.plotly_chart(fig_avg_cost, use_container_width=True)
                
                with col_chart2:
                    fig_total_cost = px.bar(
                        khoa_cost_stats.head(20),
                        x='Mã Khoa',
                        y='Tổng T_TONGCHI_BH',
                        labels={'Mã Khoa': 'Mã Khoa', 'Tổng T_TONGCHI_BH': 'Tổng Chi Phí (VNĐ)'},
                        title="Top 20 Khoa Theo Tổng Chi Phí",
                        color='Tổng T_TONGCHI_BH',
                        color_continuous_scale='Greens'
                    )
                    fig_total_cost.update_layout(height=400, xaxis_tickangle=-45)
                    st.plotly_chart(fig_total_cost, use_container_width=True)
                
                # Biểu đồ tròn
                st.subheader("🥧 Phân Bố Chi Phí Theo Khoa")
                
                col_pie1, col_pie2 = st.columns(2)
                
                with col_pie1:
                    fig_pie_avg = px.pie(
                        khoa_cost_stats.head(15),
                        values='Chi Phí Bình Quân',
                        names='Mã Khoa',
                        title="Phân Bố Chi Phí Bình Quân (Top 15 Khoa)"
                    )
                    st.plotly_chart(fig_pie_avg, use_container_width=True)
                
                with col_pie2:
                    fig_pie_total = px.pie(
                        khoa_cost_stats.head(15),
                        values='Tổng T_TONGCHI_BH',
                        names='Mã Khoa',
                        title="Phân Bố Tổng Chi Phí (Top 15 Khoa)"
                    )
                    st.plotly_chart(fig_pie_total, use_container_width=True)
                
                # Tải xuống dữ liệu
                csv_khoa_cost = khoa_cost_stats.to_csv(index=False, encoding='utf-8-sig')
                st.download_button(
                    label="📥 Tải xuống CSV (Chi Phí Theo Khoa)",
                    data=csv_khoa_cost,
                    file_name=f"thong_ke_chi_phi_theo_khoa_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    key="download_khoa_cost"
                )
        
        with tab3:
            st.header("Dữ Liệu Chi Tiết")
            
            # Tùy chọn hiển thị
            show_all = st.checkbox("Hiển thị tất cả cột", value=False)
            
            if show_all:
                display_df = df_filtered
            else:
                # Chỉ hiển thị các cột quan trọng
                important_cols = ['MA_KHOA', 'T_TONGCHI_BH', 'T_BNCCT', 'T_BHTT', 'T_TONGCHI_BV', 
                               'T_BHTT_GDV', 'NGAY_VAO', 'NGAY_RA', 'SO_NGAY_DTRI']
                display_cols = [col for col in important_cols if col in df_filtered.columns]
                display_df = df_filtered[display_cols]
            
            st.dataframe(
                display_df,
                use_container_width=True,
                height=500
            )
            
            # Nút download
            csv = df_filtered.to_csv(index=False, encoding='utf-8-sig')
            st.download_button(
                label="📥 Tải xuống CSV",
                data=csv,
                file_name=f"thong_ke_chi_phi_xm1_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        
        # Footer
        st.markdown("---")
        st.caption(f"📁 File: {file_name} | 📅 Cập nhật: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    else:
        # Xử lý cho XM2 và XM3 (code cũ)
        # Sidebar filters
        st.sidebar.header("🔍 Bộ Lọc")
        
        # Thống kê tổng quan
        total_records = len(df)
        unique_items = df[main_column].nunique()
        null_count = df[main_column].isna().sum()
        
        item_label = "thuốc" if data_type == "XM2 - Thuốc (TEN_THUOC)" else "dịch vụ"
        
        st.sidebar.metric("Tổng số bản ghi", f"{total_records:,}")
        st.sidebar.metric(f"Số loại {item_label}", f"{unique_items:,}")
        st.sidebar.metric("Bản ghi thiếu tên", f"{null_count:,}")
        
        # Lọc dữ liệu
        df_filtered = df.copy()
        
        # Lọc theo tên thuốc/dịch vụ
        item_list = ['Tất cả'] + sorted(df[main_column].dropna().unique().tolist())
        selected_item = st.sidebar.selectbox(
            f"Chọn {item_label} cụ thể",
            item_list[:100] if len(item_list) > 100 else item_list,
            help=f"Chọn 'Tất cả' để xem tất cả {item_label}"
        )
        
        if selected_item != 'Tất cả':
            df_filtered = df_filtered[df_filtered[main_column] == selected_item]
        
        # Lọc theo khoa (nếu có cột MA_KHOA)
        if 'MA_KHOA' in df.columns:
            khoa_list = ['Tất cả'] + sorted(df['MA_KHOA'].dropna().unique().tolist())
            selected_khoa = st.sidebar.selectbox(
                "Chọn khoa",
                khoa_list[:50] if len(khoa_list) > 50 else khoa_list
            )
            if selected_khoa != 'Tất cả':
                df_filtered = df_filtered[df_filtered['MA_KHOA'] == selected_khoa]
        
        # Main content - Tạo tabs khác nhau cho XM2 và XM3
        if data_type == "XM2 - Thuốc (TEN_THUOC)":
            tab1, tab2, tab3, tab4, tab5 = st.tabs(["📈 Tổng Quan", "📊 Top Thuốc", "📋 Chi Tiết", "🔍 Tìm Kiếm", "🏥 Theo Mã Khoa"])
        else:
            tab1, tab2, tab3, tab4, tab5 = st.tabs(["📈 Tổng Quan", "📊 Top Dịch Vụ", "📋 Chi Tiết", "🔍 Tìm Kiếm", "🏥 Theo Mã Khoa"])
        
        with tab1:
            st.header("Thống Kê Tổng Quan")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                # Tính delta chỉ khi có selected_item (XM2 và XM3)
                delta_value = None
                if data_type != "XM1 - Chi Phí":
                    # selected_item chỉ có trong XM2 và XM3
                    try:
                        if selected_item != 'Tất cả':
                            delta_value = f"{len(df_filtered) - total_records:,}"
                    except NameError:
                        pass  # selected_item không tồn tại
                
                st.metric(
                "Tổng số bản ghi",
                f"{len(df_filtered):,}",
                delta=delta_value
            )
        
        with col2:
            st.metric(
                f"Số loại {item_label}",
                f"{df_filtered[main_column].nunique():,}"
            )
        
        with col3:
            if 'SO_LUONG' in df_filtered.columns:
                total_quantity = df_filtered['SO_LUONG'].sum()
                st.metric(
                    "Tổng số lượng",
                    f"{total_quantity:,.0f}"
                )
            else:
                st.metric("Bản ghi có dữ liệu", f"{df_filtered['TEN_THUOC'].notna().sum():,}")
        
        with col4:
            if 'THANH_TIEN_BV' in df_filtered.columns:
                total_cost = df_filtered['THANH_TIEN_BV'].sum()
                st.metric(
                    "Tổng thành tiền",
                    f"{total_cost:,.0f} VNĐ"
                )
            else:
                st.metric("Bản ghi null", f"{df_filtered['TEN_THUOC'].isna().sum():,}")
        
        # Biểu đồ phân bố
        st.subheader(f"Phân Bố Số Lượng Theo {item_label.title()}")
        
        item_counts = df_filtered[main_column].value_counts().head(20)
        
        title_label = "Thuốc" if data_type == "XM2 - Thuốc (TEN_THUOC)" else "Dịch Vụ"
        y_label = "Tên thuốc" if data_type == "XM2 - Thuốc (TEN_THUOC)" else "Tên dịch vụ"
        
        fig_bar = px.bar(
            x=item_counts.values,
            y=item_counts.index,
            orientation='h',
            labels={'x': 'Số lượng', 'y': y_label},
            title=f"Top 20 {title_label} Được Sử Dụng Nhiều Nhất"
        )
        fig_bar.update_layout(height=600, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig_bar, use_container_width=True)
        
        with tab2:
            tab2_title = "Top Thuốc" if data_type == "XM2 - Thuốc (TEN_THUOC)" else "Top Dịch Vụ"
            st.header(tab2_title)
        
        top_n = st.slider(f"Chọn số lượng top {item_label}", 10, 50, 20)
        
        # Thống kê top items
        item_stats = df_filtered.groupby(main_column).agg({
            'STT': 'count',
            'SO_LUONG': 'sum' if 'SO_LUONG' in df_filtered.columns else 'count',
            'THANH_TIEN_BV': 'sum' if 'THANH_TIEN_BV' in df_filtered.columns else 'count'
        }).reset_index()
        
        col_name = 'Tên Thuốc' if data_type == "XM2 - Thuốc (TEN_THUOC)" else 'Tên Dịch Vụ'
        item_stats.columns = [col_name, 'Số Lần Sử Dụng', 'Tổng Số Lượng', 'Tổng Thành Tiền']
        item_stats = item_stats.sort_values('Số Lần Sử Dụng', ascending=False).head(top_n)
        
        # Hiển thị bảng
        st.subheader(f"Top {top_n} {item_label.title()}")
        st.dataframe(
            item_stats.style.format({
                'Số Lần Sử Dụng': '{:,.0f}',
                'Tổng Số Lượng': '{:,.2f}',
                'Tổng Thành Tiền': '{:,.0f}'
            }),
            use_container_width=True,
            height=400
        )
        
        # Biểu đồ tròn
        col1, col2 = st.columns(2)
        
        with col1:
            fig_pie = px.pie(
                item_stats.head(10),
                values='Số Lần Sử Dụng',
                names=col_name,
                title=f"Top 10 {title_label} (Theo Số Lần Sử Dụng)"
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            if 'Tổng Thành Tiền' in item_stats.columns and item_stats['Tổng Thành Tiền'].sum() > 0:
                fig_pie_cost = px.pie(
                    item_stats.head(10),
                    values='Tổng Thành Tiền',
                    names=col_name,
                    title=f"Top 10 {title_label} (Theo Thành Tiền)"
                )
                st.plotly_chart(fig_pie_cost, use_container_width=True)
            else:
                st.info("Không có dữ liệu thành tiền")
        
        with tab3:
            st.header("Dữ Liệu Chi Tiết")
            
            # Tùy chọn hiển thị
            show_all = st.checkbox("Hiển thị tất cả cột", value=False)
            
            if show_all:
                display_df = df_filtered
            else:
                # Chỉ hiển thị các cột quan trọng
                if data_type == "XM2 - Thuốc (TEN_THUOC)":
                    important_cols = ['TEN_THUOC', 'MA_THUOC', 'SO_LUONG', 'DON_VI_TINH', 
                                     'DON_GIA', 'THANH_TIEN_BV', 'MA_KHOA', 'NGAY_YL']
                else:
                    important_cols = ['TEN_DICH_VU', 'MA_DICH_VU', 'SO_LUONG', 'DON_VI_TINH', 
                                     'DON_GIA_BV', 'THANH_TIEN_BV', 'MA_KHOA', 'NGAY_YL']
                display_cols = [col for col in important_cols if col in df_filtered.columns]
                display_df = df_filtered[display_cols]
            
            st.dataframe(
                display_df,
                use_container_width=True,
                height=500
            )
            
            # Nút download
            csv = df_filtered.to_csv(index=False, encoding='utf-8-sig')
            file_prefix = "thuoc" if data_type == "XM2 - Thuốc (TEN_THUOC)" else "dich_vu"
            sheet_prefix = "xm2" if data_type == "XM2 - Thuốc (TEN_THUOC)" else "xm3"
            st.download_button(
                label="📥 Tải xuống CSV",
                data=csv,
                file_name=f"thong_ke_{file_prefix}_{sheet_prefix}_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        
        with tab4:
            search_title = "Tìm Kiếm Thuốc" if data_type == "XM2 - Thuốc (TEN_THUOC)" else "Tìm Kiếm Dịch Vụ"
            st.header(search_title)
            
            placeholder_text = "Ví dụ: Paracetamol, Amoxicillin..." if data_type == "XM2 - Thuốc (TEN_THUOC)" else "Ví dụ: Xét nghiệm, Siêu âm..."
            search_term = st.text_input(
                f"Nhập tên {item_label} để tìm kiếm",
                placeholder=placeholder_text
            )
            
            if search_term:
                search_results = df_filtered[
                    df_filtered[main_column].str.contains(search_term, case=False, na=False)
                ]
                
                st.metric("Số kết quả tìm thấy", len(search_results))
                
                if len(search_results) > 0:
                    # Thống kê kết quả
                    result_stats = search_results.groupby(main_column).agg({
                        'STT': 'count',
                        'SO_LUONG': 'sum' if 'SO_LUONG' in search_results.columns else 'count'
                    }).reset_index()
                    result_stats.columns = [col_name, 'Số Lần', 'Tổng Số Lượng']
                    result_stats = result_stats.sort_values('Số Lần', ascending=False)
                    
                    st.dataframe(result_stats, use_container_width=True)
                    
                    # Hiển thị chi tiết
                    st.subheader("Chi tiết kết quả")
                    st.dataframe(search_results.head(100), use_container_width=True)
                else:
                    st.warning("Không tìm thấy kết quả nào!")
            else:
                st.info(f"Nhập từ khóa để tìm kiếm {item_label}")
        
        with tab5:
            tab5_title = "Thống Kê TEN_THUOC Theo Mã Khoa" if data_type == "XM2 - Thuốc (TEN_THUOC)" else "Thống Kê TEN_DICH_VU Theo Mã Khoa"
            st.header(tab5_title)
        
        # Kiểm tra cột MA_KHOA
        if 'MA_KHOA' not in df_filtered.columns:
            st.warning("⚠️ Không tìm thấy cột MA_KHOA trong dữ liệu!")
            st.info("Vui lòng kiểm tra lại file dữ liệu.")
        else:
            # Thống kê tổng quan theo khoa
            st.subheader("📊 Tổng Quan Theo Khoa")
            
            col1, col2, col3, col4 = st.columns(4)
            
            khoa_stats = df_filtered.groupby('MA_KHOA').agg({
                'STT': 'count',
                main_column: 'nunique',
                'SO_LUONG': 'sum' if 'SO_LUONG' in df_filtered.columns else 'count',
                'THANH_TIEN_BV': 'sum' if 'THANH_TIEN_BV' in df_filtered.columns else 'count'
            }).reset_index()
            
            item_type_label = 'Số Loại Thuốc' if data_type == "XM2 - Thuốc (TEN_THUOC)" else 'Số Loại Dịch Vụ'
            khoa_stats.columns = ['Mã Khoa', 'Tổng Bản Ghi', item_type_label, 'Tổng Số Lượng', 'Tổng Thành Tiền']
            khoa_stats = khoa_stats.sort_values('Tổng Bản Ghi', ascending=False)
            
            total_khoa = len(khoa_stats)
            total_records_khoa = khoa_stats['Tổng Bản Ghi'].sum()
            total_items_khoa = df_filtered[main_column].nunique()
            
            with col1:
                st.metric("Số Khoa", f"{total_khoa:,}")
            with col2:
                st.metric("Tổng Bản Ghi", f"{total_records_khoa:,}")
            with col3:
                st.metric(f"Tổng Loại {item_label.title()}", f"{total_items_khoa:,}")
            with col4:
                if 'Tổng Thành Tiền' in khoa_stats.columns:
                    total_cost_khoa = khoa_stats['Tổng Thành Tiền'].sum()
                    st.metric("Tổng Thành Tiền", f"{total_cost_khoa:,.0f} VNĐ")
            
            # Bảng thống kê theo khoa
            st.subheader("📋 Bảng Thống Kê Theo Khoa")
            format_dict = {
                'Tổng Bản Ghi': '{:,.0f}',
                'Tổng Số Lượng': '{:,.2f}',
                'Tổng Thành Tiền': '{:,.0f}'
            }
            format_dict[item_type_label] = '{:,.0f}'
            st.dataframe(
                khoa_stats.style.format(format_dict),
                use_container_width=True,
                height=400
            )
            
            # Biểu đồ phân bố theo khoa
            st.subheader("📈 Biểu Đồ Phân Bố")
            
            col_chart1, col_chart2 = st.columns(2)
            
            with col_chart1:
                fig_khoa_bar = px.bar(
                    khoa_stats.head(20),
                    x='Mã Khoa',
                    y='Tổng Bản Ghi',
                    labels={'Mã Khoa': 'Mã Khoa', 'Tổng Bản Ghi': 'Số Bản Ghi'},
                    title="Top 20 Khoa Theo Số Bản Ghi",
                    color='Tổng Bản Ghi',
                    color_continuous_scale='Blues'
                )
                fig_khoa_bar.update_layout(height=400, xaxis_tickangle=-45)
                st.plotly_chart(fig_khoa_bar, use_container_width=True)
            
            with col_chart2:
                if 'Tổng Thành Tiền' in khoa_stats.columns:
                    fig_khoa_cost = px.bar(
                        khoa_stats.head(20),
                        x='Mã Khoa',
                        y='Tổng Thành Tiền',
                        labels={'Mã Khoa': 'Mã Khoa', 'Tổng Thành Tiền': 'Thành Tiền (VNĐ)'},
                        title="Top 20 Khoa Theo Thành Tiền",
                        color='Tổng Thành Tiền',
                        color_continuous_scale='Greens'
                    )
                    fig_khoa_cost.update_layout(height=400, xaxis_tickangle=-45)
                    st.plotly_chart(fig_khoa_cost, use_container_width=True)
                else:
                    fig_khoa_items = px.bar(
                        khoa_stats.head(20),
                        x='Mã Khoa',
                        y=item_type_label,
                        labels={'Mã Khoa': 'Mã Khoa', item_type_label: item_type_label},
                        title=f"Top 20 Khoa Theo {item_type_label}",
                        color=item_type_label,
                        color_continuous_scale='Oranges'
                    )
                    fig_khoa_items.update_layout(height=400, xaxis_tickangle=-45)
                    st.plotly_chart(fig_khoa_items, use_container_width=True)
            
            # Biểu đồ tròn
            st.subheader("🥧 Phân Bố Tỷ Lệ")
            
            col_pie1, col_pie2 = st.columns(2)
            
            with col_pie1:
                fig_khoa_pie = px.pie(
                    khoa_stats.head(15),
                    values='Tổng Bản Ghi',
                    names='Mã Khoa',
                    title="Phân Bố Bản Ghi Theo Khoa (Top 15)"
                )
                st.plotly_chart(fig_khoa_pie, use_container_width=True)
            
            with col_pie2:
                if 'Tổng Thành Tiền' in khoa_stats.columns:
                    fig_khoa_pie_cost = px.pie(
                        khoa_stats.head(15),
                        values='Tổng Thành Tiền',
                        names='Mã Khoa',
                        title="Phân Bố Thành Tiền Theo Khoa (Top 15)"
                    )
                    st.plotly_chart(fig_khoa_pie_cost, use_container_width=True)
                else:
                    fig_khoa_pie_items = px.pie(
                        khoa_stats.head(15),
                        values=item_type_label,
                        names='Mã Khoa',
                        title=f"Phân Bố {item_type_label} Theo Khoa (Top 15)"
                    )
                    st.plotly_chart(fig_khoa_pie_items, use_container_width=True)
            
            # Chi tiết theo từng khoa
            detail_title = f"🔍 Chi Tiết {item_label.title()} Theo Từng Khoa"
            st.subheader(detail_title)
            
            # Chọn khoa để xem chi tiết
            khoa_list_detail = ['Tất cả'] + sorted(df_filtered['MA_KHOA'].dropna().unique().tolist())
            selected_khoa_detail = st.selectbox(
                "Chọn khoa để xem chi tiết",
                khoa_list_detail[:50] if len(khoa_list_detail) > 50 else khoa_list_detail,
                key="khoa_detail_select"
            )
            
            if selected_khoa_detail != 'Tất cả':
                df_khoa_detail = df_filtered[df_filtered['MA_KHOA'] == selected_khoa_detail]
                
                st.info(f"📌 Đang hiển thị dữ liệu cho khoa: **{selected_khoa_detail}**")
                
                # Thống kê items trong khoa này
                item_khoa_stats = df_khoa_detail.groupby(main_column).agg({
                    'STT': 'count',
                    'SO_LUONG': 'sum' if 'SO_LUONG' in df_khoa_detail.columns else 'count',
                    'THANH_TIEN_BV': 'sum' if 'THANH_TIEN_BV' in df_khoa_detail.columns else 'count'
                }).reset_index()
                
                item_khoa_stats.columns = [col_name, 'Số Lần Sử Dụng', 'Tổng Số Lượng', 'Tổng Thành Tiền']
                item_khoa_stats = item_khoa_stats.sort_values('Số Lần Sử Dụng', ascending=False)
                
                col_detail1, col_detail2, col_detail3 = st.columns(3)
                with col_detail1:
                    st.metric(f"Số Loại {item_label.title()}", len(item_khoa_stats))
                with col_detail2:
                    st.metric("Tổng Bản Ghi", len(df_khoa_detail))
                with col_detail3:
                    if 'Tổng Thành Tiền' in item_khoa_stats.columns:
                        st.metric("Tổng Thành Tiền", f"{item_khoa_stats['Tổng Thành Tiền'].sum():,.0f} VNĐ")
                
                # Bảng chi tiết
                st.subheader(f"📋 Danh Sách {item_label.title()} Trong Khoa {selected_khoa_detail}")
                st.dataframe(
                    item_khoa_stats.style.format({
                        'Số Lần Sử Dụng': '{:,.0f}',
                        'Tổng Số Lượng': '{:,.2f}',
                        'Tổng Thành Tiền': '{:,.0f}'
                    }),
                    use_container_width=True,
                    height=400
                )
                
                # Biểu đồ items trong khoa
                if len(item_khoa_stats) > 0:
                    top_n_khoa = st.slider(
                        f"Số lượng {item_label} hiển thị",
                        5, min(30, len(item_khoa_stats)),
                        10,
                        key="top_n_khoa"
                    )
                    
                    fig_item_khoa = px.bar(
                        item_khoa_stats.head(top_n_khoa),
                        x='Số Lần Sử Dụng',
                        y=col_name,
                        orientation='h',
                        labels={'Số Lần Sử Dụng': 'Số Lần Sử Dụng', col_name: col_name},
                        title=f"Top {top_n_khoa} {item_label.title()} Trong Khoa {selected_khoa_detail}",
                        color='Số Lần Sử Dụng',
                        color_continuous_scale='Viridis'
                    )
                    fig_item_khoa.update_layout(height=500, yaxis={'categoryorder': 'total ascending'})
                    st.plotly_chart(fig_item_khoa, use_container_width=True)
            else:
                # Hiển thị tất cả items theo khoa (bảng pivot)
                st.info(f"📌 Đang hiển thị tất cả {item_label} theo từng khoa")
                
                # Tạo bảng pivot: Khoa x Items
                pivot_data = df_filtered.groupby(['MA_KHOA', main_column]).agg({
                    'STT': 'count',
                    'SO_LUONG': 'sum' if 'SO_LUONG' in df_filtered.columns else 'count'
                }).reset_index()
                
                pivot_table = pivot_data.pivot_table(
                    index='MA_KHOA',
                    columns=main_column,
                    values='STT',
                    aggfunc='sum',
                    fill_value=0
                )
                
                pivot_title = f"📊 Ma Trận {item_label.title()} Theo Khoa (Số Lần Sử Dụng)"
                st.subheader(pivot_title)
                st.dataframe(
                    pivot_table.head(30),
                    use_container_width=True,
                    height=500
                )
                
                # Tải xuống dữ liệu
                csv_khoa = pivot_data.to_csv(index=False, encoding='utf-8-sig')
                download_label = f"📥 Tải xuống CSV ({item_label.title()} theo Khoa)"
                file_prefix_khoa = "thuoc" if data_type == "XM2 - Thuốc (TEN_THUOC)" else "dich_vu"
                st.download_button(
                    label=download_label,
                    data=csv_khoa,
                    file_name=f"thong_ke_{file_prefix_khoa}_theo_khoa_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    key="download_khoa"
                )
        
        # Footer cho XM2 và XM3
        st.markdown("---")
        st.caption(f"📁 File: {file_name} | 📅 Cập nhật: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")

else:
    st.error("Không thể load dữ liệu. Vui lòng kiểm tra lại file!")
