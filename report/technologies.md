# Tóm tắt Công nghệ và Kiến trúc Mô hình

Hệ thống được thiết kế dựa trên các công nghệ tiên tiến nhất, đảm bảo tính cân bằng giữa độ chính xác (Accuracy) và tốc độ xử lý (Real-time FPS).

## 1. Mô hình Học sâu (Deep Learning Model)
*   **Kiến trúc:** **YOLOv11 (You Only Look Once - Version 11)**.
    *   **Lý do lựa chọn:** Đây là phiên bản mới nhất của dòng mô hình YOLO từ Ultralytics (phát hành năm 2024). YOLOv11 cải tiến cơ chế Attention và kiến trúc Backbone, giúp đạt độ chính xác mAP cao hơn trong khi giảm đáng kể lượng tham số so với YOLOv8 và YOLOv10.
    *   **Cấu hình:** Sử dụng biến thể **YOLOv11n (Nano)** để tối ưu tốc độ xử lý trên các thiết bị có tài nguyên hạn chế.

## 2. Thuật toán Theo dõi đối tượng (Object Tracking)
*   **Thuật toán:** **ByteTrack**.
    *   **Nguyên lý:** Khác với các thuật toán truyền thống chỉ quan tâm đến các bounding box có độ tin cậy cao, ByteTrack tận dụng cả các phát hiện có độ tin cậy thấp nhưng có sự liên kết về không gian, giúp duy trì quỹ đạo của phương tiện ngay cả khi bị che khuất hoặc mờ nhòe do tốc độ cao.

## 3. Hệ sinh thái Công nghệ (Tech Stack)
| Thành phần | Công nghệ | Vai trò kỹ thuật |
| :--- | :--- | :--- |
| **Ngôn ngữ** | **Python 3.10+** | Quản lý logic hệ thống và xử lý dữ liệu đầu vào/đầu ra. |
| **Framework AI** | **Ultralytics / PyTorch** | Cung cấp API huấn luyện, tối ưu hóa tensor và thực thi mô hình. |
| **Thị giác máy tính** | **OpenCV** | Tiền xử lý video, trích xuất luồng frame và xử lý đồ họa hậu kỳ. |
| **Tăng tốc phần cứng** | **NVIDIA CUDA** | Sử dụng lõi Tensor để tăng tốc độ tính toán ma trận trên GPU. |
| **Quản lý dữ liệu** | **NumPy / Pandas** | Xử lý các phép toán ma trận và thống kê dữ liệu lưu lượng. |

## 4. Quy trình xử lý dữ liệu (Data Pipeline)
1.  **Input:** Tiếp nhận luồng video (MP4/RTSP) thông qua thư viện OpenCV.
2.  **Detection:** Sử dụng mô hình YOLOv11 để trích xuất tọa độ vật thể và phân loại (Car, Motorbike, Bus, Truck).
3.  **Tracking:** Áp dụng ByteTrack để gán định danh (ID) duy nhất cho từng phương tiện.
4.  **Counting & Analytics:** Hệ thống tính toán sự thay đổi vị trí của các ID để thực hiện đếm xe và phân tích mật độ giao thông.

---

## 2. Đề xuất cho Nhận diện Biển số xe (ALPR)

Nhận diện biển số là tính năng mở rộng quan trọng nhằm truy vết danh tính phương tiện:

*   **Detection (Giai đoạn 1):** Huấn luyện mô hình **YOLOv11-Nano** chuyên biệt để xác định tọa độ vùng biển số trong ảnh xe.
*   **OCR (Giai đoạn 2):** 
    *   Sử dụng **PaddleOCR**: Ưu tiên nhờ khả năng xử lý tốt các ký tự tiếng Việt và font chữ đa dạng.
    *   Sử dụng **EasyOCR**: Giải pháp thay thế nhẹ và dễ triển khai.
*   **Preprocessing:** Áp dụng thuật toán **OpenCV Perspective Transform** để "làm thẳng" biển số bị nghiêng, giúp tăng tỷ lệ nhận diện OCR lên mức tối đa.

---

## 3. Đề xuất cho Hệ thống Đếm xe tự động (Vehicle Counting)

Thống kê lưu lượng giao thông tự động phục vụ quản lý đô thị thông minh:

*   **Counting Logic:** Sử dụng phương pháp **Virtual Line Crossing** (Vạch ảo). Hệ thống xác định vector di chuyển của tâm đối tượng và tăng biến đếm khi đối tượng cắt qua vạch.
*   **Region of Interest (ROI):** Thiết lập các vùng quan tâm để tập trung đếm xe trên từng làn đường cụ thể, loại bỏ các xe đậu đỗ hoặc xe ở làn ngược chiều.
*   **Data Dashboard:** 
    *   **SQLite**: Lưu trữ dữ liệu lịch sử lưu lượng theo khung giờ.
    *   **Streamlit**: Xây dựng ứng dụng web dashboard để hiển thị biểu đồ thống kê thời gian thực.

---

## 4. Tổng kết Lộ trình Tích hợp

| Giai đoạn | Tính năng | Công nghệ trọng tâm |
| :--- | :--- | :--- |
| **Hiện tại** | Phát hiện & Theo dõi | YOLOv11 + ByteTrack |
| **Nâng cấp 1** | Nhận diện Biển số | YOLOv11 + PaddleOCR |
| **Nâng cấp 2** | Thống kê lưu lượng | Line Crossing + Streamlit Dashboard |
