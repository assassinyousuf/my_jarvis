"""
Enhanced Executor with Advanced Features
Includes app detection, better error handling, and more system tasks
"""

import pyautogui
import time
import subprocess
import webbrowser
import logging
from typing import Dict, Optional, List
import os
from pathlib import Path
from datetime import datetime
import config
from window_control import WindowController, MessengerController, WhatsAppController
from web_browser import WebBrowser
from autonomous_executor import AutonomousExecutor

# Initialize logger first
logger = logging.getLogger(__name__)

# Try to import Playwright controllers
try:
    from playwright_persistent import PlaywrightMessenger, PlaywrightWhatsApp, get_browser
    PLAYWRIGHT_AVAILABLE = True
    logger.info("✓ Playwright available (persistent sessions)")
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logger.warning("Playwright not available - using PyAutoGUI method")

# Try to import Vision system
try:
    from screen_vision import get_vision
    from ui_detector import get_detector
    from verified_mouse import get_mouse
    VISION_AVAILABLE = True
    logger.info("✓ Vision system loaded - using computer vision-guided control")
except ImportError as e:
    VISION_AVAILABLE = False
    logger.warning(f"Vision system not available: {e}")

# Try to import Sherlock OSINT
try:
    from sherlock_osint import sherlock_osint
    from osint_advanced import advanced_osint
    SHERLOCK_AVAILABLE = True
    logger.info("✓ Sherlock OSINT available")
    logger.info("✓ Advanced OSINT module loaded")
except ImportError:
    SHERLOCK_AVAILABLE = False
    sherlock_osint = None
    advanced_osint = None
    logger.warning("Sherlock OSINT not available")

# Try to import System Controller
try:
    from system_controller import system_controller
    SYSTEM_CONTROL_AVAILABLE = True
    logger.info("✓ System Controller available - full system control enabled")
except ImportError:
    SYSTEM_CONTROL_AVAILABLE = False
    system_controller = None
    logger.warning("System Controller not available")

# PyAutoGUI safety
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.5

try:
    import pygetwindow as gw
    WINDOW_CONTROL_AVAILABLE = True
except ImportError:
    WINDOW_CONTROL_AVAILABLE = False
    logger.warning("pygetwindow not available - window detection disabled")

try:
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    from comtypes import CLSCTX_ALL
    AUDIO_CONTROL_AVAILABLE = True
except ImportError:
    AUDIO_CONTROL_AVAILABLE = False
    logger.warning("pycaw not available - audio control disabled")


