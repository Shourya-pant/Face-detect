"""
Enhanced Alert System for Drowsiness Detection
Supports multiple alert methods: sound, visual, SMS, email
"""

import winsound
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import json
import os
from datetime import datetime
import cv2

class AlertSystem:
    def __init__(self, config_file='alert_config.json'):
        """
        Initialize alert system
        
        Args:
            config_file: Path to configuration file
        """
        self.config_file = config_file
        self.config = self.load_config()
        
    def load_config(self):
        """Load alert configuration"""
        default_config = {
            'sound_enabled': True,
            'visual_enabled': True,
            'sms_enabled': False,
            'email_enabled': False,
            'email': {
                'smtp_server': 'smtp.gmail.com',
                'smtp_port': 587,
                'sender_email': '',
                'sender_password': '',
                'recipient_email': ''
            },
            'sms': {
                'twilio_account_sid': '',
                'twilio_auth_token': '',
                'twilio_phone_number': '',
                'recipient_phone': ''
            },
            'alert_message': 'ALERT: Drowsiness detected! Please wake up and take a break.'
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except:
                pass
        
        return default_config
    
    def save_config(self):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def send_sound_alert(self):
        """Send sound alert (Windows beep)"""
        if not self.config.get('sound_enabled', True):
            return
        
        try:
            # Beep sound (frequency, duration_ms)
            winsound.Beep(1000, 500)  # 1000Hz for 500ms
        except Exception as e:
            print(f"Sound alert error: {e}")
    
    def send_visual_alert(self, frame):
        """
        Add visual alert to frame
        
        Returns:
            frame: Frame with visual alert overlay
        """
        if not self.config.get('visual_enabled', True):
            return frame
        
        h, w = frame.shape[:2]
        
        # Red border
        cv2.rectangle(frame, (0, 0), (w, h), (0, 0, 255), 15)
        
        # Alert text
        message = self.config.get('alert_message', 'ALERT: Drowsiness detected!')
        cv2.putText(frame, message, (w//2 - 300, h//2),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 3)
        cv2.putText(frame, "WAKE UP!", (w//2 - 120, h//2 + 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
        
        return frame
    
    def send_email_alert(self, subject="Drowsiness Alert"):
        """Send email alert"""
        if not self.config.get('email_enabled', False):
            return False
        
        email_config = self.config.get('email', {})
        
        try:
            sender = email_config.get('sender_email')
            password = email_config.get('sender_password')
            recipient = email_config.get('recipient_email')
            smtp_server = email_config.get('smtp_server', 'smtp.gmail.com')
            smtp_port = email_config.get('smtp_port', 587)
            
            if not all([sender, password, recipient]):
                print("Email not configured. Please set email settings in alert_config.json")
                return False
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = sender
            msg['To'] = recipient
            msg['Subject'] = subject
            
            body = f"""
            DROWSINESS ALERT
            
            {self.config.get('alert_message', 'Drowsiness has been detected!')}
            
            Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            
            Please take a break and ensure you are alert before continuing.
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(sender, password)
            server.send_message(msg)
            server.quit()
            
            print(f"Email alert sent to {recipient}")
            return True
            
        except Exception as e:
            print(f"Email alert error: {e}")
            return False
    
    def send_sms_alert(self, message=None):
        """Send SMS alert via Twilio"""
        if not self.config.get('sms_enabled', False):
            return False
        
        sms_config = self.config.get('sms', {})
        
        try:
            from twilio.rest import Client
            
            account_sid = sms_config.get('twilio_account_sid')
            auth_token = sms_config.get('twilio_auth_token')
            from_phone = sms_config.get('twilio_phone_number')
            to_phone = sms_config.get('recipient_phone')
            
            if not all([account_sid, auth_token, from_phone, to_phone]):
                print("SMS not configured. Please set Twilio settings in alert_config.json")
                print("Install: pip install twilio")
                return False
            
            if message is None:
                message = self.config.get('alert_message', 'Drowsiness detected!')
            
            client = Client(account_sid, auth_token)
            client.messages.create(
                body=message,
                from_=from_phone,
                to=to_phone
            )
            
            print(f"SMS alert sent to {to_phone}")
            return True
            
        except ImportError:
            print("Twilio not installed. Install with: pip install twilio")
            return False
        except Exception as e:
            print(f"SMS alert error: {e}")
            return False
    
    def send_all_alerts(self, frame=None, include_email=False, include_sms=False):
        """
        Send all enabled alerts
        
        Args:
            frame: Video frame for visual alert
            include_email: Whether to send email (throttled)
            include_sms: Whether to send SMS (throttled)
        
        Returns:
            frame: Frame with visual alert (if visual enabled)
        """
        # Sound alert (always if enabled)
        self.send_sound_alert()
        
        # Visual alert
        if frame is not None and self.config.get('visual_enabled', True):
            frame = self.send_visual_alert(frame)
        
        # Email alert (throttled - only if explicitly requested)
        if include_email:
            self.send_email_alert()
        
        # SMS alert (throttled - only if explicitly requested)
        if include_sms:
            self.send_sms_alert()
        
        return frame

