import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime
import io

# Cấu hình trang
st.set_page_config(
    page_title="Thống kê kết quả xổ số",
    page_icon="🎲",
    layout="wide"
)

# Tiêu đề ứng dụng
st.title("🎲 Thống kê kết quả xổ số")
st.markdown("---")

# Tải file CSV
uploaded_file = st.file_uploader(
    "Chọn file CSV chứa kết quả xổ số",
    type=['csv'],
    help="File CSV phải có các cột: Ngày, Số1, Số2, Số3, ... (tùy theo loại xổ số)"
)

# Hàm phân tích dữ liệu xổ số
def analyze_lottery(df):
    """Phân tích và thống kê dữ liệu xổ số"""
    results = {}
    
    # Tìm các cột chứa số xổ số (bắt đầu bằng 'Số' hoặc là số)
    number_columns = [col for col in df.columns if col.startswith('Số') or col.isdigit() or 'number' in col.lower()]
    
    if not number_columns:
        # Nếu không tìm thấy, thử tìm các cột số
        number_columns = [col for col in df.columns if df[col].dtype in ['int64', 'float64'] and col != 'Ngày']
    
    if not number_columns:
        # Nếu vẫn không có, sử dụng tất cả cột trừ Ngày
        number_columns = [col for col in df.columns if col != 'Ngày']
    
    # Lấy tất cả các số từ các cột
    all_numbers = []
    for col in number_columns:
        numbers = df[col].dropna().astype(str).tolist()
        all_numbers.extend(numbers)
    
    # Đếm tần suất xuất hiện của mỗi số
    from collections import Counter
    number_frequency = Counter(all_numbers)
    
    results['number_frequency'] = number_frequency
    results['number_columns'] = number_columns
    results['total_draws'] = len(df)
    
    # Tìm số xuất hiện nhiều nhất và ít nhất
    if number_frequency:
        results['most_frequent'] = number_frequency.most_common(10)
        results['least_frequent'] = number_frequency.most_common()[-10:]
        results['most_frequent'].reverse()
    
    return results

# Hàm phân tích theo thời gian
def analyze_by_date(df, date_column='Ngày'):
    """Phân tích xu hướng theo thời gian"""
    if date_column not in df.columns:
        return None
    
    try:
        # Chuyển đổi cột ngày
        df['Date'] = pd.to_datetime(df[date_column], errors='coerce')
        df = df.dropna(subset=['Date'])
        
        # Nhóm theo tháng
        df['YearMonth'] = df['Date'].dt.to_period('M')
        monthly_counts = df.groupby('YearMonth').size()
        
        return {
            'monthly_counts': monthly_counts,
            'date_range': (df['Date'].min(), df['Date'].max())
        }
    except:
        return None

# Hàm tìm cặp số thường xuất hiện cùng nhau
def find_number_pairs(df, number_columns):
    """Tìm các cặp số thường xuất hiện cùng nhau"""
    pairs = {}
    
    for idx, row in df.iterrows():
        numbers = []
        for col in number_columns:
            if pd.notna(row[col]):
                num = str(row[col])
                numbers.append(num)
        
        # Tạo tất cả các cặp từ các số trong cùng một lần quay
        for i in range(len(numbers)):
            for j in range(i + 1, len(numbers)):
                pair = tuple(sorted([numbers[i], numbers[j]]))
                pairs[pair] = pairs.get(pair, 0) + 1
    
    # Sắp xếp theo tần suất
    sorted_pairs = sorted(pairs.items(), key=lambda x: x[1], reverse=True)
    return sorted_pairs[:20]  # Top 20 cặp số

