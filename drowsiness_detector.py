"""
Drowsiness Detection Module
Detects drowsiness using eye aspect ratio (EAR) and sends alerts
"""

import cv2
import numpy as np
import mediapipe as mp
import time
from datetime import datetime
import winsound  # Windows built-in sound
import threading
import json
import os

class DrowsinessDetector:
    def __init__(self, ear_threshold=0.25, ear_consecutive_frames=20, alert_duration=2.0):
        """
        Initialize drowsiness detector
        
        Args:
            ear_threshold: Eye Aspect Ratio threshold (lower = more sensitive)
            ear_consecutive_frames: Frames eyes must be closed to trigger alert
            alert_duration: Seconds between alerts
        """
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Eye landmarks (MediaPipe face mesh indices)
        self.LEFT_EYE_INDICES = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
        self.RIGHT_EYE_INDICES = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
        
        # Simplified eye landmarks for EAR calculation (6 points per eye)
        self.LEFT_EYE_POINTS = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE_POINTS = [362, 385, 387, 263, 373, 380]
        
        # Drowsiness parameters
        self.EAR_THRESHOLD = ear_threshold
        self.EAR_CONSECUTIVE_FRAMES = ear_consecutive_frames
        self.ALERT_DURATION = alert_duration
        
        # State tracking
        self.counter = 0  # Frame counter for consecutive closed eyes
        self.drowsy = False
        self.last_alert_time = 0
        self.total_alerts = 0
        self.start_time = time.time()
        
        # Statistics
        self.stats = {
            'total_frames': 0,
            'drowsy_frames': 0,
            'alerts_sent': 0,
            'session_start': datetime.now().isoformat()
        }
        
        # Log file
        self.log_file = 'drowsiness_log.json'
        self.load_stats()
    
    def calculate_ear(self, eye_landmarks):
        """
        Calculate Eye Aspect Ratio (EAR)
        EAR = (vertical_dist_1 + vertical_dist_2) / (2 * horizontal_dist)
        """
        # Convert to numpy array
        eye_points = np.array(eye_landmarks)
        
        # Calculate vertical distances
        vertical_1 = np.linalg.norm(eye_points[1] - eye_points[5])
        vertical_2 = np.linalg.norm(eye_points[2] - eye_points[4])
        
        # Calculate horizontal distance
        horizontal = np.linalg.norm(eye_points[0] - eye_points[3])
        
        # Calculate EAR
        if horizontal == 0:
            return 0.0
        ear = (vertical_1 + vertical_2) / (2.0 * horizontal)
        return ear
    
    def get_eye_landmarks(self, landmarks, eye_indices):
        """Extract eye landmark coordinates"""
        eye_points = []
        for idx in eye_indices:
            landmark = landmarks.landmark[idx]
            eye_points.append([landmark.x, landmark.y])
        return eye_points
    
    def detect(self, frame):
        """
        Detect drowsiness in frame
        
        Returns:
            frame: Annotated frame
            is_drowsy: Boolean indicating drowsiness
            ear_left: Left eye EAR value
            ear_right: Right eye EAR value
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        is_drowsy = False
        ear_left = 0.0
        ear_right = 0.0
        
        if results.multi_face_landmarks:
            face_landmarks = results.multi_face_landmarks[0]
            
            # Get eye landmarks
            left_eye = self.get_eye_landmarks(face_landmarks, self.LEFT_EYE_POINTS)
            right_eye = self.get_eye_landmarks(face_landmarks, self.RIGHT_EYE_POINTS)
            
            # Calculate EAR for both eyes
            ear_left = self.calculate_ear(left_eye)
            ear_right = self.calculate_ear(right_eye)
            
            # Average EAR
            ear_avg = (ear_left + ear_right) / 2.0
            
            # Check if eyes are closed
            if ear_avg < self.EAR_THRESHOLD:
                self.counter += 1
                if self.counter >= self.EAR_CONSECUTIVE_FRAMES:
                    is_drowsy = True
                    self.drowsy = True
            else:
                self.counter = 0
                self.drowsy = False
            
            # Draw face mesh (optional, can be disabled for performance)
            # self.mp_drawing.draw_landmarks(
            #     frame, face_landmarks, self.mp_face_mesh.FACEMESH_CONTOURS,
            #     None, self.mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=1, circle_radius=1)
            # )
            
            # Draw eye landmarks
            h, w = frame.shape[:2]
            for idx in self.LEFT_EYE_POINTS:
                landmark = face_landmarks.landmark[idx]
                x, y = int(landmark.x * w), int(landmark.y * h)
                cv2.circle(frame, (x, y), 2, (0, 255, 0), -1)
            for idx in self.RIGHT_EYE_POINTS:
                landmark = face_landmarks.landmark[idx]
                x, y = int(landmark.x * w), int(landmark.y * h)
                cv2.circle(frame, (x, y), 2, (0, 255, 0), -1)
        
        # Update statistics
        self.stats['total_frames'] += 1
        if is_drowsy:
            self.stats['drowsy_frames'] += 1
        
        return frame, is_drowsy, ear_left, ear_right
    
    def send_alert(self, alert_type='sound'):
        """
        Send alert to drowsy person
        
        Args:
            alert_type: 'sound', 'visual', 'both', or 'message'
        """
        current_time = time.time()
        
        # Throttle alerts
        if current_time - self.last_alert_time < self.ALERT_DURATION:
            return
        
        self.last_alert_time = current_time
        self.total_alerts += 1
        self.stats['alerts_sent'] += 1
        
        # Sound alert
        if alert_type in ['sound', 'both']:
            try:
                # Windows beep (frequency, duration_ms)
                winsound.Beep(1000, 500)  # 1000Hz for 500ms
            except:
                pass
        
        # Visual alert (will be handled in main loop)
        if alert_type in ['visual', 'both']:
            pass  # Visual handled by drawing on frame
        
        # Log alert
        self.log_alert()
    
    def log_alert(self):
        """Log drowsiness alert to file"""
        alert_data = {
            'timestamp': datetime.now().isoformat(),
            'alert_number': self.total_alerts,
            'session_duration': time.time() - self.start_time
        }
        
        # Append to log file
        if os.path.exists(self.log_file):
            with open(self.log_file, 'r') as f:
                logs = json.load(f)
        else:
            logs = {'alerts': []}
        
        logs['alerts'].append(alert_data)
        
        with open(self.log_file, 'w') as f:
            json.dump(logs, f, indent=2)
    
    def get_stats(self):
        """Get detection statistics"""
        session_duration = time.time() - self.start_time
        drowsiness_percentage = (self.stats['drowsy_frames'] / max(self.stats['total_frames'], 1)) * 100
        
        return {
            'session_duration': session_duration,
            'total_frames': self.stats['total_frames'],
            'drowsy_frames': self.stats['drowsy_frames'],
            'drowsiness_percentage': drowsiness_percentage,
            'total_alerts': self.stats['alerts_sent'],
            'current_status': 'DROWSY' if self.drowsy else 'AWAKE'
        }
    
    def save_stats(self):
        """Save statistics to file"""
        stats = self.get_stats()
        stats['session_end'] = datetime.now().isoformat()
        
        stats_file = 'drowsiness_stats.json'
        if os.path.exists(stats_file):
            with open(stats_file, 'r') as f:
                all_stats = json.load(f)
        else:
            all_stats = {'sessions': []}
        
        all_stats['sessions'].append(stats)
        
        with open(stats_file, 'w') as f:
            json.dump(all_stats, f, indent=2)
    
    def load_stats(self):
        """Load previous statistics"""
        if os.path.exists(self.log_file):
            try:
                with open(self.log_file, 'r') as f:
                    logs = json.load(f)
                    if 'alerts' in logs:
                        self.stats['alerts_sent'] = len(logs['alerts'])
            except:
                pass

