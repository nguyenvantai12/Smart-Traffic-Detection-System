import cv2
import os
import re
import argparse
import numpy as np
import pandas as pd
from ultralytics import YOLO
try:
    from paddleocr import PaddleOCR
    HAS_PADDLEOCR = True
except Exception as e:
    print(f"[WARNING] Không thể tải PaddleOCR (do xung đột Numpy/Môi trường): {e}")
    PaddleOCR = None
    HAS_PADDLEOCR = False

try:
    import easyocr
    HAS_EASYOCR = True
except ImportError:
    easyocr = None
    HAS_EASYOCR = False
from tqdm import tqdm

# Từ điển ánh xạ đầu số biển số xe với 63 tỉnh thành Việt Nam
VIETNAMESE_PROVINCES = {
    "11": "Cao Bang", "12": "Lang Son", "14": "Quang Ninh", "15": "Hai Phong", "16": "Hai Phong",
    "17": "Thai Binh", "18": "Nam Dinh", "19": "Phu Tho", "20": "Thai Nguyen", "21": "Yen Bai",
    "22": "Tuyen Quang", "23": "Ha Giang", "24": "Lao Cai", "25": "Lai Chau", "26": "Son La",
    "27": "Dien Bien", "28": "Hoa Binh", "29": "Ha Noi", "30": "Ha Noi", "31": "Ha Noi",
    "32": "Ha Noi", "33": "Ha Noi", "34": "Hai Duong", "35": "Ninh Binh", "36": "Thanh Hoa",
    "37": "Nghe An", "38": "Ha Tinh", "43": "Da Nang", "47": "Dak Lak", "48": "Dak Nong",
    "49": "Lam Dong", "60": "Dong Nai", "61": "Binh Duong", "62": "Long An", "63": "Tien Giang", 
    "64": "Vinh Long", "65": "Can Tho", "66": "Dong Thap", "67": "An Giang", "68": "Kien Giang", 
    "69": "Ca Mau", "70": "Tay Ninh", "71": "Ben Tre", "72": "Ba Ria - Vung Tau", "73": "Quang Binh", 
    "74": "Quang Tri", "75": "Thua Thien Hue", "76": "Quang Ngai", "77": "Binh Dinh", "78": "Phu Yen",
    "79": "Khanh Hoa", "81": "Gia Lai", "82": "Kon Tum", "83": "Soc Trang", "84": "Tra Vinh",
    "85": "Ninh Thuan", "86": "Binh Thuan", "88": "Vinh Phuc", "89": "Hung Yen", "90": "Ha Nam",
    "92": "Quang Nam", "93": "Binh Phuoc", "94": "Bac Lieu", "95": "Hau Giang", "97": "Bac Kan",
    "98": "Bac Giang", "99": "Bac Ninh",
    # Các biển số TP. Hồ Chí Minh
    "50": "TP. Ho Chi Minh", "51": "TP. Ho Chi Minh", "52": "TP. Ho Chi Minh", "53": "TP. Ho Chi Minh",
    "54": "TP. Ho Chi Minh", "55": "TP. Ho Chi Minh", "56": "TP. Ho Chi Minh", "57": "TP. Ho Chi Minh",
    "58": "TP. Ho Chi Minh", "59": "TP. Ho Chi Minh"
}

def get_vietnamese_province(plate_text):
    """
    Trích xuất mã tỉnh thành Việt Nam từ biển số xe.
    Biển số VN có dạng: [2 số mã tỉnh][chữ cái series][số] - [số]
    Ví dụ: 43D1-13533 -> mã tỉnh = 43 -> Đà Nẵng
    """
    cleaned = "".join([c for c in plate_text if c.isalnum()]).upper()
    # Tìm mẫu: 2 chữ số + 1 chữ cái (đây chính là mã tỉnh + ký tự series)
    match = re.search(r'(\d{2})[A-Z]', cleaned)
    if match:
        prefix = match.group(1)
        return VIETNAMESE_PROVINCES.get(prefix, "Unknown")
    # Fallback: thử lấy 2 ký tự đầu nếu đều là số
    if len(cleaned) >= 2 and cleaned[:2].isdigit():
        return VIETNAMESE_PROVINCES.get(cleaned[:2], "Unknown")
    return "Unknown"

