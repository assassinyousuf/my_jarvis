"""
Window Control Module
Proper window detection, focus management, and UI targeting
"""

import pygetwindow as gw
import pyautogui
import time
import logging
from typing import Optional, Tuple, List

logger = logging.getLogger(__name__)


class WindowController:
    """Professional window and focus management"""
    
    @staticmethod
    def find_window(title_keyword: str) -> Optional[gw.Win32Window]:
        """Find window by title keyword, preferring desktop apps over browser tabs"""
        try:
            windows = gw.getAllTitles()
            matching_windows = []
            
            for title in windows:
                if title_keyword.lower() in title.lower() and title.strip():
                    wins = gw.getWindowsWithTitle(title)
                    if wins:
                        matching_windows.extend(wins)
            
            if not matching_windows:
                logger.warning(f"No window found matching: {title_keyword}")
                return None
            
            # For WhatsApp, ONLY use desktop app, NEVER browser
            if title_keyword.lower() == "whatsapp":
                desktop_windows = []
                
                for win in matching_windows:
                    title_lower = win.title.lower()
                    # SKIP all browser windows
                    if any(browser in title_lower for browser in ["chrome", "firefox", "edge", "opera", "brave"]):
                        continue
                    # Only accept desktop app
                    desktop_windows.append(win)
                
                # ONLY return desktop app
                if desktop_windows:
                    logger.info(f"✓ Found WhatsApp DESKTOP: {desktop_windows[0].title}")
                    return desktop_windows[0]
                else:
                    logger.error(f"❌ WhatsApp DESKTOP not found - ignoring browser versions")
                    return None
            
            # For other apps, return first match
            logger.info(f"Found window: {matching_windows[0].title}")
            return matching_windows[0]
            
        except Exception as e:
            logger.error(f"Error finding window: {e}")
            return None
    
    @staticmethod
    def focus_window(title_keyword: str) -> bool:
        """Bring window to foreground and focus it"""
        try:
            window = WindowController.find_window(title_keyword)
            if window:
                window.activate()
                time.sleep(0.5)
                logger.info(f"Focused window: {window.title}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error focusing window: {e}")
            return False
    
    @staticmethod
    def is_window_active(title_keyword: str) -> bool:
        """Check if window is currently active"""
        try:
            active_window = gw.getActiveWindow()
            if active_window:
                return title_keyword.lower() in active_window.title.lower()
            return False
        except Exception as e:
            logger.error(f"Error checking active window: {e}")
            return False
    
    @staticmethod
    def list_all_windows() -> List[str]:
        """Get list of all window titles"""
        try:
            windows = [w for w in gw.getAllTitles() if w.strip()]
            return windows
        except Exception as e:
            logger.error(f"Error listing windows: {e}")
            return []
    
    @staticmethod
    def get_window_position(title_keyword: str) -> Optional[Tuple[int, int, int, int]]:
        """Get window position and size (left, top, width, height)"""
        try:
            window = WindowController.find_window(title_keyword)
            if window:
                return (window.left, window.top, window.width, window.height)
            return None
        except Exception as e:
            logger.error(f"Error getting window position: {e}")
            return None
    
    @staticmethod
    def maximize_window(title_keyword: str) -> bool:
        """Maximize window"""
        try:
            window = WindowController.find_window(title_keyword)
            if window:
                window.maximize()
                time.sleep(0.5)
                logger.info(f"Maximized window: {window.title}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error maximizing window: {e}")
            return False
    
    @staticmethod
    def close_window(title_keyword: str) -> bool:
        """Close window"""
        try:
            window = WindowController.find_window(title_keyword)
            if window:
                window.close()
                logger.info(f"Closed window: {window.title}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error closing window: {e}")
            return False


