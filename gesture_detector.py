"""
Always-On Gesture Detection System for JARVIS
Uses MediaPipe for real-time hand gesture recognition
"""

import logging
import threading
import cv2
import numpy as np
from typing import Optional, Callable, Dict
import time

logger = logging.getLogger(__name__)

GESTURE_AVAILABLE = False
try:
    import mediapipe as mp
    # Check if solutions module exists (compatibility check)
    if hasattr(mp, 'solutions'):
        GESTURE_AVAILABLE = True
        logger.info("✓ Gesture detection libraries available")
    else:
        logger.warning("⚠️ MediaPipe version incompatible - gesture detection disabled")
except ImportError as e:
    logger.warning(f"⚠️ Gesture detection not available: {e}")


class GestureDetector:
    """
    Always-on gesture detection system
    Detects hand gestures and can control cursor or trigger actions
    """
    
    def __init__(self):
        self.available = GESTURE_AVAILABLE
        self.running = False
        self.gesture_callback: Optional[Callable[[str, Dict], None]] = None
        self.camera = None
        self.mp_hands = None
        self.hands = None
        self.mp_draw = None
        
        # Gesture states
        self.current_gesture = "none"
        self.last_gesture_time = 0
        self.gesture_hold_duration = 0
        self.last_palm_pos = None
        
        if not self.available:
            logger.warning("Gesture detection disabled - MediaPipe 0.10.31+ has different API")
            logger.warning("Gestures are optional - all other features work without them")
            return
        
        try:
            # Initialize MediaPipe
            self.mp_hands = mp.solutions.hands
            self.hands = self.mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=1,
                min_detection_confidence=0.7,
                min_tracking_confidence=0.5
            )
            self.mp_draw = mp.solutions.drawing_utils
            logger.info("✓ MediaPipe hands initialized")
        except Exception as e:
            logger.error(f"Failed to initialize MediaPipe: {e}")
            self.available = False
    
    def is_available(self) -> bool:
        """Check if gesture detection is available"""
        return self.available
    
    def set_callback(self, callback: Callable[[str, Dict], None]):
        """Set callback for gesture events"""
        self.gesture_callback = callback
    
    def start(self, camera_id=0):
        """Start gesture detection in background"""
        if not self.is_available():
            logger.error("Cannot start - gesture detection not available")
            return False
        
        if self.running:
            logger.warning("Already running")
            return True
        
        # Open camera
        self.camera = cv2.VideoCapture(camera_id)
        if not self.camera.isOpened():
            logger.error("Failed to open camera")
            return False
        
        self.running = True
        self.thread = threading.Thread(target=self._detection_loop, daemon=True)
        self.thread.start()
        
        logger.info("✓ Gesture detector started")
        return True
    
    def stop(self):
        """Stop gesture detection"""
        self.running = False
        if self.camera:
            self.camera.release()
        logger.info("✓ Gesture detector stopped")
    
    def _detection_loop(self):
        """Main gesture detection loop"""
        while self.running:
            try:
                ret, frame = self.camera.read()
                if not ret:
                    time.sleep(0.1)
                    continue
                
                # Flip for mirror view
                frame = cv2.flip(frame, 1)
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Detect hands
                results = self.hands.process(rgb_frame)
                
                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        # Detect gesture
                        gesture, data = self._classify_gesture(hand_landmarks, frame.shape)
                        
                        # Update gesture state
                        if gesture != self.current_gesture:
                            self.current_gesture = gesture
                            self.last_gesture_time = time.time()
                            self.gesture_hold_duration = 0
                        else:
                            self.gesture_hold_duration = time.time() - self.last_gesture_time
                        
                        # Trigger callbacks
                        if self.gesture_callback and gesture != "none":
                            data["hold_duration"] = self.gesture_hold_duration
                            self.gesture_callback(gesture, data)
                
                else:
                    self.current_gesture = "none"
                
                # Small delay to reduce CPU usage
                time.sleep(0.033)  # ~30 FPS
                
            except Exception as e:
                logger.error(f"Detection error: {e}")
                time.sleep(0.5)
    
    def _classify_gesture(self, hand_landmarks, frame_shape) -> tuple:
        """Classify hand gesture from landmarks"""
        h, w, _ = frame_shape
        
        # Get landmark positions
        landmarks = []
        for lm in hand_landmarks.landmark:
            landmarks.append((lm.x * w, lm.y * h, lm.z))
        
        # Extract key points
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]
        palm_base = landmarks[0]
        
        # Calculate finger states (extended or not)
        fingers_up = self._count_fingers_up(landmarks)
        
        # Palm position (for cursor control)
        palm_x = int(palm_base[0])
        palm_y = int(palm_base[1])
        
        # Classify gestures
        data = {
            "palm_pos": (palm_x, palm_y),
            "fingers_up": fingers_up
        }
        
        # OPEN PALM (5 fingers) - cursor control
        if fingers_up == 5:
            return "open_palm", data
        
        # FIST (0 fingers) - stop signal
        elif fingers_up == 0:
            return "fist", data
        
        # POINTING (1 finger) - click
        elif fingers_up == 1:
            return "point", data
        
        # PEACE SIGN (2 fingers) - scroll
        elif fingers_up == 2:
            return "peace", data
        
        # THREE FINGERS - special action
        elif fingers_up == 3:
            return "three", data
        
        # FOUR FINGERS - another action
        elif fingers_up == 4:
            return "four", data
        
        return "none", data
    
    def _count_fingers_up(self, landmarks) -> int:
        """Count how many fingers are extended"""
        fingers_up = 0
        
        # Thumb (different logic - horizontal)
        if landmarks[4][0] < landmarks[3][0]:  # Thumb tip left of thumb IP
            fingers_up += 1
        
        # Other fingers (vertical check)
        finger_tips = [8, 12, 16, 20]  # Index, Middle, Ring, Pinky
        finger_pips = [6, 10, 14, 18]
        
        for tip, pip in zip(finger_tips, finger_pips):
            if landmarks[tip][1] < landmarks[pip][1]:  # Tip above PIP
                fingers_up += 1
        
        return fingers_up
    
    def get_frame(self) -> Optional[np.ndarray]:
        """Get current camera frame (for UI display)"""
        if not self.running or not self.camera:
            return None
        
        ret, frame = self.camera.read()
        if ret:
            return cv2.flip(frame, 1)
        return None


