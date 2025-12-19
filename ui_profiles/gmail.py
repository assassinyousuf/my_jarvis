"""
Gmail UI Profile
Detection patterns and strategies for Gmail compose window
"""

import logging
from typing import Dict, Optional
import numpy as np

logger = logging.getLogger(__name__)


class GmailProfile:
    """
    Gmail-specific UI detection
    """
    
    NAME = "gmail"
    
    # Color profiles (BGR format for OpenCV)
    COLORS = {
        'blue_primary': ([100, 100, 100], [130, 255, 255]),
        'compose_button': ([0, 100, 200], [20, 150, 255]),  # Red "Compose" button
    }
    
    # UI Layout expectations
    LAYOUT = {
        'compose_window_position': 'bottom-right',
        'subject_line_position': 'top-of-compose',
        'message_body_position': 'compose-center',
        'send_button_position': 'compose-bottom-left',
    }
    
    # Size expectations (pixels)
    SIZES = {
        'compose_window_min_width': 500,
        'compose_window_max_width': 700,
        'subject_line_height': 40,
        'message_body_min_height': 200,
    }
    
    @staticmethod
    def find_compose_subject(input_boxes, screenshot, screen_size):
        """
        Find Gmail compose subject line
        
        Strategy:
        - In compose window (bottom-right usually)
        - Shorter input box
        - Above the larger message body
        """
        screen_width, screen_height = screen_size
        
        # Compose window is typically bottom-right, but can be anywhere
        # Look for smaller input boxes that could be subject line
        candidates = []
        for box in input_boxes:
            # Subject line is typically single-line height
            if 30 <= box['height'] <= 60:
                if box['width'] >= 300:
                    candidates.append(box)
        
        if not candidates:
            logger.warning("No Gmail subject line candidates found")
            return None
        
        # Return first (topmost) candidate
        candidates.sort(key=lambda b: b['y'])
        
        logger.info(f"Gmail subject line found at ({candidates[0]['center_x']}, {candidates[0]['center_y']})")
        return candidates[0]
    
    @staticmethod
    def find_compose_body(input_boxes, screenshot, screen_size):
        """
        Find Gmail compose message body
        
        Strategy:
        - Large text area in compose window
        - Below subject line
        - Tallest input box
        """
        candidates = []
        for box in input_boxes:
            # Message body is tall
            if box['height'] >= GmailProfile.SIZES['message_body_min_height']:
                if box['width'] >= 400:
                    candidates.append(box)
        
        if not candidates:
            logger.warning("No Gmail message body candidates found")
            # Fallback: largest input box
            if input_boxes:
                candidates = [max(input_boxes, key=lambda b: b['area'])]
            else:
                return None
        
        # Return the largest one
        candidates.sort(key=lambda b: b['area'], reverse=True)
        
        logger.info(f"Gmail message body found at ({candidates[0]['center_x']}, {candidates[0]['center_y']})")
        return candidates[0]
    
    @staticmethod
    def find_send_button(buttons, screenshot, compose_body):
        """
        Find Gmail send button
        
        Strategy:
        - Blue button with "Send" text
        - Bottom-left of compose window
        - Below message body
        """
        if not compose_body:
            return None
        
        candidates = []
        for btn in buttons:
            # Should be below the compose body
            if btn['center_y'] <= compose_body['y']:
                continue
            
            # Should be in similar horizontal range
            horizontal_overlap = (
                btn['center_x'] >= compose_body['x'] - 100 and
                btn['center_x'] <= compose_body['x'] + compose_body['width'] + 100
            )
            
            if horizontal_overlap:
                candidates.append(btn)
        
        if not candidates:
            logger.warning("No Gmail send button candidates found")
            return None
        
        # Return the leftmost one (Send button is usually first)
        candidates.sort(key=lambda b: b['center_x'])
        
        logger.info(f"Gmail send button found at ({candidates[0]['center_x']}, {candidates[0]['center_y']})")
        return candidates[0]
    
    @staticmethod
    def verify_gmail_active(screenshot):
        """
        Verify Gmail is the active window
        
        Checks for:
        - Gmail red/white color scheme
        - Expected layout
        """
        import cv2
        
        # Gmail has distinctive red "Compose" button in top-left
        # Check left side of screen for red
        left_section = screenshot[:200, :300]
        
        # Convert to HSV
        hsv = cv2.cvtColor(left_section, cv2.COLOR_BGR2HSV)
        
        # Look for red
        lower_red1 = np.array([0, 100, 100])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 100, 100])
        upper_red2 = np.array([180, 255, 255])
        
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        mask = mask1 + mask2
        
        red_pixels = np.sum(mask > 0)
        
        if red_pixels > 100:
            logger.info("✓ Gmail appears to be active")
            return True
        else:
            logger.warning("✗ Gmail may not be active")
            return False
    
    @staticmethod
    def verify_compose_open(screenshot):
        """
        Check if compose window is open
        
        Returns:
        - True if compose window detected
        - False otherwise
        """
        # Compose window typically appears as a floating box in bottom-right
        # Look for a distinct rectangular region
        
        # This is a simplified check - could be enhanced
        # For now, if we can find large input boxes, assume compose is open
        from ui_detector import get_detector
        detector = get_detector()
        
        input_boxes = detector.vision.detect_input_boxes(screenshot)
        
        # If we have input boxes, compose might be open
        if input_boxes:
            logger.info("Compose window appears to be open")
            return True
        else:
            logger.warning("Compose window may not be open")
            return False
