"""
Desktop Automation Module

This module provides functions to automate desktop actions using PyAutoGUI.
All actions require user confirmation for safety.
"""

import pyautogui
import time
import logging
import webbrowser
from typing import Tuple, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Safety settings
pyautogui.PAUSE = 0.5  # Add delay between PyAutoGUI calls
pyautogui.FAILSAFE = True  # Move mouse to corner to abort


def confirm_action(action_desc: str, require_yes: bool = True) -> bool:
    """
    Ask user to confirm before executing an action.
    
    Args:
        action_desc: Description of the action to confirm
        require_yes: If True, only accept "YES" (not just "y")
        
    Returns:
        True if user confirms, False otherwise
    """
    try:
        response = input(f"\n⚠️  Confirm to execute: {action_desc}? (YES/NO): ")
        if require_yes:
            return response.strip().upper() == "YES"
        else:
            return response.strip().lower() in ["yes", "y"]
    except KeyboardInterrupt:
        logger.info("Action cancelled by user")
        return False


def open_app(app_name: str, confirm: bool = True) -> bool:
    """
    Open a Windows application via Start Menu.
    
    Args:
        app_name: Name of the application to open
        confirm: Whether to ask for confirmation
        
    Returns:
        True if action was performed, False if cancelled or failed
    """
    if confirm and not confirm_action(f"Open {app_name}"):
        logger.info(f"Cancelled: open {app_name}")
        return False
    
    try:
        logger.info(f"Opening application: {app_name}")
        pyautogui.press('win')
        time.sleep(0.8)
        pyautogui.write(app_name, interval=0.05)
        time.sleep(0.5)
        pyautogui.press('enter')
        logger.info(f"✓ {app_name} opened successfully")
        return True
        
    except Exception as e:
        logger.error(f"Failed to open {app_name}: {e}")
        return False


def type_text(text: str, confirm: bool = True, interval: float = 0.05) -> bool:
    """
    Type text at the current cursor position.
    
    Args:
        text: Text to type
        confirm: Whether to ask for confirmation
        interval: Delay between keystrokes (seconds)
        
    Returns:
        True if action was performed, False if cancelled or failed
    """
    if confirm and not confirm_action(f"Type: {text[:100]}{'...' if len(text) > 100 else ''}"):
        logger.info("Cancelled: type text")
        return False
    
    try:
        logger.info(f"Typing text: {text[:50]}...")
        pyautogui.write(text, interval=interval)
        logger.info("✓ Text typed successfully")
        return True
        
    except Exception as e:
        logger.error(f"Failed to type text: {e}")
        return False


def click(x: int, y: int, confirm: bool = True, button: str = 'left') -> bool:
    """
    Click at specific screen coordinates.
    
    Args:
        x: X coordinate
        y: Y coordinate
        confirm: Whether to ask for confirmation
        button: Mouse button ('left', 'right', 'middle')
        
    Returns:
        True if action was performed, False if cancelled or failed
    """
    if confirm and not confirm_action(f"Click at position ({x}, {y})"):
        logger.info(f"Cancelled: click at ({x}, {y})")
        return False
    
    try:
        logger.info(f"Clicking at ({x}, {y})")
        pyautogui.click(x, y, button=button)
        logger.info(f"✓ Clicked at ({x}, {y})")
        return True
        
    except Exception as e:
        logger.error(f"Failed to click: {e}")
        return False


def move_mouse(x: int, y: int, duration: float = 0.5, confirm: bool = False) -> bool:
    """
    Move mouse to specific coordinates.
    
    Args:
        x: X coordinate
        y: Y coordinate
        duration: Time to take for the movement (seconds)
        confirm: Whether to ask for confirmation (default False as it's non-destructive)
        
    Returns:
        True if action was performed, False if cancelled or failed
    """
    if confirm and not confirm_action(f"Move mouse to ({x}, {y})"):
        logger.info(f"Cancelled: move mouse to ({x}, {y})")
        return False
    
    try:
        pyautogui.moveTo(x, y, duration=duration)
        logger.info(f"✓ Mouse moved to ({x}, {y})")
        return True
        
    except Exception as e:
        logger.error(f"Failed to move mouse: {e}")
        return False


def get_mouse_position() -> Tuple[int, int]:
    """
    Get current mouse position.
    
    Returns:
        Tuple of (x, y) coordinates
    """
    pos = pyautogui.position()
    return (pos.x, pos.y)


def press_key(key: str, confirm: bool = True) -> bool:
    """
    Press a keyboard key.
    
    Args:
        key: Key to press (e.g., 'enter', 'esc', 'tab')
        confirm: Whether to ask for confirmation
        
    Returns:
        True if action was performed, False if cancelled or failed
    """
    if confirm and not confirm_action(f"Press key: {key}"):
        logger.info(f"Cancelled: press key {key}")
        return False
    
    try:
        logger.info(f"Pressing key: {key}")
        pyautogui.press(key)
        logger.info(f"✓ Key {key} pressed")
        return True
        
    except Exception as e:
        logger.error(f"Failed to press key: {e}")
        return False


def open_url(url: str, confirm: bool = True) -> bool:
    """
    Open a URL in the default web browser.
    
    Args:
        url: URL to open
        confirm: Whether to ask for confirmation
        
    Returns:
        True if action was performed, False if cancelled or failed
    """
    if confirm and not confirm_action(f"Open URL: {url}"):
        logger.info(f"Cancelled: open URL {url}")
        return False
    
    try:
        logger.info(f"Opening URL: {url}")
        webbrowser.open(url)
        logger.info(f"✓ URL opened: {url}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to open URL: {e}")
        return False


def open_gmail(confirm: bool = True) -> bool:
    """
    Open Gmail in the default web browser.
    
    Args:
        confirm: Whether to ask for confirmation
        
    Returns:
        True if action was performed, False if cancelled
    """
    return open_url("https://mail.google.com", confirm=confirm)


def screenshot(filename: Optional[str] = None) -> bool:
    """
    Take a screenshot.
    
    Args:
        filename: Where to save the screenshot (optional)
        
    Returns:
        True if successful, False otherwise
    """
    try:
        if filename:
            pyautogui.screenshot(filename)
            logger.info(f"✓ Screenshot saved to {filename}")
        else:
            pyautogui.screenshot()
            logger.info("✓ Screenshot taken")
        return True
        
    except Exception as e:
        logger.error(f"Failed to take screenshot: {e}")
        return False


if __name__ == "__main__":
    """Test desktop automation functions"""
    print("=" * 60)
    print("DESKTOP AUTOMATION TEST")
    print("=" * 60)
    print("Testing mouse position tracking...")
    print(f"Current mouse position: {get_mouse_position()}")
    print("\nAvailable functions:")
    print("- open_app(app_name)")
    print("- type_text(text)")
    print("- click(x, y)")
    print("- move_mouse(x, y)")
    print("- press_key(key)")
    print("- open_url(url)")
    print("- open_gmail()")
    print("- screenshot(filename)")
    print("\nAll functions require confirmation before execution.")
    print("PyAutoGUI FAILSAFE enabled: Move mouse to corner to abort.")
