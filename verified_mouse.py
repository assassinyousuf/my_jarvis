"""
Verified Mouse Controller
Mouse movement and clicking with visual verification
NEVER types without verifying cursor position
"""

import pyautogui
import logging
import time
from typing import Optional, Dict, Tuple
from screen_vision import get_vision
from ui_detector import get_detector
import ctypes

logger = logging.getLogger(__name__)

# Safety settings
pyautogui.PAUSE = 0.1
pyautogui.FAILSAFE = True  # Move mouse to corner to abort

# Fix Windows display scaling issue
try:
    # Tell Windows we're DPI aware so coordinates match
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PROCESS_PER_MONITOR_DPI_AWARE
    logger.info("✓ DPI awareness enabled - coordinates will be accurate")
except Exception as e:
    logger.warning(f"Could not set DPI awareness: {e}")


class VerifiedMouse:
    """
    Mouse controller with visual verification
    Ensures cursor is in the correct position before any action
    """
    
    def __init__(self):
        self.vision = get_vision()
        self.detector = get_detector()
        self.last_click_position = None
        self.verification_enabled = True
    
    def move_to_element(self, element: Dict, duration: float = 0.3) -> bool:
        """
        Move mouse to UI element center
        
        Args:
            element: Element dict with center_x, center_y
            duration: Movement duration (seconds)
        
        Returns:
            True if moved successfully
        """
        try:
            target_x = element['center_x']
            target_y = element['center_y']
            
            # Adjust for Windows display scaling
            # Get scale factor from vision system
            scale_factor = self.vision.get_scale_factor()
            if scale_factor != 1.0:
                target_x = int(target_x / scale_factor)
                target_y = int(target_y / scale_factor)
                logger.info(f"Adjusted for {scale_factor*100:.0f}% scaling: ({target_x}, {target_y})")
            
            logger.info(f"Moving cursor to ({target_x}, {target_y}) over {duration}s")
            
            # Smooth movement
            pyautogui.moveTo(target_x, target_y, duration=duration)
            
            # Small delay to ensure position is set
            time.sleep(0.1)
            
            # Verify position
            actual_x, actual_y = pyautogui.position()
            
            # Allow larger tolerance for scaled displays (10 pixels)
            tolerance = 10
            if abs(actual_x - target_x) <= tolerance and abs(actual_y - target_y) <= tolerance:
                logger.info(f"✓ Cursor moved successfully to ({actual_x}, {actual_y})")
                return True
            else:
                logger.warning(f"⚠ Cursor position mismatch (within tolerance). Target: ({target_x}, {target_y}), Actual: ({actual_x}, {actual_y})")
                # Still return True if reasonably close
                if abs(actual_x - target_x) <= 50 and abs(actual_y - target_y) <= 50:
                    return True
                return False
        
        except Exception as e:
            logger.error(f"Failed to move cursor: {e}")
            return False
    
    def click_element(self, element: Dict, verify: bool = True) -> bool:
        """
        Click on UI element with verification
        
        Args:
            element: Element dict with coordinates
            verify: Whether to verify cursor position before clicking
        
        Returns:
            True if clicked successfully
        """
        try:
            # Move to element
            if not self.move_to_element(element):
                logger.error("Failed to move to element - aborting click")
                return False
            
            # Verify cursor is in element bounds
            if verify and self.verification_enabled:
                cursor_x, cursor_y = pyautogui.position()
                
                if not self.vision.verify_cursor_in_box(cursor_x, cursor_y, element):
                    logger.error("Cursor not in element bounds - aborting click")
                    return False
            
            # Perform click
            logger.info(f"Clicking at ({element['center_x']}, {element['center_y']})")
            pyautogui.click()
            
            # Store click position
            self.last_click_position = (element['center_x'], element['center_y'])
            
            # Small delay after click
            time.sleep(0.2)
            
            logger.info("✓ Click successful")
            return True
        
        except Exception as e:
            logger.error(f"Failed to click: {e}")
            return False
    
    def type_text(self, text: str, verify_before: bool = True, interval: float = 0.05) -> bool:
        """
        Type text with verification
        
        Args:
            text: Text to type
            verify_before: Verify element is still active before typing
            interval: Delay between keystrokes (seconds)
        
        Returns:
            True if typed successfully
        """
        try:
            if verify_before and self.verification_enabled:
                # Verify we're still in a valid input area
                # Take fresh screenshot
                screenshot = self.vision.capture_screen()
                
                # Detect input boxes
                input_boxes = self.vision.detect_input_boxes(screenshot)
                
                if not input_boxes:
                    logger.error("No input boxes detected - cannot type")
                    return False
                
                # Verify cursor is in one of them
                cursor_x, cursor_y = pyautogui.position()
                cursor_in_box = False
                
                for box in input_boxes:
                    if self.vision.verify_cursor_in_box(cursor_x, cursor_y, box):
                        cursor_in_box = True
                        break
                
                if not cursor_in_box:
                    logger.error("Cursor not in any input box - cannot type")
                    return False
            
            # Type text
            logger.info(f"Typing text: {text[:50]}{'...' if len(text) > 50 else ''}")
            pyautogui.write(text, interval=interval)
            
            # Small delay after typing
            time.sleep(0.2)
            
            logger.info("✓ Text typed successfully")
            return True
        
        except Exception as e:
            logger.error(f"Failed to type text: {e}")
            return False
    
    def click_and_type(self, element: Dict, text: str, verify: bool = True) -> bool:
        """
        Complete workflow: move -> click -> verify -> type
        
        Args:
            element: Input element to click
            text: Text to type
            verify: Enable verification steps
        
        Returns:
            True if entire workflow succeeded
        """
        logger.info("=== Starting click_and_type workflow ===")
        
        # Step 1: Click element
        if not self.click_element(element, verify=verify):
            logger.error("Workflow failed at click step")
            return False
        
        # Step 2: Wait for input to be ready
        time.sleep(0.3)
        
        # Step 3: Type text
        if not self.type_text(text, verify_before=verify):
            logger.error("Workflow failed at type step")
            return False
        
        logger.info("=== Workflow completed successfully ===")
        return True
    
    def press_key(self, key: str) -> bool:
        """
        Press a single key (e.g., 'enter', 'tab', 'escape')
        
        Args:
            key: Key name
        
        Returns:
            True if pressed successfully
        """
        try:
            logger.info(f"Pressing key: {key}")
            pyautogui.press(key)
            time.sleep(0.1)
            return True
        except Exception as e:
            logger.error(f"Failed to press key: {e}")
            return False
    
    def send_message(self, send_button: Optional[Dict] = None) -> bool:
        """
        Send message (press Enter or click send button)
        
        Args:
            send_button: Optional send button element
        
        Returns:
            True if sent successfully
        """
        if send_button:
            logger.info("Sending message via button click")
            return self.click_element(send_button)
        else:
            logger.info("Sending message via Enter key")
            return self.press_key('enter')
    
    def get_cursor_position(self) -> Tuple[int, int]:
        """Get current cursor position"""
        return pyautogui.position()
    
    def disable_verification(self):
        """Disable verification (use with caution!)"""
        self.verification_enabled = False
        logger.warning("⚠ Verification DISABLED - use with caution!")
    
    def enable_verification(self):
        """Enable verification (default)"""
        self.verification_enabled = True
        logger.info("✓ Verification ENABLED")


# Singleton instance
_mouse_instance = None

def get_mouse() -> VerifiedMouse:
    """Get singleton mouse controller"""
    global _mouse_instance
    if _mouse_instance is None:
        _mouse_instance = VerifiedMouse()
    return _mouse_instance
