from ultralytics import YOLO
import argparse
import os

def train_model(data_path, epochs=50, batch=16, imgsz=640, optimizer='Adam', model_variant='yolo11n.pt'):
    """
    Train YOLOv11 model with specified hyperparameters.
    """
    # Load a pretrained model
    model = YOLO(model_variant)
    
    # Train the model
    results = model.train(
        data=data_path,
        epochs=epochs,
        batch=batch,
        imgsz=imgsz,
        optimizer=optimizer,
        cos_lr=True,  # Use Cosine LR scheduling
        mosaic=1.0,   # Data augmentation
        mixup=0.1,    # Data augmentation
        project='models',
        name=f'yolo11_{optimizer}_e{epochs}_b{batch}',
        verbose=True
    )
    
    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train YOLOv11 for Traffic Detection")
    parser.add_argument("--epochs", type=int, default=10, help="Number of epochs")
    parser.add_argument("--batch", type=int, default=16, help="Batch size")
    parser.add_argument("--optimizer", type=str, default="Adam", choices=["Adam", "SGD"], help="Optimizer to use")
    parser.add_argument("--model", type=str, default="yolo11n.pt", help="Pretrained model variant")
    
    args = parser.parse_args()
    
    DATA_YAML = os.path.abspath("dataset/data.yaml")
    
    print(f"Starting training with Optimizer: {args.optimizer}, Epochs: {args.epochs}, Batch: {args.batch}")
    train_model(DATA_YAML, epochs=args.epochs, batch=args.batch, optimizer=args.optimizer, model_variant=args.model)
