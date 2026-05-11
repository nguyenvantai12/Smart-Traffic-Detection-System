import os
import shutil
import random
from tqdm import tqdm

def split_dataset(image_dir, label_dir, output_base, train_ratio=0.7, val_ratio=0.2):
    images = [f for f in os.listdir(image_dir) if f.endswith('.jpg')]
    random.shuffle(images)
    
    n_total = len(images)
    n_train = int(n_total * train_ratio)
    n_val = int(n_total * val_ratio)
    
    splits = {
        'train': images[:n_train],
        'val': images[n_train:n_train+n_val],
        'test': images[n_train+n_val:]
    }
    
    for split_name, split_images in splits.items():
        img_output = os.path.join(output_base, 'images', split_name)
        lbl_output = os.path.join(output_base, 'labels', split_name)
        
        os.makedirs(img_output, exist_ok=True)
        os.makedirs(lbl_output, exist_ok=True)
        
        print(f"Copying {split_name} data...")
        for img_file in tqdm(split_images):
            # Copy image
            shutil.copy(os.path.join(image_dir, img_file), os.path.join(img_output, img_file))
            
            # Copy label if exists
            lbl_file = img_file.replace('.jpg', '.txt')
            lbl_src = os.path.join(label_dir, lbl_file)
            if os.path.exists(lbl_src):
                shutil.copy(lbl_src, os.path.join(lbl_output, lbl_file))

def create_yaml(output_base):
    content = f"""
path: {os.path.abspath(output_base)}
train: images/train
val: images/val
test: images/test

names:
  0: car
  1: motorcycle
  2: truck
"""
    with open(os.path.join(output_base, 'data.yaml'), 'w') as f:
        f.write(content.strip())
    print(f"data.yaml created in {output_base}")

if __name__ == "__main__":
    IMAGE_DIR = "frames"
    LABEL_DIR = "labels"
    OUTPUT_BASE = "dataset"
    
    split_dataset(IMAGE_DIR, LABEL_DIR, OUTPUT_BASE)
    create_yaml(OUTPUT_BASE)
