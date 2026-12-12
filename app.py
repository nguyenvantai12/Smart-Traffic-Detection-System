import streamlit as st
import pandas as pd
import plotly.express as px
import os

# Cấu hình trang Dashboard
st.set_page_config(page_title="Smart Traffic Dashboard", page_icon="🚦", layout="wide", initial_sidebar_state="expanded")

# =====================================================
# MẬT KHẨU BẢO VỆ (LOGIN)
# =====================================================
def check_password():
    """Hàm kiểm tra đăng nhập tĩnh"""
    if "password_correct" not in st.session_state:
        st.session_state["password_correct"] = False

    def password_entered():
        # Kiểm tra user/pass (Sửa user/pass mặc định ở đây)
        if st.session_state["username"] == "admin" and st.session_state["password"] == "admin":
            st.session_state["password_correct"] = True
            del st.session_state["password"]  # Xóa password khỏi session state
            del st.session_state["username"]
        else:
            st.session_state["password_correct"] = False

    if st.session_state["password_correct"]:
        return True

    # Hiển thị form đăng nhập
    st.markdown("<h1 style='text-align: center; color: #00ffcc;'>🚦 HỆ THỐNG GIAO THÔNG THÔNG MINH</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center;'>Đăng nhập Hệ thống Quản trị</h3>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        with st.form("login_form"):
            st.text_input("Tên đăng nhập", key="username")
            st.text_input("Mật khẩu", type="password", key="password")
            submit_button = st.form_submit_button("Đăng nhập", on_click=password_entered)
            
            if submit_button and not st.session_state.get("password_correct", False):
                st.error("Tên đăng nhập hoặc mật khẩu không đúng!")
    return False

if not check_password():
    st.stop()  # Dừng chạy phần dưới nếu chưa đăng nhập

# =====================================================
# LOAD DỮ LIỆU
# =====================================================
@st.cache_data
def load_data():
    stats_path = "outputs/traffic_stats_report.csv"
    plate_path = "outputs/license_plate_report.csv"
    timeline_path = "outputs/congestion_timeline.csv"
    
    df_stats = pd.DataFrame()
    df_plates = pd.DataFrame()
    df_timeline = pd.DataFrame()
    
    if os.path.exists(stats_path):
        df_stats = pd.read_csv(stats_path)
    if os.path.exists(plate_path):
        df_plates = pd.read_csv(plate_path)
    if os.path.exists(timeline_path):
        df_timeline = pd.read_csv(timeline_path)
        
    return df_stats, df_plates, df_timeline

df_stats_full, df_plates_full, df_timeline_full = load_data()

# =====================================================
# SIDEBAR - MENU ĐIỀU HƯỚNG & BỘ LỌC
# =====================================================
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/2082/2082159.png", width=80)
st.sidebar.title("🚦 Smart Traffic")

# Menu điều hướng 3 trang
page = st.sidebar.radio("Điều hướng", ["📊 Dashboard Phân Tích", "🚨 Phân tích Ùn tắc", "🧠 Về Hệ Thống AI"], label_visibility="collapsed")

st.sidebar.markdown("---")

# Bộ lọc video (hiển thị khi ở trang Dashboard hoặc Ùn tắc)
selected_video = "Tất cả Video"
if page in ["📊 Dashboard Phân Tích", "🚨 Phân tích Ùn tắc"]:
    st.sidebar.subheader("Bộ lọc dữ liệu")
    if not df_stats_full.empty:
        video_list = ["Tất cả Video"] + df_stats_full['Video'].unique().tolist()
        selected_video = st.sidebar.selectbox("Chọn Camera/Video", video_list)
    
    st.sidebar.markdown("---")
    st.sidebar.info("Dashboard giám sát lưu lượng giao thông, phân loại phương tiện và nhận diện biển số xe.")


# =====================================================
# TRANG 1: DASHBOARD PHÂN TÍCH
# =====================================================
def page_dashboard():
    # Lọc dữ liệu theo video đã chọn
    df_stats = df_stats_full.copy()
    df_plates = df_plates_full.copy()
    
    if selected_video != "Tất cả Video":
        if not df_stats.empty:
            df_stats = df_stats[df_stats['Video'] == selected_video]
        if not df_plates.empty:
            df_plates = df_plates[df_plates['Video'] == selected_video]

    # --- GIAO DIỆN CHÍNH ---
    st.title("📊 Smart Traffic Dashboard")
    st.markdown("Giám sát và Phân tích Dữ liệu Giao thông Thời gian thực.")

    if df_stats.empty and df_plates.empty:
        st.warning("⚠️ Chưa có dữ liệu! Vui lòng chạy công cụ phân tích video (`alpr_pipeline.py`) để tạo dữ liệu.")
        st.stop()

    # 1. KPIs (Chỉ số tổng quan)
    st.markdown("### 📌 Tổng quan Lưu lượng")
    col1, col2, col3, col4, col5 = st.columns(5)

    total_vehicles = int(df_stats['Total'].sum()) if not df_stats.empty and 'Total' in df_stats.columns else 0
    total_cars = int(df_stats['Car'].sum()) if not df_stats.empty and 'Car' in df_stats.columns else 0
    total_motos = int(df_stats['Motorcycle'].sum()) if not df_stats.empty and 'Motorcycle' in df_stats.columns else 0
    total_trucks = int(df_stats['Truck'].sum()) if not df_stats.empty and 'Truck' in df_stats.columns else 0
    total_bus = int(df_stats['Bus'].sum()) if not df_stats.empty and 'Bus' in df_stats.columns else 0

    total_heavy = total_trucks + total_bus
    total_plates = len(df_plates) if not df_plates.empty else 0

    col1.metric("Tổng Phương Tiện", f"{total_vehicles:,}")
    col2.metric("🚗 Ô tô", f"{total_cars:,}")
    col3.metric("🏍️ Xe máy", f"{total_motos:,}")
    col4.metric("🚚 Xe tải/Bus", f"{total_heavy:,}")
    col5.metric("🏷️ Biển số đã quét", f"{total_plates:,}")

    st.markdown("---")

    # 1.5. Trình phát Video (Chỉ hiện khi chọn 1 video cụ thể)
    if selected_video != "Tất cả Video":
        st.markdown(f"### 🎥 Video Phân Tích: {selected_video}")
        
        # Tìm kiếm ưu tiên bản H264 (chuẩn Web) trước
        web_alpr_path = os.path.join("outputs", f"web_alpr_{selected_video}")
        web_count_path = os.path.join("outputs", f"web_counted_{selected_video}")
        alpr_path = os.path.join("outputs", f"alpr_{selected_video}")
        count_path = os.path.join("outputs", f"counted_{selected_video}")
        
        display_path = None
        is_web_friendly = True
        
        if os.path.exists(web_alpr_path):
            display_path = web_alpr_path
        elif os.path.exists(web_count_path):
            display_path = web_count_path
        elif os.path.exists(alpr_path):
            display_path = alpr_path
            is_web_friendly = False
        elif os.path.exists(count_path):
            display_path = count_path
            is_web_friendly = False
            
        if display_path:
            st.video(display_path)
            if not is_web_friendly:
                st.warning("⚠️ Video này chưa được chuyển đổi sang chuẩn H264. Nếu màn hình bị đen, vui lòng chạy lệnh `python convert_web_videos.py` trên Terminal để AI chuyển đổi tự động cho bạn, hoặc Tải video về máy.")
                with open(display_path, "rb") as file:
                    st.download_button(label="⬇️ Tải Video về máy", data=file, file_name=f"analyzed_{selected_video}", mime="video/mp4")
        else:
            st.warning("Không tìm thấy file video phân tích trong thư mục `outputs/`.")
            
        st.markdown("---")

    # 2. Biểu đồ Phân tích
    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        st.markdown("#### Cơ cấu Phương Tiện")
        if total_vehicles > 0:
            vehicle_types = ['Car', 'Motorcycle', 'Truck', 'Bus']
            counts = []
            for v in vehicle_types:
                val = int(df_stats[v].sum()) if v in df_stats.columns else 0
                counts.append(val)
                
            df_pie = pd.DataFrame({'Loại xe': vehicle_types, 'Số lượng': counts})
            # Lọc bỏ các loại xe có số lượng 0
            df_pie = df_pie[df_pie['Số lượng'] > 0]
            
            fig_pie = px.pie(df_pie, values='Số lượng', names='Loại xe', hole=0.4,
                             color_discrete_sequence=px.colors.qualitative.Pastel)
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("Chưa có dữ liệu thống kê phương tiện.")

    with col_chart2:
        st.markdown("#### Thống kê Nguồn gốc Biển số (Tỉnh/Thành)")
        if not df_plates.empty and 'Province' in df_plates.columns:
            # Lọc bỏ Unknown nếu muốn biểu đồ sạch hơn
            df_prov = df_plates[df_plates['Province'] != 'Unknown']
            if not df_prov.empty:
                prov_counts = df_prov['Province'].value_counts().reset_index()
                prov_counts.columns = ['Tỉnh/Thành', 'Số lượng']
                fig_bar = px.bar(prov_counts.head(7), x='Số lượng', y='Tỉnh/Thành', orientation='h',
                                 color='Số lượng', color_continuous_scale='Blues')
                fig_bar.update_layout(yaxis={'categoryorder':'total ascending'})
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.info("Chưa nhận diện được tỉnh thành cụ thể nào.")
        else:
            st.info("Chưa có dữ liệu biển số.")

    st.markdown("---")

    # 3. Bảng dữ liệu Biển số & Tìm kiếm
    st.markdown("### 🔎 Tra cứu Biển số Xe")
    if not df_plates.empty:
        search_query = st.text_input("Nhập biển số hoặc tỉnh thành để tìm kiếm (VD: 43A hoặc Da Nang):", "")
        
        if search_query:
            # Lọc không phân biệt hoa thường
            filtered_df = df_plates[
                df_plates['License Plate'].str.contains(search_query, case=False, na=False) |
                df_plates['Province'].str.contains(search_query, case=False, na=False)
            ]
        else:
            filtered_df = df_plates
            
        st.dataframe(filtered_df, use_container_width=True)
        
        # --- TÍNH NĂNG MỚI: Xuất Báo cáo CSV ---
        st.markdown("#### 📥 Xuất Báo cáo")
        col_dl1, col_dl2 = st.columns(2)
        
        with col_dl1:
            # Nút tải báo cáo Biển số
            csv_plates = filtered_df.to_csv(index=False).encode('utf-8-sig')
            st.download_button(
                label="📥 Tải Báo cáo Biển số (CSV)",
                data=csv_plates,
                file_name="bao_cao_bien_so.csv",
                mime="text/csv",
                help="Tải xuống danh sách biển số xe đã lọc ở trên"
            )
        
        with col_dl2:
            # Nút tải báo cáo Thống kê phương tiện
            if not df_stats.empty:
                csv_stats = df_stats.to_csv(index=False).encode('utf-8-sig')
                st.download_button(
                    label="📥 Tải Thống kê Phương tiện (CSV)",
                    data=csv_stats,
                    file_name="bao_cao_thong_ke_phuong_tien.csv",
                    mime="text/csv",
                    help="Tải xuống bảng thống kê số lượng phương tiện"
                )
    else:
        st.info("Chưa có dữ liệu biển số để tra cứu.")


# =====================================================
# TRANG 2: VỀ HỆ THỐNG AI
# =====================================================
def page_about():
    st.title("🧠 Về Hệ Thống AI")
    st.markdown("Tổng quan kiến trúc và công nghệ được sử dụng trong hệ thống **Smart Traffic Detection System**.")
    
    st.markdown("---")
    
    # --- Tổng quan hệ thống ---
    st.markdown("### 🏗️ Kiến trúc Tổng quan")
    st.markdown("""
    Hệ thống được thiết kế theo kiến trúc **Pipeline tuần tự**, gồm 4 giai đoạn xử lý chính 
    từ đầu vào là video giao thông thô cho đến đầu ra là dữ liệu phân tích có cấu trúc.
    """)
    
    # Sơ đồ Pipeline bằng Mermaid-like (dùng columns + markdown vì Streamlit không render mermaid)
    cols = st.columns(4)
    
    with cols[0]:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #667eea, #764ba2); padding: 20px; border-radius: 15px; text-align: center; color: white; min-height: 180px;">
            <h3>🎯 Giai đoạn 1</h3>
            <p><b>Phát hiện Phương tiện</b></p>
            <p style="font-size: 0.85em;">YOLOv11n</p>
            <p style="font-size: 0.8em;">Car • Motorcycle<br>Bus • Truck</p>
        </div>
        """, unsafe_allow_html=True)
        
    with cols[1]:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #f093fb, #f5576c); padding: 20px; border-radius: 15px; text-align: center; color: white; min-height: 180px;">
            <h3>📍 Giai đoạn 2</h3>
            <p><b>Theo dõi Phương tiện</b></p>
            <p style="font-size: 0.85em;">ByteTrack</p>
            <p style="font-size: 0.8em;">Multi-Object Tracking<br>Gán ID duy nhất</p>
        </div>
        """, unsafe_allow_html=True)
        
    with cols[2]:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #4facfe, #00f2fe); padding: 20px; border-radius: 15px; text-align: center; color: white; min-height: 180px;">
            <h3>🔍 Giai đoạn 3</h3>
            <p><b>Phát hiện Biển số</b></p>
            <p style="font-size: 0.85em;">YOLOv8n (Fine-tuned)</p>
            <p style="font-size: 0.8em;">License Plate<br>Detection</p>
        </div>
        """, unsafe_allow_html=True)
        
    with cols[3]:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #43e97b, #38f9d7); padding: 20px; border-radius: 15px; text-align: center; color: white; min-height: 180px;">
            <h3>🔤 Giai đoạn 4</h3>
            <p><b>Nhận diện Ký tự</b></p>
            <p style="font-size: 0.85em;">PaddleOCR / EasyOCR</p>
            <p style="font-size: 0.8em;">OCR + Temporal<br>Voting</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("")
    st.markdown("---")
    
    # --- Chi tiết công nghệ ---
    st.markdown("### ⚙️ Công nghệ Sử dụng")
    
    col_tech1, col_tech2 = st.columns(2)
    
    with col_tech1:
        st.markdown("#### 🤖 Mô hình AI")
        st.markdown("""
        | Thành phần | Công nghệ | Mô tả |
        |:---|:---|:---|
        | Phát hiện phương tiện | **YOLOv11n** | Mô hình YOLO thế hệ mới nhất của Ultralytics, nhanh và chính xác |
        | Theo dõi đối tượng | **ByteTrack** | Thuật toán MOT (Multi-Object Tracking), gán ID ổn định cho mỗi xe |
        | Phát hiện biển số | **YOLOv8n** | Fine-tuned trên tập dữ liệu biển số xe, tải tự động từ HuggingFace |
        | Nhận diện ký tự | **PaddleOCR** | OCR Engine do Baidu phát triển, hỗ trợ đa ngôn ngữ, độ chính xác cao |
        | Nhận diện ký tự (dự phòng) | **EasyOCR** | Fallback OCR khi PaddleOCR không khả dụng |
        """)
    
    with col_tech2:
        st.markdown("#### 🛠️ Công cụ & Thư viện")
        st.markdown("""
        | Thành phần | Công nghệ | Mô tả |
        |:---|:---|:---|
        | Xử lý ảnh/video | **OpenCV** | Đọc video, tiền xử lý ảnh biển số (CLAHE, Resize) |
        | Dashboard | **Streamlit** | Framework xây dựng ứng dụng web cho Data Science |
        | Biểu đồ | **Plotly** | Thư viện vẽ biểu đồ tương tác chuyên nghiệp |
        | Xử lý dữ liệu | **Pandas** | Đọc/ghi CSV, lọc và tổng hợp dữ liệu báo cáo |
        | Deep Learning | **PyTorch** | Backend cho các mô hình YOLO |
        | Quản lý mô hình | **Ultralytics** | API huấn luyện và suy luận YOLO |
        """)
    
    st.markdown("---")
    
    # --- Xử lý đặc thù Việt Nam ---
    st.markdown("### 🇻🇳 Xử lý Đặc thù Biển số Việt Nam")
    
    col_vn1, col_vn2 = st.columns(2)
    
    with col_vn1:
        st.markdown("""
        Hệ thống được tối ưu hóa riêng cho **biển số xe Việt Nam** với các tính năng:
        
        - 🔢 **Ánh xạ mã tỉnh:** Tự động nhận diện 63 tỉnh/thành phố từ 2 chữ số đầu biển số 
          (VD: `43` → Đà Nẵng, `51` → TP. Hồ Chí Minh)
        - 🔧 **Sửa lỗi OCR thông minh:** Tự động sửa các lỗi nhận dạng phổ biến dựa trên luật 
          biển số VN (VD: chữ `O` → số `0`, chữ `B` → số `8`)
        - ✅ **Xác thực định dạng:** Kiểm tra chuỗi ký tự có đúng chuẩn biển số VN 
          (VD: `43A-51630`, `43D1-13533`)
        - 🗳️ **Temporal Voting:** Tích lũy kết quả OCR qua nhiều khung hình, chọn kết quả 
          xuất hiện nhiều nhất để đảm bảo độ chính xác cao
        """)
    
    with col_vn2:
        st.markdown("""
        #### Ví dụ Luồng Xử lý Biển số
        
        ```
        📸 Ảnh gốc (crop từ xe)
            ↓
        🔍 YOLO Plate Detection (conf > 0.3)
            ↓
        🖼️ Tiền xử lý: Resize x2.5 + CLAHE
            ↓
        🔤 PaddleOCR: "43A 51630"
            ↓
        🧹 Làm sạch: "43A51630"
            ↓
        🔧 Sửa lỗi OCR: "43A51630" (OK)
            ↓
        📋 Định dạng: "43A-51630"
            ↓
        🗺️ Tra mã tỉnh: 43 → Đà Nẵng
        ```
        """)
    
    st.markdown("---")
    
    # --- Các scripts chính ---
    st.markdown("### 📂 Cấu trúc Dự án")
    st.markdown("""
    | File / Thư mục | Chức năng |
    |:---|:---|
    | `scripts/alpr_pipeline.py` | 🧠 Pipeline chính: Phát hiện + Theo dõi + Đọc biển số + Xuất báo cáo |
    | `scripts/count_vehicles.py` | 🔢 Đếm và phân loại phương tiện giao thông |
    | `scripts/track_and_detect.py` | 📍 Phát hiện và theo dõi phương tiện (chế độ nhanh) |
    | `scripts/extract_frames.py` | 🖼️ Trích xuất khung hình từ video để tạo dataset (lọc mờ + trùng lặp) |
    | `app.py` | 📊 Streamlit Dashboard (file hiện tại) |
    | `convert_web_videos.py` | 🎬 Chuyển đổi video sang chuẩn H264 cho trình duyệt web |
    | `yolo11n.pt` | Trọng số mô hình YOLOv11 (phát hiện phương tiện) |
    | `yolov8n_plate.pt` | Trọng số mô hình YOLOv8 (phát hiện biển số) |
    | `outputs/` | Thư mục chứa video đã phân tích và file báo cáo CSV |
    | `videos/` | Thư mục chứa video giao thông đầu vào |
    """)
    
    st.markdown("---")
    
    # --- Thông tin nhóm ---
    st.markdown("### 👨‍💻 Thông tin Dự án")
    st.info("""
    **Tên dự án:** Smart Traffic Detection System  
    **Mô tả:** Hệ thống giám sát giao thông thông minh sử dụng Trí tuệ Nhân tạo  
    **Công nghệ cốt lõi:** Computer Vision, Deep Learning, OCR  
    **Ngôn ngữ:** Python  
    """)


# =====================================================
# TRANG 3: PHÂN TÍCH ÙN TẮC GIAO THÔNG
# =====================================================
def page_congestion():
    st.title("🚨 Phân tích Ùn tắc Giao thông")
    st.markdown("Phân tích mật độ phương tiện theo dòng thời gian để phát hiện các điểm ùn tắc và giờ cao điểm.")
    
    if df_timeline_full.empty:
        st.warning("""
        ⚠️ Chưa có dữ liệu dòng thời gian! 
        
        Bạn cần chạy lại pipeline phân tích để tạo dữ liệu ùn tắc:
        ```
        python scripts/alpr_pipeline.py --limit 0
        ```
        """)
        st.stop()
    
    # Lọc dữ liệu timeline theo video đã chọn
    df_tl = df_timeline_full.copy()
    if selected_video != "Tất cả Video":
        df_tl = df_tl[df_tl['Video'] == selected_video]
    
    if df_tl.empty:
        st.info("Không có dữ liệu dòng thời gian cho video này.")
        st.stop()
    
    st.markdown("---")
    
    # --- Thanh trượt ngưỡng cảnh báo ---
    congestion_threshold = st.slider(
        "🚦 Ngưỡng cảnh báo ùn tắc (Số xe trên khung hình)",
        min_value=5, max_value=50, value=15, step=1,
        help="Khi số phương tiện xuất hiện đồng thời vượt ngưỡng này, hệ thống sẽ cảnh báo ùn tắc."
    )
    
    # --- Tính toán chỉ số ùn tắc ---
    max_density = int(df_tl['active_vehicles'].max())
    avg_density = round(df_tl['active_vehicles'].mean(), 1)
    
    # Tỷ lệ thời gian ùn tắc (% số frame vượt ngưỡng)
    congested_frames = len(df_tl[df_tl['active_vehicles'] >= congestion_threshold])
    total_frames = len(df_tl)
    congestion_ratio = round((congested_frames / total_frames) * 100, 1) if total_frames > 0 else 0
    
    # Xác định mức độ ùn tắc
    if congestion_ratio < 10:
        level = "🟢 THÔNG THOÁNG"
        level_color = "green"
        level_desc = "Lưu lượng giao thông ổn định, không có dấu hiệu ùn tắc."
    elif congestion_ratio < 30:
        level = "🟡 ĐÔNG ĐÚC"
        level_color = "orange"
        level_desc = "Lưu lượng giao thông đông, có một số thời điểm ùn ứ."
    elif congestion_ratio < 60:
        level = "🟠 ÙN TẮC"
        level_color = "red"
        level_desc = "Giao thông ùn tắc nhiều thời điểm. Cần can thiệp điều tiết."
    else:
        level = "🔴 TẮC NGHẼN"
        level_color = "red"
        level_desc = "Giao thông tắc nghẽ nghiêm trọng! Cần phân luồng khẩn cấp."
    
    # --- Hiển thị KPIs ---
    st.markdown("### 📊 Chỉ số Giao thông")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("🚗 Mật độ Cao nhất", f"{max_density} xe/frame")
    k2.metric("🚗 Mật độ Trung bình", f"{avg_density} xe/frame")
    k3.metric("⏱️ Tỷ lệ Ùn tắc", f"{congestion_ratio}%")
    k4.metric("🚦 Mức độ", level)
    
    # Cảnh báo nếu tắc nghẽ
    if congestion_ratio >= 30:
        st.error(f"🚨 **CẢNH BÁO:** {level_desc}")
    elif congestion_ratio >= 10:
        st.warning(f"⚠️ **CHÚ Ý:** {level_desc}")
    else:
        st.success(f"✅ {level_desc}")
    
    st.markdown("---")
    
    # --- Biểu đồ dòng thời gian ---
    st.markdown("### 📈 Mật độ Giao thông theo Thời gian")
    
    # Nếu xem tất cả video, vẽ từng video 1 đường riêng
    if selected_video == "Tất cả Video":
        fig_line = px.line(
            df_tl, x='time_sec', y='active_vehicles', color='Video',
            labels={'time_sec': 'Thời gian (giây)', 'active_vehicles': 'Số xe trên khung hình'},
            title='Mật độ phương tiện theo thời gian'
        )
    else:
        fig_line = px.area(
            df_tl, x='time_sec', y='active_vehicles',
            labels={'time_sec': 'Thời gian (giây)', 'active_vehicles': 'Số xe trên khung hình'},
            title=f'Mật độ phương tiện - {selected_video}'
        )
    
    # Vẽ đường ngưỡng ùn tắc
    fig_line.add_hline(
        y=congestion_threshold, 
        line_dash="dash", 
        line_color="red",
        annotation_text=f"Ngưỡng ùn tắc ({congestion_threshold} xe)",
        annotation_position="top left"
    )
    fig_line.update_layout(height=450)
    st.plotly_chart(fig_line, use_container_width=True)
    
    # --- Biểu đồ phân bổ theo loại xe ---
    st.markdown("### 🚛 Phân bổ Loại Xe theo Thời gian")
    
    vehicle_cols = ['Car', 'Motorcycle', 'Truck', 'Bus']
    available_cols = [c for c in vehicle_cols if c in df_tl.columns]
    
    if available_cols:
        # Chuyển dữ liệu sang dạng dài (long format) cho plotly
        df_melt = df_tl.melt(
            id_vars=['time_sec'],
            value_vars=available_cols,
            var_name='Loại xe',
            value_name='Số lượng'
        )
        
        fig_stack = px.area(
            df_melt, x='time_sec', y='Số lượng', color='Loại xe',
            labels={'time_sec': 'Thời gian (giây)'},
            title='Phân bổ loại phương tiện theo thời gian',
            color_discrete_map={'Car': '#636EFA', 'Motorcycle': '#EF553B', 'Truck': '#00CC96', 'Bus': '#AB63FA'}
        )
        fig_stack.update_layout(height=400)
        st.plotly_chart(fig_stack, use_container_width=True)
    
    st.markdown("---")
    
    # --- Bảng tóm tắt so sánh các video ---
    if selected_video == "Tất cả Video" and not df_timeline_full.empty:
        st.markdown("### 🏆 Xếp hạng Mức độ Ùn tắc theo Camera")
        
        summary_rows = []
        for vid in df_timeline_full['Video'].unique():
            vid_data = df_timeline_full[df_timeline_full['Video'] == vid]
            vid_max = int(vid_data['active_vehicles'].max())
            vid_avg = round(vid_data['active_vehicles'].mean(), 1)
            vid_congested = len(vid_data[vid_data['active_vehicles'] >= congestion_threshold])
            vid_total = len(vid_data)
            vid_ratio = round((vid_congested / vid_total) * 100, 1) if vid_total > 0 else 0
            
            if vid_ratio < 10:
                vid_level = "🟢 Thông thoáng"
            elif vid_ratio < 30:
                vid_level = "🟡 Đông đúc"
            elif vid_ratio < 60:
                vid_level = "🟠 Ùn tắc"
            else:
                vid_level = "🔴 Tắc nghẽ"
            
            summary_rows.append({
                'Camera/Video': vid,
                'Mật độ TB': vid_avg,
                'Mật độ Max': vid_max,
                'Tỷ lệ Ùn tắc (%)': vid_ratio,
                'Mức độ': vid_level
            })
        
        df_summary = pd.DataFrame(summary_rows).sort_values('Tỷ lệ Ùn tắc (%)', ascending=False)
        st.dataframe(df_summary, use_container_width=True, hide_index=True)


# =====================================================
# ĐIỀU HƯỚNG TRANG
# =====================================================
if page == "📊 Dashboard Phân Tích":
    page_dashboard()
elif page == "🚨 Phân tích Ùn tắc":
    page_congestion()
elif page == "🧠 Về Hệ Thống AI":
    page_about()
