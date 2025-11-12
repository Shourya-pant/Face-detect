# Drowsiness Detection System - Enhanced Features

## 🎯 What's New

Your YOLO project now includes a complete **Drowsiness Detection System** with intelligent alerts!

## ✨ Features Added

### 1. **Real-Time Drowsiness Detection**
- Uses **Eye Aspect Ratio (EAR)** algorithm
- Detects when eyes are closed for extended periods
- Works with any webcam
- Real-time processing with FPS display

### 2. **Multi-Modal Alert System**
- 🔊 **Sound Alerts**: Beep sound when drowsiness detected
- 👁️ **Visual Alerts**: Red border and warning text on screen
- 📧 **Email Alerts**: Send email notifications (configurable)
- 📱 **SMS Alerts**: Send SMS via Twilio (configurable)

### 3. **Statistics & Logging**
- Track drowsiness percentage
- Count total alerts sent
- Session duration tracking
- Alert history log
- JSON export for analysis

### 4. **Customizable Parameters**
- **EAR Threshold**: Adjust sensitivity (0.2-0.3)
- **Consecutive Frames**: How long eyes must be closed
- **Alert Frequency**: Control how often alerts trigger

## 📁 New Files

1. **`drowsiness_detector.py`** - Core detection engine
2. **`alert_system.py`** - Enhanced alert system (email/SMS)
3. **`drowsiness_detection_demo.py`** - Standalone demo script
4. **`drowsiness_stats.json`** - Statistics (auto-generated)
5. **`drowsiness_log.json`** - Alert log (auto-generated)
6. **`alert_config.json`** - Alert configuration (auto-generated)

## 🚀 Quick Start

### Basic Usage (Notebook)
1. Run cells 1-4 (install dependencies)
2. Run cell 16 (install MediaPipe)
3. Run cell 17 (import detector)
4. Run cell 19 (initialize detector)
5. Run cell 20 (start detection)

### Standalone Script
```bash
python drowsiness_detection_demo.py
```

## ⚙️ Configuration

### Adjust Sensitivity
In the detector initialization:
```python
detector = DrowsinessDetector(
    ear_threshold=0.25,        # Lower = more sensitive (0.2-0.3)
    ear_consecutive_frames=20,  # Frames before alert (15-30)
    alert_duration=2.0         # Seconds between alerts
)
```

### Email Setup (Optional)
1. Edit `alert_config.json`:
```json
{
  "email_enabled": true,
  "email": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "your-email@gmail.com",
    "sender_password": "your-app-password",
    "recipient_email": "recipient@gmail.com"
  }
}
```

### SMS Setup (Optional)
1. Install Twilio: `pip install twilio`
2. Get Twilio account from https://www.twilio.com
3. Edit `alert_config.json`:
```json
{
  "sms_enabled": true,
  "sms": {
    "twilio_account_sid": "your-sid",
    "twilio_auth_token": "your-token",
    "twilio_phone_number": "+1234567890",
    "recipient_phone": "+0987654321"
  }
}
```

## 📊 Understanding the Detection

### Eye Aspect Ratio (EAR)
- **EAR > 0.25**: Eyes open (AWAKE)
- **EAR < 0.25**: Eyes closed (DROWSY)
- Calculated from 6 facial landmarks per eye

### Detection Flow
1. Face detection using MediaPipe
2. Extract eye landmarks
3. Calculate EAR for both eyes
4. Average the EAR values
5. If below threshold for N frames → DROWSY
6. Trigger alerts

## 🎮 Controls

- **'q'**: Quit detection
- **'s'**: Show statistics

## 📈 Statistics

View detection statistics:
- Session duration
- Total frames processed
- Drowsy frames count
- Drowsiness percentage
- Total alerts sent

## 🔧 Troubleshooting

### Camera not working
- Check if webcam is connected
- Close other applications using camera
- Try different camera index: `cv2.VideoCapture(1)`

### Detection not accurate
- Adjust `ear_threshold` (try 0.2 or 0.3)
- Ensure good lighting
- Face the camera directly
- Remove glasses if possible

### Alerts not working
- Check Windows sound settings
- Verify alert_config.json settings
- For email/SMS: check credentials

## 💡 Tips for Best Results

1. **Lighting**: Ensure face is well-lit
2. **Distance**: Sit 1-2 feet from camera
3. **Angle**: Face camera directly
4. **Calibration**: Adjust threshold based on your blinking pattern
5. **Testing**: Close eyes for 2-3 seconds to test

## 🔮 Future Enhancements

Potential additions:
- [ ] Head pose detection
- [ ] Yawning detection
- [ ] Machine learning model for better accuracy
- [ ] Mobile app integration
- [ ] Cloud dashboard
- [ ] Integration with smart home devices

## 📝 Notes

- Detection works best with clear face visibility
- May have false positives with sunglasses
- Works in real-time (30+ FPS on most systems)
- Statistics are saved automatically

---

**Enjoy your enhanced drowsiness detection system!** 🎉

