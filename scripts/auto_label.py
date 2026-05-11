from ultralytics import YOLO
import os
import cv2
from tqdm import tqdm

def auto_label(image_dir, label_dir, model_name='yolo11n.pt'):
    """
    Use a pretrained YOLO model to automatically label images.
    Classes of interest: 2 (car), 3 (motorcycle), 5 (bus), 7 (truck)
    Mapping to our project:
    - Car: 2
    - Motorcycle: 3
    - Truck: 7 (and maybe 5 for Bus/Truck)
    """
    model = YOLO(model_name)
    
    if not os.path.exists(label_dir):
        os.makedirs(label_dir)
        
    image_files = [f for f in os.listdir(image_dir) if f.endswith('.jpg')]
    
    # Class mapping for our project:
    # 0: Car, 1: Motorcycle, 2: Truck
    COCO_TO_PROJECT = {
        2: 0,  # car -> Car
        3: 1,  # motorcycle -> Motorcycle
        5: 2,  # bus -> Truck (often grouped in traffic projects)
        7: 2   # truck -> Truck
    }

    print(f"Starting auto-labeling with {model_name}...")
    for img_file in tqdm(image_files):
        img_path = os.path.join(image_dir, img_file)
        results = model(img_path, verbose=False)[0]
        
        label_path = os.path.join(label_dir, img_file.replace('.jpg', '.txt'))
        
        with open(label_path, 'w') as f:
            for box in results.boxes:
                cls = int(box.cls[0])
                if cls in COCO_TO_PROJECT:
                    project_cls = COCO_TO_PROJECT[cls]
                    # YOLO format: cls x_center y_center width height (normalized)
                    xywh = box.xywhn[0].tolist()
                    f.write(f"{project_cls} {xywh[0]} {xywh[1]} {xywh[2]} {xywh[3]}\n")

    print(f"Auto-labeling complete. Labels saved to {label_dir}")

if __name__ == "__main__":
    IMAGE_DIR = "frames"
    LABEL_DIR = "labels"
    auto_label(IMAGE_DIR, LABEL_DIR, model_name='yolo11n.pt')
