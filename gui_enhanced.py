"""
Enhanced AI Assistant - Architecture inspired by Karna

Key improvements:
1. Modular service architecture
2. Action queue with safety validation
3. Screenshot capture and vision capabilities
4. Better error handling and logging
5. Command caching system
6. Extensible robot managers
"""

import tkinter as tk
from tkinter import messagebox, simpledialog
import requests
import threading
import asyncio
import queue
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List, Callable
import logging
from dataclasses import dataclass, asdict
from enum import Enum

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ai_assistant.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Import agents
try:
    from voice_agent import VoiceAgent
    import auto_agent
    AGENTS_AVAILABLE = True
except Exception as e:
    logger.warning(f"Some agents unavailable: {e}")
    AGENTS_AVAILABLE = False

# =============================================================================
# DOMAIN MODELS
# =============================================================================

class ActionType(Enum):
    """Action types for automation"""
    CLICK = "click"
    TYPE = "type"
    SCREENSHOT = "screenshot"
    SCROLL = "scroll"
    PRESS_KEY = "press_key"

@dataclass
class Action:
    """Action model"""
    type: ActionType
    x: Optional[int] = None
    y: Optional[int] = None
    text: Optional[str] = None
    key: Optional[str] = None
    
    def to_dict(self) -> dict:
        return asdict(self)

@dataclass
class ActionResult:
    """Result of action execution"""
    success: bool
    message: str
    timestamp: datetime = None
    data: Optional[dict] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()

# =============================================================================
# SERVICES
# =============================================================================

class ActionService:
    """
    Service for executing and queueing automation actions.
    Inspired by Karna's action_execution.py
    """
    
    def __init__(self):
        self.action_queue = queue.Queue()
        self.running_actions = set()
        self.action_history: List[ActionResult] = []
        logger.info("ActionService initialized")
    
    def validate_action(self, action: Action) -> bool:
        """Validate action safety"""
        try:
            if action.type == ActionType.CLICK:
                if action.x is None or action.y is None:
                    return False
                # Check screen bounds
                import pyautogui
                screen_width, screen_height = pyautogui.size()
                return 0 <= action.x <= screen_width and 0 <= action.y <= screen_height
            
            elif action.type == ActionType.TYPE:
                return action.text is not None and isinstance(action.text, str)
            
            elif action.type == ActionType.PRESS_KEY:
                return action.key is not None
            
            return True
            
        except Exception as e:
            logger.error(f"Action validation error: {e}")
            return False
    
    def execute_action(self, action: Action) -> ActionResult:
        """Execute a single action with validation"""
        if not self.validate_action(action):
            return ActionResult(
                success=False,
                message=f"Invalid action: {action.type.value}"
            )
        
        # Check if similar action is running
        if action.type.value in self.running_actions:
            return ActionResult(
                success=False,
                message=f"Action {action.type.value} already in progress"
            )
        
        self.running_actions.add(action.type.value)
        
        try:
            if action.type == ActionType.CLICK:
                auto_agent.click(action.x, action.y)
                result = ActionResult(
                    success=True,
                    message=f"Clicked at ({action.x}, {action.y})",
                    data={"x": action.x, "y": action.y}
                )
            
            elif action.type == ActionType.TYPE:
                auto_agent.type_text(action.text, interval=0.05)
                result = ActionResult(
                    success=True,
                    message=f"Typed: {action.text}",
                    data={"text": action.text}
                )
            
            elif action.type == ActionType.SCREENSHOT:
                filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                auto_agent.screenshot(filename)
                full_path = Path(filename).absolute()
                result = ActionResult(
                    success=True,
                    message=f"Screenshot saved",
                    data={"path": str(full_path)}
                )
            
            elif action.type == ActionType.PRESS_KEY:
                auto_agent.press_key(action.key)
                result = ActionResult(
                    success=True,
                    message=f"Pressed key: {action.key}",
                    data={"key": action.key}
                )
            
            else:
                result = ActionResult(
                    success=False,
                    message=f"Unknown action type: {action.type}"
                )
            
            self.action_history.append(result)
            logger.info(f"Action executed: {result.message}")
            return result
            
        except Exception as e:
            logger.error(f"Action execution failed: {e}")
            result = ActionResult(
                success=False,
                message=f"Execution error: {str(e)}"
            )
            self.action_history.append(result)
            return result
            
        finally:
            self.running_actions.remove(action.type.value)
    
    def get_action_history(self, limit: int = 10) -> List[ActionResult]:
        """Get recent action history"""
        return self.action_history[-limit:]


