from ultralytics import YOLO
import cv2
import os
import argparse

def process_video(video_path, model_path, output_path, max_frames=300, classes=None):
    # Load model
    model = YOLO(model_path)
    
    # Open video
    cap = cv2.VideoCapture(video_path)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    
    # Define codec and create VideoWriter object
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    print(f"Processing video: {video_path} (Max frames: {max_frames})")
    
    frame_count = 0
    while cap.isOpened():
        if max_frames > 0 and frame_count >= max_frames:
            break
        ret, frame = cap.read()
        if not ret:
            break
        
        # Run tracking
        results = model.track(frame, persist=True, tracker="bytetrack.yaml", verbose=False, classes=classes)[0]
        
        # Plot results on frame
        annotated_frame = results.plot()
        
        # Write the frame
        out.write(annotated_frame)
        frame_count += 1
        if frame_count % 50 == 0:
            print(f"Processed {frame_count}/{max_frames} frames...")
        
    cap.release()
    out.release()
    print(f"Output saved to: {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Vehicle Tracking and Detection")
    parser.add_argument("--video", type=str, required=True, help="Path to input video")
    parser.add_argument("--model", type=str, default="yolo11n.pt", help="Path to trained weights")
    parser.add_argument("--output", type=str, default="outputs/result.mp4", help="Path to output video")
    parser.add_argument("--limit", type=int, default=300, help="Limit number of frames (set to 0 for no limit)")
    parser.add_argument("--classes", type=int, nargs='+', help="Classes to detect (e.g. --classes 2 3 5 7 for COCO traffic)")
    
    args = parser.parse_args()
    
    if not os.path.exists("outputs"):
        os.makedirs("outputs")
        
    # Handle default traffic classes if using pretrained model and no classes specified
    selected_classes = args.classes
    if selected_classes is None and args.model == "yolo11n.pt":
        print("Using pretrained model without specified classes. Filtering for traffic (car, motorcycle, bus, truck)...")
        selected_classes = [2, 3, 5, 7]
        
    process_video(args.video, args.model, args.output, max_frames=args.limit, classes=selected_classes)