# Global instance
_gesture_detector = None

def get_gesture_detector() -> GestureDetector:
    """Get global gesture detector instance"""
    global _gesture_detector
    if _gesture_detector is None:
        _gesture_detector = GestureDetector()
    return _gesture_detector


if __name__ == "__main__":
    # Test gesture detection
    print("="*60)
    print("  JARVIS GESTURE DETECTION TEST")
    print("="*60)
    print()
    
    detector = GestureDetector()
    
    if detector.is_available():
        print("✓ Gesture detection available!")
        print()
        print("Gestures:")
        print("  🖐️  Open Palm (5 fingers) - Cursor control")
        print("  ✊  Fist (0 fingers) - STOP signal")
        print("  ☝️  Point (1 finger) - Click")
        print("  ✌️  Peace (2 fingers) - Scroll")
        print()
        print("Starting test... Press Ctrl+C to stop")
        print()
        
        def gesture_callback(gesture, data):
            hold = data.get("hold_duration", 0)
            print(f"Gesture: {gesture:15} Hold: {hold:.1f}s  Position: {data['palm_pos']}")
        
        detector.set_callback(gesture_callback)
        detector.start()
        
        try:
            while True:
                time.sleep(0.1)
        except KeyboardInterrupt:
            detector.stop()
            print("\n✓ Test stopped")
    else:
        print("❌ Gesture detection not available")
        print("Install: pip install mediapipe opencv-python")
    
    print()
    print("="*60)
