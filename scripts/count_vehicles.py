import cv2
import os
import argparse
import json
import pandas as pd
from ultralytics import YOLO
from tqdm import tqdm

def count_vehicles(video_path, model_path, output_dir, stability_threshold=10, classes=None):
    # Load model
    model = YOLO(model_path)
    
    # Open video
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: Could not open video {video_path}")
        return None

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    video_name = os.path.basename(video_path)
    output_path = os.path.join(output_dir, f"counted_{video_name}")
    
    # Define codec and create VideoWriter object
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    # Registry to keep track of unique vehicles
    # format: {id: {'class': class_name, 'frames': count, 'counted': bool}}
    vehicle_registry = {}
    
    # Final counts
    final_counts = {}
    
    # Class names mapping
    # If using pretrained COCO model, we map these specific classes
    COCO_CLASSES = {2: 'Car', 3: 'Motorcycle', 5: 'Bus', 7: 'Truck'}
    
    print(f"Processing: {video_name}")
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    pbar = tqdm(total=total_frames, desc=video_name)
    
    while cap.isOpened():
        # Skip frames for speed (process every 2nd frame)
        for _ in range(2):
            ret, frame = cap.read()
            if not ret:
                break
        if not ret:
            break
        
        # Run tracking
        results = model.track(frame, persist=True, tracker="bytetrack.yaml", verbose=False, classes=classes)[0]
        
        if results.boxes.id is not None:
            ids = results.boxes.id.int().cpu().numpy()
            clss = results.boxes.cls.int().cpu().numpy()
            
            for id, cls in zip(ids, clss):
                # Get class name safely from model
                class_name = model.names[int(cls)].capitalize()
                
                # Update registry
                if id not in vehicle_registry:
                    vehicle_registry[id] = {'class': class_name, 'frames': 1, 'counted': False}
                else:
                    vehicle_registry[id]['frames'] += 1
                
                # Check if it meets stability threshold
                if not vehicle_registry[id]['counted'] and vehicle_registry[id]['frames'] >= stability_threshold:
                    vehicle_registry[id]['counted'] = True
                    final_counts[class_name] = final_counts.get(class_name, 0) + 1
                    
        # Use YOLO's built-in plotting for professional-looking boxes and labels
        annotated_frame = results.plot()
        
        # Draw professional statistics overlay on the annotated frame
        overlay = annotated_frame.copy()
        cv2.rectangle(overlay, (20, 20), (350, 180), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, annotated_frame, 0.4, 0, annotated_frame)
        
        y_offset = 50
        cv2.putText(annotated_frame, "TRAFFIC MONITORING", (40, y_offset), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.8, (0, 255, 255), 2)
        
        y_offset += 40
        total_all = sum(final_counts.values())
        cv2.putText(annotated_frame, f"TOTAL VEHICLES: {total_all}", (40, y_offset), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 255, 255), 1)
        
        for cls_name, count in final_counts.items():
            y_offset += 25
            cv2.putText(annotated_frame, f"- {cls_name}: {count}", (40, y_offset), 
                        cv2.FONT_HERSHEY_DUPLEX, 0.6, (200, 200, 200), 1)
            
        out.write(annotated_frame)
        
        if hasattr(args, 'show') and args.show:
            cv2.imshow("Smart Traffic Detection System", annotated_frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
        pbar.update(2)
        
    cap.release()
    out.release()
    if hasattr(args, 'show') and args.show:
        cv2.destroyAllWindows()
    pbar.close()
    
    print(f"Finished {video_name}. Total vehicles: {sum(final_counts.values())}")
    return final_counts

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Detailed Vehicle Counting and Statistics")
    parser.add_argument("--video", type=str, help="Path to a single input video")
    parser.add_argument("--videos_dir", type=str, help="Directory containing multiple videos")
    parser.add_argument("--model", type=str, default="yolo11n.pt", help="Path to YOLO weights")
    parser.add_argument("--output_dir", type=str, default="outputs", help="Directory to save results")
    parser.add_argument("--stability", type=int, default=10, help="Stability threshold (frames)")
    parser.add_argument("--show", action="store_true", help="Show the video processing window")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.output_dir):
        os.makedirs(args.output_dir)
        
    video_files = []
    if args.video:
        video_files = [os.path.basename(args.video)]
        args.videos_dir = os.path.dirname(args.video) or "."
    elif args.videos_dir:
        video_files = [f for f in os.listdir(args.videos_dir) if f.lower().endswith(('.mp4', '.avi', '.mov'))]
    else:
        # Default to "videos" directory if nothing specified
        args.videos_dir = "videos"
        if os.path.exists(args.videos_dir):
            video_files = [f for f in os.listdir(args.videos_dir) if f.lower().endswith(('.mp4', '.avi', '.mov'))]
    
    all_reports = []
    
    # Filter classes for traffic if using default yolo11n.pt
    selected_classes = None
    if args.model == "yolo11n.pt":
        selected_classes = [2, 3, 5, 7] # car, motorcycle, bus, truck
        
    for video_file in video_files:
        video_path = os.path.join(args.videos_dir, video_file)
        counts = count_vehicles(video_path, args.model, args.output_dir, args.stability, classes=selected_classes)
        
        if counts:
            report = {"Video": video_file}
            report.update(counts)
            report["Total"] = sum(counts.values())
            all_reports.append(report)
            
    # Save/Update report
    if all_reports:
        new_df = pd.DataFrame(all_reports).fillna(0)
        report_path = os.path.join(args.output_dir, "traffic_stats_report.csv")
        
        if os.path.exists(report_path):
            # Load existing report and merge
            old_df = pd.read_csv(report_path)
            # Combine and remove duplicates (keep newest result for each video)
            combined_df = pd.concat([old_df, new_df]).drop_duplicates(subset=['Video'], keep='last')
            combined_df.to_csv(report_path, index=False)
            df = combined_df
        else:
            new_df.to_csv(report_path, index=False)
            df = new_df
            
        print(f"\nFinal report updated at: {report_path}")
        print("\nSummary Statistics (All Processed Videos):")
        print(df.to_string(index=False))