def validate_vn_plate(text):
    """
    Kiểm tra xem chuỗi có khớp với định dạng biển số Việt Nam chuẩn.
    Ví dụ hợp lệ: 43A51630, 43D113533, 92C12345, 51AA12345
    """
    return bool(re.match(r'^\d{2}[A-Z][A-Z0-9]?\d{4,5}$', text))


def is_plate_like(text):
    """
    Kiểm tra xem chuỗi có chứa cả chữ và số, đủ dài để coi là biển số.
    """
    cleaned = "".join([c for c in text if c.isalnum()]).upper()
    if len(cleaned) < 5 or len(cleaned) > 12:
        return False
    return any(c.isdigit() for c in cleaned) and any(c.isalpha() for c in cleaned)


def clean_plate_text(text):
    """
    Lọc bỏ các ký tự rác, chỉ giữ lại chữ cái và chữ số cho biển số xe.
    """
    return "".join([c for c in text if c.isalnum()]).upper()

def correct_ocr_mistakes(text):
    """
    Sửa các lỗi nhận diện ký tự phổ biến của OCR dựa trên luật biển số Việt Nam.
    """
    if len(text) < 5:
        return text
        
    chars = list(text)
    dict_char_to_int = {'O': '0', 'Q': '0', 'D': '0', 'I': '1', 'L': '1', 'Z': '2', 'B': '8', 'S': '5', 'G': '6', 'A': '4', 'T': '1'}
    dict_int_to_char = {'0': 'D', '1': 'I', '2': 'Z', '8': 'B', '5': 'S', '6': 'G', '4': 'A'}
    
    # 2 ký tự đầu luôn là số (Mã tỉnh)
    for i in range(min(2, len(chars))):
        if chars[i] in dict_char_to_int:
            chars[i] = dict_char_to_int[chars[i]]
            
    # Fix đặc thù cho OCR: Tỉnh "13" không tồn tại ở VN (dễ do số 4 bị đứt nét ngang thành số 1)
    if len(chars) >= 2 and chars[0] == '1' and chars[1] == '3':
        chars[0] = '4'  # Ép thành 43 (Đà Nẵng)
        
    # Ký tự thứ 3 luôn là chữ cái (Series)
    if len(chars) > 2 and chars[2] in dict_int_to_char:
        chars[2] = dict_int_to_char[chars[2]]
        
    # Từ ký tự thứ 4 trở đi (trừ ký tự thứ 4 có thể là chữ), phần đuôi luôn là số
    for i in range(len(chars) - 1, max(3, len(chars) - 6), -1):
        if chars[i] in dict_char_to_int:
            chars[i] = dict_char_to_int[chars[i]]
            
    return "".join(chars)


def normalize_plate_text(text):
    """
    Giữ nguyên chuỗi sạch nếu nó đã có đủ dạng biển số hoặc dạng đọc được cả số và chữ.
    Không thay đổi ký tự số hoặc chữ cái; chỉ loại bỏ ký tự rác không phải chữ số/chữ cái.
    """
    cleaned = clean_plate_text(text)
    if validate_vn_plate(cleaned) or is_plate_like(cleaned):
        return cleaned
    return ""

def format_plate_text(plate_text):
    """
    Định dạng biển số xe Việt Nam thành dạng chuẩn: 43A-51630 hoặc 43D1-13533
    Quy tắc: [2 số tỉnh][chữ series][số/chữ series tùy chọn] - [4-5 số]
    """
    cleaned = "".join([c for c in plate_text if c.isalnum()]).upper()
    
    # Dùng regex cẩn thận để không tham lam nuốt số của phần đuôi
    # Nếu biển là 43A51630 -> 43A - 51630
    # Nếu biển là 43D113533 -> 43D1 - 13533
    # Phân tách: 2 số + 1 chữ + (có thể 1 ký tự nữa nếu còn đủ 4-5 số phía sau)
    # Ta có thể tách phần số cuối (4 hoặc 5 số) từ cuối chuỗi lên
    match_5_digits = re.match(r'^(.{3,4})(\d{5})$', cleaned)
    if match_5_digits:
        return f"{match_5_digits.group(1)}-{match_5_digits.group(2)}"
        
    match_4_digits = re.match(r'^(.{3,4})(\d{4})$', cleaned)
    if match_4_digits:
        return f"{match_4_digits.group(1)}-{match_4_digits.group(2)}"
        
    return cleaned

