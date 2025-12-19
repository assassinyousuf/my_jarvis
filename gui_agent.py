"""
AI Agent with JSON Tool Calling Architecture

The LLM outputs structured JSON commands, Python executes them.
This is more reliable than parsing natural language.
"""

import tkinter as tk
from tkinter import scrolledtext
import requests
import threading
import subprocess
import os
import json
import re
import time
import webbrowser
from datetime import datetime
from pathlib import Path
import pyautogui
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ai_agent.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Try to import optional modules
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    logger.warning("psutil not available - system monitoring disabled")

try:
    import pyttsx3
    from voice_agent import VoiceAgent
    VOICE_AVAILABLE = True
except ImportError:
    VOICE_AVAILABLE = False
    logger.warning("pyttsx3 not available - voice features disabled")


class ToolExecutor:
    """Executes commands from JSON tool calls"""
    
    def __init__(self):
        self.screenshot_count = 0
        
    def execute(self, tool_call: dict) -> dict:
        """Execute a tool call and return result"""
        try:
            action = tool_call.get("action")
            params = tool_call.get("params", {})
            
            # Map actions to methods
            action_map = {
                "screenshot": self._screenshot,
                "type_text": self._type_text,
                "click": self._click,
                "open_app": self._open_app,
                "open_url": self._open_url,
                "search_web": self._search_web,
                "create_file": self._create_file,
                "delete_file": self._delete_file,
                "press_key": self._press_key,
                "run_command": self._run_command,
                "system_info": self._system_info,
                "list_processes": self._list_processes,
                "close_app": self._close_app,
                "wait": self._wait
            }
            
            if action in action_map:
                return action_map[action](params)
            else:
                return {"success": False, "message": f"Unknown action: {action}"}
                
        except Exception as e:
            logger.error(f"Tool execution error: {e}")
            return {"success": False, "message": str(e)}
    
    def _screenshot(self, params: dict) -> dict:
        """Take a screenshot"""
        try:
            filename = params.get("filename", f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
            screenshot = pyautogui.screenshot()
            screenshot.save(filename)
            logger.info(f"Screenshot saved: {filename}")
            return {
                "success": True,
                "message": f"Screenshot saved as {filename}",
                "file": filename
            }
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _type_text(self, params: dict) -> dict:
        """Type text"""
        try:
            text = params.get("text", "")
            interval = params.get("interval", 0.05)
            pyautogui.write(text, interval=interval)
            logger.info(f"Typed: {text}")
            return {"success": True, "message": f"Typed: {text}"}
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _click(self, params: dict) -> dict:
        """Click at coordinates"""
        try:
            x = params.get("x")
            y = params.get("y")
            if x is None or y is None:
                return {"success": False, "message": "Missing x or y coordinates"}
            pyautogui.click(x, y)
            logger.info(f"Clicked at ({x}, {y})")
            return {"success": True, "message": f"Clicked at ({x}, {y})"}
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _open_app(self, params: dict) -> dict:
        """Open an application"""
        try:
            app = params.get("app_name", "")
            
            # Common app mappings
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
                'vscode': 'Visual Studio Code',
                'code': 'Visual Studio Code',
                'messenger': 'Messenger',
                'whatsapp': 'WhatsApp'
            }
            
            search_name = app_mapping.get(app.lower(), app)
            
            # Open via Windows Start menu
            pyautogui.press('win')
            time.sleep(0.5)
            pyautogui.write(search_name, interval=0.1)
            time.sleep(0.5)
            pyautogui.press('enter')
            
            logger.info(f"Opened: {search_name}")
            return {"success": True, "message": f"Opened {search_name}"}
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _open_url(self, params: dict) -> dict:
        """Open URL in browser"""
        try:
            url = params.get("url", "")
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            webbrowser.open(url)
            logger.info(f"Opened URL: {url}")
            return {"success": True, "message": f"Opened {url}"}
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _search_web(self, params: dict) -> dict:
        """Search on Google"""
        try:
            query = params.get("query", "")
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(url)
            logger.info(f"Searched: {query}")
            return {"success": True, "message": f"Searched for: {query}"}
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _create_file(self, params: dict) -> dict:
        """Create a file"""
        try:
            filename = params.get("filename", "")
            content = params.get("content", "")
            Path(filename).write_text(content)
            logger.info(f"Created file: {filename}")
            return {"success": True, "message": f"Created {filename}"}
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _delete_file(self, params: dict) -> dict:
        """Delete a file"""
        try:
            filename = params.get("filename", "")
            if Path(filename).exists():
                Path(filename).unlink()
                logger.info(f"Deleted file: {filename}")
                return {"success": True, "message": f"Deleted {filename}"}
            else:
                return {"success": False, "message": "File not found"}
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _press_key(self, params: dict) -> dict:
        """Press a key"""
        try:
            key = params.get("key", "")
            pyautogui.press(key)
            logger.info(f"Pressed key: {key}")
            return {"success": True, "message": f"Pressed {key}"}
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _run_command(self, params: dict) -> dict:
        """Run system command"""
        try:
            command = params.get("command", "")
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=10)
            logger.info(f"Ran command: {command}")
            return {
                "success": True,
                "message": "Command executed",
                "output": result.stdout[:500]  # Limit output
            }
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _system_info(self, params: dict) -> dict:
        """Get system information"""
        try:
            if PSUTIL_AVAILABLE:
                cpu = psutil.cpu_percent(interval=1)
                memory = psutil.virtual_memory().percent
                disk = psutil.disk_usage('/').percent
                info = f"CPU: {cpu}% | RAM: {memory}% | Disk: {disk}%"
            else:
                info = "psutil not available"
            
            logger.info("Retrieved system info")
            return {"success": True, "message": info}
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _list_processes(self, params: dict) -> dict:
        """List running processes"""
        try:
            if PSUTIL_AVAILABLE:
                processes = [p.name() for p in psutil.process_iter(['name'])][:20]
                proc_list = ", ".join(processes)
            else:
                proc_list = "psutil not available"
            
            logger.info("Listed processes")
            return {"success": True, "message": proc_list}
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _close_app(self, params: dict) -> dict:
        """Close an application"""
        try:
            app_name = params.get("app_name", "")
            if PSUTIL_AVAILABLE:
                for proc in psutil.process_iter(['name']):
                    if app_name.lower() in proc.info['name'].lower():
                        proc.kill()
                        logger.info(f"Closed: {app_name}")
                        return {"success": True, "message": f"Closed {app_name}"}
                return {"success": False, "message": "App not found"}
            else:
                return {"success": False, "message": "psutil not available"}
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    def _wait(self, params: dict) -> dict:
        """Wait for specified seconds"""
        try:
            seconds = params.get("seconds", 1)
            time.sleep(seconds)
            return {"success": True, "message": f"Waited {seconds}s"}
        except Exception as e:
            return {"success": False, "message": str(e)}


