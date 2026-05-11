import os
import subprocess

def run_batch():
    videos_dir = "videos"
    output_dir = "outputs"
    model = "yolo11n.pt"
    limit = 0  # 0 means full duration

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    video_files = [f for f in os.listdir(videos_dir) if f.endswith(('.mp4', '.avi', '.mov'))]
    
    print(f"Found {len(video_files)} videos to process.")

    for video in video_files:
        video_path = os.path.join(videos_dir, video)
        # Generate output name: video_name_result.mp4
        output_name = os.path.splitext(video)[0] + "_result.mp4"
        output_path = os.path.join(output_dir, output_name)
        
        print(f"\n" + "="*50)
        print(f"Processing: {video}")
        print(f"Output: {output_path}")
        print("="*50)
        
        cmd = [
            "python", "scripts/track_and_detect.py",
            "--video", video_path,
            "--model", model,
            "--output", output_path,
            "--limit", str(limit)
        ]
        
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            print(f"Error processing {video}: {e}")

if __name__ == "__main__":
    run_batch()