if uploaded_file is not None:
    try:
        # Đọc file CSV
        df = pd.read_csv(uploaded_file, encoding='utf-8-sig')
        
        # Hiển thị thông tin file
        st.success(f"✅ Đã tải file: **{uploaded_file.name}**")
        
        # Hiển thị thông tin cơ bản
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Tổng số lần quay", len(df))
        with col2:
            st.metric("Số cột", len(df.columns))
        with col3:
            st.metric("Kích thước", f"{df.memory_usage(deep=True).sum() / 1024:.2f} KB")
        with col4:
            st.metric("Cột dữ liệu", f"{len([c for c in df.columns if 'Số' in c or c.isdigit()])}")
        
        st.markdown("---")
        
        # Tab để xem dữ liệu và thống kê
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📋 Dữ liệu", 
            "📊 Thống kê số", 
            "📈 Biểu đồ", 
            "🔗 Cặp số", 
            "📅 Theo thời gian"
        ])
        
        with tab1:
            st.subheader("Dữ liệu xổ số")
            st.dataframe(df, use_container_width=True)
            
            st.subheader("Thông tin cột")
            st.write(f"Các cột trong file: {', '.join(df.columns.tolist())}")
        
        with tab2:
            st.subheader("Thống kê tần suất xuất hiện")
            
            # Phân tích dữ liệu
            analysis = analyze_lottery(df)
            
            col_left, col_right = st.columns(2)
            
            with col_left:
                st.write("**Top 20 số xuất hiện nhiều nhất:**")
                if analysis['most_frequent']:
                    freq_df = pd.DataFrame(
                        analysis['most_frequent'], 
                        columns=['Số', 'Tần suất']
                    )
                    freq_df['Tần suất'] = freq_df['Tần suất'].astype(int)
                    st.dataframe(freq_df, use_container_width=True)
            
            with col_right:
                st.write("**Top 20 số xuất hiện ít nhất:**")
                if analysis['least_frequent']:
                    least_df = pd.DataFrame(
                        analysis['least_frequent'], 
                        columns=['Số', 'Tần suất']
                    )
                    least_df['Tần suất'] = least_df['Tần suất'].astype(int)
                    st.dataframe(least_df, use_container_width=True)
            
            # Thống kê tổng quan
            st.subheader("Thống kê tổng quan")
            if analysis['number_frequency']:
                stats_df = pd.DataFrame(list(analysis['number_frequency'].items()), columns=['Số', 'Tần suất'])
                st.write(f"Tổng số các số khác nhau: {len(stats_df)}")
                st.write(f"Tần suất trung bình: {stats_df['Tần suất'].mean():.2f}")
                st.write(f"Tần suất cao nhất: {stats_df['Tần suất'].max()}")
                st.write(f"Tần suất thấp nhất: {stats_df['Tần suất'].min()}")
        
        with tab3:
            st.subheader("Biểu đồ thống kê")
            
            analysis = analyze_lottery(df)
            
            if analysis['number_frequency']:
                # Biểu đồ cột tần suất
                freq_df = pd.DataFrame(
                    list(analysis['number_frequency'].items()), 
                    columns=['Số', 'Tần suất']
                ).sort_values('Tần suất', ascending=False)
                
                # Top 30 số
                top_freq = freq_df.head(30)
                
                fig = px.bar(
                    top_freq, 
                    x='Số', 
                    y='Tần suất',
                    title='Top 30 số xuất hiện nhiều nhất',
                    labels={'Số': 'Số', 'Tần suất': 'Số lần xuất hiện'}
                )
                fig.update_layout(showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
                
                # Biểu đồ phân bố
                fig2 = px.histogram(
                    freq_df, 
                    x='Tần suất',
                    title='Phân bố tần suất xuất hiện',
                    labels={'Tần suất': 'Tần suất', 'count': 'Số lượng số'},
                    nbins=30
                )
                st.plotly_chart(fig2, use_container_width=True)
        
        with tab4:
            st.subheader("Các cặp số thường xuất hiện cùng nhau")
            
            analysis = analyze_lottery(df)
            pairs = find_number_pairs(df, analysis['number_columns'])
            
            if pairs:
                pairs_df = pd.DataFrame(
                    pairs, 
                    columns=['Cặp số', 'Tần suất']
                )
                pairs_df['Cặp số'] = pairs_df['Cặp số'].apply(lambda x: f"{x[0]} - {x[1]}")
                st.dataframe(pairs_df, use_container_width=True)
                
                # Biểu đồ cặp số
                fig = px.bar(
                    pairs_df, 
                    x='Cặp số', 
                    y='Tần suất',
                    title='Top 20 cặp số xuất hiện cùng nhau nhiều nhất'
                )
                fig.update_xaxes(tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Không tìm thấy dữ liệu cặp số")
        
        with tab5:
            st.subheader("Phân tích theo thời gian")
            
            # Tìm cột ngày
            date_columns = [col for col in df.columns if 'ngày' in col.lower() or 'date' in col.lower() or 'Ngày' in col]
            
            if date_columns:
                date_col = st.selectbox("Chọn cột ngày:", date_columns)
                time_analysis = analyze_by_date(df, date_col)
                
                if time_analysis:
                    st.write(f"Khoảng thời gian: {time_analysis['date_range'][0]} đến {time_analysis['date_range'][1]}")
                    
                    # Biểu đồ theo tháng
                    monthly_df = time_analysis['monthly_counts'].reset_index()
                    monthly_df.columns = ['Tháng', 'Số lần quay']
                    monthly_df['Tháng'] = monthly_df['Tháng'].astype(str)
                    
                    fig = px.line(
                        monthly_df, 
                        x='Tháng', 
                        y='Số lần quay',
                        title='Xu hướng số lần quay theo tháng',
                        markers=True
                    )
                    fig.update_xaxes(tickangle=-45)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning("Không thể phân tích theo thời gian. Kiểm tra định dạng cột ngày.")
            else:
                st.info("Không tìm thấy cột ngày trong dữ liệu")
        
        # Tùy chọn tải xuống
        st.markdown("---")
        st.subheader("Tải xuống dữ liệu đã xử lý")
        
        csv = df.to_csv(index=False).encode('utf-8-sig')
        st.download_button(
            label="📥 Tải xuống CSV",
            data=csv,
            file_name=f"lottery_data_processed_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    
    except Exception as e:
        st.error(f"❌ Lỗi khi đọc file: {str(e)}")
        st.info("Vui lòng kiểm tra định dạng file CSV. File phải có encoding UTF-8 và có các cột chứa số xổ số.")

else:
    # Hiển thị hướng dẫn khi chưa có file
    st.info("👆 Vui lòng tải lên file CSV chứa kết quả xổ số để bắt đầu phân tích")
    
    st.markdown("---")
    st.subheader("📖 Hướng dẫn sử dụng")
    
    st.markdown("""
    ### Cấu trúc file CSV đề xuất:
    
    File CSV nên có cấu trúc như sau:
    
    | Ngày | Số1 | Số2 | Số3 | Số4 | Số5 | Số6 |
    |------|-----|-----|-----|-----|-----|-----|
    | 2024-01-01 | 1 | 5 | 12 | 23 | 45 | 49 |
    | 2024-01-02 | 3 | 8 | 15 | 28 | 32 | 47 |
    
    **Lưu ý:**
    - Cột "Ngày" (hoặc bất kỳ tên nào chứa "ngày"/"date") dùng để phân tích theo thời gian
    - Các cột số có thể đặt tên là "Số1", "Số2", ... hoặc bất kỳ tên nào
    - Ứng dụng sẽ tự động nhận diện các cột chứa số
    """)
    
    st.markdown("---")
    st.subheader("💡 Tính năng")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **📊 Thống kê số**
        - Top số xuất hiện nhiều nhất
        - Top số xuất hiện ít nhất
        - Thống kê tổng quan
        """)
    
    with col2:
        st.markdown("""
        **📈 Biểu đồ**
        - Biểu đồ tần suất số
        - Phân bố tần suất
        - Xu hướng theo thời gian
        """)
    
    with col3:
        st.markdown("""
        **🔗 Phân tích nâng cao**
        - Cặp số xuất hiện cùng nhau
        - Phân tích theo thời gian
        - Xuất dữ liệu đã xử lý
        """)