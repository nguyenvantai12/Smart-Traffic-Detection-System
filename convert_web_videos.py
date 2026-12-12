import os
import imageio
from glob import glob

def convert_to_web_format(input_path, output_path):
    print(f"[*] Đang chuyển đổi chuẩn Web (H264) cho: {input_path}")
    print("    Quá trình này có thể mất vài phút tùy vào độ dài video...")
    try:
        reader = imageio.get_reader(input_path)
        fps = reader.get_meta_data().get('fps', 30)
        # Sử dụng chuẩn H264 (libx264) thân thiện với tất cả các trình duyệt Web
        writer = imageio.get_writer(output_path, fps=fps, codec='libx264', macro_block_size=None)
        
        for i, frame in enumerate(reader):
            writer.append_data(frame)
            if i % 300 == 0 and i > 0:
                print(f"    ...đã xử lý {i} khung hình...")
                
        writer.close()
        reader.close()
        print(f"[+] Hoàn tất lưu file chuẩn Web: {output_path}")
    except Exception as e:
        print(f"[-] Lỗi khi chuyển đổi {input_path}: {e}")

def main():
    target_dir = "outputs"
    if not os.path.exists(target_dir):
        print("Không tìm thấy thư mục outputs.")
        return
        
    videos = glob(os.path.join(target_dir, "*.mp4"))
    
    # Chỉ chuyển đổi các video phân tích
    for v in videos:
        basename = os.path.basename(v)
        if basename.startswith("alpr_") or basename.startswith("counted_"):
            if not basename.startswith("web_"):
                web_name = f"web_{basename}"
                web_path = os.path.join(target_dir, web_name)
                
                # Nếu chưa có file chuẩn Web thì bắt đầu chuyển đổi
                if not os.path.exists(web_path):
                    convert_to_web_format(v, web_path)
                else:
                    print(f"[*] Đã tồn tại bản web cho {basename}, bỏ qua.")

if __name__ == "__main__":
    main()