def preprocess_plate(plate_img):
    """
    Tiền xử lý ảnh biển số xe bằng OpenCV trước khi đưa vào OCR.
    Các mô hình Deep Learning (như PaddleOCR/EasyOCR) hoạt động tối ưu nhất trên ảnh màu (RGB/BGR) nguyên bản đã được phóng to, thay vì ảnh xám bị can thiệp bộ lọc.
    """
    if plate_img is None or plate_img.size == 0:
        return None

    # Chỉ cần phóng to ảnh lên 2-3 lần để OCR dễ đọc các chi tiết nhỏ
    gray = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, None, fx=2.5, fy=2.5, interpolation=cv2.INTER_CUBIC)
    
    # Dùng CLAHE để tăng độ tương phản của chữ (EasyOCR rất cần cái này)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    equalized = clahe.apply(resized)
    
    return equalized

def sort_ocr_results(ocr_results, plate_height):
    """
    Sắp xếp các kết quả nhận diện OCR theo thứ tự đọc tự nhiên từ trên xuống dưới, từ trái qua phải.
    Đặc biệt tối ưu cho biển số xe Việt Nam dạng 2 dòng hoặc 1 dòng.
    """
    centers = []
    for item in ocr_results:
        bbox, text, conf = item
        # Tính trọng tâm bounding box của chữ
        cx = sum([p[0] for p in bbox]) / 4
        cy = sum([p[1] for p in bbox]) / 4
        centers.append((cx, cy, item))
        
    # Gom nhóm các dòng ký tự (các phần tử có cy chênh lệch không quá 30% chiều cao ảnh)
    lines = []
    threshold = plate_height * 0.3
    
    sorted_by_y = sorted(centers, key=lambda x: x[1])
    
    for cx, cy, item in sorted_by_y:
        placed = False
        for line in lines:
            avg_y = sum([member[1] for member in line]) / len(line)
            if abs(cy - avg_y) < threshold:
                line.append((cx, cy, item))
                placed = True
                break
        if not placed:
            lines.append([(cx, cy, item)])
            
    # Sắp xếp các dòng từ trên xuống dưới
    lines = sorted(lines, key=lambda line: sum([member[1] for member in line]) / len(line))
    
    # Sắp xếp các chữ trong mỗi dòng từ trái qua phải
    final_items = []
    for line in lines:
        sorted_line = sorted(line, key=lambda x: x[0])
        for cx, cy, item in sorted_line:
            final_items.append(item)
            
    return final_items

import urllib.request

def download_file(url, output_path):
    print(f"[INFO] Downloading model from {url} to {output_path}...")
    try:
        # User-agent header to avoid 403 forbidden error from huggingface/some sites
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        with urllib.request.urlopen(req) as response, open(output_path, 'wb') as out_file:
            data = response.read()
            out_file.write(data)
        print("[INFO] Download complete!")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to download model weights: {e}")
        return False

def create_ocr_reader(ocr_engine='easyocr', use_gpu=False):
    if ocr_engine == 'paddle':
        if not HAS_PADDLEOCR:
            print("[WARNING] PaddleOCR not installed. Falling back to EasyOCR.")
        else:
            print("[INFO] Initializing PaddleOCR Reader...")
            try:
                if use_gpu:
                    print("[WARNING] PaddleOCR GPU option is not explicitly supported by this wrapper; GPU behavior is managed by PaddlePaddle installation.")
                return PaddleOCR(use_textline_orientation=False, lang='en')
            except Exception as e:
                print(f"[WARNING] PaddleOCR initialization failed: {e}")
                print("[WARNING] Falling back to EasyOCR.")

    if not HAS_EASYOCR:
        raise RuntimeError("EasyOCR is required but not installed. Install with `pip install easyocr` or use `--ocr_engine paddle` if PaddleOCR is available.")

    print("[INFO] Initializing EasyOCR Reader...")
    return easyocr.Reader(['en'], gpu=use_gpu)


