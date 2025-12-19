"""
Enhanced Vision Module
Grid overlay + better element detection + OCR confirmation
"""

import cv2
import numpy as np
from screen_vision import ScreenVision
import logging
from typing import Tuple, List, Dict, Optional
try:
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

logger = logging.getLogger(__name__)


class EnhancedVision(ScreenVision):
    """Enhanced vision with grid overlay and better detection"""
    
    def __init__(self, grid_size: int = 8, **kwargs):
        super().__init__(**kwargs)
        self.grid_size = grid_size
        self.grid_zones = self._create_grid_zones()
    
    def _create_grid_zones(self) -> Dict[str, Tuple[int, int, int, int]]:
        """Create grid zones for easier targeting"""
        import pyautogui
        width, height = pyautogui.size()
        
        zone_width = width // self.grid_size
        zone_height = height // self.grid_size
        
        zones = {}
        for row in range(self.grid_size):
            for col in range(self.grid_size):
                zone_name = f"{chr(65 + row)}{col + 1}"  # A1, A2, B1, etc.
                x = col * zone_width
                y = row * zone_height
                zones[zone_name] = (x, y, zone_width, zone_height)
        
        return zones
    
    def get_zone_center(self, zone_name: str) -> Optional[Tuple[int, int]]:
        """Get center coordinates of a grid zone"""
        if zone_name not in self.grid_zones:
            return None
        
        x, y, w, h = self.grid_zones[zone_name]
        return (x + w // 2, y + h // 2)
    
    def draw_grid_overlay(self, image: np.ndarray) -> np.ndarray:
        """Draw grid overlay on image for visualization"""
        img_copy = image.copy()
        height, width = img_copy.shape[:2]
        
        zone_width = width // self.grid_size
        zone_height = height // self.grid_size
        
        # Draw vertical lines
        for i in range(1, self.grid_size):
            x = i * zone_width
            cv2.line(img_copy, (x, 0), (x, height), (0, 255, 0), 1)
        
        # Draw horizontal lines
        for i in range(1, self.grid_size):
            y = i * zone_height
            cv2.line(img_copy, (0, y), (width, y), (0, 255, 0), 1)
        
        # Add labels
        for zone_name, (x, y, w, h) in self.grid_zones.items():
            cx, cy = x + w // 2, y + h // 2
            cv2.putText(img_copy, zone_name, (cx - 15, cy), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        
        return img_copy
    
    def find_text_on_screen(self, target_text: str, screenshot: Optional[np.ndarray] = None) -> List[Tuple[int, int]]:
        """Find text on screen using OCR"""
        if not OCR_AVAILABLE:
            logger.warning("OCR not available")
            return []
        
        if screenshot is None:
            screenshot = self.capture_screen()
            if screenshot is None:
                return []
        
        try:
            # Convert to grayscale for better OCR
            gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
            
            # Use pytesseract to get text with bounding boxes
            data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
            
            matches = []
            target_lower = target_text.lower()
            
            for i, text in enumerate(data['text']):
                if text.lower().strip() and target_lower in text.lower():
                    x = data['left'][i]
                    y = data['top'][i]
                    w = data['width'][i]
                    h = data['height'][i]
                    
                    # Return center of text
                    matches.append((x + w // 2, y + h // 2))
                    logger.info(f"Found text '{text}' at ({x + w // 2}, {y + h // 2})")
            
            return matches
        
        except Exception as e:
            logger.error(f"OCR error: {e}")
            return []
    
    def verify_text_at_location(self, x: int, y: int, expected_text: str, region_size: int = 100) -> bool:
        """Verify that expected text is at location"""
        if not OCR_AVAILABLE:
            logger.warning("OCR not available")
            return False
        
        try:
            screenshot = self.capture_screen()
            if screenshot is None:
                return False
            
            # Extract region around location
            x1 = max(0, x - region_size // 2)
            y1 = max(0, y - region_size // 2)
            x2 = min(screenshot.shape[1], x + region_size // 2)
            y2 = min(screenshot.shape[0], y + region_size // 2)
            
            region = screenshot[y1:y2, x1:x2]
            
            # Convert to grayscale
            gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
            
            # OCR
            text = pytesseract.image_to_string(gray).strip()
            
            # Check if expected text is in detected text
            match = expected_text.lower() in text.lower()
            
            if match:
                logger.info(f"✓ Verified text '{expected_text}' at ({x}, {y})")
            else:
                logger.warning(f"✗ Expected '{expected_text}' but found '{text}' at ({x}, {y})")
            
            return match
        
        except Exception as e:
            logger.error(f"Text verification error: {e}")
            return False
    
    def find_element_by_color(self, color_range: Tuple[Tuple[int, int, int], Tuple[int, int, int]], 
                             min_area: int = 100) -> List[Tuple[int, int, int, int]]:
        """Find elements by color range (useful for buttons, UI elements)"""
        try:
            screenshot = self.capture_screen()
            if screenshot is None:
                return []
            
            # Convert to HSV for better color detection
            hsv = cv2.cvtColor(screenshot, cv2.COLOR_BGR2HSV)
            
            # Create mask for color range
            lower_bound, upper_bound = color_range
            mask = cv2.inRange(hsv, np.array(lower_bound), np.array(upper_bound))
            
            # Find contours
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Filter by area and get bounding boxes
            elements = []
            for contour in contours:
                area = cv2.contourArea(contour)
                if area >= min_area:
                    x, y, w, h = cv2.boundingRect(contour)
                    elements.append((x, y, w, h))
            
            logger.info(f"Found {len(elements)} elements matching color range")
            return elements
        
        except Exception as e:
            logger.error(f"Color detection error: {e}")
            return []


# Global instance
_enhanced_vision_instance = None


def get_enhanced_vision() -> EnhancedVision:
    """Get global enhanced vision instance"""
    global _enhanced_vision_instance
    if _enhanced_vision_instance is None:
        _enhanced_vision_instance = EnhancedVision()
    return _enhanced_vision_instance


if __name__ == "__main__":
    # Test
    logging.basicConfig(level=logging.INFO)
    
    vision = EnhancedVision()
    
    # Capture with grid
    screenshot = vision.capture_screen()
    if screenshot is not None:
        grid_img = vision.draw_grid_overlay(screenshot)
        cv2.imwrite("screen_with_grid.png", grid_img)
        print("Grid overlay saved to screen_with_grid.png")
    
    # Test zone center
    center = vision.get_zone_center("D4")
    print(f"Center of zone D4: {center}")