class CommandCache:
    """
    Cache frequently used commands for faster execution.
    Inspired by Karna's commands-store.json
    """
    
    def __init__(self, cache_file: str = "data/commands_cache.json"):
        self.cache_file = Path(cache_file)
        self.cache_file.parent.mkdir(exist_ok=True)
        self.commands: Dict[str, dict] = {}
        self.load_cache()
    
    def load_cache(self):
        """Load commands from cache file"""
        try:
            if self.cache_file.exists():
                with open(self.cache_file, 'r') as f:
                    self.commands = json.load(f)
                logger.info(f"Loaded {len(self.commands)} cached commands")
        except Exception as e:
            logger.error(f"Failed to load command cache: {e}")
    
    def save_cache(self):
        """Save commands to cache file"""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.commands, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save command cache: {e}")
    
    def add_command(self, name: str, actions: List[Action], description: str = ""):
        """Add a command to cache"""
        self.commands[name] = {
            "actions": [action.to_dict() for action in actions],
            "description": description,
            "usage_count": self.commands.get(name, {}).get("usage_count", 0),
            "last_used": datetime.now().isoformat()
        }
        self.save_cache()
    
    def get_command(self, name: str) -> Optional[List[Action]]:
        """Get command from cache"""
        if name in self.commands:
            cmd = self.commands[name]
            cmd["usage_count"] = cmd.get("usage_count", 0) + 1
            cmd["last_used"] = datetime.now().isoformat()
            self.save_cache()
            return [Action(**action_dict) for action_dict in cmd["actions"]]
        return None
    
    def get_popular_commands(self, limit: int = 5) -> List[dict]:
        """Get most used commands"""
        sorted_commands = sorted(
            self.commands.items(),
            key=lambda x: x[1].get("usage_count", 0),
            reverse=True
        )
        return [{"name": k, **v} for k, v in sorted_commands[:limit]]


class ConversationManager:
    """
    Manage conversation history with context window.
    Inspired by Karna's database models
    """
    
    def __init__(self, max_messages: int = 20):
        self.max_messages = max_messages
        self.messages: List[dict] = []
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.history_file = Path(f"data/conversations/{self.session_id}.json")
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
    
    def add_message(self, role: str, content: str):
        """Add message to conversation"""
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        self.messages.append(message)
        
        # Trim if exceeds max
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]
        
        self.save_history()
    
    def get_messages(self, include_system: bool = True) -> List[dict]:
        """Get conversation messages"""
        if include_system:
            return self.messages
        return [m for m in self.messages if m["role"] != "system"]
    
    def save_history(self):
        """Save conversation to file"""
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.messages, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save conversation: {e}")
    
    def clear(self):
        """Clear conversation history"""
        self.messages = []
        self.save_history()


# =============================================================================
# CONFIGURATION
# =============================================================================

API_URL = "http://192.168.56.1:1234/v1/chat/completions"
MODEL_NAME = "microsoft/phi-4-mini-reasoning"

SYSTEM_PROMPT = """You are a helpful AI assistant with automation capabilities.

Be concise and clear. When users ask you to perform actions, acknowledge and execute them.

Available actions:
- Click at coordinates
- Type text
- Take screenshots  
- Press keys

Respond naturally in 1-3 sentences."""

# =============================================================================
# GLASSMORPHISM GUI
# =============================================================================

