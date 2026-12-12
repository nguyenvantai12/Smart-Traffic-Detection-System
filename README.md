# Smart Traffic Detection System

**Hệ thống phân tích giao thông từ video sử dụng Python, YOLO11, ByteTrack và OCR.** Hệ thống phát hiện, theo dõi, đếm phương tiện, nhận diện biển số và hiển thị thống kê trên dashboard Streamlit.

Dự án tích hợp mô hình thị giác máy tính với xử lý video, tổng hợp kết quả OCR qua nhiều khung hình, xuất báo cáo và trực quan hóa dữ liệu tương tác.

## Chức năng chính

- **Phát hiện phương tiện:** YOLO11n nhận diện ô tô, xe máy, xe buýt và xe tải theo các lớp COCO được huấn luyện sẵn.
- **Theo dõi nhiều đối tượng:** ByteTrack gán ID để theo dõi phương tiện qua các khung hình được xử lý.
- **Đếm phương tiện:** Mỗi ID được đếm một lần sau khi đạt ngưỡng số lần quan sát.
- **Nhận diện biển số:** Mô hình YOLO riêng phát hiện vùng biển số để đưa vào OCR. Kết quả được sắp xếp theo thứ tự đọc, làm sạch và tổng hợp bằng cơ chế bỏ phiếu qua nhiều khung hình (temporal voting).
- **Xử lý biển số Việt Nam:** Sửa một số lỗi ký tự theo quy tắc, định dạng biển số và tra cứu tỉnh/thành theo bảng mã đầu số trong mã nguồn.
- **Phân tích mật độ giao thông:** Thống kê số phương tiện đang được theo dõi trong mỗi khung hình lấy mẫu; cho phép điều chỉnh ngưỡng cảnh báo.
- **Dashboard:** Lọc theo video, xem thống kê, tra cứu biển số, tương tác với biểu đồ Plotly và tải báo cáo CSV.
- **Chuẩn bị dữ liệu và huấn luyện:** Trích xuất khung hình, lọc ảnh mờ và trùng lặp, gán nhãn tự động, chia tập dữ liệu, huấn luyện và đánh giá mô hình.

## Kiến trúc hệ thống

```mermaid
flowchart TD
    A[Video giao thông đầu vào] --> B[Phát hiện phương tiện bằng YOLO11n]
    B --> C[Theo dõi bằng ByteTrack]
    C --> D[Đếm phương tiện theo ID]
    C --> E[Cắt vùng ảnh phương tiện]
    E --> F[Phát hiện biển số bằng YOLO]
    F --> G[Phóng to ảnh và tăng tương phản bằng CLAHE]
    G --> H[OCR và xử lý chuỗi ký tự]
    H --> I[Tổng hợp kết quả qua nhiều khung hình theo ID]
    C --> J[Thống kê mật độ theo khung hình]
    D --> K[Báo cáo CSV và video có chú thích]
    I --> K
    J --> K
    K --> L[Dashboard Streamlit]
```

Các script phân tích chạy riêng với dashboard. Dashboard đọc CSV và video đã tạo trong `outputs/`; hiện chưa trực tiếp chạy mô hình hoặc tiếp nhận luồng camera trực tiếp.

## Chạy thử dashboard với dữ liệu mẫu

Các lệnh dưới đây sử dụng Windows PowerShell, chạy từ thư mục gốc dự án.

```powershell
git clone https://github.com/nguyenvantai12/Smart-Traffic-Detection-System.git
cd Smart-Traffic-Detection-System
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements-dashboard.txt
New-Item -ItemType Directory -Force outputs | Out-Null
Copy-Item demo_data/*.csv outputs/
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Mở địa chỉ cục bộ mà Streamlit hiển thị trong terminal. Tài khoản demo hiện tại là **`admin` / `admin`**. Đây là cơ chế đăng nhập tĩnh phục vụ minh họa, cần thay thế trước khi triển khai công khai.

Dữ liệu mẫu gồm thống kê phương tiện của **4 video** và **3.476 mốc thời gian** của video `truongtieuhoclytutrong.mp4`. Bạn có thể xem thống kê cho cả 4 video và biểu đồ ùn tắc cho video này. Video gốc và danh sách biển số không được đính kèm; chức năng phát video và tra cứu biển số cần kết quả do bạn tự tạo. Lệnh sao chép dữ liệu mẫu ghi đè các file cùng tên trong `outputs/`, vì vậy nên chạy demo trên một bản clone mới.

Môi trường ghi nhận phiên bản thư viện sử dụng Python **3.13.7**. Các phiên bản được khai báo trong file requirements; việc cài đặt trong môi trường sạch và khả năng tương thích với các phiên bản Python khác chưa được xác minh.

## Chạy toàn bộ quy trình phân tích

Cài đầy đủ thư viện trong cùng môi trường ảo:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
New-Item -ItemType Directory -Force videos, outputs | Out-Null
```

Đặt video giao thông vào `videos/`, sau đó chạy:

```powershell
# Thử đoạn ngắn; giới hạn tính theo vị trí khung hình trong video nguồn.
.\.venv\Scripts\python.exe scripts/alpr_pipeline.py --video "videos/your_video.mp4" --ocr_engine easyocr --limit 150

# Xử lý toàn bộ video.
.\.venv\Scripts\python.exe scripts/alpr_pipeline.py --video "videos/your_video.mp4" --ocr_engine easyocr --limit 0

# Xử lý tất cả video có định dạng được hỗ trợ trong thư mục đầu vào.
.\.venv\Scripts\python.exe scripts/alpr_pipeline.py --videos_dir videos --ocr_engine easyocr --limit 0

# Chuyển video MP4 kết quả sang định dạng phù hợp để phát trên trình duyệt.
.\.venv\Scripts\python.exe convert_web_videos.py

# Mở dashboard sau khi đã tạo báo cáo.
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Trọng số phát hiện phương tiện mặc định là `yolo11n.pt`; Ultralytics có thể tự tải nếu chưa có. Mô hình phát hiện biển số mặc định được tải từ [yasirfaizahmed/license-plate-object-detection](https://huggingface.co/yasirfaizahmed/license-plate-object-detection) và lưu thành `yolov8n_plate.pt`. EasyOCR cũng có thể tải trọng số khi chạy lần đầu. Quá trình thiết lập mô hình ban đầu cần kết nối mạng.

Có thể chỉ định trọng số có sẵn bằng `--vehicle_model` và `--plate_model`. Mô hình phương tiện cần dùng đúng ID lớp COCO mà pipeline ALPR hiện tại đang lọc. Tùy chọn `--use_gpu` bật GPU cho OCR khi được hỗ trợ; việc chọn thiết bị chạy mô hình phương tiện do Ultralytics quản lý riêng.

Giao diện dòng lệnh hiện mặc định dùng PaddleOCR và có cơ chế chuyển sang EasyOCR khi không khởi tạo được. Các lệnh trên chủ động chọn EasyOCR vì khả năng tương thích giữa PaddleOCR/PaddlePaddle và định dạng kết quả trả về cần được kiểm tra riêng. PaddleOCR chưa được đưa vào requirements cơ bản.

Các chế độ chạy khác:

```powershell
# Chỉ phát hiện và theo dõi phương tiện.
.\.venv\Scripts\python.exe scripts/track_and_detect.py --video "videos/your_video.mp4" --limit 0