class EnhancedExecutor:
    """Enhanced executor with advanced features"""
    
    def __init__(self, memory_system=None):
        self.last_platform = None
        self.memory = memory_system
        self.web_browser = WebBrowser()
        self.autonomous = AutonomousExecutor()
        logger.info("Enhanced executor initialized with web access and autonomous mode")
    
    def execute(self, command: Dict, gui=None) -> Dict:
        """Execute a command"""
        try:
            action = command.get("action")
            
            # Store GUI reference for stopping
            self.gui = gui
            
            # Record command usage
            if self.memory:
                self.memory.record_command(action)
            
            action_map = {
                "open_app": self._open_app,
                "send_message": self._send_message,
                "wait": self._wait,
                "chat": self._chat,
                "search_files": self._search_files,
                "open_folder": self._open_folder,
                "adjust_volume": self._adjust_volume,
                "screenshot": self._screenshot,
                "read_screen": self._read_screen,
                "close_app": self._close_app,
                "list_windows": self._list_windows,
                "switch_window": self._switch_window,
                "web_search": self._web_search,
                "fetch_page": self._fetch_page,
                "learn_about": self._learn_about,
                "find_username": self._find_username,
                "execute_goal": self._execute_goal,
                # System control actions
                "create_file": self._create_file,
                "delete_file": self._delete_file,
                "move_file": self._move_file,
                "copy_file": self._copy_file,
                "read_file": self._read_file,
                "list_directory": self._list_directory,
                "list_processes": self._list_processes,
                "kill_process": self._kill_process,
                "run_command": self._run_command,
                "system_info": self._system_info,
                "get_clipboard": self._get_clipboard,
                "set_clipboard": self._set_clipboard,
                "network_info": self._network_info,
                "error": lambda c: c
            }
            
            if action in action_map:
                result = action_map[action](command)
                
                # Enhanced error handling
                if not result.get("success"):
                    result["suggestions"] = self._get_error_suggestions(action, result.get("message", ""))
                
                return result
            else:
                return {
                    "success": False,
                    "message": f"Unknown action: {action}",
                    "suggestions": ["Try: open_app, send_message, search_files, screenshot"]
                }
        
        except Exception as e:
            logger.error(f"Execution error: {e}")
            return {
                "success": False,
                "message": str(e),
                "suggestions": self._get_error_suggestions(command.get("action", ""), str(e))
            }
    
    def _get_error_suggestions(self, action: str, error_msg: str) -> List[str]:
        """Get suggestions based on error"""
        suggestions = []
        
        if "timeout" in error_msg.lower():
            suggestions.append("The operation timed out. Try again or check if the app is responding.")
        
        if "not found" in error_msg.lower():
            suggestions.append("The app or file wasn't found. Check the name and try again.")
        
        if "permission" in error_msg.lower():
            suggestions.append("Permission denied. Try running as administrator.")
        
        if action == "open_app":
            suggestions.append("Make sure the app is installed and spelled correctly.")
        
        if action == "send_message":
            suggestions.extend([
                "Ensure the messaging app is open and logged in.",
                "Check if the contact name is correct."
            ])
        
        return suggestions if suggestions else ["Please try a different approach or command."]
    
    def _open_app(self, command: Dict) -> Dict:
        """Open app with detection"""
        try:
            app_name = command.get("app_name", "").lower()
            
            # Check if app already open
            if WINDOW_CONTROL_AVAILABLE:
                if self._is_app_running(app_name):
                    self._focus_app(app_name)
                    
                    # Record usage
                    if self.memory:
                        self.memory.record_app_usage(app_name)
                    
                    return {
                        "success": True,
                        "message": f"{app_name} is already open - brought to foreground",
                        "action": "open_app"
                    }
            
            # Special handling for WhatsApp - check desktop app first
            if app_name == "whatsapp":
                logger.info("🔍 DEBUG: Checking WhatsApp installation...")
                desktop_installed = self._check_desktop_app_installed("WhatsApp")
                logger.info(f"🔍 DEBUG: Detection result = {desktop_installed}")
                
                if desktop_installed:
                    logger.info("📱 WhatsApp desktop detected - opening desktop app")
                    self._open_desktop_app("WhatsApp")
                    self.last_platform = app_name
                    
                    if self.memory:
                        self.memory.record_app_usage(app_name)
                    
                    return {
                        "success": True,
                        "message": "✅ Opened WhatsApp DESKTOP app",
                        "action": "open_app"
                    }
                else:
                    logger.error("❌ WhatsApp DESKTOP not found - please install desktop app")
                    logger.error("⚠️ NEVER using web version - desktop ONLY policy")
                    
                    return {
                        "success": False,
                        "message": "❌ WhatsApp desktop not found. Please install WhatsApp desktop app. Web version disabled.",
                        "action": "open_app"
                    }
            
            # Open app
            if app_name in config.APP_MAPPINGS:
                url = config.APP_MAPPINGS[app_name]
                
                if url.startswith("http"):
                    webbrowser.open(url)
                    self.last_platform = app_name
                elif url == "default":
                    webbrowser.open("about:blank")
                else:
                    self._open_desktop_app(url)
            else:
                self._open_desktop_app(app_name)
            
            # Record usage
            if self.memory:
                self.memory.record_app_usage(app_name)
            
            logger.info(f"Opened: {app_name}")
            return {
                "success": True,
                "message": f"Opening {app_name}...",
                "action": "open_app"
            }
        
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _is_app_running(self, app_name: str) -> bool:
        """Check if app is running"""
        if not WINDOW_CONTROL_AVAILABLE:
            return False
        
        try:
            windows = gw.getAllTitles()
            app_name_lower = app_name.lower()
            
            matching = []
            for window in windows:
                if app_name_lower in window.lower():
                    matching.append(window)
            
            if matching:
                logger.info(f"🔍 Found {len(matching)} window(s) matching '{app_name}': {matching}")
                return True
            
            return False
        except:
            return False
    
    def _focus_app(self, app_name: str):
        """Bring app to foreground"""
        if not WINDOW_CONTROL_AVAILABLE:
            return
        
        try:
            windows = gw.getWindowsWithTitle(app_name)
            if windows:
                # For WhatsApp, STRICTLY ONLY use desktop app - NEVER browser
                if app_name.lower() == "whatsapp":
                    desktop_win = None
                    
                    for win in windows:
                        title = win.title.lower()
                        # IGNORE all browser windows
                        if any(browser in title for browser in ["chrome", "firefox", "edge", "opera", "brave"]):
                            continue
                        # Desktop app only
                        desktop_win = win
                        break
                    
                    # ONLY use desktop app
                    if desktop_win:
                        desktop_win.activate()
                        logger.info(f"✅ Focused WhatsApp DESKTOP: {desktop_win.title}")
                    else:
                        logger.error(f"❌ WhatsApp DESKTOP not found - browser version ignored")
                        logger.error(f"Make sure WhatsApp desktop app is running!")
                        return
                else:
                    windows[0].activate()
                    logger.info(f"Focused: {app_name}")
        except Exception as e:
            logger.warning(f"Could not focus {app_name}: {e}")
    
    def _check_desktop_app_installed(self, app_name: str) -> bool:
        """Check if a desktop app is installed on Windows"""
        try:
            import os
            import glob
            
            logger.info(f"🔍 Step 1: Checking if {app_name} is running...")
            # Check if process is currently running first (fastest check)
            if SYSTEM_CONTROL_AVAILABLE:
                import psutil
                for proc in psutil.process_iter(['name', 'exe']):
                    try:
                        proc_name = proc.info.get('name', '').lower()
                        if app_name.lower() in proc_name:
                            exe_path = proc.info.get('exe', '')
                            logger.info(f"✅ Found {app_name} RUNNING at: {exe_path}")
                            return True
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass
                logger.info(f"❌ {app_name} is not currently running")
            
            # Common installation paths - more comprehensive
            logger.info(f"🔍 Step 2: Checking file system for {app_name}...")
            localappdata = os.environ.get('LOCALAPPDATA', '')
            programfiles = os.environ.get('PROGRAMFILES', '')
            programfiles_x86 = os.environ.get('PROGRAMFILES(X86)', '')
            
            logger.info(f"   LOCALAPPDATA: {localappdata}")
            
            possible_paths = [
                # WhatsApp specific paths
                os.path.join(localappdata, app_name, f'{app_name}.exe'),
                os.path.join(localappdata, app_name, 'app*', f'{app_name}.exe'),
                os.path.join(localappdata, 'WhatsApp', 'WhatsApp.exe'),
                os.path.join(programfiles, app_name, f'{app_name}.exe'),
                os.path.join(programfiles_x86, app_name, f'{app_name}.exe'),
                # Generic paths
                os.path.join(localappdata, app_name),
                os.path.join(programfiles, app_name),
            ]
            
            # Check file system
            for pattern in possible_paths:
                # Use glob to handle wildcards
                matching_paths = glob.glob(pattern) if '*' in pattern else [pattern]
                for path in matching_paths:
                    if os.path.exists(path):
                        logger.info(f"✅ Found {app_name} INSTALLED at: {path}")
                        return True
            logger.info(f"❌ {app_name} not found in file system")
            
            # Try to find via Windows Registry
            logger.info(f"🔍 Step 3: Checking Windows Registry for {app_name}...")
            try:
                import winreg
                key_paths = [
                    r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
                    r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"
                ]
                for key_path in key_paths:
                    try:
                        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path)
                        for i in range(winreg.QueryInfoKey(key)[0]):
                            try:
                                subkey_name = winreg.EnumKey(key, i)
                                subkey = winreg.OpenKey(key, subkey_name)
                                display_name = winreg.QueryValueEx(subkey, "DisplayName")[0]
                                if app_name.lower() in display_name.lower():
                                    logger.info(f"✅ Found {app_name} in REGISTRY: {display_name}")
                                    winreg.CloseKey(subkey)
                                    winreg.CloseKey(key)
                                    return True
                                winreg.CloseKey(subkey)
                            except:
                                continue
                        winreg.CloseKey(key)
                    except:
                        continue
                logger.info(f"❌ {app_name} not found in registry")
            except:
                pass
                
            logger.info(f"✗ {app_name} desktop app not found")
            return False
            
        except Exception as e:
            logger.warning(f"Error checking for {app_name}: {e}")
            return False
    
    def _open_desktop_app(self, app_name: str) -> Dict:
        """Open desktop app via Start menu"""
        try:
            pyautogui.press('win')
            time.sleep(0.5)
            pyautogui.write(app_name, interval=config.TYPING_INTERVAL)
            time.sleep(0.5)
            pyautogui.press('enter')
            return {"success": True, "message": f"Opening {app_name}..."}
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _send_message(self, command: Dict) -> Dict:
        """Enhanced message sending with FOUR-TIER reliability system"""
        try:
            platform = command.get("platform", "").lower()
            contact_name = command.get("contact_name", "")
            message = command.get("message", "")
            use_vision = command.get("use_vision", True)  # Default to Vision (NEW!)
            use_playwright = command.get("use_playwright", True)
            
            # Resolve contact alias
            if self.memory:
                real_name = self.memory.resolve_contact(contact_name)
                if real_name:
                    contact_name = real_name
                    logger.info(f"Resolved alias to: {real_name}")
                
                # Learn platform preference
                self.memory.learn_platform_preference(contact_name, platform)
                self.memory.record_contact_interaction(contact_name)
            
            # METHOD 0: Vision-Guided (DISABLED due to reliability issues)
            # Skip vision for now, go straight to specialized controllers
            logger.info("🎯 Using specialized controller method")
            
            # Method 1: Try Playwright (DOM-Based)
            if use_playwright and PLAYWRIGHT_AVAILABLE:
                logger.info("Using Playwright method (DOM-based)")
                
                if platform == "messenger":
                    success = PlaywrightMessenger.send_message(contact_name, message)
                    if success:
                        return {
                            "success": True,
                            "message": f"✓ Sent '{message}' to {contact_name} on Messenger (Playwright)",
                            "action": "send_message",
                            "method": "playwright"
                        }
                
                elif platform == "whatsapp":
                    success = PlaywrightWhatsApp.send_message(contact_name, message)
                    if success:
                        return {
                            "success": True,
                            "message": f"✓ Sent '{message}' to {contact_name} on WhatsApp (Playwright)",
                            "action": "send_message",
                            "method": "playwright"
                        }
                
                logger.warning("Playwright method failed, falling back to PyAutoGUI")
            
            # Method 2: PyAutoGUI with proper focus management
            logger.info("Using PyAutoGUI method with window focus")
            
            # Open platform if needed
            if platform != self.last_platform:
                open_result = self._open_app({"app_name": platform})
                if not open_result.get("success"):
                    return open_result
                time.sleep(config.DEFAULT_WAIT * 3)  # Extra wait for loading
            
            # Use specialized controllers
            if platform == "messenger":
                success = MessengerController.send_message_safe(contact_name, message)
                method = "messenger_controller"
            elif platform == "whatsapp":
                success = WhatsAppController.send_message_safe(contact_name, message)
                method = "whatsapp_controller"
            else:
                # Generic method with window focus
                success = self._send_message_generic(platform, contact_name, message)
                method = "generic"
            
            if success:
                return {
                    "success": True,
                    "message": f"✓ Sent '{message}' to {contact_name} on {platform}",
                    "action": "send_message",
                    "method": method
                }
            else:
                return {
                    "success": False,
                    "message": "Failed to send message - could not focus window",
                    "suggestions": [
                        f"Make sure {platform} is open and logged in",
                        "Check if the contact name is correct",
                        "Try manually opening the chat first"
                    ]
                }
        
        except Exception as e:
            return {
                "success": False,
                "message": str(e),
                "suggestions": [
                    "Make sure the messaging app is open and logged in",
                    "Check if the contact name is correct",
                    f"Try adding contact: remember {contact_name} as [real name]"
                ]
            }
    
    def _send_message_generic(self, platform: str, contact_name: str, message: str) -> bool:
        """Generic message sending with window focus"""
        try:
            # Focus the platform window
            if not WindowController.focus_window(platform):
                logger.error(f"Could not focus {platform} window")
                return False
            
            time.sleep(1)
            
            # Open search
            pyautogui.hotkey('ctrl', 'f')
            time.sleep(1)
            
            # Type contact name
            pyautogui.write(contact_name, interval=config.TYPING_INTERVAL)
            time.sleep(config.SEARCH_WAIT)
            
            # Select result
            pyautogui.press('enter')
            time.sleep(2)
            
            # Verify window still focused
            if not WindowController.is_window_active(platform):
                logger.warning(f"{platform} window lost focus")
                WindowController.focus_window(platform)
                time.sleep(1)
            
            # Click in message area (bottom center)
            width, height = pyautogui.size()
            pyautogui.click(width // 2, height - 120)
            time.sleep(1)
            
            # Type message
            pyautogui.write(message, interval=config.TYPING_INTERVAL)
            time.sleep(0.5)
            
            # Send
            pyautogui.press('enter')
            
            logger.info(f"Message sent via generic method to {contact_name}")
            return True
        
        except Exception as e:
            logger.error(f"Generic send failed: {e}")
            return False
    
    def _send_message_vision_guided(self, platform: str, contact_name: str, message: str) -> Dict:
        """
        Vision-guided message sending using computer vision
        
        This is the MOST RELIABLE method:
        1. Capture screen
        2. Detect message input box
        3. Move cursor to input
        4. Click input (verified)
        5. Type message (verified)
        6. Send (Enter or button click)
        
        Returns full result dict
        """
        if not VISION_AVAILABLE:
            return {
                "success": False,
                "message": "Vision system not available",
                "method": "vision_not_available"
            }
        
        logger.info("=" * 60)
        logger.info(f"VISION-GUIDED MESSAGING: {platform} → {contact_name}")
        logger.info("=" * 60)
        
        try:
            # Initialize vision components
            vision = get_vision()
            detector = get_detector()
            mouse = get_mouse()
            
            # Step 0.5: Check if app is running, if not open it
            if not self._is_app_running(platform):
                logger.info(f"📱 {platform} not running - opening it first...")
                open_result = self._open_app({"app_name": platform})
                if not open_result.get("success"):
                    return {
                        "success": False,
                        "message": f"Failed to open {platform}: {open_result.get('message')}",
                        "method": "vision"
                    }
                # Wait longer for app to fully load
                logger.info(f"⏳ Waiting for {platform} to load...")
                time.sleep(5)
            
            # Step 1: Ensure app is focused
            logger.info(f"Step 1: Focusing {platform} window...")
            if not WindowController.focus_window(platform):
                logger.warning(f"Could not focus {platform} - trying one more time...")
                time.sleep(1)
                if not WindowController.focus_window(platform):
                    return {
                        "success": False,
                        "message": f"Cannot focus {platform} window. Make sure it's open and logged in.",
                        "method": "vision"
                    }
            time.sleep(1)
            
            # Step 2: Capture screen
            logger.info("Step 2: Capturing screen...")
            screenshot = vision.capture_screen()
            if screenshot is None:
                return {
                    "success": False,
                    "message": "Failed to capture screen",
                    "method": "vision"
                }
            
            # Step 3: Find message input box
            logger.info(f"Step 3: Detecting message input for {platform}...")
            input_box = detector.find_message_input(platform)
            
            if not input_box:
                logger.error("No message input box detected")
                return {
                    "success": False,
                    "message": "Could not find message input box on screen",
                    "method": "vision",
                    "suggestions": [
                        f"Make sure {platform} is open and visible",
                        "Make sure a chat is open (not just the app)",
                        "Try opening the chat manually first"
                    ]
                }
            
            logger.info(f"✓ Input found at ({input_box['center_x']}, {input_box['center_y']})")
            
            # Step 4: Click the input box (with verification)
            logger.info("Step 4: Clicking input box...")
            if not mouse.click_element(input_box, verify=True):
                return {
                    "success": False,
                    "message": "Failed to click input box",
                    "method": "vision"
                }
            
            logger.info("✓ Input box clicked")
            time.sleep(0.5)
            
            # Step 5: Type the message (with verification)
            logger.info("Step 5: Typing message...")
            if not mouse.type_text(message, verify_before=True):
                return {
                    "success": False,
                    "message": "Failed to type message (cursor not in input box)",
                    "method": "vision"
                }
            
            logger.info("✓ Message typed")
            time.sleep(0.5)
            
            # Step 5.5: Confirmation (if GUI is available)
            logger.info("Step 5.5: User confirmation...")
            # Note: Confirmation will be handled by app.py before calling this method
            # For now, we'll add a small delay for user to cancel if needed
            logger.info("Message preview: '%s' → %s on %s", message[:50], contact_name, platform)
            time.sleep(1)  # Brief moment to cancel via FAILSAFE if needed
            
            # Step 6: Send the message
            logger.info("Step 6: Sending message...")
            
            # Try to find send button
            send_button = detector.find_send_button(near_input=input_box)
            
            if send_button:
                logger.info(f"Sending via button at ({send_button['center_x']}, {send_button['center_y']})")
                if not mouse.send_message(send_button):
                    # Fallback to Enter key
                    logger.warning("Button click failed, using Enter key")
                    mouse.press_key('enter')
            else:
                logger.info("No send button found, using Enter key")
                mouse.press_key('enter')
            
            logger.info("=" * 60)
            logger.info(f"✅ MESSAGE SENT VIA VISION SYSTEM")
            logger.info("=" * 60)
            
            return {
                "success": True,
                "message": f"✓ Sent '{message}' to {contact_name} on {platform} (Vision-Guided)",
                "action": "send_message",
                "method": "vision",
                "details": {
                    "input_location": (input_box['center_x'], input_box['center_y']),
                    "verified": True
                }
            }
        
        except Exception as e:
            logger.error(f"Vision-guided sending failed: {e}", exc_info=True)
            return {
                "success": False,
                "message": f"Vision system error: {str(e)}",
                "method": "vision"
            }
    
    def _search_files(self, command: Dict) -> Dict:
        """Search for files"""
        try:
            query = command.get("query", "")
            
            # Open Windows search
            pyautogui.press('win')
            time.sleep(0.5)
            pyautogui.write(query, interval=0.1)
            
            return {
                "success": True,
                "message": f"Searching for: {query}",
                "action": "search_files"
            }
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _open_folder(self, command: Dict) -> Dict:
        """Open folder"""
        try:
            folder_path = command.get("path", "")
            
            if not folder_path:
                # Open user folder
                folder_path = str(Path.home())
            
            if Path(folder_path).exists():
                os.startfile(folder_path)
                return {
                    "success": True,
                    "message": f"Opened folder: {folder_path}",
                    "action": "open_folder"
                }
            else:
                return {
                    "success": False,
                    "message": "Folder not found",
                    "suggestions": [f"Check if path exists: {folder_path}"]
                }
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _adjust_volume(self, command: Dict) -> Dict:
        """Adjust system volume"""
        try:
            if not AUDIO_CONTROL_AVAILABLE:
                return {
                    "success": False,
                    "message": "Audio control not available",
                    "suggestions": ["Install pycaw: pip install pycaw"]
                }
            
            level = command.get("level", 50)  # 0-100
            
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = interface.QueryInterface(IAudioEndpointVolume)
            
            # Set volume (0.0 to 1.0)
            volume.SetMasterVolumeLevelScalar(level / 100, None)
            
            return {
                "success": True,
                "message": f"Volume set to {level}%",
                "action": "adjust_volume"
            }
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _screenshot(self, command: Dict) -> Dict:
        """Take enhanced screenshot"""
        try:
            import os
            
            # Create screenshots directory if it doesn't exist
            screenshot_dir = r"E:\llm models\screenshots"
            os.makedirs(screenshot_dir, exist_ok=True)
            
            filename = command.get("filename", f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
            
            # If filename is just a name (no path), prepend the screenshots directory
            if not os.path.dirname(filename):
                filename = os.path.join(screenshot_dir, filename)
            
            region = command.get("region", None)  # (x, y, width, height)
            
            if region:
                screenshot = pyautogui.screenshot(region=region)
            else:
                screenshot = pyautogui.screenshot()
            
            screenshot.save(filename)
            
            return {
                "success": True,
                "message": f"Screenshot saved: {filename}",
                "action": "screenshot",
                "file": filename
            }
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _read_screen(self, command: Dict) -> Dict:
        """Read and analyze current screen content using vision system"""
        try:
            from screen_vision import ScreenVision
            import pytesseract
            
            logger.info("Reading screen content...")
            
            # Capture screen
            vision = ScreenVision(debug_mode=False)
            screenshot = vision.capture_screen()
            
            if screenshot is None:
                return {
                    "success": False,
                    "message": "Failed to capture screen"
                }
            
            # Extract text using OCR
            try:
                text = pytesseract.image_to_string(screenshot)
                text = text.strip()
                
                if not text:
                    text = "[No readable text found on screen]"
                
                # Get screen info
                height, width = screenshot.shape[:2]
                
                # Detect UI elements
                input_boxes = vision.detect_input_boxes(screenshot)
                buttons = vision.detect_buttons(screenshot)
                
                result_message = f"Screen Content ({width}x{height}):\n\n"
                result_message += f"Detected Elements:\n"
                result_message += f"  - Input boxes: {len(input_boxes)}\n"
                result_message += f"  - Buttons: {len(buttons)}\n\n"
                result_message += f"Visible Text:\n{text[:2000]}"  # Limit to 2000 chars
                
                if len(text) > 2000:
                    result_message += "\n\n[Text truncated... use 'screenshot' to save full view]"
                
                return {
                    "success": True,
                    "message": result_message,
                    "action": "read_screen",
                    "text": text,
                    "input_boxes": len(input_boxes),
                    "buttons": len(buttons)
                }
            
            except Exception as ocr_error:
                logger.error(f"OCR failed: {ocr_error}")
                return {
                    "success": False,
                    "message": f"Could not read text from screen: {ocr_error}"
                }
        
        except Exception as e:
            logger.error(f"Screen reading failed: {e}")
            return {
                "success": False,
                "message": f"Failed to read screen: {str(e)}"
            }
    
    def _close_app(self, command: Dict) -> Dict:
        """Close application using WindowController"""
        try:
            app_name = command.get("app_name", "")
            
            if WindowController.close_window(app_name):
                return {
                    "success": True,
                    "message": f"✓ Closed {app_name}",
                    "action": "close_app"
                }
            else:
                return {
                    "success": False,
                    "message": f"{app_name} not found or could not close",
                    "suggestions": [
                        "Check if the app is running",
                        "Try using the exact window title",
                        "Use 'list windows' to see open applications"
                    ]
                }
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _list_windows(self, command: Dict) -> Dict:
        """List open windows using WindowController"""
        try:
            windows = WindowController.list_all_windows()
            if not windows:
                return {
                    "success": False,
                    "message": "Could not retrieve window list",
                    "suggestions": ["Check if pygetwindow is installed"]
                }
            
            window_list = "\n".join(f"  • {w}" for w in windows[:15])
            
            return {
                "success": True,
                "message": f"Open windows ({len(windows)} total):\n{window_list}",
                "action": "list_windows",
                "data": windows
            }
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _switch_window(self, command: Dict) -> Dict:
        """Switch to a window using WindowController"""
        try:
            window_title = command.get("window", "")
            
            if WindowController.focus_window(window_title):
                return {
                    "success": True,
                    "message": f"✓ Switched to: {window_title}",
                    "action": "switch_window"
                }
            else:
                windows = WindowController.list_all_windows()
                matching = [w for w in windows if window_title.lower() in w.lower()]
                
                return {
                    "success": False,
                    "message": f"Window not found: {window_title}",
                    "suggestions": [
                        "Check if the window is open",
                        "Try using part of the window title"
                    ] + ([f"Did you mean: {matching[0]}?" ] if matching else [])
                }
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _wait(self, command: Dict) -> Dict:
        """Wait"""
        seconds = command.get("seconds", config.DEFAULT_WAIT)
        time.sleep(seconds)
        return {
            "success": True,
            "message": f"Waited {seconds} seconds",
            "action": "wait"
        }
    
    def _web_search(self, command: Dict) -> Dict:
        """Search the web"""
        try:
            query = command.get("query", "")
            max_results = command.get("max_results", 5)
            
            logger.info(f"🔍 Web search: {query}")
            result = self.web_browser.search(query, max_results=max_results)
            
            if result['success']:
                # Format results nicely
                formatted_results = []
                for i, r in enumerate(result['results'], 1):
                    formatted_results.append(
                        f"{i}. **{r['title']}**\n"
                        f"   {r['url']}\n"
                        f"   {r['snippet']}"
                    )
                
                return {
                    "success": True,
                    "message": f"Found {result['count']} results for '{query}'",
                    "results": result['results'],
                    "formatted": "\n\n".join(formatted_results),
                    "action": "web_search"
                }
            else:
                return {
                    "success": False,
                    "message": f"Search failed: {result.get('error')}",
                    "action": "web_search"
                }
        except Exception as e:
            logger.error(f"Web search error: {e}")
            return {
                "success": False,
                "message": str(e),
                "action": "web_search"
            }
    
    def _fetch_page(self, command: Dict) -> Dict:
        """Fetch webpage content"""
        try:
            url = command.get("url", "")
            
            logger.info(f"📄 Fetching: {url}")
            result = self.web_browser.fetch_page(url)
            
            if result['success']:
                return {
                    "success": True,
                    "message": f"Fetched: {result['title']}",
                    "title": result['title'],
                    "content": result['content'],
                    "url": result['url'],
                    "length": result['length'],
                    "action": "fetch_page"
                }
            else:
                return {
                    "success": False,
                    "message": f"Fetch failed: {result.get('error')}",
                    "action": "fetch_page"
                }
        except Exception as e:
            logger.error(f"Fetch page error: {e}")
            return {
                "success": False,
                "message": str(e),
                "action": "fetch_page"
            }
    
    def _learn_about(self, command: Dict) -> Dict:
        """Learn about a topic by searching and reading"""
        try:
            topic = command.get("topic", "")
            num_pages = command.get("num_pages", 3)
            
            logger.info(f"📚 Learning about: {topic}")
            result = self.web_browser.search_and_read(topic, num_pages=num_pages)
            
            if result['success']:
                # Format learned information cleanly
                import re
                
                def clean_text(text):
                    """Clean up text content"""
                    # Remove excessive whitespace
                    text = re.sub(r'\s+', ' ', text)
                    # Remove wiki/html artifacts
                    text = re.sub(r'\[\d+\]', '', text)  # Remove [1] references
                    text = re.sub(r'\{[^}]+\}', '', text)  # Remove {tags}
                    text = re.sub(r'From Wikipedia.*?encyclopedia', '', text)
                    text = text.strip()
                    return text
                
                info_parts = []
                for i, page in enumerate(result['pages'][:3], 1):  # Only show top 3
                    title = page['title']
                    content = clean_text(page['content'][:400])  # Shorter, cleaner snippets
                    
                    info_parts.append(
                        f"📌 **{title}**\n"
                        f"{content}...\n"
                    )
                
                combined_info = "\n".join(info_parts)
                
                # Create a clean summary
                summary = f"Here's what I found about **{topic}**:\n\n{combined_info}"
                
                return {
                    "success": True,
                    "message": summary,
                    "topic": topic,
                    "sources": [{'title': p['title'], 'url': p['url']} for p in result['pages'][:3]],
                    "action": "learn_about"
                }
            else:
                return {
                    "success": False,
                    "message": f"Learning failed: {result.get('error')}",
                    "action": "learn_about"
                }
        except Exception as e:
            logger.error(f"Learn about error: {e}")
            return {
                "success": False,
                "message": str(e),
                "action": "learn_about"
            }
    
    def _find_username(self, command: Dict) -> Dict:
        """Search for username/person using advanced OSINT"""
        try:
            username = command.get("username", "")
            
            if not username:
                return {
                    "success": False,
                    "message": "No username or name provided",
                    "action": "find_username"
                }
            
            if not SHERLOCK_AVAILABLE or not advanced_osint:
                return {
                    "success": False,
                    "message": "🔍 OSINT tools not available. Install with: pip install sherlock-project",
                    "action": "find_username"
                }
            
            logger.info(f"🔍 Advanced OSINT search for: {username}")
            
            # Use advanced OSINT for comprehensive search
            search_results = advanced_osint.search_person(username)
            
            if not search_results.get("success"):
                return {
                    "success": False,
                    "message": f"❌ Search failed: {search_results.get('error', 'Unknown error')}",
                    "action": "find_username"
                }
            
            # Format results
            formatted_results = advanced_osint.format_results(search_results)
            
            results_data = search_results.get("results", {})
            found_count = results_data.get("found_count", 0)
            
            logger.info(f"✓ OSINT search complete: {found_count} results found")
            
            return {
                "success": True,
                "message": formatted_results,
                "username": username,
                "found_count": found_count,
                "profiles": results_data.get("social_profiles", []),
                "search_type": results_data.get("type", "unknown"),
                "action": "find_username"
            }
            
        except Exception as e:
            logger.error(f"OSINT search error: {e}")
            return {
                "success": False,
                "message": f"❌ OSINT search failed: {str(e)}",
                "action": "find_username"
            }
    
    def _execute_goal(self, command: Dict) -> Dict:
        """Execute multi-step autonomous goal"""
        try:
            goal = command.get("goal", "")
            
            logger.info(f"🎯 Autonomous goal: {goal}")
            result = self.autonomous.execute_goal(goal, gui=self.gui)
            
            if result['success']:
                return {
                    "success": True,
                    "message": result['message'],
                    "goal": goal,
                    "steps": result.get('steps', 0),
                    "action": "execute_goal"
                }
            else:
                return {
                    "success": False,
                    "message": result.get('message', 'Goal execution failed'),
                    "goal": goal,
                    "action": "execute_goal"
                }
        except Exception as e:
            logger.error(f"Execute goal error: {e}")
            return {
                "success": False,
                "message": f"Failed to execute goal: {str(e)}",
                "action": "execute_goal"
            }
    
    # ==================== SYSTEM CONTROL METHODS ====================
    
    def _create_file(self, command: Dict) -> Dict:
        """Create a new file"""
        if not SYSTEM_CONTROL_AVAILABLE:
            return {"success": False, "message": "System control not available"}
        
        path = command.get("path", "")
        content = command.get("content", "")
        return system_controller.create_file(path, content)
    
    def _delete_file(self, command: Dict) -> Dict:
        """Delete a file"""
        if not SYSTEM_CONTROL_AVAILABLE:
            return {"success": False, "message": "System control not available"}
        
        path = command.get("path", "")
        return system_controller.delete_file(path)
    
    def _move_file(self, command: Dict) -> Dict:
        """Move or rename a file"""
        if not SYSTEM_CONTROL_AVAILABLE:
            return {"success": False, "message": "System control not available"}
        
        source = command.get("source", "")
        destination = command.get("destination", "")
        return system_controller.move_file(source, destination)
    
    def _copy_file(self, command: Dict) -> Dict:
        """Copy a file"""
        if not SYSTEM_CONTROL_AVAILABLE:
            return {"success": False, "message": "System control not available"}
        
        source = command.get("source", "")
        destination = command.get("destination", "")
        return system_controller.copy_file(source, destination)
    
    def _read_file(self, command: Dict) -> Dict:
        """Read file contents"""
        if not SYSTEM_CONTROL_AVAILABLE:
            return {"success": False, "message": "System control not available"}
        
        path = command.get("path", "")
        result = system_controller.read_file(path)
        
        # Truncate long content
        if result.get("success") and "content" in result:
            content = result["content"]
            if len(content) > 2000:
                result["content"] = content[:2000] + "... (truncated)"
                result["message"] = f"Read {len(content)} characters (showing first 2000)"
        
        return result
    
    def _list_directory(self, command: Dict) -> Dict:
        """List directory contents"""
        if not SYSTEM_CONTROL_AVAILABLE:
            return {"success": False, "message": "System control not available"}
        
        path = command.get("path", ".")
        result = system_controller.list_directory(path)
        
        # Format output nicely
        if result.get("success"):
            items = result.get("items", [])
            dirs = [f"📁 {i['name']}" for i in items if i['type'] == 'dir']
            files = [f"📄 {i['name']} ({i['size']} bytes)" for i in items if i['type'] == 'file']
            
            formatted = "**Directory Contents:**\n"
            if dirs:
                formatted += "\n**Folders:**\n" + "\n".join(dirs[:20])
            if files:
                formatted += "\n\n**Files:**\n" + "\n".join(files[:20])
            
            result["message"] = formatted
        
        return result
    
    def _list_processes(self, command: Dict) -> Dict:
        """List running processes"""
        if not SYSTEM_CONTROL_AVAILABLE:
            return {"success": False, "message": "System control not available"}
        
        result = system_controller.list_processes()
        
        # Format output
        if result.get("success"):
            processes = result.get("processes", [])
            formatted = f"**Running Processes:** ({result.get('total', 0)} total)\n\n"
            for proc in processes[:15]:
                formatted += f"• {proc['name']} (PID: {proc['pid']}) - CPU: {proc.get('cpu_percent', 0)}%\n"
            result["message"] = formatted
        
        return result
    
    def _kill_process(self, command: Dict) -> Dict:
        """Kill a process"""
        if not SYSTEM_CONTROL_AVAILABLE:
            return {"success": False, "message": "System control not available"}
        
        name_or_pid = command.get("name", command.get("pid", ""))
        return system_controller.kill_process(str(name_or_pid))
    
    def _run_command(self, command: Dict) -> Dict:
        """Run system command"""
        if not SYSTEM_CONTROL_AVAILABLE:
            return {"success": False, "message": "System control not available"}
        
        cmd = command.get("command", "")
        result = system_controller.run_command(cmd)
        
        # Format output
        if result.get("success"):
            output = result.get("output", "")
            if len(output) > 1500:
                output = output[:1500] + "... (truncated)"
            result["message"] = f"Command output:\n```\n{output}\n```"
        else:
            error = result.get("error", "")
            if error:
                result["message"] = f"Command failed:\n```\n{error}\n```"
        
        return result
    
    def _system_info(self, command: Dict) -> Dict:
        """Get system information"""
        if not SYSTEM_CONTROL_AVAILABLE:
            return {"success": False, "message": "System control not available"}
        
        result = system_controller.get_system_info()
        
        # Format output nicely
        if result.get("success"):
            info = "**System Information:**\n\n"
            info += f"🖥️ **CPU Usage:** {result.get('cpu_percent', 0)}%\n"
            
            memory = result.get('memory', {})
            mem_total = memory.get('total', 0) / (1024**3)
            mem_avail = memory.get('available', 0) / (1024**3)
            info += f"💾 **Memory:** {mem_avail:.1f}GB free / {mem_total:.1f}GB total ({memory.get('percent', 0)}% used)\n"
            
            disk = result.get('disk', {})
            disk_total = disk.get('total', 0) / (1024**3)
            disk_free = disk.get('free', 0) / (1024**3)
            info += f"💿 **Disk:** {disk_free:.1f}GB free / {disk_total:.1f}GB total ({disk.get('percent', 0)}% used)\n"
            
            battery = result.get('battery')
            if battery:
                info += f"🔋 **Battery:** {battery.get('percent', 0)}% "
                info += "(Charging)" if battery.get('power_plugged') else "(Not Charging)"
            
            result["message"] = info
        
        return result
    
    def _get_clipboard(self, command: Dict) -> Dict:
        """Get clipboard contents"""
        if not SYSTEM_CONTROL_AVAILABLE:
            return {"success": False, "message": "System control not available"}
        
        result = system_controller.get_clipboard()
        
        if result.get("success"):
            content = result.get("content", "")
            if len(content) > 500:
                result["message"] = f"Clipboard content (truncated):\n{content[:500]}..."
            else:
                result["message"] = f"Clipboard content:\n{content}"
        
        return result
    
    def _set_clipboard(self, command: Dict) -> Dict:
        """Set clipboard contents"""
        if not SYSTEM_CONTROL_AVAILABLE:
            return {"success": False, "message": "System control not available"}
        
        text = command.get("text", "")
        return system_controller.set_clipboard(text)
    
    def _network_info(self, command: Dict) -> Dict:
        """Get network information"""
        if not SYSTEM_CONTROL_AVAILABLE:
            return {"success": False, "message": "System control not available"}
        
        result = system_controller.get_network_info()
        
        if result.get("success"):
            info = "**Network Information:**\n\n"
            info += f"🌐 **Active Connections:** {result.get('active_connections', 0)}\n"
            info += f"📡 **Interfaces:** {', '.join(result.get('interfaces', []))}\n"
            
            sent = result.get('bytes_sent', 0) / (1024**2)
            recv = result.get('bytes_recv', 0) / (1024**2)
            info += f"📤 **Sent:** {sent:.1f} MB\n"
            info += f"📥 **Received:** {recv:.1f} MB"
            
            result["message"] = info
        
        return result
    
    def _chat(self, command: Dict) -> Dict:
        """Chat response"""
        response = command.get("response", "I'm here to help!")
        return {
            "success": True,
            "message": response,
            "action": "chat"
        }
