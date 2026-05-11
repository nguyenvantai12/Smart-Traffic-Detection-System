from ultralytics import YOLO
import os
import argparse

def evaluate_model(model_path, data_yaml):
    model = YOLO(model_path)
    
    # Run validation
    metrics = model.val(data=data_yaml, split='test')
    
    print("Evaluation Metrics:")
    print(f"mAP@0.5: {metrics.box.map50}")
    print(f"mAP@0.5:0.95: {metrics.box.map}")
    print(f"Precision: {metrics.box.mp}")
    print(f"Recall: {metrics.box.mr}")
    
    return metrics

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate YOLOv11 Model")
    parser.add_argument("--model", type=str, required=True, help="Path to trained weights")
    parser.add_argument("--data", type=str, default="dataset/data.yaml", help="Path to data.yaml")
    
    args = parser.parse_args()
    
    evaluate_model(args.model, args.data)
