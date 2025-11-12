"""
Real-time Drowsiness Detection Demo
Run this to test the drowsiness detection system
"""

import cv2
import numpy as np
from drowsiness_detector import DrowsinessDetector
import time

def main():
    # Initialize detector
    detector = DrowsinessDetector(
        ear_threshold=0.25,  # Adjust this: lower = more sensitive
        ear_consecutive_frames=20,  # Frames eyes must be closed
        alert_duration=2.0  # Seconds between alerts
    )
    
    # Initialize camera
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open camera")
        return
    
    print("Drowsiness Detection Started")
    print("Press 'q' to quit")
    print("Press 's' to show statistics")
    print("-" * 50)
    
    frame_count = 0
    fps_start_time = time.time()
    fps = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Detect drowsiness
            frame, is_drowsy, ear_left, ear_right = detector.detect(frame)
            
            # Calculate FPS
            frame_count += 1
            if frame_count % 30 == 0:
                fps = 30 / (time.time() - fps_start_time)
                fps_start_time = time.time()
            
            # Display information
            h, w = frame.shape[:2]
            
            # Status box
            status_color = (0, 0, 255) if is_drowsy else (0, 255, 0)
            status_text = "DROWSY!" if is_drowsy else "AWAKE"
            
            cv2.rectangle(frame, (10, 10), (300, 150), (0, 0, 0), -1)
            cv2.putText(frame, f"Status: {status_text}", (20, 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
            cv2.putText(frame, f"Left EAR: {ear_left:.3f}", (20, 70),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            cv2.putText(frame, f"Right EAR: {ear_right:.3f}", (20, 100),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            cv2.putText(frame, f"FPS: {fps:.1f}", (20, 130),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            
            # Alert box
            if is_drowsy:
                # Send alert
                detector.send_alert(alert_type='sound')
                
                # Visual warning
                cv2.rectangle(frame, (0, 0), (w, h), (0, 0, 255), 10)
                cv2.putText(frame, "ALERT: DROWSINESS DETECTED!", (w//2 - 200, h//2),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
                cv2.putText(frame, "Wake Up!", (w//2 - 100, h//2 + 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
            
            # Display frame
            cv2.imshow('Drowsiness Detection', frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                stats = detector.get_stats()
                print("\n" + "=" * 50)
                print("DROWSINESS DETECTION STATISTICS")
                print("=" * 50)
                print(f"Session Duration: {stats['session_duration']:.1f} seconds")
                print(f"Total Frames: {stats['total_frames']}")
                print(f"Drowsy Frames: {stats['drowsy_frames']}")
                print(f"Drowsiness Percentage: {stats['drowsiness_percentage']:.2f}%")
                print(f"Total Alerts: {stats['total_alerts']}")
                print(f"Current Status: {stats['current_status']}")
                print("=" * 50 + "\n")
    
    except KeyboardInterrupt:
        print("\nStopping detection...")
    
    finally:
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        detector.save_stats()
        print("Detection stopped. Statistics saved.")

if __name__ == "__main__":
    main()

