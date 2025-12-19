"""
WhatsApp Web UI Profile
Detection patterns and strategies for WhatsApp Web
"""

import logging
from typing import Dict, Optional
import numpy as np

logger = logging.getLogger(__name__)


class WhatsAppProfile:
    """
    WhatsApp Web-specific UI detection
    """
    
    NAME = "whatsapp"
    
    # Color profiles (BGR format for OpenCV)
    COLORS = {
        'green_primary': ([35, 100, 100], [85, 255, 255]),   # HSV range for WhatsApp green
        'send_button': ([80, 150, 100], [100, 255, 200]),    # Send button green/teal
        'dark_bg': ([0, 0, 30], [180, 50, 60]),              # Dark background
    }
    
    # UI Layout expectations
    LAYOUT = {
        'search_box_position': 'top-left',
        'message_input_position': 'bottom',
        'send_button_position': 'bottom-right',
        'contact_list_position': 'left-panel',
        'chat_header_position': 'top',
    }
    
    # Size expectations (pixels)
    SIZES = {
        'message_input_min_width': 400,
        'message_input_max_width': 900,
        'message_input_min_height': 40,
        'message_input_max_height': 100,
        'send_button_size': (45, 45),
    }
    
    @staticmethod
    def find_message_input(input_boxes, screenshot, screen_size):
        """
        Find WhatsApp Web message input box
        
        Strategy:
        - Look at very bottom of screen (90%+)
        - Very wide input box
        - Has "Type a message" placeholder
        """
        screen_width, screen_height = screen_size
        bottom_threshold = screen_height * 0.75
        
        candidates = []
        for box in input_boxes:
            # Must be very low on screen
            if box['y'] < bottom_threshold:
                continue
            
            # Size check - WhatsApp input is typically very wide
            if box['width'] >= WhatsAppProfile.SIZES['message_input_min_width']:
                if (WhatsAppProfile.SIZES['message_input_min_height'] <= box['height'] <= 
                    WhatsAppProfile.SIZES['message_input_max_height']):
                    candidates.append(box)
        
        if not candidates:
            logger.warning("No WhatsApp message input candidates found")
            return None
        
        # Return the widest one (WhatsApp input is very wide)
        candidates.sort(key=lambda b: b['width'], reverse=True)
        
        logger.info(f"WhatsApp input found at ({candidates[0]['center_x']}, {candidates[0]['center_y']})")
        return candidates[0]
    
    @staticmethod
    def find_search_box(input_boxes, screenshot, screen_size):
        """
        Find WhatsApp contact search box
        
        Strategy:
        - Top-left area, in the contacts panel
        - Smaller than message input
        - Has search icon nearby
        """
        screen_width, screen_height = screen_size
        top_threshold = screen_height * 0.15
        left_threshold = screen_width * 0.35  # WhatsApp has wider left panel
        
        candidates = []
        for box in input_boxes:
            # Must be in top-left area
            if box['y'] > top_threshold or box['x'] > left_threshold:
                continue
            
            # Should be narrower than message input
            if box['width'] < WhatsAppProfile.SIZES['message_input_min_width']:
                candidates.append(box)
        
        if not candidates:
            logger.warning("No WhatsApp search box candidates found")
            return None
        
        # Return the highest one
        candidates.sort(key=lambda b: b['y'])
        
        logger.info(f"WhatsApp search found at ({candidates[0]['center_x']}, {candidates[0]['center_y']})")
        return candidates[0]
    
    @staticmethod
    def find_send_button(buttons, screenshot, message_input):
        """
        Find WhatsApp send button
        
        Strategy:
        - Green/teal circular button with paper plane icon
        - Far right of message input area
        - Same height as input
        """
        if not message_input:
            return None
        
        candidates = []
        for btn in buttons:
            # Must be to the right of input
            if btn['center_x'] <= message_input['x'] + message_input['width']:
                continue
            
            # Should be at same height
            height_diff = abs(btn['center_y'] - message_input['center_y'])
            if height_diff > 30:
                continue
            
            # Should be circular (width ≈ height)
            aspect_ratio = btn['width'] / max(btn['height'], 1)
            if 0.8 <= aspect_ratio <= 1.2:
                candidates.append(btn)
        
        if not candidates:
            logger.warning("No WhatsApp send button candidates found")
            return None
        
        # Return the rightmost one
        candidates.sort(key=lambda b: b['center_x'], reverse=True)
        
        logger.info(f"WhatsApp send button found at ({candidates[0]['center_x']}, {candidates[0]['center_y']})")
        return candidates[0]
    
    @staticmethod
    def find_contact_in_list(contact_name, screenshot, ocr_matches):
        """
        Find contact in WhatsApp contact list
        
        Strategy:
        - Contacts are in left panel
        - Listed vertically
        - Use OCR matches in left portion of screen
        """
        if not ocr_matches:
            return None
        
        import cv2
        screen_height, screen_width = screenshot.shape[:2]
        left_panel_width = screen_width * 0.35
        
        candidates = []
        for match in ocr_matches:
            x, y, w, h = match
            
            # Must be in left panel
            if x > left_panel_width:
                continue
            
            # Must be in reasonable position (not too high or low)
            if y < 100 or y > screen_height - 100:
                continue
            
            candidates.append({
                'x': x,
                'y': y,
                'width': w,
                'height': h,
                'center_x': x + w // 2,
                'center_y': y + h // 2
            })
        
        if not candidates:
            logger.warning(f"Contact '{contact_name}' not found in left panel")
            return None
        
        # Return first match (topmost)
        candidates.sort(key=lambda c: c['y'])
        
        logger.info(f"WhatsApp contact found at ({candidates[0]['center_x']}, {candidates[0]['center_y']})")
        return candidates[0]
    
    @staticmethod
    def verify_whatsapp_active(screenshot):
        """
        Verify WhatsApp Web is the active window
        
        Checks for:
        - WhatsApp green color
        - Dark background theme
        - Expected layout
        """
        import cv2
        
        # Get top portion of screen
        top_section = screenshot[:150, :]
        
        # Convert to HSV
        hsv = cv2.cvtColor(top_section, cv2.COLOR_BGR2HSV)
        
        # Look for WhatsApp green/teal
        lower, upper = WhatsAppProfile.COLORS['green_primary']
        mask = cv2.inRange(hsv, np.array(lower), np.array(upper))
        
        green_pixels = np.sum(mask > 0)
        
        if green_pixels > 50:
            logger.info("✓ WhatsApp Web appears to be active")
            return True
        else:
            logger.warning("✗ WhatsApp Web may not be active")
            return False
    
    @staticmethod
    def get_chat_state(screenshot):
        """
        Determine WhatsApp chat state
        
        Returns:
        - 'chat_open': A chat is open
        - 'no_chat': No chat selected
        - 'unknown': Cannot determine
        """
        import cv2
        
        # Check right side of screen for chat content
        screen_height, screen_width = screenshot.shape[:2]
        right_panel = screenshot[:, int(screen_width * 0.4):]
        
        # If right panel has content, a chat is open
        mean_color = np.mean(right_panel)
        
        if mean_color < 50:  # Very dark - no chat
            return 'no_chat'
        elif mean_color > 80:  # Has content - chat open
            return 'chat_open'
        else:
            return 'unknown'
