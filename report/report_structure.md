# BÁO CÁO ĐỒ ÁN: HỆ THỐNG PHÁT HIỆN VÀ PHÂN LOẠI PHƯƠNG TIỆN GIAO THÔNG

## 1. GIỚI THIỆU (INTRODUCTION)
- Lý do chọn đề tài.
- Mục tiêu dự án.
- Phạm vi nghiên cứu (Da Nang Traffic Dataset).

## 2. DỮ LIỆU (DATASET)
- Nguồn dữ liệu: COCO, UA-DETRAC, Custom Da Nang Video.
- Quy trình xử lý:
    - Trích xuất Frame (OpenCV).
    - Làm sạch dữ liệu (Blur & Duplicate Detection).
    - Gán nhãn (Auto-labeling & Refinement).
- Phân chia dữ liệu: Train/Val/Test (70/20/10).

## 3. KIẾN TRÚC HỆ THỐNG (SYSTEM ARCHITECTURE)
- Pipeline xử lý: Video -> Detection -> Tracking -> Output.
- Model sử dụng: YOLOv11 (n/s).
- Thuật toán Tracking: ByteTrack.

## 4. HUẤN LUYỆN VÀ TỐI ƯU (TRAINING & OPTIMIZATION)
- Thiết lập Hyperparameters (LR, Batch size, Epochs).
- So sánh Optimizer: SGD vs Adam.
- Chiến lược Augmentation: Mosaic, Mixup, Flip.
- Learning Rate Scheduling: Cosine Decay.

## 5. KẾT QUẢ VÀ ĐÁNH GIÁ (RESULTS & EVALUATION)
- Metrics: Precision, Recall, F1-score, mAP@0.5, mAP@0.5:0.95.
- Visualization:
    - Biểu đồ Loss (Train/Val).
    - Biểu đồ Precision-Recall.
    - Confusion Matrix.
- Phân tích tốc độ (FPS/Inference time).

## 6. NHẬN DIỆN BIỂN SỐ XE VÀ XÁC ĐỊNH TỈNH THÀNH (ALPR & PROVINCE MAPPING)
- Quy trình phát hiện biển số xe (YOLOv8-License-Plate-Detector).
- Trích xuất ký tự OCR (EasyOCR).
- Bộ lọc tích lũy ổn định biển số (Temporal Voting).
- Ánh xạ đầu số nhận diện ra 63 tỉnh thành Việt Nam.

## 7. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN (CONCLUSION)
- Ưu điểm và hạn chế của hệ thống.
- Hướng mở rộng: Phát triển giao diện Web Dashboard tương tác bằng Streamlit.

## PHỤ LỤC (APPENDIX)
- Hướng dẫn cài đặt và khởi chạy Pipeline ALPR (`scripts/alpr_pipeline.py`).
- Demo video results (`outputs/alpr_cameracongsaubvc.mp4`).
