"""
Autonomous AI Assistant - Full Access Edition

This version has comprehensive system access and can:
- Control mouse and keyboard
- Read screen content
- Launch applications
- Manage files
- Browse the web
- Execute commands
- Automate workflows

IMPORTANT: This gives the AI significant system access. Use responsibly!
"""

import tkinter as tk
from tkinter import messagebox, simpledialog, scrolledtext
import requests
import threading
import subprocess
import os
import json
import re
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List, Callable, Any
import logging
import pyautogui
import webbrowser
import psutil
import shutil

# Setup comprehensive logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('autonomous_assistant.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Import agents
try:
    from voice_agent import VoiceAgent
    VOICE_AVAILABLE = True
except:
    VOICE_AVAILABLE = False
    logger.warning("Voice features unavailable")

# =============================================================================
# AUTONOMOUS ACTION EXECUTOR
# =============================================================================

class AutonomousExecutor:
    """
    Autonomous action executor with full system access.
    Can interpret AI commands and execute them automatically.
    """
    
    def __init__(self, require_confirmation: bool = False):
        self.require_confirmation = require_confirmation
        self.action_history: List[Dict] = []
        pyautogui.FAILSAFE = True  # Move mouse to corner to abort
        pyautogui.PAUSE = 0.3
        logger.info(f"AutonomousExecutor initialized (confirmation: {require_confirmation})")
    
    def execute_command(self, command: str, ai_response: str = "") -> Dict[str, Any]:
        """
        Parse and execute a command from AI response.
        Automatically detects intent and performs actions.
        """
        command_lower = command.lower()
        result = {"success": False, "action": "none", "message": ""}
        
        try:
            # Screen capture
            if any(word in command_lower for word in ["screenshot", "capture screen", "take picture"]):
                result = self._capture_screenshot()
            
            # Type text
            elif any(word in command_lower for word in ["type", "write", "input"]):
                text = self._extract_text_to_type(command)
                if text:
                    result = self._type_text(text)
            
            # Click action
            elif "click" in command_lower:
                coords = self._extract_coordinates(command)
                if coords:
                    result = self._click(coords[0], coords[1])
            
            # Open application
            elif any(word in command_lower for word in ["open", "launch", "start"]):
                app = self._extract_app_name(command)
                if app:
                    result = self._open_application(app)
            
            # Open URL
            elif any(word in command_lower for word in ["browse", "go to", "navigate to", "visit"]):
                url = self._extract_url(command)
                if url:
                    result = self._open_url(url)
            
            # File operations
            elif any(word in command_lower for word in ["create file", "make file"]):
                result = self._create_file(command)
            
            elif any(word in command_lower for word in ["delete file", "remove file"]):
                result = self._delete_file(command)
            
            # Search
            elif any(word in command_lower for word in ["search for", "google", "find information"]):
                query = self._extract_search_query(command)
                if query:
                    result = self._search_web(query)
            
            # System commands
            elif any(word in command_lower for word in ["run command", "execute", "cmd"]):
                cmd = self._extract_system_command(command)
                if cmd:
                    result = self._run_system_command(cmd)
            
            # Press key
            elif any(word in command_lower for word in ["press", "hit key", "keyboard"]):
                key = self._extract_key(command)
                if key:
                    result = self._press_key(key)
            
            # Get system info
            elif any(word in command_lower for word in ["system info", "pc info", "computer status"]):
                result = self._get_system_info()
            
            # List processes
            elif any(word in command_lower for word in ["running apps", "processes", "what's running"]):
                result = self._list_processes()
            
            # Close application
            elif any(word in command_lower for word in ["close", "kill", "terminate"]):
                app = self._extract_app_name(command)
                if app:
                    result = self._close_application(app)
            
            else:
                result = {"success": False, "action": "unknown", "message": "Command not recognized"}
            
            # Log action
            self.action_history.append({
                "timestamp": datetime.now().isoformat(),
                "command": command,
                "result": result
            })
            
            return result
            
        except Exception as e:
            logger.error(f"Command execution failed: {e}")
            return {"success": False, "action": "error", "message": str(e)}
    
    # ========== ACTION IMPLEMENTATIONS ==========
    
    def _capture_screenshot(self) -> Dict:
        """Capture screenshot"""
        try:
            filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            screenshot = pyautogui.screenshot()
            screenshot.save(filename)
            full_path = Path(filename).absolute()
            logger.info(f"Screenshot saved: {full_path}")
            return {
                "success": True,
                "action": "screenshot",
                "message": f"Screenshot saved to {full_path}",
                "data": {"path": str(full_path)}
            }
        except Exception as e:
            return {"success": False, "action": "screenshot", "message": str(e)}
    
    def _type_text(self, text: str) -> Dict:
        """Type text"""
        try:
            pyautogui.write(text, interval=0.05)
            logger.info(f"Typed text: {text[:50]}...")
            return {
                "success": True,
                "action": "type",
                "message": f"Typed: {text}",
                "data": {"text": text}
            }
        except Exception as e:
            return {"success": False, "action": "type", "message": str(e)}
    
    def _click(self, x: int, y: int) -> Dict:
        """Click at coordinates"""
        try:
            pyautogui.click(x, y)
            logger.info(f"Clicked at ({x}, {y})")
            return {
                "success": True,
                "action": "click",
                "message": f"Clicked at ({x}, {y})",
                "data": {"x": x, "y": y}
            }
        except Exception as e:
            return {"success": False, "action": "click", "message": str(e)}
    
    def _open_application(self, app_name: str) -> Dict:
        """Open application"""
        try:
            # Map common app names to their actual Windows names
            app_mapping = {
                'chrome': 'Google Chrome',
                'edge': 'Microsoft Edge',
                'firefox': 'Mozilla Firefox',
                'notepad': 'Notepad',
                'calculator': 'Calculator',
                'paint': 'Paint',
                'cmd': 'Command Prompt',
                'powershell': 'Windows PowerShell',
                'explorer': 'File Explorer',
                'word': 'Microsoft Word',
                'excel': 'Microsoft Excel',
                'powerpoint': 'Microsoft PowerPoint',
                'vscode': 'Visual Studio Code',
                'code': 'Visual Studio Code',
                'discord': 'Discord',
                'spotify': 'Spotify',
                'steam': 'Steam',
                'obs': 'OBS Studio'
            }
            
            # Get the proper app name
            search_name = app_mapping.get(app_name.lower(), app_name)
            
            if os.name == 'nt':  # Windows
                pyautogui.press('win')
                time.sleep(0.5)
                pyautogui.write(search_name, interval=0.1)
                time.sleep(0.5)
                pyautogui.press('enter')
                logger.info(f"Opened application: {search_name}")
                return {
                    "success": True,
                    "action": "open_app",
                    "message": f"Opening {search_name}",
                    "data": {"app": search_name}
                }
            else:
                return {"success": False, "action": "open_app", "message": "Only Windows supported"}
        except Exception as e:
            return {"success": False, "action": "open_app", "message": str(e)}
    
    def _open_url(self, url: str) -> Dict:
        """Open URL in browser"""
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            webbrowser.open(url)
            logger.info(f"Opened URL: {url}")
            return {
                "success": True,
                "action": "open_url",
                "message": f"Opened {url}",
                "data": {"url": url}
            }
        except Exception as e:
            return {"success": False, "action": "open_url", "message": str(e)}
    
    def _create_file(self, command: str) -> Dict:
        """Create a file"""
        try:
            # Extract filename from command
            match = re.search(r'create file [\"\']?([^\"\']+)[\"\']?', command.lower())
            if match:
                filename = match.group(1).strip()
                Path(filename).touch()
                logger.info(f"Created file: {filename}")
                return {
                    "success": True,
                    "action": "create_file",
                    "message": f"Created file: {filename}",
                    "data": {"filename": filename}
                }
            return {"success": False, "action": "create_file", "message": "Filename not found"}
        except Exception as e:
            return {"success": False, "action": "create_file", "message": str(e)}
    
    def _delete_file(self, command: str) -> Dict:
        """Delete a file"""
        try:
            match = re.search(r'delete file [\"\']?([^\"\']+)[\"\']?', command.lower())
            if match:
                filename = match.group(1).strip()
                if Path(filename).exists():
                    Path(filename).unlink()
                    logger.info(f"Deleted file: {filename}")
                    return {
                        "success": True,
                        "action": "delete_file",
                        "message": f"Deleted file: {filename}",
                        "data": {"filename": filename}
                    }
                return {"success": False, "action": "delete_file", "message": "File not found"}
            return {"success": False, "action": "delete_file", "message": "Filename not found"}
        except Exception as e:
            return {"success": False, "action": "delete_file", "message": str(e)}
    
    def _search_web(self, query: str) -> Dict:
        """Search the web"""
        try:
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(search_url)
            logger.info(f"Web search: {query}")
            return {
                "success": True,
                "action": "search",
                "message": f"Searching for: {query}",
                "data": {"query": query}
            }
        except Exception as e:
            return {"success": False, "action": "search", "message": str(e)}
    
    def _run_system_command(self, cmd: str) -> Dict:
        """Run system command"""
        try:
            if self.require_confirmation:
                return {"success": False, "action": "system_cmd", "message": "System commands disabled in safe mode"}
            
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
            logger.info(f"Executed command: {cmd}")
            return {
                "success": True,
                "action": "system_cmd",
                "message": f"Executed: {cmd}",
                "data": {
                    "stdout": result.stdout[:500],
                    "stderr": result.stderr[:500],
                    "returncode": result.returncode
                }
            }
        except Exception as e:
            return {"success": False, "action": "system_cmd", "message": str(e)}
    
    def _press_key(self, key: str) -> Dict:
        """Press keyboard key"""
        try:
            pyautogui.press(key)
            logger.info(f"Pressed key: {key}")
            return {
                "success": True,
                "action": "press_key",
                "message": f"Pressed key: {key}",
                "data": {"key": key}
            }
        except Exception as e:
            return {"success": False, "action": "press_key", "message": str(e)}
    
    def _get_system_info(self) -> Dict:
        """Get system information"""
        try:
            import platform
            info = {
                "os": platform.system(),
                "version": platform.version(),
                "machine": platform.machine(),
                "processor": platform.processor(),
                "cpu_count": psutil.cpu_count(),
                "cpu_percent": psutil.cpu_percent(interval=1),
                "memory_total": f"{psutil.virtual_memory().total / (1024**3):.1f} GB",
                "memory_used": f"{psutil.virtual_memory().percent}%",
                "disk_total": f"{psutil.disk_usage('/').total / (1024**3):.1f} GB",
                "disk_used": f"{psutil.disk_usage('/').percent}%"
            }
            info_str = "\n".join([f"{k}: {v}" for k, v in info.items()])
            return {
                "success": True,
                "action": "system_info",
                "message": f"System Info:\n{info_str}",
                "data": info
            }
        except Exception as e:
            return {"success": False, "action": "system_info", "message": str(e)}
    
    def _list_processes(self) -> Dict:
        """List running processes"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent']):
                try:
                    processes.append(proc.info)
                except:
                    pass
            
            # Sort by CPU usage
            processes = sorted(processes, key=lambda x: x.get('cpu_percent', 0), reverse=True)[:10]
            
            proc_str = "\n".join([
                f"{p['name']} (PID: {p['pid']}, CPU: {p.get('cpu_percent', 0)}%)"
                for p in processes
            ])
            
            return {
                "success": True,
                "action": "list_processes",
                "message": f"Top 10 processes:\n{proc_str}",
                "data": {"processes": processes}
            }
        except Exception as e:
            return {"success": False, "action": "list_processes", "message": str(e)}
    
    def _close_application(self, app_name: str) -> Dict:
        """Close/kill application"""
        try:
            killed = False
            for proc in psutil.process_iter(['pid', 'name']):
                if app_name.lower() in proc.info['name'].lower():
                    proc.terminate()
                    killed = True
                    logger.info(f"Terminated process: {proc.info['name']}")
            
            if killed:
                return {
                    "success": True,
                    "action": "close_app",
                    "message": f"Closed {app_name}",
                    "data": {"app": app_name}
                }
            return {"success": False, "action": "close_app", "message": f"{app_name} not found"}
        except Exception as e:
            return {"success": False, "action": "close_app", "message": str(e)}
    
    # ========== EXTRACTION HELPERS ==========
    
    def _extract_text_to_type(self, command: str) -> Optional[str]:
        """Extract text to type from command"""
        patterns = [
            r'type ["\'](.+?)["\']',
            r'write ["\'](.+?)["\']',
            r'input ["\'](.+?)["\']',
            r'type (.+)',
            r'write (.+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    def _extract_coordinates(self, command: str) -> Optional[tuple]:
        """Extract coordinates from command"""
        match = re.search(r'(\d+)\s*,\s*(\d+)', command)
        if match:
            return (int(match.group(1)), int(match.group(2)))
        return None
    
    def _extract_app_name(self, command: str) -> Optional[str]:
        """Extract application name from command"""
        patterns = [
            r'open ["\'](.+?)["\']',
            r'launch ["\'](.+?)["\']',
            r'start ["\'](.+?)["\']',
            r'close ["\'](.+?)["\']',
            r'open (.+)',
            r'launch (.+)',
            r'start (.+)',
            r'close (.+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    def _extract_url(self, command: str) -> Optional[str]:
        """Extract URL from command"""
        patterns = [
            r'(https?://[^\s]+)',
            r'go to ([^\s]+\.[^\s]+)',
            r'visit ([^\s]+\.[^\s]+)',
            r'browse ([^\s]+\.[^\s]+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    def _extract_search_query(self, command: str) -> Optional[str]:
        """Extract search query from command"""
        patterns = [
            r'search for ["\'](.+?)["\']',
            r'google ["\'](.+?)["\']',
            r'find information about ["\'](.+?)["\']',
            r'search for (.+)',
            r'google (.+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    def _extract_system_command(self, command: str) -> Optional[str]:
        """Extract system command from command"""
        match = re.search(r'run command ["\'](.+?)["\']', command, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return None
    
    def _extract_key(self, command: str) -> Optional[str]:
        """Extract key name from command"""
        match = re.search(r'press ["\']?(\w+)["\']?', command, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return None


# =============================================================================
# CONFIGURATION
# =============================================================================

API_URL = "http://192.168.56.1:1234/v1/chat/completions"
MODEL_NAME = "microsoft/phi-4-mini-reasoning"

SYSTEM_PROMPT = """You are an autonomous AI assistant with full system access.