# Đếm phương tiện, không chạy OCR.
.\.venv\Scripts\python.exe scripts/count_vehicles.py --videos_dir videos
```

## Kết quả đầu ra

| File | Nội dung |
| --- | --- |
| `outputs/alpr_<video>` | Video có khung nhận diện phương tiện và thông tin biển số |
| `outputs/counted_<video>` | Video có chú thích kết quả đếm phương tiện |
| `outputs/web_alpr_<video>` | Bản video H.264 để phát trên trình duyệt |
| `outputs/traffic_stats_report.csv` | Số lượng phương tiện theo video và loại xe |
| `outputs/license_plate_report.csv` | Biển số, ID phương tiện, loại xe và tỉnh/thành tra cứu được |
| `outputs/congestion_timeline.csv` | Thời điểm lấy mẫu và số phương tiện theo từng loại |

Cấu trúc cột của báo cáo mật độ theo thời gian:

```text
time_sec,active_vehicles,Car,Motorcycle,Truck,Bus,Video
```

Cấu trúc cột của báo cáo biển số:

```text
Video,Vehicle ID,Vehicle Class,License Plate,Province
```

## Chuẩn bị dữ liệu, huấn luyện và đánh giá

Sau khi đặt video đầu vào trong `videos/`, chạy các lệnh sau từ thư mục gốc dự án:

```powershell
.\.venv\Scripts\python.exe scripts/extract_frames.py
.\.venv\Scripts\python.exe scripts/auto_label.py
.\.venv\Scripts\python.exe scripts/prepare_dataset.py
.\.venv\Scripts\python.exe scripts/train.py --epochs 50 --batch 16 --optimizer Adam
.\.venv\Scripts\python.exe scripts/evaluate.py --model "models/yolo11_Adam_e50_b16/weights/best.pt" --data dataset/data.yaml
```

Thư mục kết quả huấn luyện có thể được thêm hậu tố số khi chạy lại. Hãy dùng đúng đường dẫn trọng số đã lưu khi đánh giá.

Script chuẩn bị dữ liệu chia ảnh theo tỷ lệ **70/20/10** cho tập huấn luyện, xác thực và kiểm tra, đồng thời tạo `dataset/data.yaml` với đường dẫn trên máy chạy. Bộ dữ liệu sử dụng 3 lớp `car`, `motorcycle`, `truck`; xe buýt được gộp vào `truck` khi gán nhãn tự động. Cấu hình này khác với 4 lớp COCO trong ALPR; cần điều chỉnh bộ lọc lớp trước khi sử dụng trọng số tự huấn luyện với pipeline đó.

Nhãn tự động cần được kiểm tra thủ công. Để đánh giá đáng tin cậy, nên chia dữ liệu theo video nguồn hoặc camera, tránh để các khung hình gần nhau xuất hiện ở cả tập huấn luyện và kiểm tra; đồng thời kiểm tra độc lập nhãn của tập kiểm tra. Script hiện tại đang xáo trộn và chia từng ảnh riêng lẻ.

## Kết quả hiện có và giới hạn

Bộ dữ liệu cục bộ gồm **816 ảnh**: 571 ảnh huấn luyện, 163 ảnh xác thực và 82 ảnh kiểm tra. Báo cáo tổng hợp hiện có **2.305 lượt phương tiện được đếm theo ID** trên 4 video. Đây là kết quả do pipeline tạo ra, **chưa phải chỉ số độ chính xác được đối chiếu với dữ liệu chuẩn**. Báo cáo mẫu phục vụ minh họa giao diện.

- Chưa công bố kết quả đã kiểm chứng về độ chính xác phát hiện, theo dõi, đọc biển số hoặc FPS của toàn bộ pipeline.
- Đếm xe dựa trên ngưỡng số lần quan sát ID, chưa đếm qua vạch ảo hoặc phân biệt hướng di chuyển. Thay đổi ID có thể gây đếm trùng.
- Pipeline ALPR xử lý mỗi khung hình thứ ba nhưng ghi video với FPS gốc, khiến video kết quả phát nhanh hơn nguồn. Script chỉ đếm xe cũng có vấn đề tương tự giữa tần suất lấy mẫu và FPS đầu ra.
- Phân loại mức độ ùn tắc dựa trên số xe trong khung hình lấy mẫu, chưa xét diện tích mặt đường đã hiệu chuẩn hoặc tốc độ phương tiện.
- Quy tắc sửa OCR có thể làm thay đổi ký tự đúng; bộ lọc còn chấp nhận một số chuỗi sai định dạng biển số. Bảng tra tỉnh/thành là bảng tĩnh trong mã nguồn, chưa đại diện cho dữ liệu đăng ký cập nhật.
- Khi xử lý lại video, báo cáo biển số được gộp theo tên video và ID; một số bản ghi cũ có thể vẫn còn.
- Dashboard lưu bộ nhớ đệm khi đọc CSV. Nếu dữ liệu hiển thị chưa cập nhật sau khi chạy lại, hãy xóa bộ nhớ đệm của Streamlit.
- Trọng số mô hình, video nguồn, ảnh dataset và video kết quả được loại khỏi Git; người chạy cần tự cung cấp dữ liệu gốc.

## Cấu trúc dự án

```text
app.py                         Dashboard Streamlit
convert_web_videos.py          Công cụ chuyển video sang H.264
imghdr.py                      Mô-đun tương thích tối thiểu cho thư viện cũ
requirements-dashboard.txt    Phiên bản thư viện cho dashboard
requirements.txt              Phiên bản thư viện cho toàn bộ pipeline
demo_data/                    Báo cáo thống kê mẫu
scripts/
  alpr_pipeline.py            Phát hiện, theo dõi, OCR và xuất báo cáo
  count_vehicles.py           Đếm phương tiện theo ID
  track_and_detect.py         Phát hiện và theo dõi phương tiện
  process_all_videos.py       Chạy đếm xe cho nhiều video
  extract_frames.py          Trích xuất và lọc khung hình
  auto_label.py              Gán nhãn tự động theo định dạng YOLO
  prepare_dataset.py         Chia dữ liệu và tạo cấu hình YAML
  train.py                   Huấn luyện YOLO
  evaluate.py                Đánh giá mô hình phát hiện
report/                       Ghi chú dự án và đề cương báo cáo
docs/github-upload-guide.md   Hướng dẫn cập nhật GitHub và nội dung CV
```

Một số ghi chú trong `report/` mô tả các tính năng dự kiến phát triển. README này mô tả phần triển khai hiện tại.

## Hướng phát triển

- Kiểm tra cài đặt trong môi trường sạch và bổ sung kết quả đánh giá có thể tái lập.
- Sửa thời gian phát video đầu ra và thống nhất ánh xạ lớp với mô hình tự huấn luyện.
- So sánh OCR có và không có temporal voting trên ảnh biển số được kiểm tra thủ công.
- Bổ sung đếm xe qua vạch, phân tích hướng di chuyển và đánh giá ùn tắc có xét tốc độ.
- Thay thế đăng nhập tĩnh và kiểm tra cấu hình triển khai.

## Công nghệ và nguồn mô hình

Dự án sử dụng Ultralytics YOLO, ByteTrack, OpenCV, EasyOCR/PaddleOCR, Streamlit, Plotly và Pandas. Mô hình phát hiện biển số sử dụng trọng số được huấn luyện sẵn từ bên thứ ba. Cần xem giấy phép của thư viện, trọng số và bộ dữ liệu trước khi phân phối lại hoặc sử dụng thương mại.