class MessengerController:
    """Specialized controller for Messenger Web"""
    
    @staticmethod
    def click_input_box():
        """Click Messenger input box (bottom center of screen)"""
        try:
            width, height = pyautogui.size()
            # Messenger input is typically at bottom center
            x = width // 2
            y = height - 120
            pyautogui.click(x, y)
            time.sleep(0.5)
            logger.info(f"Clicked Messenger input at ({x}, {y})")
            return True
        except Exception as e:
            logger.error(f"Error clicking input box: {e}")
            return False
    
    @staticmethod
    def ensure_focused() -> bool:
        """Ensure Messenger window is focused and input ready"""
        try:
            # Focus window
            if not WindowController.focus_window("Messenger"):
                return False
            
            # Wait for window to be active
            time.sleep(1)
            
            # Click input box
            return MessengerController.click_input_box()
        except Exception as e:
            logger.error(f"Error ensuring focus: {e}")
            return False
    
    @staticmethod
    def search_contact(contact_name: str) -> bool:
        """Search for contact in Messenger"""
        try:
            # Open search
            pyautogui.hotkey('ctrl', 'k')
            time.sleep(1)
            
            # Type contact name
            pyautogui.write(contact_name, interval=0.1)
            time.sleep(2)
            
            # Select first result
            pyautogui.press('enter')
            time.sleep(2)
            
            logger.info(f"Searched for contact: {contact_name}")
            return True
        except Exception as e:
            logger.error(f"Error searching contact: {e}")
            return False
    
    @staticmethod
    def send_message_safe(contact_name: str, message: str) -> bool:
        """Send message with proper focus management"""
        try:
            # Ensure Messenger is focused
            if not MessengerController.ensure_focused():
                logger.error("Could not focus Messenger")
                return False
            
            # Search for contact
            if not MessengerController.search_contact(contact_name):
                logger.error(f"Could not find contact: {contact_name}")
                return False
            
            # Ensure input is focused
            MessengerController.click_input_box()
            time.sleep(1)
            
            # Type message
            pyautogui.write(message, interval=0.05)
            time.sleep(0.5)
            
            # Send
            pyautogui.press('enter')
            
            logger.info(f"Sent message to {contact_name}: {message}")
            return True
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            return False


class WhatsAppController:
    """Specialized controller for WhatsApp Web"""
    
    @staticmethod
    def click_input_box():
        """Click WhatsApp input box"""
        try:
            width, height = pyautogui.size()
            # WhatsApp input is at bottom
            x = width // 2
            y = height - 100
            pyautogui.click(x, y)
            time.sleep(0.5)
            logger.info(f"Clicked WhatsApp input at ({x}, {y})")
            return True
        except Exception as e:
            logger.error(f"Error clicking input box: {e}")
            return False
    
    @staticmethod
    def ensure_focused() -> bool:
        """Ensure WhatsApp window is focused and input ready"""
        try:
            if not WindowController.focus_window("WhatsApp"):
                return False
            time.sleep(1)
            return WhatsAppController.click_input_box()
        except Exception as e:
            logger.error(f"Error ensuring focus: {e}")
            return False
    
    @staticmethod
    def search_contact(contact_name: str) -> bool:
        """Search for contact in WhatsApp"""
        try:
            # Open search
            pyautogui.hotkey('ctrl', 'f')
            time.sleep(1)
            
            # Type contact name
            pyautogui.write(contact_name, interval=0.1)
            time.sleep(2)
            
            # Select first result
            pyautogui.press('enter')
            time.sleep(2)
            
            logger.info(f"Searched for contact: {contact_name}")
            return True
        except Exception as e:
            logger.error(f"Error searching contact: {e}")
            return False
    
    @staticmethod
    def send_message_safe(contact_name: str, message: str) -> bool:
        """Send message with proper focus management"""
        try:
            if not WhatsAppController.ensure_focused():
                return False
            
            if not WhatsAppController.search_contact(contact_name):
                return False
            
            WhatsAppController.click_input_box()
            time.sleep(1)
            
            pyautogui.write(message, interval=0.05)
            time.sleep(0.5)
            pyautogui.press('enter')
            
            logger.info(f"Sent message to {contact_name}: {message}")
            return True
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            return False
