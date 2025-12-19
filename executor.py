"""
Executor
Executes automation commands on Windows PC
"""

import pyautogui
import time
import subprocess
import webbrowser
import logging
from typing import Dict
import config

logger = logging.getLogger(__name__)

# PyAutoGUI safety settings
pyautogui.FAILSAFE = True  # Move mouse to corner to abort
pyautogui.PAUSE = 0.5  # Pause between actions


class Executor:
    """Executes PC automation commands"""
    
    def __init__(self):
        self.last_platform = None
        logger.info("Executor initialized")
    
    def execute(self, command: Dict) -> Dict:
        """Execute a command and return result"""
        try:
            action = command.get("action")
            
            if action == "open_app":
                return self._open_app(command)
            elif action == "send_message":
                return self._send_message(command)
            elif action == "wait":
                return self._wait(command)
            elif action == "chat":
                return self._chat(command)
            elif action == "error":
                return command
            else:
                return {
                    "success": False,
                    "message": f"Unknown action: {action}"
                }
        
        except Exception as e:
            logger.error(f"Execution error: {e}")
            return {
                "success": False,
                "message": str(e)
            }
    
    def _open_app(self, command: Dict) -> Dict:
        """Open an application"""
        try:
            app_name = command.get("app_name", "").lower()
            
            # Check if it's a web app
            if app_name in config.APP_MAPPINGS:
                url = config.APP_MAPPINGS[app_name]
                
                if url.startswith("http"):
                    # Open web app
                    webbrowser.open(url)
                    logger.info(f"Opened web app: {app_name}")
                    self.last_platform = app_name
                    return {
                        "success": True,
                        "message": f"Opening {app_name}...",
                        "action": "open_app"
                    }
                elif url == "default":
                    # Open default browser
                    webbrowser.open("about:blank")
                    logger.info("Opened browser")
                    return {
                        "success": True,
                        "message": "Opening browser...",
                        "action": "open_app"
                    }
                else:
                    # Desktop app - open via Windows Start
                    return self._open_desktop_app(url)
            else:
                # Try to open as desktop app
                return self._open_desktop_app(app_name)
        
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _open_desktop_app(self, app_name: str) -> Dict:
        """Open desktop application via Windows Start menu"""
        try:
            pyautogui.press('win')
            time.sleep(0.5)
            pyautogui.write(app_name, interval=config.TYPING_INTERVAL)
            time.sleep(0.5)
            pyautogui.press('enter')
            
            logger.info(f"Opened desktop app: {app_name}")
            return {
                "success": True,
                "message": f"Opening {app_name}...",
                "action": "open_app"
            }
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _send_message(self, command: Dict) -> Dict:
        """Send a message on a platform"""
        try:
            platform = command.get("platform", "").lower()
            contact_name = command.get("contact_name", "")
            message = command.get("message", "")
            
            logger.info(f"Sending message on {platform} to {contact_name}: {message}")
            
            # Open platform if not already open
            if platform != self.last_platform:
                open_result = self._open_app({"app_name": platform})
                if not open_result.get("success"):
                    return open_result
                
                # Wait for platform to load
                time.sleep(config.DEFAULT_WAIT * 2)
            
            # Search for contact
            pyautogui.hotkey('ctrl', 'f')  # Open search
            time.sleep(1)
            
            pyautogui.write(contact_name, interval=config.TYPING_INTERVAL)
            time.sleep(config.SEARCH_WAIT)
            
            pyautogui.press('enter')  # Select first result
            time.sleep(2)
            
            # Type message
            pyautogui.write(message, interval=config.TYPING_INTERVAL)
            time.sleep(0.5)
            
            pyautogui.press('enter')  # Send
            
            logger.info("Message sent successfully")
            return {
                "success": True,
                "message": f"Sent '{message}' to {contact_name} on {platform}",
                "action": "send_message"
            }
        
        except Exception as e:
            logger.error(f"Send message error: {e}")
            return {"success": False, "message": str(e)}
    
    def _wait(self, command: Dict) -> Dict:
        """Wait for specified seconds"""
        try:
            seconds = command.get("seconds", config.DEFAULT_WAIT)
            time.sleep(seconds)
            
            return {
                "success": True,
                "message": f"Waited {seconds} seconds",
                "action": "wait"
            }
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _chat(self, command: Dict) -> Dict:
        """Simple chat response"""
        response = command.get("response", "I'm here to help!")
        return {
            "success": True,
            "message": response,
            "action": "chat"
        }