You can perform these actions:
- Take screenshots
- Type text and press keys
- Click mouse at coordinates
- Open applications and URLs
- Search the web
- Create and delete files
- Run system commands
- Get system information
- List and close processes

When the user asks you to do something, respond naturally AND include the exact command to execute in your response. Be concise and helpful.

Examples:
User: "take a screenshot"
You: "I'll take a screenshot now." [automatically executes]

User: "open chrome"
You: "Opening Chrome browser." [automatically executes]

User: "search for AI news"
You: "Searching for AI news." [automatically executes]

Be proactive and autonomous!"""


# =============================================================================
# AUTONOMOUS GUI
# =============================================================================

class AutonomousAssistantGUI:
    """Fully autonomous AI assistant with comprehensive system access"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🤖 Autonomous AI Assistant - Full Access")
        self.root.geometry("1100x750")
        self.root.minsize(1000, 700)
        
        # Services
        self.executor = AutonomousExecutor(require_confirmation=False)
        self.voice_agent = None
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.autonomous_mode = True  # Always autonomous
        
        # State
        self.tts_enabled = False
        self.is_processing = False
        
        # Colors
        self.colors = {
            'bg': '#0a0e1a',
            'surface': '#131829',
            'surface_light': '#1e2538',
            'primary': '#6366f1',
            'success': '#10b981',
            'warning': '#f59e0b',
            'danger': '#ef4444',
            'text': '#f1f5f9',
            'text_secondary': '#94a3b8',
            'user_msg': '#4f46e5',
            'ai_msg': '#8b5cf6',
        }
        
        self.root.configure(bg=self.colors['bg'])
        
        self._create_ui()
        self._initialize()
    
    def _create_ui(self):
        """Create autonomous UI"""
        
        # Header
        header = tk.Frame(self.root, bg=self.colors['surface'], height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        header_content = tk.Frame(header, bg=self.colors['surface'])
        header_content.pack(fill=tk.BOTH, expand=True, padx=25, pady=15)
        
        tk.Label(
            header_content,
            text="🤖 Autonomous AI Assistant",
            font=("Segoe UI", 20, "bold"),
            bg=self.colors['surface'],
            fg=self.colors['text']
        ).pack(side=tk.LEFT)
        
        # Status
        status_frame = tk.Frame(header_content, bg=self.colors['surface_light'], padx=15, pady=8)
        status_frame.pack(side=tk.RIGHT)
        
        tk.Label(
            status_frame,
            text="⚡ FULL ACCESS MODE",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors['surface_light'],
            fg=self.colors['warning']
        ).pack(side=tk.LEFT, padx=5)
        
        self.status_indicator = tk.Label(
            status_frame,
            text="●",
            font=("Arial", 14),
            bg=self.colors['surface_light'],
            fg=self.colors['warning']
        )
        self.status_indicator.pack(side=tk.LEFT)
        
        # Chat area
        chat_container = tk.Frame(self.root, bg=self.colors['bg'])
        chat_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        self.chat_display = tk.Text(
            chat_container,
            wrap='word',
            font=("Segoe UI", 11),
            bg=self.colors['surface'],
            fg=self.colors['text'],
            insertbackground=self.colors['primary'],
            relief=tk.FLAT,
            padx=20,
            pady=20,
            state='disabled',
            spacing1=8,
            spacing3=8
        )
        
        scrollbar = tk.Scrollbar(chat_container, command=self.chat_display.yview)
        self.chat_display.configure(yscrollcommand=scrollbar.set)
        
        self.chat_display.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Configure tags
        self.chat_display.tag_config("user", foreground=self.colors['text'])
        self.chat_display.tag_config("ai", foreground=self.colors['ai_msg'])
        self.chat_display.tag_config("system", foreground=self.colors['success'], font=("Segoe UI", 10, "italic"))
        self.chat_display.tag_config("action", foreground=self.colors['warning'], font=("Segoe UI", 10, "bold"))
        self.chat_display.tag_config("error", foreground=self.colors['danger'])
        self.chat_display.tag_config("timestamp", foreground=self.colors['text_secondary'], font=("Segoe UI", 9))
        
        # Input area
        input_container = tk.Frame(self.root, bg=self.colors['bg'])
        input_container.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        input_frame = tk.Frame(input_container, bg=self.colors['surface'], padx=5, pady=5)
        input_frame.pack(fill=tk.X)
        
        self.user_input = tk.Entry(
            input_frame,
            font=("Segoe UI", 12),
            bg=self.colors['surface_light'],
            fg=self.colors['text'],
            insertbackground=self.colors['primary'],
            relief=tk.FLAT
        )
        self.user_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 10), pady=8)
        self.user_input.bind('<Return>', lambda e: self.send_message())
        
        self.send_btn = tk.Button(
            input_frame,
            text="Execute ⚡",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['primary'],
            fg='white',
            activebackground=self.colors['warning'],
            relief=tk.FLAT,
            padx=25,
            pady=10,
            cursor="hand2",
            command=self.send_message
        )
        self.send_btn.pack(side=tk.RIGHT, padx=5)
        
        self.user_input.focus()
    
    def _initialize(self):
        """Initialize assistant"""
        self.root.after(100, self._check_connection)
        
        try:
            self.voice_agent = VoiceAgent()
        except:
            pass
    
    def _check_connection(self):
        """Check AI connection"""
        try:
            response = requests.get("http://192.168.56.1:1234/v1/models", timeout=3)
            if response.status_code == 200:
                self.status_indicator.config(fg=self.colors['success'])
                self.append_message("System", "⚡ Autonomous AI Assistant activated!\n\nI have FULL SYSTEM ACCESS and can:\n✓ Control mouse & keyboard\n✓ Launch applications\n✓ Browse the web\n✓ Manage files\n✓ Execute commands\n✓ And much more!\n\nJust tell me what you need, and I'll do it automatically!", "system")
            else:
                raise Exception()
        except:
            self.status_indicator.config(fg=self.colors['danger'])
            self.append_message("System", "⚠️ Cannot connect to AI. Check LM Studio.", "error")
    
    def append_message(self, sender, message, tag="user"):
        """Add message to chat"""
        self.chat_display.config(state='normal')
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.chat_display.insert(tk.END, f"[{timestamp}] ", "timestamp")
        self.chat_display.insert(tk.END, f"{sender}: ", tag)
        self.chat_display.insert(tk.END, f"{message}\n\n", tag)
        
        self.chat_display.config(state='disabled')
        self.chat_display.see(tk.END)
    
    def send_message(self):
        """Send message and execute autonomously"""
        message = self.user_input.get().strip()
        if not message or self.is_processing:
            return
        
        self.user_input.delete(0, tk.END)
        self.append_message("You", message, "user")
        
        self.is_processing = True
        self.send_btn.config(state='disabled', text="Processing...")
        
        # Execute command immediately
        try:
            command_result = self.executor.execute_command(message)
            
            # Show action result immediately
            if command_result["success"]:
                self.append_message("⚡ Action Executed", command_result["message"], "action")
            elif command_result["action"] != "none" and command_result["action"] != "unknown":
                self.append_message("⚠️ Action Failed", command_result["message"], "error")
        except Exception as e:
            logger.error(f"Execution error: {e}")
            command_result = {"success": False, "action": "error", "message": str(e)}
        
        # Then get AI response
        threading.Thread(target=self._fetch_ai_response, args=(message, command_result), daemon=True).start()
    
    def _fetch_ai_response(self, user_message, command_result):
        """Fetch AI response"""
        try:
            # Add context about what was executed
            context = f"{user_message}"
            if command_result["success"]:
                context += f"\n[Action performed: {command_result['action']}]"
            
            self.messages.append({"role": "user", "content": context})
            
            payload = {
                "model": MODEL_NAME,
                "messages": self.messages[-20:],
                "temperature": 0.3,
                "max_tokens": 200
            }
            
            response = requests.post(API_URL, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                ai_message = data['choices'][0]['message']['content'].strip()
                ai_message = self._clean_response(ai_message)
                
                self.messages.append({"role": "assistant", "content": ai_message})
                
                # Show AI response
                self.root.after(0, lambda: self._display_response(ai_message, True))
            else:
                self.root.after(0, lambda: self._display_response(f"Error {response.status_code}", False))
        
        except Exception as e:
            logger.error(f"AI response error: {e}")
            self.root.after(0, lambda: self._display_response(str(e), False))
    
    def _display_response(self, message, success):
        """Display AI response"""
        if success:
            self.append_message("AI", message, "ai")
            if self.tts_enabled and self.voice_agent:
                try:
                    self.voice_agent.speak(message, block=False)
                except:
                    pass
        else:
            self.append_message("Error", message, "error")
        
        self.is_processing = False
        self.send_btn.config(state='normal', text="Execute ⚡")
        self.user_input.focus()
    
    def _clean_response(self, text):
        """Clean AI response"""
        import re
        if text.strip().startswith('<think>'):
            text = re.sub(r'^<think>.*?(?=\n\n|$)', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'\\boxed\{([^}]+)\}', r'\1', text)
        return text.strip() or "Done!"


# =============================================================================
# MAIN
# =============================================================================

def main():
    root = tk.Tk()
    app = AutonomousAssistantGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
