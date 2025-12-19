"""
UI Element Detector
High-level interface for finding specific UI elements on screen
"""

import logging
from typing import Optional, List, Dict, Tuple
from screen_vision import get_vision
import cv2
import numpy as np

logger = logging.getLogger(__name__)


class UIDetector:
    """
    High-level UI element detection system
    Provides methods to find specific UI components
    """
    
    def __init__(self):
        self.vision = get_vision()
    
    def find_message_input(self, app_name: str = "generic") -> Optional[Dict]:
        """
        Find the message input box for a specific app
        
        Args:
            app_name: App to search for (messenger, whatsapp, gmail, generic)
        
        Returns:
            Dictionary with input box coordinates or None
        """
        logger.info(f"Searching for message input box ({app_name})...")
        
        # Capture screen
        screenshot = self.vision.capture_screen()
        if screenshot is None:
            logger.error("Failed to capture screen")
            return None
        
        # Detect all input boxes
        input_boxes = self.vision.detect_input_boxes(screenshot)
        
        if not input_boxes:
            logger.warning("No input boxes detected")
            return None
        
        # Use app-specific logic to find the right one
        if app_name == "messenger":
            return self._find_messenger_input(input_boxes, screenshot)
        elif app_name == "whatsapp":
            return self._find_whatsapp_input(input_boxes, screenshot)
        elif app_name == "gmail":
            return self._find_gmail_input(input_boxes, screenshot)
        else:
            # Generic: return the largest input box near bottom of screen
            return self._find_generic_input(input_boxes, screenshot)
    
    def find_send_button(self, near_input: Optional[Dict] = None) -> Optional[Dict]:
        """
        Find the send button, optionally near a specific input box
        
        Args:
            near_input: Input box to search near (optional)
        
        Returns:
            Dictionary with button coordinates or None
        """
        logger.info("Searching for send button...")
        
        # Capture screen
        screenshot = self.vision.capture_screen()
        if screenshot is None:
            return None
        
        # Detect buttons
        buttons = self.vision.detect_buttons(screenshot)
        
        if not buttons:
            logger.warning("No buttons detected")
            return None
        
        # If we have an input box, find button near it (to the right)
        if near_input:
            best_button = None
            min_distance = float('inf')
            
            for btn in buttons:
                # Button should be to the right and roughly at same height
                if btn['center_x'] > near_input['center_x']:
                    # Calculate distance
                    dx = btn['center_x'] - (near_input['x'] + near_input['width'])
                    dy = abs(btn['center_y'] - near_input['center_y'])
                    distance = dx + dy * 2  # Prioritize horizontal alignment
                    
                    if distance < min_distance:
                        min_distance = distance
                        best_button = btn
            
            if best_button:
                logger.info(f"Found send button near input at ({best_button['center_x']}, {best_button['center_y']})")
                return best_button
        
        # Fallback: return first detected button
        if buttons:
            logger.info(f"Using fallback button at ({buttons[0]['center_x']}, {buttons[0]['center_y']})")
            return buttons[0]
        
        return None
    
    def find_search_box(self) -> Optional[Dict]:
        """
        Find the search/contact search box
        
        Returns:
            Dictionary with search box coordinates or None
        """
        logger.info("Searching for search box...")
        
        screenshot = self.vision.capture_screen()
        if screenshot is None:
            return None
        
        input_boxes = self.vision.detect_input_boxes(screenshot)
        
        if not input_boxes:
            return None
        
        # Search box is typically:
        # - Near top of screen
        # - Smaller than message input
        # - Wide but not too tall
        
        screen_width, screen_height = self.vision.get_screen_size()
        top_quarter = screen_height // 4
        
        search_candidates = []
        
        for box in input_boxes:
            # Must be in top quarter of screen
            if box['y'] < top_quarter:
                # Smaller than typical message input
                if box['height'] < 60:
                    search_candidates.append(box)
        
        if search_candidates:
            # Return the highest one (most likely to be search)
            search_candidates.sort(key=lambda b: b['y'])
            logger.info(f"Found search box at ({search_candidates[0]['center_x']}, {search_candidates[0]['center_y']})")
            return search_candidates[0]
        
        logger.warning("No search box found")
        return None
    
    def _find_messenger_input(self, input_boxes: List[Dict], screenshot: np.ndarray) -> Optional[Dict]:
        """
        Find Messenger-specific message input box
        
        Messenger characteristics:
        - Large input box at bottom of chat area
        - Usually has placeholder text "Aa"
        - Blue send button nearby
        """
        screen_width, screen_height = self.vision.get_screen_size()
        
        # Filter boxes in bottom half of screen
        bottom_boxes = [b for b in input_boxes if b['y'] > screen_height // 2]
        
        if bottom_boxes:
            # Return the largest one
            bottom_boxes.sort(key=lambda b: b['area'], reverse=True)
            logger.info(f"Found Messenger input at ({bottom_boxes[0]['center_x']}, {bottom_boxes[0]['center_y']})")
            return bottom_boxes[0]
        
        # Fallback: largest box overall
        if input_boxes:
            return input_boxes[0]
        
        return None
    
    def _find_whatsapp_input(self, input_boxes: List[Dict], screenshot: np.ndarray) -> Optional[Dict]:
        """
        Find WhatsApp Web-specific message input box
        
        WhatsApp characteristics:
        - Large input at bottom
        - Usually has "Type a message" placeholder
        - Green send button nearby
        """
        screen_width, screen_height = self.vision.get_screen_size()
        
        # Very bottom of screen
        bottom_boxes = [b for b in input_boxes if b['y'] > screen_height * 0.7]
        
        if bottom_boxes:
            # Return the widest one
            bottom_boxes.sort(key=lambda b: b['width'], reverse=True)
            logger.info(f"Found WhatsApp input at ({bottom_boxes[0]['center_x']}, {bottom_boxes[0]['center_y']})")
            return bottom_boxes[0]
        
        if input_boxes:
            return input_boxes[0]
        
        return None
    
    def _find_gmail_input(self, input_boxes: List[Dict], screenshot: np.ndarray) -> Optional[Dict]:
        """
        Find Gmail compose input box
        
        Gmail characteristics:
        - Compose window with subject line above body
        - Body is large text area
        """
        # Return largest input box (likely the compose body)
        if input_boxes:
            logger.info(f"Found Gmail input at ({input_boxes[0]['center_x']}, {input_boxes[0]['center_y']})")
            return input_boxes[0]
        
        return None
    
    def _find_generic_input(self, input_boxes: List[Dict], screenshot: np.ndarray) -> Optional[Dict]:
        """
        Generic input box finder
        Returns largest box in bottom half of screen
        """
        screen_width, screen_height = self.vision.get_screen_size()
        
        # Prefer bottom half
        bottom_boxes = [b for b in input_boxes if b['y'] > screen_height // 2]
        
        if bottom_boxes:
            logger.info(f"Found generic input at ({bottom_boxes[0]['center_x']}, {bottom_boxes[0]['center_y']})")
            return bottom_boxes[0]
        
        # Fallback: any box
        if input_boxes:
            logger.info(f"Found fallback input at ({input_boxes[0]['center_x']}, {input_boxes[0]['center_y']})")
            return input_boxes[0]
        
        return None
    
    def verify_element_visible(self, element: Dict) -> bool:
        """
        Verify an element is still visible on screen
        
        Args:
            element: Element dictionary with coordinates
        
        Returns:
            True if element is still visible
        """
        # Take new screenshot
        screenshot = self.vision.capture_screen()
        if screenshot is None:
            return False
        
        # Extract region where element should be
        x, y, w, h = element['x'], element['y'], element['width'], element['height']
        
        # Make sure coordinates are within bounds
        screen_width, screen_height = self.vision.get_screen_size()
        
        if x < 0 or y < 0 or x + w > screen_width or y + h > screen_height:
            logger.warning(f"Element coordinates out of bounds")
            return False
        
        # Element exists if region has content
        region = screenshot[y:y+h, x:x+w]
        
        # Check if region is not all black or white
        mean_color = np.mean(region)
        
        if 10 < mean_color < 245:  # Not pure black or white
            logger.info("✓ Element verified visible")
            return True
        else:
            logger.warning("✗ Element not visible (blank region)")
            return False
    
    def find_contact_in_list(self, contact_name: str) -> Optional[Dict]:
        """
        Find a contact name in the chat/contact list using OCR
        
        Args:
            contact_name: Name to search for
        
        Returns:
            Dictionary with contact location or None
        """
        logger.info(f"Searching for contact: {contact_name}")
        
        screenshot = self.vision.capture_screen()
        if screenshot is None:
            return None
        
        # Use OCR to find text
        matches = self.vision.find_text_on_screen(contact_name, screenshot)
        
        if matches:
            # Return first match (most likely correct one)
            x, y, w, h = matches[0]
            contact = {
                'x': x,
                'y': y,
                'width': w,
                'height': h,
                'center_x': x + w // 2,
                'center_y': y + h // 2
            }
            logger.info(f"Found contact at ({contact['center_x']}, {contact['center_y']})")
            return contact
        
        logger.warning(f"Contact '{contact_name}' not found on screen")
        return None


# Singleton instance
_detector_instance = None

def get_detector() -> UIDetector:
    """Get singleton detector instance"""
    global _detector_instance
    if _detector_instance is None:
        _detector_instance = UIDetector()
    return _detector_instance
