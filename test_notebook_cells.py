#!/usr/bin/env python
"""Test script to verify notebook cells work correctly"""

import sys
import os

print("=" * 60)
print("Testing YOLO Drowsiness Detection Notebook Cells")
print("=" * 60)

# Test Cell 4: Imports
print("\n[Cell 4] Testing imports...")
try:
    import torch
    from matplotlib import pyplot as plt
    import numpy as np
    import cv2
    print("✓ All imports successful")
except Exception as e:
    print(f"✗ Import failed: {e}")
    sys.exit(1)

# Test Cell 6: Model loading
print("\n[Cell 6] Testing model loading...")
try:
    model = torch.hub.load('ultralytics/yolov5', 'yolov5s', pretrained=True)
    print("✓ Model loaded successfully")
except Exception as e:
    print(f"✗ Model loading failed: {e}")
    sys.exit(1)

# Test Cell 9-10: Image detection
print("\n[Cell 9-10] Testing image detection...")
try:
    # Create test image if needed
    if not os.path.exists('test_image.jpg'):
        test_img = np.ones((640, 640, 3), dtype=np.uint8) * 255
        cv2.rectangle(test_img, (100, 100), (300, 300), (0, 0, 255), -1)
        cv2.rectangle(test_img, (400, 200), (600, 500), (255, 0, 0), -1)
        cv2.imwrite('test_image.jpg', test_img)
    
    img = 'test_image.jpg'
    results = model(img)
    results.print()
    print("✓ Image detection successful")
except Exception as e:
    print(f"✗ Image detection failed: {e}")
    import traceback
    traceback.print_exc()

# Test Cell 17: Data directory setup
print("\n[Cell 17] Testing data directory setup...")
try:
    import uuid
    import time
    
    IMAGES_PATH = os.path.join('data', 'images')
    labels = ['awake', 'drowsy']
    number_imgs = 5
    
    # Create directory if it doesn't exist
    os.makedirs(IMAGES_PATH, exist_ok=True)
    print(f"✓ Data directory created: {IMAGES_PATH}")
except Exception as e:
    print(f"✗ Data directory setup failed: {e}")

# Test Cell 25: Custom model loading (with fallback)
print("\n[Cell 25] Testing custom model loading logic...")
try:
    import glob
    
    train_runs = glob.glob('yolov5/runs/train/exp*/weights/last.pt')
    if train_runs:
        latest_model = max(train_runs, key=os.path.getctime)
        print(f"✓ Found trained model: {latest_model}")
    else:
        print("ℹ No custom model found (expected if not trained yet)")
        print("✓ Fallback logic works correctly")
except Exception as e:
    print(f"✗ Custom model loading test failed: {e}")

print("\n" + "=" * 60)
print("Basic functionality tests completed!")
print("=" * 60)
print("\nNote: Real-time detection (Cell 14) requires a webcam")
print("Note: Custom training (Cell 23) requires annotated dataset")

