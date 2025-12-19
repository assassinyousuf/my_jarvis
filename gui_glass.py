"""
Glassmorphism AI Assistant - Modern Glass Theme

Features:
- Beautiful glassmorphism UI design
- Text chat with AI
- Voice input/output
- Desktop automation controls
- Email automation
- Settings panel
- All features properly integrated
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk, font as tkfont
import requests
import threading
import re
import json
from datetime import datetime
from pathlib import Path

# Import our agents
try:
    from agent import LocalAI
    from voice_agent import VoiceAgent
    import auto_agent
    from email_agent import GmailAutomation
    AGENTS_AVAILABLE = True
except Exception as e:
    print(f"⚠️ Some agents unavailable: {e}")
    AGENTS_AVAILABLE = False

# =============================================================================
# CONFIGURATION
# =============================================================================

API_URL = "http://192.168.56.1:1234/v1/chat/completions"
MODEL_NAME = "microsoft/phi-4-mini-reasoning"
MAX_MESSAGES = 20

SYSTEM_PROMPT = """You are a helpful AI assistant. Be concise and clear.

Rules:
- Answer directly without showing reasoning
- Keep responses under 3 sentences
- Be friendly and professional

Examples:
User: hi -> You: Hello! How can I help you today?
User: 59+1 -> You: 60
User: what can you do -> You: I can chat, answer questions, help with tasks, and more!"""

# =============================================================================
# GLASSMORPHISM GUI
# =============================================================================

class GlassChatGUI:
    """Modern AI Assistant with Glassmorphism Design."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("AI Assistant")
        self.root.geometry("1100x750")
        self.root.minsize(1000, 700)
        
        # State
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.ai = None
        self.voice_agent = None
        self.gmail_agent = None
        self.tts_enabled = False
        self.voice_listening = False
        self.is_processing = False
        self.show_automation = False
        
        # Glassmorphism color palette
        self.colors = {
            # Base colors with transparency effect
            'bg_gradient_start': '#0f172a',
            'bg_gradient_end': '#1e293b',
            'glass_bg': '#1e293b',
            'glass_light': '#334155',
            'glass_border': '#475569',
            'glass_hover': '#3b4a63',
            
            # Accent colors
            'primary': '#3b82f6',
            'primary_light': '#60a5fa',
            'primary_dark': '#2563eb',
            'success': '#10b981',
            'success_light': '#34d399',
            'warning': '#f59e0b',
            'danger': '#ef4444',
            'danger_light': '#f87171',
            
            # Text colors
            'text': '#f1f5f9',
            'text_secondary': '#94a3b8',
            'text_dim': '#64748b',
            
            # Message colors
            'user_bubble': '#3b82f6',
            'ai_bubble': '#8b5cf6',
            'system_bubble': '#06b6d4',
        }
        
        # Apply background gradient
        self.root.configure(bg=self.colors['bg_gradient_start'])
        
        # Build interface
        self._create_widgets()
        self._setup_bindings()
        
        # Initialize
        self.root.after(100, self._initialize_systems)
    
    def _create_widgets(self):
        """Create glassmorphism UI components."""
        
        # ============= SIDEBAR =============
        sidebar = tk.Frame(
            self.root,
            bg=self.colors['glass_bg'],
            width=280
        )
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)
        
        # Sidebar header
        sidebar_header = tk.Frame(sidebar, bg=self.colors['glass_bg'])
        sidebar_header.pack(fill=tk.X, padx=20, pady=20)
        
        logo_label = tk.Label(
            sidebar_header,
            text="🤖",
            font=("Segoe UI", 32),
            bg=self.colors['glass_bg'],
            fg=self.colors['text']
        )
        logo_label.pack()
        
        title_label = tk.Label(
            sidebar_header,
            text="AI Assistant",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['glass_bg'],
            fg=self.colors['text']
        )
        title_label.pack(pady=(5, 0))
        
        subtitle_label = tk.Label(
            sidebar_header,
            text="Your intelligent companion",
            font=("Segoe UI", 9),
            bg=self.colors['glass_bg'],
            fg=self.colors['text_secondary']
        )
        subtitle_label.pack()
        
        # Connection status
        status_frame = tk.Frame(sidebar, bg=self.colors['glass_light'], padx=15, pady=10)
        status_frame.pack(fill=tk.X, padx=15, pady=(10, 20))
        
        self.status_dot = tk.Label(
            status_frame,
            text="●",
            font=("Arial", 12),
            bg=self.colors['glass_light'],
            fg=self.colors['warning']
        )
        self.status_dot.pack(side=tk.LEFT)
        
        self.status_label = tk.Label(
            status_frame,
            text="Connecting...",
            font=("Segoe UI", 10),
            bg=self.colors['glass_light'],
            fg=self.colors['text']
        )
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        # Divider
        tk.Frame(sidebar, bg=self.colors['glass_border'], height=1).pack(fill=tk.X, padx=20, pady=10)
        
        # Voice Controls
        voice_section = tk.Label(
            sidebar,
            text="Voice Controls",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['glass_bg'],
            fg=self.colors['text']
        )
        voice_section.pack(anchor='w', padx=20, pady=(10, 10))
        
        # TTS Toggle
        self.tts_btn = self._create_glass_button(
            sidebar,
            "🔇 Text-to-Speech",
            self.toggle_tts,
            self.colors['glass_light']
        )
        
        # Voice Input Toggle
        self.voice_input_btn = self._create_glass_button(
            sidebar,
            "🎤 Voice Input",
            self.toggle_voice_input,
            self.colors['glass_light']
        )
        
        # Stop Speaking
        self.stop_speech_btn = self._create_glass_button(
            sidebar,
            "⏹️ Stop Speaking",
            self.stop_speaking,
            self.colors['danger']
        )
        
        # Divider
        tk.Frame(sidebar, bg=self.colors['glass_border'], height=1).pack(fill=tk.X, padx=20, pady=15)
        
        # Automation Section
        automation_section = tk.Label(
            sidebar,
            text="Automation",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['glass_bg'],
            fg=self.colors['text']
        )
        automation_section.pack(anchor='w', padx=20, pady=(10, 10))
        
        # Toggle Automation Panel
        self.automation_toggle_btn = self._create_glass_button(
            sidebar,
            "⚙️ Show Tools",
            self.toggle_automation_panel,
            self.colors['primary']
        )
        
        # Divider
        tk.Frame(sidebar, bg=self.colors['glass_border'], height=1).pack(fill=tk.X, padx=20, pady=15)
        
        # Actions
        actions_section = tk.Label(
            sidebar,
            text="Actions",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['glass_bg'],
            fg=self.colors['text']
        )
        actions_section.pack(anchor='w', padx=20, pady=(10, 10))
        
        # Clear Chat
        self._create_glass_button(
            sidebar,
            "🗑️ Clear Chat",
            self.clear_chat,
            self.colors['glass_light']
        )
        
        # Settings (placeholder)
        self._create_glass_button(
            sidebar,
            "⚙️ Settings",
            self.show_settings,
            self.colors['glass_light']
        )
        
        # ============= MAIN CONTENT AREA =============
        main_container = tk.Frame(self.root, bg=self.colors['bg_gradient_end'])
        main_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Header
        header = tk.Frame(main_container, bg=self.colors['glass_bg'], height=70)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        header_content = tk.Frame(header, bg=self.colors['glass_bg'])
        header_content.pack(fill=tk.BOTH, expand=True, padx=25, pady=15)
        
        chat_title = tk.Label(
            header_content,
            text="Chat",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors['glass_bg'],
            fg=self.colors['text']
        )
        chat_title.pack(side=tk.LEFT)
        
        # Online indicator
        online_frame = tk.Frame(header_content, bg=self.colors['glass_bg'])
        online_frame.pack(side=tk.RIGHT)
        
        self.online_dot = tk.Label(
            online_frame,
            text="●",
            font=("Arial", 10),
            bg=self.colors['glass_bg'],
            fg=self.colors['text_dim']
        )
        self.online_dot.pack(side=tk.LEFT, padx=(0, 5))
        
        self.online_label = tk.Label(
            online_frame,
            text="Offline",
            font=("Segoe UI", 10),
            bg=self.colors['glass_bg'],
            fg=self.colors['text_secondary']
        )
        self.online_label.pack(side=tk.LEFT)
        
        # Chat Container
        chat_outer = tk.Frame(main_container, bg=self.colors['bg_gradient_end'])
        chat_outer.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # Glass effect for chat
        chat_glass = tk.Frame(
            chat_outer,
            bg=self.colors['glass_bg'],
            highlightthickness=1,
            highlightbackground=self.colors['glass_border']
        )
        chat_glass.pack(fill=tk.BOTH, expand=True)
        
        # Chat display
        self.chat_display = tk.Text(
            chat_glass,
            wrap='word',
            font=("Segoe UI", 11),
            bg=self.colors['glass_bg'],
            fg=self.colors['text'],
            insertbackground=self.colors['primary'],
            relief=tk.FLAT,
            padx=20,
            pady=20,
            state='disabled',
            spacing1=8,
            spacing3=8,
            cursor="arrow"
        )
        
        scrollbar = tk.Scrollbar(
            chat_glass,
            command=self.chat_display.yview,
            bg=self.colors['glass_bg'],
            troughcolor=self.colors['glass_bg'],
            activebackground=self.colors['primary'],
            width=12
        )
        self.chat_display.configure(yscrollcommand=scrollbar.set)
        
        self.chat_display.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Configure tags
        self.chat_display.tag_config("timestamp", 
            foreground=self.colors['text_dim'], 
            font=("Segoe UI", 9)
        )
        self.chat_display.tag_config("user", 
            foreground=self.colors['text'],
            background=self.colors['user_bubble'],
            font=("Segoe UI", 11),
            lmargin1=10, lmargin2=10, rmargin=10,
            spacing1=8, spacing3=8
        )
        self.chat_display.tag_config("ai", 
            foreground=self.colors['text'],
            background=self.colors['ai_bubble'],
            font=("Segoe UI", 11),
            lmargin1=10, lmargin2=10, rmargin=10,
            spacing1=8, spacing3=8
        )
        self.chat_display.tag_config("system", 
            foreground=self.colors['text_secondary'],
            font=("Segoe UI", 10, "italic"),
            justify='center'
        )
        self.chat_display.tag_config("error", 
            foreground=self.colors['danger_light'],
            font=("Segoe UI", 10, "italic")
        )
        
        # Input Area
        input_container = tk.Frame(main_container, bg=self.colors['bg_gradient_end'])
        input_container.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        # Typing indicator
        self.typing_frame = tk.Frame(input_container, bg=self.colors['bg_gradient_end'])
        self.typing_label = tk.Label(
            self.typing_frame,
            text="● ● ● AI is typing",
            font=("Segoe UI", 9, "italic"),
            bg=self.colors['bg_gradient_end'],
            fg=self.colors['text_secondary']
        )
        self.typing_label.pack(pady=5)
        
        # Glass input frame
        input_glass = tk.Frame(
            input_container,
            bg=self.colors['glass_bg'],
            highlightthickness=1,
            highlightbackground=self.colors['glass_border']
        )
        input_glass.pack(fill=tk.X)
        
        input_inner = tk.Frame(input_glass, bg=self.colors['glass_bg'])
        input_inner.pack(fill=tk.X, padx=5, pady=5)
        
        # Input field
        self.user_input = tk.Entry(
            input_inner,
            font=("Segoe UI", 12),
            bg=self.colors['glass_light'],
            fg=self.colors['text'],
            insertbackground=self.colors['primary'],
            relief=tk.FLAT,
            insertwidth=2,
            highlightthickness=0
        )
        self.user_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 10), pady=8)
        
        # Send button with glass effect
        self.send_btn = tk.Button(
            input_inner,
            text="Send ➤",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['primary'],
            fg='white',
            activebackground=self.colors['primary_light'],
            activeforeground='white',
            relief=tk.FLAT,
            padx=25,
            pady=10,
            cursor="hand2",
            command=self.send_message,
            borderwidth=0
        )
        self.send_btn.pack(side=tk.RIGHT, padx=5)
        
        # ============= AUTOMATION PANEL (Hidden by default) =============
        self.automation_panel = tk.Frame(
            main_container,
            bg=self.colors['glass_bg'],
            highlightthickness=1,
            highlightbackground=self.colors['glass_border']
        )
        # Don't pack yet - will show on toggle
        
        automation_header = tk.Label(
            self.automation_panel,
            text="🛠️ Automation Tools",
            font=("Segoe UI", 14, "bold"),
            bg=self.colors['glass_bg'],
            fg=self.colors['text']
        )
        automation_header.pack(pady=15)
        
        # Desktop Automation
        desktop_frame = tk.LabelFrame(
            self.automation_panel,
            text="Desktop Control",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['glass_bg'],
            fg=self.colors['text'],
            borderwidth=1,
            relief=tk.FLAT
        )
        desktop_frame.pack(fill=tk.X, padx=20, pady=10)
        
        btn_frame1 = tk.Frame(desktop_frame, bg=self.colors['glass_bg'])
        btn_frame1.pack(fill=tk.X, padx=10, pady=10)
        
        self._create_small_button(btn_frame1, "📝 Type Text", self.automation_type_text)
        self._create_small_button(btn_frame1, "🖱️ Click", self.automation_click)
        self._create_small_button(btn_frame1, "📸 Screenshot", self.automation_screenshot)
        
        # Email Automation
        email_frame = tk.LabelFrame(
            self.automation_panel,
            text="Email Automation",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['glass_bg'],
            fg=self.colors['text'],
            borderwidth=1,
            relief=tk.FLAT
        )
        email_frame.pack(fill=tk.X, padx=20, pady=10)
        
        btn_frame2 = tk.Frame(email_frame, bg=self.colors['glass_bg'])
        btn_frame2.pack(fill=tk.X, padx=10, pady=10)
        
        self._create_small_button(btn_frame2, "📧 Open Gmail", self.automation_open_gmail)
        self._create_small_button(btn_frame2, "✉️ Compose Email", self.automation_compose_email)
    
    def _create_glass_button(self, parent, text, command, bg_color):
        """Create a glassmorphism styled button."""
        btn = tk.Button(
            parent,
            text=text,
            font=("Segoe UI", 10),
            bg=bg_color,
            fg=self.colors['text'],
            activebackground=self.colors['glass_hover'],
            activeforeground=self.colors['text'],
            relief=tk.FLAT,
            padx=15,
            pady=10,
            cursor="hand2",
            command=command,
            anchor='w',
            borderwidth=0
        )
        btn.pack(fill=tk.X, padx=15, pady=5)
        
        # Hover effects
        def on_enter(e):
            btn['bg'] = self.colors['glass_hover']
        
        def on_leave(e):
            btn['bg'] = bg_color
        
        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)
        
        return btn
    
    def _create_small_button(self, parent, text, command):
        """Create small automation buttons."""
        btn = tk.Button(
            parent,
            text=text,
            font=("Segoe UI", 9),
            bg=self.colors['glass_light'],
            fg=self.colors['text'],
            activebackground=self.colors['primary'],
            activeforeground='white',
            relief=tk.FLAT,
            padx=10,
            pady=6,
            cursor="hand2",
            command=command
        )
        btn.pack(side=tk.LEFT, padx=5, pady=5)
        return btn
    
    def _setup_bindings(self):
        """Setup keyboard shortcuts."""
        self.user_input.bind('<Return>', lambda e: self.send_message())
        self.user_input.focus()
    
    def _initialize_systems(self):
        """Initialize AI and agents."""
        try:
            # Test API connection
            response = requests.get("http://192.168.56.1:1234/v1/models", timeout=3)
            if response.status_code == 200:
                self.status_dot.config(fg=self.colors['success'])
                self.status_label.config(text="Connected")
                self.online_dot.config(fg=self.colors['success'])
                self.online_label.config(text="Online")
                self.append_message("System", "✨ AI Assistant ready! Start chatting below.", "system")
            else:
                raise Exception("API not ready")
        except:
            self.status_dot.config(fg=self.colors['danger'])
            self.status_label.config(text="Connection Failed")
            self.append_message("System", "⚠️ Cannot connect to LM Studio. Check if it's running at http://192.168.56.1:1234", "error")
        
        # Initialize voice agent
        try:
            self.voice_agent = VoiceAgent()
        except:
            pass
    
    def append_message(self, sender, message, tag="user"):
        """Add message to chat with glassmorphism styling."""
        self.chat_display.config(state='normal')
        
        if tag == "system":
            # System messages centered
            self.chat_display.insert(tk.END, f"\n{message}\n\n", tag)
        elif tag == "error":
            self.chat_display.insert(tk.END, f"⚠️ {message}\n\n", tag)
        else:
            # Regular messages with bubble effect
            timestamp = datetime.now().strftime("%H:%M")
            
            if sender == "You":
                self.chat_display.insert(tk.END, f"\n{timestamp} ", "timestamp")
                self.chat_display.insert(tk.END, f" You ", "timestamp")
                self.chat_display.insert(tk.END, f"\n{message}\n", "user")
            else:
                self.chat_display.insert(tk.END, f"\n{timestamp} ", "timestamp")
                self.chat_display.insert(tk.END, f" AI ", "timestamp")
                self.chat_display.insert(tk.END, f"\n{message}\n", "ai")
        
        self.chat_display.config(state='disabled')
        self.chat_display.see(tk.END)
    
    def send_message(self):
        """Send message to AI."""
        message = self.user_input.get().strip()
        if not message or self.is_processing:
            return
        
        self.user_input.delete(0, tk.END)
        self.append_message("You", message, "user")
        
        # Show typing indicator
        self.is_processing = True
        self.typing_frame.pack(before=self.user_input.master.master, pady=(0, 5))
        self.send_btn.config(state='disabled', bg=self.colors['glass_light'])
        self.user_input.config(state='disabled')
        
        # Get AI response
        threading.Thread(target=self._fetch_ai_response, args=(message,), daemon=True).start()
    
    def _fetch_ai_response(self, user_message):
        """Fetch AI response in background."""
        try:
            self.messages.append({"role": "user", "content": user_message})
            
            payload = {
                "model": MODEL_NAME,
                "messages": self.messages[-MAX_MESSAGES:],
                "temperature": 0.3,
                "max_tokens": 150,
                "top_p": 0.8
            }
            
            response = requests.post(API_URL, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                ai_message = data['choices'][0]['message']['content'].strip()
                ai_message = self._clean_response(ai_message)
                self.messages.append({"role": "assistant", "content": ai_message})
                self.root.after(0, lambda: self._display_response(ai_message, True))
            else:
                error_msg = f"Error {response.status_code}"
                self.root.after(0, lambda: self._display_response(error_msg, False))
        
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            self.root.after(0, lambda: self._display_response(error_msg, False))
    
    def _display_response(self, message, success):
        """Display AI response."""
        self.typing_frame.pack_forget()
        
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
        self.send_btn.config(state='normal', bg=self.colors['primary'])
        self.user_input.config(state='normal')
        self.user_input.focus()
    
    def _clean_response(self, text):
        """Clean AI response."""
        import re
        
        # Remove think tags
        if text.strip().startswith('<think>'):
            text = re.sub(r'^<think>.*?(?=\n\n|$)', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # Remove LaTeX
        text = re.sub(r'\\boxed\{([^}]+)\}', r'\1', text)
        text = re.sub(r'\$\$([^$]+)\$\$', r'\1', text)
        text = re.sub(r'\$([^$]+)\$', r'\1', text)
        
        text = re.sub(r'\n{2,}', '\n', text).strip()
        
        return text if text else "I'm here to help!"
    
    def clear_chat(self):
        """Clear chat history."""
        if messagebox.askyesno("Clear Chat", "Clear all messages?"):
            self.chat_display.config(state='normal')
            self.chat_display.delete(1.0, tk.END)
            self.chat_display.config(state='disabled')
            self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            self.append_message("System", "Chat cleared!", "system")
    
    def toggle_tts(self):
        """Toggle text-to-speech."""
        if not self.voice_agent:
            messagebox.showwarning("TTS Unavailable", "Voice features not available.")
            return
        
        self.tts_enabled = not self.tts_enabled
        
        if self.tts_enabled:
            self.tts_btn.config(text="🔊 Text-to-Speech", bg=self.colors['success'])
        else:
            self.tts_btn.config(text="🔇 Text-to-Speech", bg=self.colors['glass_light'])
            try:
                self.voice_agent.stop_speaking()
            except:
                pass
    
    def toggle_voice_input(self):
        """Toggle voice input."""
        if not self.voice_agent:
            messagebox.showwarning("Voice Unavailable", "Voice input not available.\n\nVoice agent not initialized.")
            return
        
        if not self.voice_listening:
            if not self.voice_agent.test_microphone():
                messagebox.showerror("Microphone Error", 
                    "Microphone not available.\n\n" +
                    "PyAudio is not installed.\n\n" +
                    "To fix:\n" +
                    "1. Install Visual C++ Build Tools\n" +
                    "2. Run: pip install pyaudio\n\n" +
                    "Or use Python 3.10-3.12 instead of 3.14")
                return
            
            self.voice_listening = True
            self.voice_input_btn.config(text="🎤 Listening...", bg=self.colors['danger'])
            self.voice_agent.start_continuous_listening(self._on_voice_command)
        else:
            self.voice_listening = False
            self.voice_input_btn.config(text="🎤 Voice Input", bg=self.colors['glass_light'])
            self.voice_agent.stop_listening()
    
    def _on_voice_command(self, command):
        """Handle voice command."""
        if command:
            self.user_input.delete(0, tk.END)
            self.user_input.insert(0, command)
            self.send_message()
    
    def stop_speaking(self):
        """Stop TTS."""
        if self.voice_agent:
            try:
                self.voice_agent.stop_speaking()
                self.append_message("System", "Speech stopped.", "system")
            except:
                pass
    
    def toggle_automation_panel(self):
        """Toggle automation tools panel."""
        self.show_automation = not self.show_automation
        
        if self.show_automation:
            self.automation_panel.pack(fill=tk.BOTH, expand=False, padx=20, pady=(0, 15), before=self.user_input.master.master)
            self.automation_toggle_btn.config(text="⚙️ Hide Tools")
        else:
            self.automation_panel.pack_forget()
            self.automation_toggle_btn.config(text="⚙️ Show Tools")
    
    def show_settings(self):
        """Show settings dialog."""
        messagebox.showinfo("Settings", "Settings panel coming soon!\n\nCurrent config:\n- Model: Phi-4-mini-reasoning\n- Max tokens: 150\n- Temperature: 0.3")
    
    # Automation methods
    def automation_type_text(self):
        """Automation: Type text."""
        import tkinter.simpledialog as simpledialog
        text = simpledialog.askstring("Type Text", "Enter text to type:")
        if text:
            try:
                import auto_agent
                auto_agent.type_text(text, interval=0.05)
                self.append_message("System", f"✓ Typed: {text}", "system")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to type text:\n{str(e)}")
    
    def automation_click(self):
        """Automation: Click at position."""
        import tkinter.simpledialog as simpledialog
        coords = simpledialog.askstring("Click", "Enter coordinates (x,y):\n\nTip: Hover mouse to see coordinates in most apps")
        if coords:
            try:
                x, y = map(int, coords.split(','))
                import auto_agent
                auto_agent.click(x, y)
                self.append_message("System", f"✓ Clicked at ({x}, {y})", "system")
            except ValueError:
                messagebox.showerror("Error", "Invalid format. Use: x,y (e.g., 100,200)")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to click:\n{str(e)}")
    
    def automation_screenshot(self):
        """Automation: Take screenshot."""
        try:
            import auto_agent
            from pathlib import Path
            filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            auto_agent.screenshot(filename)
            full_path = Path(filename).absolute()
            self.append_message("System", f"✓ Screenshot saved:\n{full_path}", "system")
            messagebox.showinfo("Screenshot Saved", f"Screenshot saved to:\n{full_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to take screenshot:\n{str(e)}")
    
    def automation_open_gmail(self):
        """Automation: Open Gmail."""
        self.append_message("System", "Opening Gmail...", "system")
        try:
            from email_agent import GmailAutomation
            if not self.gmail_agent:
                self.gmail_agent = GmailAutomation()
            threading.Thread(target=self.gmail_agent.start, daemon=True).start()
            self.append_message("System", "✓ Gmail opening in browser...", "system")
        except ImportError:
            messagebox.showerror("Error", "Email agent not available.\nMake sure Playwright is installed:\npip install playwright\nplaywright install chromium")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open Gmail:\n{str(e)}")
    
    def automation_compose_email(self):
        """Automation: Compose email."""
        messagebox.showinfo("Compose Email", "Email composition feature requires Gmail to be open.\n\nPlease open Gmail first, then use voice commands like:\n'Send email to [address]'")


# =============================================================================
# MAIN
# =============================================================================

def main():
    root = tk.Tk()
    app = GlassChatGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
