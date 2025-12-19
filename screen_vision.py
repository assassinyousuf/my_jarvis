"""
Screen Vision Module
Real-time screen capture and computer vision for UI element detection
"""

import mss
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Optional, Tuple, List, Dict
from datetime import datetime
import os

logger = logging.getLogger(__name__)


class ScreenVision:
    """
    Computer vision system for real-time screen analysis
    Captures screen, detects UI elements, returns pixel coordinates
    """
    
    def __init__(self, debug_mode: bool = True):
        self.debug_mode = debug_mode
        self.sct = mss.mss()
        self.last_screenshot = None
        self.last_screenshot_time = None
        
        # Detect Windows display scaling
        self.scale_factor = 1.0
        try:
            import ctypes
            user32 = ctypes.windll.user32
            # Get DPI scaling
            dc = user32.GetDC(0)
            dpi = ctypes.windll.gdi32.GetDeviceCaps(dc, 88)  # LOGPIXELSX
            user32.ReleaseDC(0, dc)
            self.scale_factor = dpi / 96.0  # 96 DPI = 100% scaling
            if self.scale_factor != 1.0:
                logger.info(f"Display scaling detected: {self.scale_factor*100:.0f}% ({dpi} DPI)")
        except Exception as e:
            logger.warning(f"Could not detect display scaling: {e}")
        
        # Create debug directory for screenshots
        if self.debug_mode:
            self.debug_dir = "vision_debug"
            os.makedirs(self.debug_dir, exist_ok=True)
            logger.info(f"Vision debug mode enabled. Screenshots will be saved to: {self.debug_dir}")
    
    def capture_screen(self, monitor: Optional[int] = None) -> np.ndarray:
        """
        Capture the screen as a numpy array
        
        Args:
            monitor: Monitor number (None = primary monitor)
        
        Returns:
            numpy array (BGR format for OpenCV)
        """
        try:
            # Get the monitor to capture (default: primary)
            if monitor is None:
                monitor = 1  # Primary monitor in mss
            
            # Reinitialize mss if needed (fixes threading issues)
            try:
                screenshot = self.sct.grab(self.sct.monitors[monitor])
            except Exception as reinit_error:
                logger.warning(f"MSS error, reinitializing: {reinit_error}")
                self.sct = mss.mss()
                screenshot = self.sct.grab(self.sct.monitors[monitor])
            
            # Convert to numpy array
            img = np.array(screenshot)
            
            # Convert from BGRA to BGR (remove alpha channel)
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
            
            # Store for later use
            self.last_screenshot = img
            self.last_screenshot_time = datetime.now()
            
            # Save debug screenshot
            if self.debug_mode:
                self._save_debug_screenshot(img, "capture")
            
            logger.info(f"Screen captured: {img.shape[1]}x{img.shape[0]}")
            return img
            
        except Exception as e:
            logger.error(f"Failed to capture screen: {e}")
            # Try one more time with fresh mss instance
            try:
                logger.info("Attempting screen capture with new MSS instance...")
                self.sct = mss.mss()
                screenshot = self.sct.grab(self.sct.monitors[monitor if monitor else 1])
                img = np.array(screenshot)
                img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
                logger.info("✓ Screen capture successful on retry")
                return img
            except Exception as retry_error:
                logger.error(f"Screen capture retry failed: {retry_error}")
                return None
    
    def capture_window_region(self, x: int, y: int, width: int, height: int) -> np.ndarray:
        """
        Capture a specific region of the screen
        
        Args:
            x, y: Top-left corner coordinates
            width, height: Region dimensions
        
        Returns:
            numpy array of the region
        """
        try:
            # Define the region
            region = {
                'top': y,
                'left': x,
                'width': width,
                'height': height
            }
            
            # Capture the region
            screenshot = self.sct.grab(region)
            
            # Convert to numpy array (BGR)
            img = np.array(screenshot)
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
            
            logger.info(f"Region captured: ({x}, {y}) {width}x{height}")
            return img
            
        except Exception as e:
            logger.error(f"Failed to capture region: {e}")
            return None
    
    def find_text_on_screen(self, text: str, screenshot: Optional[np.ndarray] = None) -> List[Tuple[int, int, int, int]]:
        """
        Find text on screen using OCR (pytesseract)
        
        Args:
            text: Text to search for
            screenshot: Optional screenshot (uses last if None)
        
        Returns:
            List of bounding boxes (x, y, w, h) where text was found
        """
        try:
            import pytesseract
            
            if screenshot is None:
                if self.last_screenshot is None:
                    screenshot = self.capture_screen()
                else:
                    screenshot = self.last_screenshot
            
            # Convert to grayscale for better OCR
            gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
            
            # Apply thresholding for better text detection
            _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
            
            # Use pytesseract to get detailed data
            data = pytesseract.image_to_data(thresh, output_type=pytesseract.Output.DICT)
            
            # Find matching text
            matches = []
            text_lower = text.lower()
            
            for i, word in enumerate(data['text']):
                if word and text_lower in word.lower():
                    x = data['left'][i]
                    y = data['top'][i]
                    w = data['width'][i]
                    h = data['height'][i]
                    matches.append((x, y, w, h))
                    logger.info(f"Found text '{text}' at ({x}, {y}) {w}x{h}")
            
            return matches
            
        except ImportError:
            logger.warning("pytesseract not available. Install: pip install pytesseract")
            return []
        except Exception as e:
            logger.error(f"OCR error: {e}")
            return []
    
    def detect_input_boxes(self, screenshot: Optional[np.ndarray] = None) -> List[Dict]:
        """
        Detect input boxes on screen using edge detection and contours
        
        Args:
            screenshot: Optional screenshot (uses last if None)
        
        Returns:
            List of detected input boxes with properties
        """
        if screenshot is None:
            if self.last_screenshot is None:
                screenshot = self.capture_screen()
            else:
                screenshot = self.last_screenshot
        
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
            
            # Apply Gaussian blur to reduce noise
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            
            # Edge detection
            edges = cv2.Canny(blurred, 50, 150)
            
            # Find contours
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Filter contours that look like input boxes
            input_boxes = []
            
            for contour in contours:
                # Get bounding rectangle
                x, y, w, h = cv2.boundingRect(contour)
                
                # Filter by size and aspect ratio
                # Input boxes are typically wide and not too tall
                if w > 100 and h > 20 and h < 100 and w > h * 2:
                    # Calculate center point
                    center_x = x + w // 2
                    center_y = y + h // 2
                    
                    input_box = {
                        'x': x,
                        'y': y,
                        'width': w,
                        'height': h,
                        'center_x': center_x,
                        'center_y': center_y,
                        'area': w * h
                    }
                    input_boxes.append(input_box)
            
            # Sort by area (larger boxes first)
            input_boxes.sort(key=lambda b: b['area'], reverse=True)
            
            # Debug: Draw bounding boxes
            if self.debug_mode and input_boxes:
                debug_img = screenshot.copy()
                for box in input_boxes:
                    cv2.rectangle(
                        debug_img,
                        (box['x'], box['y']),
                        (box['x'] + box['width'], box['y'] + box['height']),
                        (0, 255, 0),
                        2
                    )
                self._save_debug_screenshot(debug_img, "input_boxes")
            
            logger.info(f"Detected {len(input_boxes)} potential input boxes")
            return input_boxes
            
        except Exception as e:
            logger.error(f"Failed to detect input boxes: {e}")
            return []
    
    def detect_buttons(self, screenshot: Optional[np.ndarray] = None) -> List[Dict]:
        """
        Detect buttons on screen using color detection and shape analysis
        
        Args:
            screenshot: Optional screenshot (uses last if None)
        
        Returns:
            List of detected buttons with properties
        """
        if screenshot is None:
            if self.last_screenshot is None:
                screenshot = self.capture_screen()
            else:
                screenshot = self.last_screenshot
        
        try:
            # Convert to HSV for better color detection
            hsv = cv2.cvtColor(screenshot, cv2.COLOR_BGR2HSV)
            
            # Detect blue buttons (common for send/submit)
            lower_blue = np.array([100, 100, 100])
            upper_blue = np.array([130, 255, 255])
            blue_mask = cv2.inRange(hsv, lower_blue, upper_blue)
            
            # Find contours in the mask
            contours, _ = cv2.findContours(blue_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            buttons = []
            
            for contour in contours:
                # Get bounding rectangle
                x, y, w, h = cv2.boundingRect(contour)
                
                # Filter by size (buttons are typically small to medium)
                if 30 < w < 200 and 20 < h < 80:
                    center_x = x + w // 2
                    center_y = y + h // 2
                    
                    button = {
                        'x': x,
                        'y': y,
                        'width': w,
                        'height': h,
                        'center_x': center_x,
                        'center_y': center_y,
                        'color': 'blue'
                    }
                    buttons.append(button)
            
            # Debug: Draw bounding boxes
            if self.debug_mode and buttons:
                debug_img = screenshot.copy()
                for btn in buttons:
                    cv2.rectangle(
                        debug_img,
                        (btn['x'], btn['y']),
                        (btn['x'] + btn['width'], btn['y'] + btn['height']),
                        (255, 0, 0),
                        2
                    )
                self._save_debug_screenshot(debug_img, "buttons")
            
            logger.info(f"Detected {len(buttons)} potential buttons")
            return buttons
            
        except Exception as e:
            logger.error(f"Failed to detect buttons: {e}")
            return []
    
    def verify_cursor_in_box(self, cursor_x: int, cursor_y: int, box: Dict) -> bool:
        """
        Verify cursor is inside a detected box
        
        Args:
            cursor_x, cursor_y: Cursor coordinates (scaled/actual screen coordinates)
            box: Box dictionary with x, y, width, height (from vision system)
        
        Returns:
            True if cursor is inside box
        """
        # Scale cursor coordinates UP to match vision coordinates
        # Vision captures at high DPI (e.g., 2400x1350 for 125% scaling)
        # Cursor is at system coordinates (e.g., 1920x1080 equivalent)
        scaled_cursor_x = int(cursor_x * self.scale_factor)
        scaled_cursor_y = int(cursor_y * self.scale_factor)
        
        in_box = (
            box['x'] <= scaled_cursor_x <= box['x'] + box['width'] and
            box['y'] <= scaled_cursor_y <= box['y'] + box['height']
        )
        
        if in_box:
            logger.info(f"✓ Cursor verified inside box at ({cursor_x}, {cursor_y}) [scaled: ({scaled_cursor_x}, {scaled_cursor_y})]")
        else:
            logger.warning(f"✗ Cursor NOT in box. Expected: ({box['x']}, {box['y']}) {box['width']}x{box['height']}, Got: ({scaled_cursor_x}, {scaled_cursor_y}) [actual: ({cursor_x}, {cursor_y})]")
        
        return in_box
    
    def _save_debug_screenshot(self, img: np.ndarray, label: str):
        """Save debug screenshot with timestamp"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            filename = f"{self.debug_dir}/{timestamp}_{label}.png"
            cv2.imwrite(filename, img)
            logger.debug(f"Debug screenshot saved: {filename}")
        except Exception as e:
            logger.error(f"Failed to save debug screenshot: {e}")
    
    def get_screen_size(self) -> Tuple[int, int]:
        """Get primary screen dimensions"""
        monitor = self.sct.monitors[1]  # Primary monitor
        return (monitor['width'], monitor['height'])
    
    def get_scale_factor(self) -> float:
        """Get display scaling factor"""
        return self.scale_factor
    
    def cleanup(self):
        """Cleanup resources"""
        try:
            self.sct.close()
            logger.info("Screen vision cleanup complete")
        except:
            pass


# Singleton instance
_vision_instance = None

def get_vision() -> ScreenVision:
    """Get singleton vision instance"""
    global _vision_instance
    if _vision_instance is None:
        _vision_instance = ScreenVision(debug_mode=True)
    return _vision_instance