def read_plate_ocr(reader, image, ocr_engine='easyocr'):
    if image is None or image.size == 0:
        return []
    
    # Convert grayscale to BGR if necessary for PaddleOCR
    if len(image.shape) == 2:
        image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    
    # Nếu reader là PaddleOCR thì dùng phương thức ocr()
    if hasattr(reader, 'ocr'):
        results = reader.ocr(image)
        ocr_items = []
        if results:
            for line in results:
                if line and len(line) >= 2:
                    bbox, (text, conf) = line[0], line[1]
                    ocr_items.append((bbox, text, float(conf)))
        return ocr_items
    # Nếu reader fallback sang EasyOCR thì dùng readtext()
    return reader.readtext(
        image,
        paragraph=False,
        allowlist='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ',
        contrast_ths=0.1,
        adjust_contrast=0.7,
        text_threshold=0.4
    )


def run_alpr(video_path, vehicle_model_path, plate_model_path, output_dir, stability_threshold=10, max_frames=300, ocr_engine='paddle', use_gpu=False):
    reader = create_ocr_reader(ocr_engine=ocr_engine, use_gpu=use_gpu)
    
    # Tải mô hình phát hiện phương tiện (YOLOv11)
    print(f"[INFO] Loading vehicle detection model: {vehicle_model_path}")
    vehicle_model = YOLO(vehicle_model_path)
    
    # Tải mô hình phát hiện biển số xe
    # Nếu dùng YOLOv8 plate model mặc định thì có thể tải tự động từ Hugging Face
    if plate_model_path in ["keremberke/yolov8n-license-plate-detector", "yasirfaizahmed/license-plate-object-detection", "yolov8n_plate.pt"]:
        local_path = "yolov8n_plate.pt"
        if not os.path.exists(local_path):
            url = "https://huggingface.co/yasirfaizahmed/license-plate-object-detection/resolve/main/best.pt"
            success = download_file(url, local_path)
            if not success:
                print("[ERROR] Could not download pre-trained license plate model weights.")
                return
        plate_model_path = local_path
        
    print(f"[INFO] Loading license plate detection model: {plate_model_path}")
    plate_model = YOLO(plate_model_path)
    
    # Mở video
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"[ERROR] Could not open video {video_path}")
        return
    
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    video_name = os.path.basename(video_path)
    output_path = os.path.join(output_dir, f"alpr_{video_name}")
    
    # Bộ mã hóa lưu video kết quả
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    # Bộ nhớ lưu trữ lịch sử nhận diện biển số của từng ID xe
    # Cấu trúc: {track_id: {plate_text: count}}
    plate_history = {}
    
    # Registry thông tin chi tiết từng xe để xuất báo cáo
    # Cấu trúc: {track_id: {'class': class_name, 'plate': '...', 'province': '...'}}
    vehicle_registry = {}
    
    # Registry để đếm xe (vehicle counting)
    # Cấu trúc: {track_id: {'class': class_name, 'frames': count, 'counted': bool}}
    vehicle_tracking_registry = {}
    
    # Bộ đếm số lượng xe theo phân loại
    final_counts = {}
    
    # Thống kê số lượng xe có biển số
    counted_vehicles = set()
    
    # Dữ liệu dòng thời gian (time-series) cho phân tích ùn tắc
    # Mỗi phần tử: {'time_sec': ..., 'active_vehicles': ..., 'Car': ..., 'Motorcycle': ..., 'Truck': ..., 'Bus': ...}
    congestion_timeline = []
    
    print(f"[INFO] Processing: {video_name}")
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if max_frames > 0:
        total_frames = min(total_frames, max_frames)
        
    pbar = tqdm(total=total_frames, desc=video_name)
    
    frame_count = 0
    
    # Lọc class phương tiện của COCO
    vehicle_classes = [2, 3, 5, 7] # car, motorcycle, bus, truck
    
    frame_step = 3
    while cap.isOpened():
        # Bỏ qua các frame trung gian (chỉ grab mà không decode) để tăng tốc độ xử lý
        for _ in range(frame_step - 1):
            cap.grab()
        ret, frame = cap.read()
        if not ret:
            break
            
        frame_count += frame_step
        if max_frames > 0 and frame_count > max_frames:
            break
            
        # 1. Phát hiện và theo dõi phương tiện bằng YOLOv11 + ByteTrack
        results = vehicle_model.track(
            frame, 
            persist=True, 
            tracker="bytetrack.yaml", 
            verbose=False, 
            classes=vehicle_classes
        )[0]
        
        annotated_frame = frame.copy()
        
        # Ghi nhận mật độ phương tiện tại thời điểm hiện tại (cho phân tích ùn tắc)
        time_sec = round(frame_count / max(fps, 1), 1)
        frame_class_counts = {'Car': 0, 'Motorcycle': 0, 'Truck': 0, 'Bus': 0}
        
        if results.boxes.id is not None:
            boxes = results.boxes.xyxy.cpu().numpy()
            ids = results.boxes.id.int().cpu().numpy()
            clss = results.boxes.cls.int().cpu().numpy()
            confs = results.boxes.conf.cpu().numpy()
            
            for box, track_id, cls, conf in zip(boxes, ids, clss, confs):
                class_name = vehicle_model.names[int(cls)].capitalize()
                x1, y1, x2, y2 = map(int, box)
                
                # Cập nhật bộ đếm mật độ tức thời cho phân tích ùn tắc
                if class_name in frame_class_counts:
                    frame_class_counts[class_name] += 1
                
                # 1.1 Cập nhật bộ đếm phương tiện và phân loại (vehicle counting)
                if track_id not in vehicle_tracking_registry:
                    vehicle_tracking_registry[track_id] = {'class': class_name, 'frames': 1, 'counted': False}
                else:
                    vehicle_tracking_registry[track_id]['frames'] += 1
                
                # Xác nhận đếm xe sau khi đi qua ổn định
                if not vehicle_tracking_registry[track_id]['counted'] and vehicle_tracking_registry[track_id]['frames'] >= stability_threshold:
                    vehicle_tracking_registry[track_id]['counted'] = True
                    final_counts[class_name] = final_counts.get(class_name, 0) + 1
                
                # Vẽ bounding box cho phương tiện
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                
                # Cắt (crop) vùng ảnh xe để tìm biển số
                # Đảm bảo bounding box nằm trong phạm vi ảnh
                x1_crop = max(0, x1)
                y1_crop = max(0, y1)
                x2_crop = min(width, x2)
                y2_crop = min(height, y2)
                
                vehicle_crop = frame[y1_crop:y2_crop, x1_crop:x2_crop]
                
                best_plate = "Unknown"
                best_province = "Unknown"
                
                # Check if this vehicle has already been successfully recognized
                if track_id in vehicle_registry:
                    best_plate = vehicle_registry[track_id]['plate']
                    best_province = vehicle_registry[track_id]['province']
                else:
                    if vehicle_crop.size > 0:
                        # 2. Phát hiện biển số xe bên trong vùng ảnh xe
                        plate_results = plate_model(vehicle_crop, verbose=False)[0]
                        
                        if len(plate_results.boxes) > 0:
                            # Lấy biển số có độ tự tin cao nhất
                            plate_box = plate_results.boxes[0]
                            px1, py1, px2, py2 = map(int, plate_box.xyxy[0].cpu().numpy())
                            pconf = float(plate_box.conf[0])
                            
                            # Chỉ xử lý khi phát hiện biển số đủ tin cậy
                            if pconf > 0.3:
                                # Tính toán kích thước và tỷ lệ biển số để áp dụng độ rộng mở rộng phù hợp
                                p_w = px2 - px1
                                p_h = py2 - py1
                                aspect_ratio = p_w / p_h
                                
                                # Giảm padding xuống để tránh lọt nhiễu từ khung xe hoặc nhãn khác
                                padding_x = int(p_w * 0.05)
                                padding_y = int(p_h * 0.10)
                                if aspect_ratio > 2.5:
                                    # Biển số dài (Car long plate) -> mở rộng vùng vừa phải theo cả chiều ngang và dọc
                                    px1_ext = max(0, px1 - padding_x)
                                    py1_ext = max(0, py1 - int(p_h * 0.10))
                                    px2_ext = min(vehicle_crop.shape[1], px2 + padding_x)
                                    py2_ext = min(vehicle_crop.shape[0], py2 + int(p_h * 0.10))
                                else:
                                    # Biển số vuông/hai dòng -> mở rộng lớn hơn để ôm trọn ký tự
                                    px1_ext = max(0, px1 - padding_x)
                                    py1_ext = max(0, py1 - padding_y)
                                    px2_ext = min(vehicle_crop.shape[1], px2 + padding_x)
                                    py2_ext = min(vehicle_crop.shape[0], py2 + padding_y)
                                
                                # Cắt vùng ảnh biển số mở rộng
                                plate_crop = vehicle_crop[py1_ext:py2_ext, px1_ext:px2_ext]
                                
                                # Vẽ viền biển số màu vàng lên khung hình chính (tọa độ tương đối trên xe cộng với tọa độ xe)
                                abs_px1 = x1_crop + px1_ext
                                abs_py1 = y1_crop + py1_ext
                                abs_px2 = x1_crop + px2_ext
                                abs_py2 = y1_crop + py2_ext
                                cv2.rectangle(annotated_frame, (abs_px1, abs_py1), (abs_px2, abs_py2), (0, 255, 255), 2)
                                
                                # 3. Tiền xử lý ảnh biển số xe
                                preprocessed_plate = preprocess_plate(plate_crop)
                                
                                if preprocessed_plate is not None:
                                    # 4. Nhận diện ký tự OCR bằng engine được chọn
                                    ocr_results = read_plate_ocr(
                                        reader,
                                        preprocessed_plate,
                                        ocr_engine=ocr_engine
                                    )
                                    
                                    if ocr_results:
                                        # Sắp xếp kết quả theo thứ tự đọc tự nhiên để lấy dòng chứa mã tỉnh (43...) lên trước
                                        plate_h = preprocessed_plate.shape[0]
                                        sorted_ocr = sort_ocr_results(ocr_results, plate_h)
                                        
                                        # Lọc các ký tự/cụm từ có độ tự tin cao (>= 0.3)
                                        filtered_ocr = [item for item in sorted_ocr if item[2] >= 0.3]
                                        
                                        # Kết hợp toàn bộ các dòng chữ lại để lấy đầy đủ thông tin biển số
                                        raw_text = "".join([item[1] for item in filtered_ocr])
                                        cleaned_text = clean_plate_text(raw_text)
                                        
                                        # Sửa các lỗi nhận dạng ký tự (nhầm lẫn O-0, B-8, ...)
                                        corrected_text = correct_ocr_mistakes(cleaned_text)
                                        
                                        candidate_plate = normalize_plate_text(corrected_text)
                                        
                                        print(f"[DEBUG] Vehicle ID {track_id} - OCR: '{raw_text}' -> Clean: '{cleaned_text}' -> Candidate: '{candidate_plate}'")
                                        
                                        if candidate_plate:
                                            # 5. Tích lũy kết quả nhận diện (Temporal Voting) theo ID xe
                                            if track_id not in plate_history:
                                                plate_history[track_id] = {}
                                            plate_history[track_id][candidate_plate] = plate_history[track_id].get(candidate_plate, 0) + 1
                    
                    # Lấy kết quả biển số tốt nhất đã tích lũy cho xe này
                    if track_id in plate_history and plate_history[track_id]:
                        best_plate = max(plate_history[track_id], key=plate_history[track_id].get)
                        # Lấy số lần đọc được biển số này
                        occurrences = plate_history[track_id][best_plate]
                        
                        # Chỉ công nhận biển số nếu được nhận diện ổn định (đọc được nhiều hơn stability_threshold lần)
                        if occurrences >= stability_threshold:
                            formatted_plate = format_plate_text(best_plate)
                            best_province = get_vietnamese_province(best_plate)
                            best_plate = formatted_plate
                            # Lưu thông tin xe vào registry
                            vehicle_registry[track_id] = {
                                'class': class_name,
                                'plate': formatted_plate,
                                'province': best_province
                            }
                            counted_vehicles.add(track_id)
                
                # Hiển thị nhãn ID, loại xe và biển số ngay phía trên phương tiện
                label = f"ID:{track_id} {class_name}"
                if best_plate != "Unknown":
                    if best_province != "Unknown":
                        label += f" | {best_plate} ({best_province})"
                    else:
                        label += f" | {best_plate}"
                        
                cv2.putText(annotated_frame, label, (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        # 6. Vẽ bảng overlay thống kê trực quan cao cấp ở góc trái màn hình
        overlay = annotated_frame.copy()
        cv2.rectangle(overlay, (20, 20), (480, 320), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.65, annotated_frame, 0.35, 0, annotated_frame)
        
        y_offset = 55
        cv2.putText(annotated_frame, "SMART TRAFFIC MONITORING", (40, y_offset), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.75, (0, 255, 255), 2)
        
        # Thống kê số lượng xe theo từng loại (Car - Moto - Truck - Bus)
        y_offset += 30
        cv2.putText(annotated_frame, "VEHICLE COUNT:", (40, y_offset), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.55, (180, 180, 180), 1)
        
        y_offset += 22
        car_count = final_counts.get('Car', 0)
        moto_count = final_counts.get('Motorcycle', 0)
        truck_count = final_counts.get('Truck', 0)
        bus_count = final_counts.get('Bus', 0)
        total_all = car_count + moto_count + truck_count + bus_count
        
        cv2.putText(annotated_frame, f"Car: {car_count}", (50, y_offset), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.5, (100, 255, 100), 1)
        cv2.putText(annotated_frame, f"Moto: {moto_count}", (170, y_offset), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.5, (100, 255, 100), 1)
        cv2.putText(annotated_frame, f"Truck: {truck_count}", (300, y_offset), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.5, (100, 255, 100), 1)
        
        y_offset += 22
        cv2.putText(annotated_frame, f"Bus: {bus_count}", (50, y_offset), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.5, (100, 255, 100), 1)
        cv2.putText(annotated_frame, f"Total: {total_all}", (170, y_offset), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.5, (255, 255, 255), 1)
                    
        y_offset += 25
        cv2.putText(annotated_frame, f"Plates Recognized: {len(vehicle_registry)}", (40, y_offset), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.55, (255, 255, 255), 1)
        
        # Hiển thị 3 biển số được nhận diện gần nhất với định dạng 43D1-13533 (Đà Nẵng)
        y_offset += 10
        cv2.line(annotated_frame, (40, y_offset), (460, y_offset), (100, 100, 100), 1)
        
        y_offset += 22
        cv2.putText(annotated_frame, "DETECTED PLATES:", (40, y_offset), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.5, (0, 255, 255), 1)
        
        recent_ids = list(vehicle_registry.keys())[-3:]
        for r_id in reversed(recent_ids):
            y_offset += 22
            info = vehicle_registry[r_id]
            plate_label = f"{info['plate']}"
            province_label = f"({info['province']})" if info['province'] != "Unknown" else ""
            recent_label = f"  {info['class']} -> {plate_label} {province_label}"
            cv2.putText(annotated_frame, recent_label, (50, y_offset), 
                        cv2.FONT_HERSHEY_DUPLEX, 0.5, (200, 200, 200), 1)
            
        # Cập nhật dữ liệu dòng thời gian ùn tắc
        active_in_frame = sum(frame_class_counts.values())
        congestion_timeline.append({
            'time_sec': time_sec,
            'active_vehicles': active_in_frame,
            'Car': frame_class_counts['Car'],
            'Motorcycle': frame_class_counts['Motorcycle'],
            'Truck': frame_class_counts['Truck'],
            'Bus': frame_class_counts['Bus']
        })
        
        out.write(annotated_frame)
        pbar.update(frame_step)
        
    cap.release()
    out.release()
    pbar.close()
    
    print(f"\n[INFO] Finished processing video.")
    print(f"[INFO] Output video saved to: {output_path}")
    
    # 7. Lưu báo cáo CSV chi tiết
    if vehicle_registry:
        report_data = []
        for v_id, info in vehicle_registry.items():
            report_data.append({
                "Video": video_name,
                "Vehicle ID": v_id,
                "Vehicle Class": info['class'],
                "License Plate": info['plate'],
                "Province": info['province']
            })
            
        report_df = pd.DataFrame(report_data)
        csv_report_path = os.path.join(output_dir, "license_plate_report.csv")
        
        if os.path.exists(csv_report_path):
            old_df = pd.read_csv(csv_report_path)
            # Gộp và giữ lại bản ghi mới nhất cho từng (Video, Vehicle ID)
            combined_df = pd.concat([old_df, report_df]).drop_duplicates(
                subset=['Video', 'Vehicle ID'], keep='last'
            )
            combined_df.to_csv(csv_report_path, index=False)
            df = combined_df
        else:
            report_df.to_csv(csv_report_path, index=False)
            df = report_df
            
        print(f"[INFO] Final ALPR report updated at: {csv_report_path}")
        print("\n=== RECOGNIZED VEHICLES SUMMARY ===")
        print(df.to_string(index=False))
    else:
        print("[WARNING] No license plates were successfully recognized in this run.")
        
    # 8. Lưu báo cáo thống kê đếm xe (Vehicle Counting Report)
    if final_counts:
        count_report = {"Video": video_name}
        count_report.update(final_counts)
        count_report["Total"] = sum(final_counts.values())
        
        count_df = pd.DataFrame([count_report]).fillna(0)
        stats_csv_path = os.path.join(output_dir, "traffic_stats_report.csv")
        
        if os.path.exists(stats_csv_path):
            old_stats_df = pd.read_csv(stats_csv_path)
            combined_stats_df = pd.concat([old_stats_df, count_df]).drop_duplicates(
                subset=['Video'], keep='last'
            )
            combined_stats_df.to_csv(stats_csv_path, index=False)
        else:
            count_df.to_csv(stats_csv_path, index=False)
        print(f"[INFO] Final Traffic Stats report updated at: {stats_csv_path}")
    
    # 9. Lưu dữ liệu dòng thời gian ùn tắc (Congestion Timeline)
    if congestion_timeline:
        timeline_df = pd.DataFrame(congestion_timeline)
        timeline_df['Video'] = video_name
        timeline_csv_path = os.path.join(output_dir, "congestion_timeline.csv")
        
        if os.path.exists(timeline_csv_path):
            old_timeline = pd.read_csv(timeline_csv_path)
            # Xóa dữ liệu cũ của video này (nếu có) và thay bằng dữ liệu mới
            old_timeline = old_timeline[old_timeline['Video'] != video_name]
            combined_timeline = pd.concat([old_timeline, timeline_df], ignore_index=True)
            combined_timeline.to_csv(timeline_csv_path, index=False)
        else:
            timeline_df.to_csv(timeline_csv_path, index=False)
        print(f"[INFO] Congestion timeline saved at: {timeline_csv_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Vehicle Tracking & License Plate Recognition (ALPR) Pipeline")
    parser.add_argument("--video", type=str, help="Path to input video")
    parser.add_argument("--videos_dir", type=str, help="Directory containing multiple videos")
    parser.add_argument("--vehicle_model", type=str, default="yolo11n.pt", help="Path to vehicle YOLOv11 weights")
    # Sử dụng model phát hiện biển số tự động tải từ Hugging Face
    parser.add_argument("--plate_model", type=str, default="yasirfaizahmed/license-plate-object-detection", help="Path or HuggingFace ID of plate YOLO model (use YOLOv11 plate weights if available)")
    parser.add_argument("--ocr_engine", type=str, default="paddle", choices=["paddle", "easyocr"], help="OCR engine for license plate recognition (default: paddle). PaddleOCR is highly recommended.")
    parser.add_argument("--use_gpu", action="store_true", help="Enable GPU for OCR engine if supported")
    parser.add_argument("--stability", type=int, default=3, help="Minimum matching plate reads for stability")
    parser.add_argument("--output_dir", type=str, default="outputs", help="Directory to save output files")
    parser.add_argument("--limit", type=int, default=150, help="Max frames to process (0 for no limit)")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.output_dir):
        os.makedirs(args.output_dir)
        
    video_files = []
    if args.video:
        video_files = [os.path.basename(args.video)]
        args.videos_dir = os.path.dirname(args.video) or "."
    else:
        # Nếu không có video cụ thể, lấy toàn bộ video trong thư mục videos_dir
        if not args.videos_dir:
            args.videos_dir = "videos"
        if os.path.exists(args.videos_dir):
            video_files = [f for f in os.listdir(args.videos_dir) if f.lower().endswith(('.mp4', '.avi', '.mov'))]
            
    if not video_files:
        print(f"[ERROR] No video files found to process in: {args.videos_dir}")
    else:
        print(f"[INFO] Found {len(video_files)} video(s) to process.")
        for video_file in video_files:
            video_path = os.path.join(args.videos_dir, video_file)
            print(f"\n==================================================")
            print(f"[INFO] Running ALPR on: {video_path}")
            print(f"==================================================")
            run_alpr(
                video_path=video_path,
                vehicle_model_path=args.vehicle_model,
                plate_model_path=args.plate_model,
                output_dir=args.output_dir,
                stability_threshold=args.stability,
                max_frames=args.limit,
                ocr_engine=args.ocr_engine,
                use_gpu=args.use_gpu
            )
