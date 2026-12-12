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

    # Call count_vehicles.py once for the entire directory to get a consolidated report
    cmd = [
        "python", "scripts/count_vehicles.py",
        "--videos_dir", videos_dir,
        "--model", model,
        "--output_dir", output_dir
    ]
    
    print(f"\n" + "="*50)
    print(f"Starting consolidated batch processing...")
    print("="*50)
    
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error during batch processing: {e}")

if __name__ == "__main__":
    run_batch()
