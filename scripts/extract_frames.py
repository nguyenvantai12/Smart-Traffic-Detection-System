import cv2
import os
import numpy as np
from tqdm import tqdm
import hashlib

def is_blurry(image, threshold=100.0):
    """Detect if an image is blurry using the Laplacian variance."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    variance = cv2.Laplacian(gray, cv2.CV_64F).var()
    return variance < threshold

def get_image_hash(image):
    """Generate a simple hash for duplicate detection."""
    resized = cv2.resize(image, (8, 8), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
    avg = gray.mean()
    diff = gray > avg
    return hashlib.md5(diff.tobytes()).hexdigest()

def extract_frames(video_path, output_dir, interval=10, blur_threshold=100.0):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    video_name = os.path.basename(video_path).split('.')[0]
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    count = 0
    saved_count = 0
    hashes = set()
    
    pbar = tqdm(total=total_frames, desc=f"Processing {video_name}")
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        if count % interval == 0:
            # 1. Check for blur
            if is_blurry(frame, blur_threshold):
                count += 1
                pbar.update(1)
                continue
            
            # 2. Check for duplicates
            img_hash = get_image_hash(frame)
            if img_hash in hashes:
                count += 1
                pbar.update(1)
                continue
            
            hashes.add(img_hash)
            
            # 3. Save frame
            frame_filename = f"{video_name}_frame_{count:06d}.jpg"
            cv2.imwrite(os.path.join(output_dir, frame_filename), frame)
            saved_count += 1
            
        count += 1
        pbar.update(1)
        
    cap.release()
    pbar.close()
    print(f"Finished {video_name}: Saved {saved_count} frames.")

if __name__ == "__main__":
    VIDEO_DIR = "videos"
    OUTPUT_DIR = "frames"
    INTERVAL = 30  # Extract 1 frame every 30 frames (~1 frame per second for 30fps video)
    BLUR_THRESHOLD = 50.0 # Lower threshold means less strict (allow more frames)
    
    video_files = [f for f in os.listdir(VIDEO_DIR) if f.endswith(('.mp4', '.avi', '.mov'))]
    
    for video in video_files:
        path = os.path.join(VIDEO_DIR, video)
        extract_frames(path, OUTPUT_DIR, interval=INTERVAL, blur_threshold=BLUR_THRESHOLD)