class AIAgent:
    """AI Agent that outputs JSON tool calls"""
    
    def __init__(self, api_url="http://192.168.56.1:1234/v1/chat/completions"):
        self.api_url = api_url
        self.conversation_history = []
        
        # Test connection
        try:
            response = requests.get("http://192.168.56.1:1234/v1/models", timeout=5)
            if response.status_code == 200:
                logger.info("Connected to LM Studio")
            else:
                logger.warning("LM Studio connection issues")
        except Exception as e:
            logger.error(f"Cannot connect to LM Studio: {e}")
    
    def get_system_prompt(self) -> str:
        """System prompt that forces JSON output"""
        return """You are a local AI assistant controlling a Windows PC.

CRITICAL RULES:
- You MUST respond ONLY in valid JSON format
- NO explanations before or after JSON
- NO markdown code blocks
- NO thinking or reasoning text
- Just pure JSON

Available tools:
1. screenshot - Take a screenshot
   {"action": "screenshot", "params": {}}

2. type_text - Type text
   {"action": "type_text", "params": {"text": "hello"}}

3. click - Click coordinates
   {"action": "click", "params": {"x": 500, "y": 300}}

4. open_app - Open application
   {"action": "open_app", "params": {"app_name": "chrome"}}

5. open_url - Open URL
   {"action": "open_url", "params": {"url": "youtube.com"}}

6. search_web - Google search
   {"action": "search_web", "params": {"query": "AI news"}}

7. create_file - Create file
   {"action": "create_file", "params": {"filename": "test.txt", "content": "hello"}}

8. delete_file - Delete file
   {"action": "delete_file", "params": {"filename": "test.txt"}}

9. press_key - Press keyboard key
   {"action": "press_key", "params": {"key": "enter"}}

10. run_command - Run system command
    {"action": "run_command", "params": {"command": "dir"}}

11. system_info - Get system info
    {"action": "system_info", "params": {}}

12. list_processes - List running processes
    {"action": "list_processes", "params": {}}

13. close_app - Close application
    {"action": "close_app", "params": {"app_name": "chrome"}}

14. wait - Wait seconds
    {"action": "wait", "params": {"seconds": 2}}

Examples:

User: "open chrome"
AI: {"action": "open_app", "params": {"app_name": "chrome"}}

User: "take a screenshot"
AI: {"action": "screenshot", "params": {}}

User: "search for AI news"
AI: {"action": "search_web", "params": {"query": "AI news"}}

User: "type hello world"
AI: {"action": "type_text", "params": {"text": "hello world"}}

REMEMBER: Output ONLY the JSON, nothing else!"""
    
    def ask(self, user_message: str) -> str:
        """Send message and get JSON response"""
        try:
            # Add user message to history
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })
            
            # Prepare messages
            messages = [
                {"role": "system", "content": self.get_system_prompt()},
                *self.conversation_history[-10:]  # Last 10 messages
            ]
            
            # API request
            response = requests.post(
                self.api_url,
                json={
                    "messages": messages,
                    "temperature": 0.1,
                    "max_tokens": 200,
                    "stop": ["\n\n", "User:", "AI:"]
                },
                timeout=30
            )
            
            if response.status_code == 200:
                ai_response = response.json()['choices'][0]['message']['content'].strip()
                
                # Clean response
                ai_response = self._extract_json(ai_response)
                
                # Add to history
                self.conversation_history.append({
                    "role": "assistant",
                    "content": ai_response
                })
                
                return ai_response
            else:
                return json.dumps({"action": "error", "params": {"message": "API error"}})
                
        except Exception as e:
            logger.error(f"AI request error: {e}")
            return json.dumps({"action": "error", "params": {"message": str(e)}})
    
    def _extract_json(self, text: str) -> str:
        """Extract JSON from response"""
        # Remove markdown code blocks
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        
        # Find JSON object
        match = re.search(r'\{[^}]+\}', text, re.DOTALL)
        if match:
            return match.group(0)
        
        return text.strip()


