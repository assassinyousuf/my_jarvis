"""
Facebook Messenger UI Profile
Detection patterns and strategies for Messenger (web and desktop)
"""

import logging
from typing import Dict, Optional
import numpy as np

logger = logging.getLogger(__name__)


class MessengerProfile:
    """
    Facebook Messenger-specific UI detection
    """
    
    NAME = "messenger"
    
    # Color profiles (BGR format for OpenCV)
    COLORS = {
        'blue_primary': ([100, 100, 100], [130, 255, 255]),  # HSV range for Messenger blue
        'send_button': ([100, 150, 200], [140, 200, 255]),   # Send button blue
    }
    
    # UI Layout expectations
    LAYOUT = {
        'search_box_position': 'top-left',        # Contact search is top-left
        'message_input_position': 'bottom',        # Message input at bottom
        'send_button_position': 'bottom-right',    # Send button to right of input
        'contact_list_position': 'left-panel',     # Contact list on left side
    }
    
    # Size expectations (pixels)
    SIZES = {
        'message_input_min_width': 300,
        'message_input_max_width': 800,
        'message_input_min_height': 30,
        'message_input_max_height': 80,
        'send_button_size': (40, 40),
    }
    
    @staticmethod
    def find_message_input(input_boxes, screenshot, screen_size):
        """
        Find Messenger message input box
        
        Strategy:
        - Look in bottom 40% of screen
        - Find large horizontal input
        - Should have "Aa" placeholder or similar
        """
        screen_width, screen_height = screen_size
        bottom_threshold = screen_height * 0.6
        
        # Filter boxes in bottom area
        candidates = []
        for box in input_boxes:
            # Must be in bottom area
            if box['y'] < bottom_threshold:
                continue
            
            # Size check
            if (MessengerProfile.SIZES['message_input_min_width'] <= box['width'] <= 
                MessengerProfile.SIZES['message_input_max_width']):
                if (MessengerProfile.SIZES['message_input_min_height'] <= box['height'] <= 
                    MessengerProfile.SIZES['message_input_max_height']):
                    candidates.append(box)
        
        if not candidates:
            logger.warning("No Messenger message input candidates found")
            return None
        
        # Return the lowest one (most likely the active chat input)
        candidates.sort(key=lambda b: b['y'], reverse=True)
        
        logger.info(f"Messenger input found at ({candidates[0]['center_x']}, {candidates[0]['center_y']})")
        return candidates[0]
    
    @staticmethod
    def find_search_box(input_boxes, screenshot, screen_size):
        """
        Find Messenger contact search box
        
        Strategy:
        - Look in top-left area
        - Smaller than message input
        - Near the chat list
        """
        screen_width, screen_height = screen_size
        top_threshold = screen_height * 0.2
        left_threshold = screen_width * 0.3
        
        candidates = []
        for box in input_boxes:
            # Must be in top-left
            if box['y'] > top_threshold or box['x'] > left_threshold:
                continue
            
            # Should be smaller than message input
            if box['width'] < MessengerProfile.SIZES['message_input_min_width']:
                candidates.append(box)
        
        if not candidates:
            logger.warning("No Messenger search box candidates found")
            return None
        
        # Return the highest one
        candidates.sort(key=lambda b: b['y'])
        
        logger.info(f"Messenger search found at ({candidates[0]['center_x']}, {candidates[0]['center_y']})")
        return candidates[0]
    
    @staticmethod
    def find_send_button(buttons, screenshot, message_input):
        """
        Find Messenger send button
        
        Strategy:
        - Blue circular button
        - To the right of message input
        - At same height as input
        """
        if not message_input:
            return None
        
        candidates = []
        for btn in buttons:
            # Must be to the right of input
            if btn['center_x'] <= message_input['x'] + message_input['width']:
                continue
            
            # Should be at roughly same height
            height_diff = abs(btn['center_y'] - message_input['center_y'])
            if height_diff > 50:
                continue
            
            candidates.append(btn)
        
        if not candidates:
            logger.warning("No Messenger send button candidates found")
            return None
        
        # Return the closest one to the input
        candidates.sort(key=lambda b: abs(b['center_x'] - (message_input['x'] + message_input['width'])))
        
        logger.info(f"Messenger send button found at ({candidates[0]['center_x']}, {candidates[0]['center_y']})")
        return candidates[0]
    
    @staticmethod
    def verify_messenger_active(screenshot):
        """
        Verify Messenger is the active window
        
        Checks for:
        - Messenger blue color scheme
        - Expected layout
        """
        # Simple check: look for Messenger blue in top area
        import cv2
        
        # Get top portion of screen
        top_section = screenshot[:100, :]
        
        # Convert to HSV
        hsv = cv2.cvtColor(top_section, cv2.COLOR_BGR2HSV)
        
        # Look for Messenger blue
        lower, upper = MessengerProfile.COLORS['blue_primary']
        mask = cv2.inRange(hsv, np.array(lower), np.array(upper))
        
        # If we find blue pixels, Messenger is likely active
        blue_pixels = np.sum(mask > 0)
        
        if blue_pixels > 100:
            logger.info("✓ Messenger appears to be active")
            return True
        else:
            logger.warning("✗ Messenger may not be active")
            return False
