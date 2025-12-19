"""
Message Monitor
Monitors screen for incoming messages and triggers auto-replies
"""

import logging
import time
from typing import Dict, Optional, Callable
from threading import Thread
from datetime import datetime
from screen_vision import ScreenVision
import pytesseract

logger = logging.getLogger(__name__)

class MessageMonitor:
    """Monitor for incoming messages and trigger auto-replies"""
    
    def __init__(self, auto_responder, executor, callback: Optional[Callable] = None):
        self.auto_responder = auto_responder
        self.executor = executor
        self.callback = callback  # Callback to notify GUI
        self.monitoring = False
        self.monitor_thread = None
        self.last_seen_messages = set()
        self.vision = None
        logger.info("Message monitor initialized")
    
    def start_monitoring(self):
        """Start monitoring for incoming messages"""
        if self.monitoring:
            logger.warning("Already monitoring")
            return False
        
        if not self.auto_responder.is_enabled():
            logger.warning("Auto-responder not enabled")
            return False
        
        self.monitoring = True
        self.monitor_thread = Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logger.info("✓ Started message monitoring")
        return True
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2)
        logger.info("Stopped message monitoring")
    
    def is_monitoring(self) -> bool:
        """Check if monitoring is active"""
        return self.monitoring
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        self.vision = ScreenVision(debug_mode=False)
        check_interval = 5  # Check every 5 seconds
        
        logger.info("Message monitoring loop started")
        
        while self.monitoring:
            try:
                # Capture screen
                screenshot = self.vision.capture_screen()
                
                if screenshot is None:
                    time.sleep(check_interval)
                    continue
                
                # Look for message indicators
                # This is a simple implementation - looks for new text at typical message locations
                new_messages = self._detect_new_messages(screenshot)
                
                for message_data in new_messages:
                    self._handle_incoming_message(message_data)
                
                time.sleep(check_interval)
            
            except Exception as e:
                logger.error(f"Monitoring error: {e}")
                time.sleep(check_interval)
        
        logger.info("Message monitoring loop stopped")
    
    def _detect_new_messages(self, screenshot) -> list:
        """
        Detect new incoming messages on screen
        
        Returns list of detected messages with metadata
        """
        try:
            detected_messages = []
            
            # Get text from screen
            text = pytesseract.image_to_string(screenshot)
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            # Look for message patterns (very basic implementation)
            # In production, you'd use more sophisticated detection
            for i, line in enumerate(lines):
                # Skip if we've seen this message
                message_id = hash(line)
                if message_id in self.last_seen_messages:
                    continue
                
                # Check if it looks like a message (heuristics)
                if len(line) > 10 and len(line) < 500:
                    # Look for typical message indicators
                    lower = line.lower()
                    if any(word in lower for word in ['?', 'hey', 'hi', 'hello', 'how']):
                        # Try to detect contact name (line before message)
                        contact = "Unknown"
                        if i > 0:
                            potential_name = lines[i-1]
                            if len(potential_name) < 50:
                                contact = potential_name
                        
                        detected_messages.append({
                            'message': line,
                            'contact': contact,
                            'platform': self._guess_platform(screenshot),
                            'timestamp': datetime.now().isoformat()
                        })
                        
                        # Mark as seen
                        self.last_seen_messages.add(message_id)
                        
                        # Keep last_seen_messages from growing too large
                        if len(self.last_seen_messages) > 100:
                            self.last_seen_messages = set(list(self.last_seen_messages)[-50:])
            
            return detected_messages
        
        except Exception as e:
            logger.error(f"Message detection error: {e}")
            return []
    
    def _guess_platform(self, screenshot) -> str:
        """Guess which platform based on screen colors/patterns"""
        # Very basic - in production you'd use more sophisticated detection
        try:
            import numpy as np
            
            # Sample colors from specific regions
            height, width = screenshot.shape[:2]
            
            # Get average color from top bar area
            top_sample = screenshot[0:50, :]
            avg_color = np.mean(top_sample, axis=(0, 1))
            
            # Messenger: Blue-ish
            if avg_color[0] > 150 and avg_color[2] < 150:  # More blue than red
                return "messenger"
            
            # WhatsApp: Green-ish
            if avg_color[1] > avg_color[0] and avg_color[1] > avg_color[2]:
                return "whatsapp"
            
            return "unknown"
        
        except:
            return "unknown"
    
    def _handle_incoming_message(self, message_data: Dict):
        """Handle a detected incoming message"""
        try:
            logger.info(f"Incoming message detected from {message_data['contact']}")
            
            # Notify callback (GUI)
            if self.callback:
                self.callback("incoming_message", message_data)
            
            # Generate auto-reply
            reply = self.auto_responder.generate_reply(
                message_data['message'],
                message_data['contact'],
                message_data['platform']
            )
            
            if not reply:
                logger.warning("Could not generate reply")
                return
            
            logger.info(f"Generated auto-reply: {reply[:50]}...")
            
            # Notify callback about generated reply
            if self.callback:
                self.callback("generated_reply", {
                    'contact': message_data['contact'],
                    'reply': reply
                })
            
            # Send the reply using executor
            command = {
                "action": "send_message",
                "platform": message_data['platform'],
                "contact_name": message_data['contact'],
                "message": reply
            }
            
            result = self.executor.execute(command)
            
            if result.get("success"):
                logger.info(f"✓ Auto-replied to {message_data['contact']}")
                if self.callback:
                    self.callback("reply_sent", message_data['contact'])
            else:
                logger.error(f"Failed to send auto-reply: {result.get('message')}")
        
        except Exception as e:
            logger.error(f"Error handling incoming message: {e}")
