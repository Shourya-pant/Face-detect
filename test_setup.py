#!/usr/bin/env python
"""Test script to verify YOLO setup and fix issues"""

import sys
import os

print("Testing imports...")
try:
    import torch
    print(f"✓ PyTorch version: {torch.__version__}")
except ImportError as e:
    print(f"✗ PyTorch import failed: {e}")
    sys.exit(1)

try:
    from matplotlib import pyplot as plt
    print("✓ Matplotlib imported")
except ImportError as e:
    print(f"✗ Matplotlib import failed: {e}")
    sys.exit(1)

try:
    import numpy as np
    print("✓ NumPy imported")
except ImportError as e:
    print(f"✗ NumPy import failed: {e}")
    sys.exit(1)

try:
    import cv2
    print(f"✓ OpenCV version: {cv2.__version__}")
except ImportError as e:
    print(f"✗ OpenCV import failed: {e}")
    sys.exit(1)

print("\nTesting YOLOv5 model loading...")
try:
    # Try loading YOLOv5 model
    model = torch.hub.load('ultralytics/yolov5', 'yolov5s', pretrained=True)
    print("✓ YOLOv5 model loaded successfully")
    print(f"Model: {model}")
except Exception as e:
    print(f"✗ Model loading failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\nTesting image detection...")
try:
    # Try using a local test image first
    test_img_path = 'test_image.jpg'
    if os.path.exists(test_img_path):
        results = model(test_img_path)
        results.print()
        print("✓ Image detection successful (local image)")
    else:
        # Create a simple test image
        test_img = np.ones((640, 640, 3), dtype=np.uint8) * 255
        cv2.rectangle(test_img, (100, 100), (300, 300), (0, 0, 255), -1)
        cv2.rectangle(test_img, (400, 200), (600, 500), (255, 0, 0), -1)
        cv2.imwrite(test_img_path, test_img)
        
        results = model(test_img_path)
        results.print()
        print("✓ Image detection successful (created test image)")
except Exception as e:
    print(f"✗ Image detection failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\nAll tests passed! ✓")