class AIAssistantGUI:
    """Modern GUI for AI Assistant"""
    
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("AI Agent - JSON Tool Calling")
        self.window.geometry("800x700")
        self.window.configure(bg='#1a1a2e')
        
        self.agent = AIAgent()
        self.executor = ToolExecutor()
        
        # Initialize voice if available
        if VOICE_AVAILABLE:
            try:
                self.voice = VoiceAgent()
                self.voice_enabled = False
                logger.info("Voice agent initialized")
            except:
                self.voice = None
                self.voice_enabled = False
        else:
            self.voice = None
            self.voice_enabled = False
        
        self.setup_gui()
        logger.info("GUI initialized")
    
    def setup_gui(self):
        """Setup the GUI"""
        # Header
        header = tk.Frame(self.window, bg='#0f3460', height=60)
        header.pack(fill=tk.X)
        
        title = tk.Label(
            header,
            text="🤖 AI Agent - Tool Calling Architecture",
            font=('Segoe UI', 16, 'bold'),
            bg='#0f3460',
            fg='white'
        )
        title.pack(pady=15)
        
        # Status indicator
        self.status_label = tk.Label(
            header,
            text="● Ready",
            font=('Segoe UI', 10),
            bg='#0f3460',
            fg='#00ff00'
        )
        self.status_label.place(x=700, y=20)
        
        # Chat display
        chat_frame = tk.Frame(self.window, bg='#16213e')
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            font=('Consolas', 10),
            bg='#16213e',
            fg='#e0e0e0',
            insertbackground='white',
            relief=tk.FLAT,
            padx=10,
            pady=10
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # Configure tags for colors
        self.chat_display.tag_config("user", foreground="#00d4ff", font=('Consolas', 10, 'bold'))
        self.chat_display.tag_config("ai", foreground="#00ff88")
        self.chat_display.tag_config("action", foreground="#ffaa00")
        self.chat_display.tag_config("error", foreground="#ff4444")
        self.chat_display.tag_config("success", foreground="#00ff00")
        
        # Input frame
        input_frame = tk.Frame(self.window, bg='#1a1a2e')
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.input_box = tk.Entry(
            input_frame,
            font=('Segoe UI', 11),
            bg='#16213e',
            fg='white',
            insertbackground='white',
            relief=tk.FLAT,
            bd=5
        )
        self.input_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        self.input_box.bind('<Return>', lambda e: self.send_message())
        
        send_btn = tk.Button(
            input_frame,
            text="Send",
            command=self.send_message,
            bg='#0f3460',
            fg='white',
            font=('Segoe UI', 10, 'bold'),
            relief=tk.FLAT,
            padx=20,
            cursor='hand2'
        )
        send_btn.pack(side=tk.LEFT)
        
        # Voice toggle (if available)
        if self.voice:
            voice_btn = tk.Button(
                input_frame,
                text="🎤 Voice",
                command=self.toggle_voice,
                bg='#16213e',
                fg='white',
                font=('Segoe UI', 10),
                relief=tk.FLAT,
                padx=15,
                cursor='hand2'
            )
            voice_btn.pack(side=tk.LEFT, padx=5)
        
        # Welcome message
        self.append_message(
            "System",
            "AI Agent ready! Using JSON tool calling architecture.\nTry: 'open chrome', 'take screenshot', 'search for AI news'",
            "ai"
        )
    
    def append_message(self, sender: str, message: str, tag: str):
        """Add message to chat"""
        self.chat_display.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] ", "")
        self.chat_display.insert(tk.END, f"{sender}: ", tag)
        self.chat_display.insert(tk.END, f"{message}\n\n", "")
        self.chat_display.see(tk.END)
    
    def send_message(self):
        """Process user message"""
        message = self.input_box.get().strip()
        if not message:
            return
        
        self.input_box.delete(0, tk.END)
        self.append_message("You", message, "user")
        
        # Get AI response in background
        threading.Thread(target=self._process_command, args=(message,), daemon=True).start()
    
    def _process_command(self, message: str):
        """Process command and execute tool"""
        try:
            # Update status
            self.status_label.config(text="● Thinking...", fg='#ffaa00')
            
            # Get AI response (JSON)
            json_response = self.agent.ask(message)
            
            # Parse JSON
            try:
                tool_call = json.loads(json_response)
                
                # Show what AI decided
                action = tool_call.get("action", "unknown")
                self.append_message("AI", f"Command: {action}", "action")
                
                # Execute tool
                result = self.executor.execute(tool_call)
                
                # Show result
                if result.get("success"):
                    self.append_message("✓ Success", result.get("message", "Done"), "success")
                    
                    # Speak result if voice enabled
                    if self.voice_enabled and self.voice:
                        self.voice.speak(result.get("message", "Done"))
                else:
                    self.append_message("✗ Error", result.get("message", "Failed"), "error")
                
            except json.JSONDecodeError as e:
                # If not valid JSON, show the response
                self.append_message("AI Response", json_response, "ai")
                logger.warning(f"Invalid JSON: {json_response}")
            
            # Update status
            self.status_label.config(text="● Ready", fg='#00ff00')
            
        except Exception as e:
            logger.error(f"Process error: {e}")
            self.append_message("Error", str(e), "error")
            self.status_label.config(text="● Error", fg='#ff4444')
    
    def toggle_voice(self):
        """Toggle voice output"""
        if self.voice:
            self.voice_enabled = not self.voice_enabled
            status = "enabled" if self.voice_enabled else "disabled"
            self.append_message("System", f"Voice output {status}", "ai")
    
    def run(self):
        """Start the GUI"""
        self.window.mainloop()


if __name__ == "__main__":
    app = AIAssistantGUI()
    app.run()
