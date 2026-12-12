# Hướng dẫn cập nhật GitHub và gắn vào CV

Repository: https://github.com/nguyenvantai12/Smart-Traffic-Detection-System

## 1. Nội dung đã chuẩn bị

- README tiếng Việt: chức năng, kiến trúc, cài đặt, demo, huấn luyện và giới hạn hiện tại.
- `requirements-dashboard.txt`: thư viện cho dashboard.
- `requirements.txt`: thư viện cho pipeline và dashboard, ghi theo phiên bản môi trường hiện tại.
- `demo_data/`: thống kê tổng hợp và timeline để chạy thử dashboard.
- `.gitignore`: loại video, dữ liệu huấn luyện, trọng số, môi trường ảo và file cấu hình cục bộ.

Các phiên bản thư viện được ghi nhận từ môi trường hiện tại; chưa xác minh cài đặt trong môi trường sạch. Không dùng các số đếm hiện tại như chỉ số accuracy.

## 2. Kiểm tra thay đổi trong PowerShell

```powershell
cd "D:\Smart Traffic Detection System"
git status --short
git branch --show-current
git remote -v
git diff --stat
```

Nhánh đang dùng khi chuẩn bị tài liệu là `main`, remote `origin` đã trỏ đúng repository. Không cần `git init` hoặc thêm remote lần nữa.

Nếu terminal cá nhân báo `detected dubious ownership`, chỉ khi bạn xác nhận đây là thư mục dự án của mình, có thể chạy lệnh Git theo từng lần như sau:

```powershell
git -c safe.directory="D:/Smart Traffic Detection System" status --short
```

Áp dụng cùng tùy chọn `-c` ngay sau `git` cho những lệnh tiếp theo nếu cần. Tùy chọn này không thay đổi cấu hình Git toàn cục.

## 3. Đưa các file cần thiết vào commit

```powershell
git add .gitignore README.md requirements.txt requirements-dashboard.txt app.py convert_web_videos.py imghdr.py scripts report docs demo_data
git diff --cached --stat
git diff --cached --name-only
```

Kiểm tra danh sách staged: chỉ có mã nguồn, tài liệu và CSV thống kê mẫu. Các sửa đổi trước đó của bạn trong `scripts/` và `report/` cũng được đưa vào bằng lệnh trên; xem kỹ bằng `git diff --cached` trước khi commit. Video, dataset và trọng số không cần nằm trong Git để repository đầy đủ về mã nguồn và cách tái chạy.

## 4. Commit và đồng bộ lên GitHub

```powershell
git commit -m "Complete traffic analytics pipeline, dashboard, and project documentation"
git fetch origin
git log --oneline --left-right HEAD...origin/main
```

Trong kết quả log, `<` là commit chỉ có ở máy bạn; `>` là commit chỉ có trên remote. Nếu không có dòng `>`, chạy:

```powershell
git push origin main
```

Nếu có dòng `>`, hãy tích hợp thay đổi remote trước, khi working tree đã sạch:

```powershell
git rebase origin/main
```

Nếu có conflict, sửa các file Git báo, chạy `git add <file>` rồi `git rebase --continue`. Nếu chưa muốn xử lý, `git rebase --abort` sẽ hủy lần rebase. Khi rebase hoàn tất:

```powershell
git push origin main
```

Nếu push yêu cầu xác thực, đăng nhập qua cửa sổ trình duyệt/Git Credential Manager của Git. Không đặt token vào mã nguồn hoặc URL remote. Nếu Git báo thiếu tên/email, cấu hình `git config user.name "Tên của bạn"` và `git config user.email "Email GitHub của bạn"` trong repository rồi commit lại.

## 5. Hoàn thiện trang repository

Sau khi push, mở GitHub và kiểm tra README, thư mục `scripts/`, `demo_data/`, cùng các file dependency đã hiện đầy đủ.

Trong phần About của repository, dùng mô tả:

> Hệ thống phân tích video giao thông sử dụng YOLO11, ByteTrack và OCR để đếm phương tiện, nhận diện biển số Việt Nam và hiển thị thống kê trên dashboard Streamlit.

Topics gợi ý: `computer-vision`, `object-detection`, `multi-object-tracking`, `yolo`, `bytetrack`, `ocr`, `license-plate-recognition`, `streamlit`, `python`.

Để repository dễ đánh giá hơn, bổ sung ảnh chụp thật của Dashboard và trang Phân tích ùn tắc vào `docs/images/`, sau đó nhúng ảnh vào README. Có thể gắn link video demo ngắn; không cần tải các video nguồn dung lượng lớn vào repository. Các bước này có thể thực hiện sau lần push mã nguồn.

Kiểm tra URL repository bằng cửa sổ chưa đăng nhập để xác nhận nhà tuyển dụng truy cập được. Có thể pin repository trên profile GitHub của bạn.

## 6. Đoạn mô tả dùng cho CV

**Smart Traffic Detection System | Python, YOLO11, ByteTrack, OpenCV, OCR, Streamlit**

- Xây dựng pipeline phân tích video giao thông, tích hợp phát hiện, theo dõi nhiều đối tượng, đếm phương tiện theo ID và nhận diện biển số.
- Triển khai xử lý biển số Việt Nam và cơ chế temporal voting để tổng hợp kết quả OCR qua nhiều khung hình.
- Phát triển dashboard Streamlit để trực quan hóa mật độ giao thông, tra cứu biển số và xuất báo cáo CSV.

Liên kết dự án: https://github.com/nguyenvantai12/Smart-Traffic-Detection-System

Chỉ thêm accuracy, FPS hoặc tuyên bố fine-tuning khi đã có kết quả đánh giá và cách đo có thể giải thích được.
