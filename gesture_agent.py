"""
Gesture Agent Module

Hand gesture recognition using OpenCV and MediaPipe.
Maps hand gestures to commands for controlling the AI assistant.
"""

import cv2
import mediapipe as mp
import logging
import threading
import time
from typing import Optional, Callable, Dict
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GestureAgent:
    """
    Hand gesture recognition agent using MediaPipe.
    """
    
    # Predefined gesture commands
    GESTURES = {
        "open_hand": "Open hand - Open Gmail",
        "fist": "Closed fist - Close application",
        "peace": "Peace sign - Take screenshot",
        "thumbs_up": "Thumbs up - Approve/Confirm",
        "thumbs_down": "Thumbs down - Cancel/Reject",
        "ok_sign": "OK sign - Send email",
        "pointing_up": "Pointing up - Scroll up",
        "pointing_down": "Pointing down - Scroll down"
    }
    
    def __init__(self, camera_index=0):
        """
        Initialize gesture agent.
        
        Args:
            camera_index: Index of camera to use (usually 0)
        """
        self.camera_index = camera_index
        self.cap = None
        self.is_running = False
        self.capture_thread = None
        self.callback = None
        self.last_gesture = None
        self.last_gesture_time = 0
        self.gesture_cooldown = 2.0  # Seconds between same gesture detections
        
        # Initialize MediaPipe
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        
        # Current frame for display
        self.current_frame = None
        self.frame_lock = threading.Lock()
        
        logger.info("GestureAgent initialized")
    
    def test_camera(self) -> bool:
        """
        Test if camera is available.
        
        Returns:
            True if camera works, False otherwise
        """
        try:
            cap = cv2.VideoCapture(self.camera_index)
            if cap.isOpened():
                ret, frame = cap.read()
                cap.release()
                if ret:
                    logger.info("✓ Camera detected")
                    return True
            logger.error("Camera not available")
            return False
        except Exception as e:
            logger.error(f"Camera test failed: {e}")
            return False
    
    def start_gesture_recognition(self, callback: Callable[[str, str], None]):
        """
        Start gesture recognition in background thread.
        
        Args:
            callback: Function to call with (gesture_name, command_description)
        """
        if self.is_running:
            logger.warning("Gesture recognition already running")
            return
        
        self.callback = callback
        self.is_running = True
        
        self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.capture_thread.start()
        
        logger.info("✓ Gesture recognition started")
    
    def stop_gesture_recognition(self):
        """Stop gesture recognition."""
        if not self.is_running:
            return
        
        self.is_running = False
        
        if self.capture_thread:
            self.capture_thread.join(timeout=2)
        
        if self.cap:
            self.cap.release()
        
        logger.info("✓ Gesture recognition stopped")
    
    def _capture_loop(self):
        """Internal loop for capturing and processing frames."""
        try:
            self.cap = cv2.VideoCapture(self.camera_index)
            
            if not self.cap.isOpened():
                logger.error("Failed to open camera")
                self.is_running = False
                return
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            logger.info("Camera opened, starting gesture detection...")
            
            while self.is_running:
                ret, frame = self.cap.read()
                
                if not ret:
                    logger.error("Failed to read frame")
                    break
                
                # Flip frame horizontally for mirror effect
                frame = cv2.flip(frame, 1)
                
                # Process frame for gestures
                processed_frame, gesture = self._process_frame(frame)
                
                # Update current frame for display
                with self.frame_lock:
                    self.current_frame = processed_frame
                
                # Detect gesture and call callback
                if gesture:
                    current_time = time.time()
                    if (gesture != self.last_gesture or 
                        current_time - self.last_gesture_time > self.gesture_cooldown):
                        
                        self.last_gesture = gesture
                        self.last_gesture_time = current_time
                        
                        command_desc = self.GESTURES.get(gesture, "Unknown gesture")
                        logger.info(f"✋ Detected: {gesture} - {command_desc}")
                        
                        if self.callback:
                            self.callback(gesture, command_desc)
                
                # Small delay to reduce CPU usage
                time.sleep(0.03)
                
        except Exception as e:
            logger.error(f"Error in capture loop: {e}")
        finally:
            if self.cap:
                self.cap.release()
            self.is_running = False
    
    def _process_frame(self, frame):
        """
        Process frame to detect hands and gestures.
        
        Args:
            frame: Input frame from camera
            
        Returns:
            Tuple of (processed_frame, detected_gesture)
        """
        # Convert to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        detected_gesture = None
        
        # Draw hand landmarks
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw landmarks
                self.mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing_styles.get_default_hand_landmarks_style(),
                    self.mp_drawing_styles.get_default_hand_connections_style()
                )
                
                # Detect gesture from landmarks
                gesture = self._classify_gesture(hand_landmarks)
                if gesture:
                    detected_gesture = gesture
                    
                    # Display gesture name on frame
                    cv2.putText(
                        frame,
                        f"Gesture: {gesture}",
                        (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 255, 0),
                        2
                    )
        
        # Add FPS counter
        cv2.putText(
            frame,
            "Gesture Recognition Active",
            (10, frame.shape[0] - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            1
        )
        
        return frame, detected_gesture
    
    def _classify_gesture(self, hand_landmarks) -> Optional[str]:
        """
        Classify hand gesture based on landmarks.
        
        Args:
            hand_landmarks: MediaPipe hand landmarks
            
        Returns:
            Gesture name or None
        """
        # Extract landmark positions
        landmarks = hand_landmarks.landmark
        
        # Get finger tip and base positions
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]
        
        thumb_ip = landmarks[3]
        index_pip = landmarks[6]
        middle_pip = landmarks[10]
        ring_pip = landmarks[14]
        pinky_pip = landmarks[18]
        
        wrist = landmarks[0]
        
        # Helper function to check if finger is extended
        def is_finger_extended(tip, pip, wrist_y):
            return tip.y < pip.y
        
        # Count extended fingers
        fingers_extended = []
        
        # Thumb (special case - check x-axis)
        if thumb_tip.x < thumb_ip.x:  # Right hand
            fingers_extended.append(True)
        else:
            fingers_extended.append(False)
        
        # Other fingers
        fingers_extended.append(is_finger_extended(index_tip, index_pip, wrist.y))
        fingers_extended.append(is_finger_extended(middle_tip, middle_pip, wrist.y))
        fingers_extended.append(is_finger_extended(ring_tip, ring_pip, wrist.y))
        fingers_extended.append(is_finger_extended(pinky_tip, pinky_pip, wrist.y))
        
        extended_count = sum(fingers_extended)
        
        # Classify gestures
        if extended_count == 5:
            return "open_hand"
        
        elif extended_count == 0:
            return "fist"
        
        elif extended_count == 2 and fingers_extended[1] and fingers_extended[2]:
            return "peace"
        
        elif extended_count == 1 and fingers_extended[0]:
            # Check if thumb is pointing up
            if thumb_tip.y < index_tip.y:
                return "thumbs_up"
            else:
                return "thumbs_down"
        
        elif extended_count == 1 and fingers_extended[1]:
            # Check if pointing up or down
            if index_tip.y < wrist.y - 0.1:
                return "pointing_up"
            elif index_tip.y > wrist.y + 0.1:
                return "pointing_down"
        
        elif extended_count == 3 and fingers_extended[0] and fingers_extended[1] and fingers_extended[2]:
            # Check if forming OK sign (thumb and index close)
            thumb_index_dist = np.sqrt(
                (thumb_tip.x - index_tip.x) ** 2 + 
                (thumb_tip.y - index_tip.y) ** 2
            )
            if thumb_index_dist < 0.05:
                return "ok_sign"
        
        return None
    
    def get_current_frame(self):
        """
        Get current camera frame.
        
        Returns:
            Current frame or None
        """
        with self.frame_lock:
            return self.current_frame.copy() if self.current_frame is not None else None
    
    def cleanup(self):
        """Clean up resources."""
        self.stop_gesture_recognition()
        if self.hands:
            self.hands.close()
        logger.info("GestureAgent cleaned up")