class EnhancedAIAssistant:
    """Enhanced AI Assistant with advanced architecture"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("AI Assistant Pro")
        self.root.geometry("1200x800")
        self.root.minsize(1100, 750)
        
        # Services
        self.action_service = ActionService()
        self.command_cache = CommandCache()
        self.conversation = ConversationManager()
        self.voice_agent = None
        
        # State
        self.tts_enabled = False
        self.voice_listening = False
        self.is_processing = False
        
        # Colors - Enhanced glassmorphism
        self.colors = {
            'bg': '#0a0e1a',
            'surface': '#131829',
            'surface_light': '#1e2538',
            'glass': '#1a2035',
            'primary': '#4f46e5',
            'primary_light': '#6366f1',
            'success': '#10b981',
            'warning': '#f59e0b',
            'danger': '#ef4444',
            'text': '#f1f5f9',
            'text_secondary': '#94a3b8',
            'text_dim': '#64748b',
            'user_msg': '#4f46e5',
            'ai_msg': '#8b5cf6',
            'border': '#334155',
        }
        
        self.root.configure(bg=self.colors['bg'])
        
        # Initialize system message
        self.conversation.add_message("system", SYSTEM_PROMPT)
        
        # Build UI
        self._create_ui()
        self._initialize_services()
    
    def _create_ui(self):
        """Create enhanced UI with sidebar"""
        
        # Sidebar
        sidebar = tk.Frame(self.root, bg=self.colors['surface'], width=300)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)
        
        # Sidebar header
        header = tk.Frame(sidebar, bg=self.colors['surface'])
        header.pack(pady=25, padx=20)
        
        tk.Label(
            header,
            text="🚀",
            font=("Segoe UI", 36),
            bg=self.colors['surface'],
            fg=self.colors['text']
        ).pack()
        
        tk.Label(
            header,
            text="AI Assistant Pro",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['surface'],
            fg=self.colors['text']
        ).pack(pady=(10, 0))
        
        tk.Label(
            header,
            text="Advanced Automation",
            font=("Segoe UI", 9),
            bg=self.colors['surface'],
            fg=self.colors['text_secondary']
        ).pack()
        
        # Status
        status_frame = tk.Frame(sidebar, bg=self.colors['glass'], padx=15, pady=12)
        status_frame.pack(fill=tk.X, padx=15, pady=(15, 20))
        
        self.status_indicator = tk.Label(
            status_frame,
            text="●",
            font=("Arial", 12),
            bg=self.colors['glass'],
            fg=self.colors['warning']
        )
        self.status_indicator.pack(side=tk.LEFT)
        
        self.status_text = tk.Label(
            status_frame,
            text="Initializing...",
            font=("Segoe UI", 10),
            bg=self.colors['glass'],
            fg=self.colors['text']
        )
        self.status_text.pack(side=tk.LEFT, padx=10)
        
        # Sections
        self._create_sidebar_section(sidebar, "Voice Controls", [
            ("🔊 Text-to-Speech", self.toggle_tts),
            ("🎤 Voice Input", self.toggle_voice),
            ("⏹️ Stop Speaking", self.stop_speech)
        ])
        
        self._create_sidebar_section(sidebar, "Quick Actions", [
            ("📸 Screenshot", self.quick_screenshot),
            ("⌨️ Type Text", self.quick_type),
            ("🖱️ Click", self.quick_click)
        ])
        
        self._create_sidebar_section(sidebar, "History", [
            ("📋 Action History", self.show_action_history),
            ("💾 Saved Commands", self.show_saved_commands),
            ("🗑️ Clear Chat", self.clear_chat)
        ])
        
        # Main area
        main = tk.Frame(self.root, bg=self.colors['bg'])
        main.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Chat area
        chat_container = tk.Frame(main, bg=self.colors['bg'])
        chat_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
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
        self.chat_display.tag_config("user", 
            foreground=self.colors['text'],
            font=("Segoe UI", 11))
        self.chat_display.tag_config("ai", 
            foreground=self.colors['ai_msg'],
            font=("Segoe UI", 11))
        self.chat_display.tag_config("system", 
            foreground=self.colors['success'],
            font=("Segoe UI", 10, "italic"))
        self.chat_display.tag_config("error", 
            foreground=self.colors['danger'],
            font=("Segoe UI", 10, "italic"))
        self.chat_display.tag_config("timestamp", 
            foreground=self.colors['text_dim'],
            font=("Segoe UI", 9))
        
        # Input area
        input_container = tk.Frame(main, bg=self.colors['bg'])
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
            text="Send ➤",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['primary'],
            fg='white',
            activebackground=self.colors['primary_light'],
            relief=tk.FLAT,
            padx=25,
            pady=10,
            cursor="hand2",
            command=self.send_message
        )
        self.send_btn.pack(side=tk.RIGHT, padx=5)
        
        self.user_input.focus()
    
    def _create_sidebar_section(self, parent, title, buttons):
        """Create sidebar section with buttons"""
        tk.Frame(parent, bg=self.colors['border'], height=1).pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(
            parent,
            text=title,
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['surface'],
            fg=self.colors['text']
        ).pack(anchor='w', padx=20, pady=(10, 10))
        
        for text, command in buttons:
            self._create_sidebar_button(parent, text, command)
    
    def _create_sidebar_button(self, parent, text, command):
        """Create styled sidebar button"""
        btn = tk.Button(
            parent,
            text=text,
            font=("Segoe UI", 10),
            bg=self.colors['glass'],
            fg=self.colors['text'],
            activebackground=self.colors['surface_light'],
            relief=tk.FLAT,
            padx=15,
            pady=10,
            cursor="hand2",
            command=command,
            anchor='w'
        )
        btn.pack(fill=tk.X, padx=15, pady=3)
        return btn
    
    def _initialize_services(self):
        """Initialize all services"""
        self.root.after(100, self._check_ai_connection)
        
        # Initialize voice agent
        try:
            self.voice_agent = VoiceAgent()
            logger.info("Voice agent initialized")
        except:
            logger.warning("Voice agent unavailable")
    
    def _check_ai_connection(self):
        """Check AI API connection"""
        try:
            response = requests.get("http://192.168.56.1:1234/v1/models", timeout=3)
            if response.status_code == 200:
                self.status_indicator.config(fg=self.colors['success'])
                self.status_text.config(text="Connected")
                self.append_message("System", "✨ AI Assistant Pro ready! Advanced features enabled.", "system")
            else:
                raise Exception("API not ready")
        except:
            self.status_indicator.config(fg=self.colors['danger'])
            self.status_text.config(text="Offline")
            self.append_message("System", "⚠️ Cannot connect to AI. Check LM Studio.", "error")
    
    def append_message(self, sender, message, tag="user"):
        """Add message to chat"""
        self.chat_display.config(state='normal')
        
        timestamp = datetime.now().strftime("%H:%M")
        self.chat_display.insert(tk.END, f"[{timestamp}] ", "timestamp")
        self.chat_display.insert(tk.END, f"{sender}: ", tag)
        self.chat_display.insert(tk.END, f"{message}\n\n", tag)
        
        self.chat_display.config(state='disabled')
        self.chat_display.see(tk.END)
    
    def send_message(self):
        """Send message to AI"""
        message = self.user_input.get().strip()
        if not message or self.is_processing:
            return
        
        self.user_input.delete(0, tk.END)
        self.append_message("You", message, "user")
        self.conversation.add_message("user", message)
        
        self.is_processing = True
        self.send_btn.config(state='disabled')
        
        threading.Thread(target=self._fetch_ai_response, args=(message,), daemon=True).start()
    
    def _fetch_ai_response(self, user_message):
        """Fetch AI response"""
        try:
            payload = {
                "model": MODEL_NAME,
                "messages": self.conversation.get_messages(),
                "temperature": 0.3,
                "max_tokens": 200
            }
            
            response = requests.post(API_URL, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                ai_message = data['choices'][0]['message']['content'].strip()
                ai_message = self._clean_response(ai_message)
                
                self.conversation.add_message("assistant", ai_message)
                self.root.after(0, lambda: self._display_response(ai_message, True))
            else:
                self.root.after(0, lambda: self._display_response(f"Error {response.status_code}", False))
        
        except Exception as e:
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
        self.send_btn.config(state='normal')
        self.user_input.focus()
    
    def _clean_response(self, text):
        """Clean AI response"""
        import re
        if text.strip().startswith('<think>'):
            text = re.sub(r'^<think>.*?(?=\n\n|$)', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'\\boxed\{([^}]+)\}', r'\1', text)
        return text.strip() or "I'm here to help!"
    
    # Quick actions
    def quick_screenshot(self):
        """Quick screenshot action"""
        action = Action(type=ActionType.SCREENSHOT)
        result = self.action_service.execute_action(action)
        self.append_message("System", result.message, "system" if result.success else "error")
        if result.success and result.data:
            messagebox.showinfo("Screenshot", f"Saved to:\n{result.data['path']}")
    
    def quick_type(self):
        """Quick type text action"""
        text = simpledialog.askstring("Type Text", "Enter text to type:")
        if text:
            action = Action(type=ActionType.TYPE, text=text)
            result = self.action_service.execute_action(action)
            self.append_message("System", result.message, "system" if result.success else "error")
    
    def quick_click(self):
        """Quick click action"""
        coords = simpledialog.askstring("Click", "Enter coordinates (x,y):")
        if coords:
            try:
                x, y = map(int, coords.split(','))
                action = Action(type=ActionType.CLICK, x=x, y=y)
                result = self.action_service.execute_action(action)
                self.append_message("System", result.message, "system" if result.success else "error")
            except ValueError:
                messagebox.showerror("Error", "Invalid format. Use: x,y")
    
    def show_action_history(self):
        """Show recent action history"""
        history = self.action_service.get_action_history()
        if not history:
            messagebox.showinfo("Action History", "No actions performed yet.")
            return
        
        history_text = "\n".join([
            f"{i+1}. {r.timestamp.strftime('%H:%M:%S')} - {r.message}"
            for i, r in enumerate(history)
        ])
        messagebox.showinfo("Action History", f"Recent actions:\n\n{history_text}")
    
    def show_saved_commands(self):
        """Show cached commands"""
        commands = self.command_cache.get_popular_commands()
        if not commands:
            messagebox.showinfo("Saved Commands", "No saved commands yet.")
            return
        
        cmd_text = "\n".join([
            f"{i+1}. {c['name']} (used {c.get('usage_count', 0)} times)"
            for i, c in enumerate(commands)
        ])
        messagebox.showinfo("Saved Commands", f"Popular commands:\n\n{cmd_text}")
    
    def clear_chat(self):
        """Clear chat history"""
        if messagebox.askyesno("Clear Chat", "Clear conversation?"):
            self.chat_display.config(state='normal')
            self.chat_display.delete(1.0, tk.END)
            self.chat_display.config(state='disabled')
            self.conversation.clear()
            self.conversation.add_message("system", SYSTEM_PROMPT)
            self.append_message("System", "Chat cleared!", "system")
    
    def toggle_tts(self):
        """Toggle TTS"""
        self.tts_enabled = not self.tts_enabled
        status = "enabled" if self.tts_enabled else "disabled"
        self.append_message("System", f"Text-to-speech {status}", "system")
    
    def toggle_voice(self):
        """Toggle voice input"""
        if not self.voice_agent:
            messagebox.showwarning("Voice Unavailable", "Voice features not available.\nPyAudio required.")
            return
        
        self.voice_listening = not self.voice_listening
        if self.voice_listening:
            if self.voice_agent.test_microphone():
                self.append_message("System", "Voice input activated", "system")
            else:
                self.voice_listening = False
                messagebox.showerror("Microphone Error", "Microphone not available.")
        else:
            self.append_message("System", "Voice input deactivated", "system")
    
    def stop_speech(self):
        """Stop TTS"""
        if self.voice_agent:
            try:
                self.voice_agent.stop_speaking()
                self.append_message("System", "Speech stopped", "system")
            except:
                pass


# =============================================================================
# MAIN
# =============================================================================

def main():
    root = tk.Tk()
    app = EnhancedAIAssistant(root)
    root.mainloop()

if __name__ == "__main__":
    main()