# =============================================================================
# STANDALONE FUNCTION
# =============================================================================

def show_gesture_window():
    """Display gesture recognition in a window."""
    agent = GestureAgent()
    
    if not agent.test_camera():
        print("❌ Camera not available")
        return
    
    def on_gesture(gesture, command):
        print(f"✋ {gesture}: {command}")
    
    agent.start_gesture_recognition(on_gesture)
    
    print("Gesture recognition running. Press 'q' to quit.")
    
    try:
        while agent.is_running:
            frame = agent.get_current_frame()
            if frame is not None:
                cv2.imshow("Gesture Recognition", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            
            time.sleep(0.03)
    finally:
        agent.cleanup()
        cv2.destroyAllWindows()


# =============================================================================
# TEST / DEMO
# =============================================================================

if __name__ == "__main__":
    """Test gesture agent functionality."""
    print("=" * 60)
    print("GESTURE AGENT TEST")
    print("=" * 60)
    print("\nAvailable gestures:")
    for gesture, desc in GestureAgent.GESTURES.items():
        print(f"  • {desc}")
    
    print("\nStarting gesture recognition...")
    print("Show hand gestures to the camera.")
    print("Press 'q' in the video window to quit.\n")
    
    show_gesture_window()
    
    print("\n" + "=" * 60)
    print("Test complete!")
