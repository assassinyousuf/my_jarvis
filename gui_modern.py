"""
Modern AI Assistant GUI - User-Friendly & Responsive

Features:
- Clean, modern interface with smooth animations
- Text chat with typing indicators
- Voice input/output controls
- Clear chat functionality
- Proper error handling
- Responsive layout
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
import requests
import threading
import re
from datetime import datetime
from agent import LocalAI

# Optional: Voice agent
try:
    from voice_agent import VoiceAgent
    VOICE_AVAILABLE = True
except:
    VOICE_AVAILABLE = False
    print("⚠️ Voice features limited")

# =============================================================================
# CONFIGURATION
# =============================================================================

API_URL = "http://192.168.56.1:1234/v1/chat/completions"
MODEL_NAME = "microsoft/phi-4-mini-reasoning"
MAX_MESSAGES = 20

SYSTEM_PROMPT = """Answer in 5 words or less. NO explanations.

Examples:
User: hi
You: Hello!

User: what's 2+2?
You: 4

User: what's 59+1?
You: 60

Just the answer. Nothing else."""


# =============================================================================
# MODERN GUI
# =============================================================================

class ModernChatGUI:
    """Modern, user-friendly AI assistant interface."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("AI Assistant")
        self.root.geometry("1000x700")
        self.root.minsize(900, 650)
        
        # State
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.voice_agent = None
        self.tts_enabled = False
        self.voice_listening = False
        self.is_processing = False
        
        # Modern color scheme
        self.colors = {
            'bg': '#0d1117',
            'surface': '#161b22',
            'surface_light': '#21262d',
            'primary': '#58a6ff',
            'primary_hover': '#1f6feb',
            'success': '#3fb950',
            'warning': '#d29922',
            'danger': '#f85149',
            'text': '#c9d1d9',
            'text_secondary': '#8b949e',
            'border': '#30363d',
            'user_msg': '#238636',
            'ai_msg': '#1f6feb',
        }
        
        self.root.configure(bg=self.colors['bg'])
        
        # Build interface
        self._create_widgets()
        self._setup_bindings()
        
        # Initialize systems
        self.root.after(100, self._initialize)
    
    def _create_widgets(self):
        """Create modern, responsive UI."""
        
        # ============= HEADER =============
        header = tk.Frame(self.root, bg=self.colors['surface'], height=70)
        header.pack(fill=tk.X, pady=(0, 1))
        header.pack_propagate(False)
        
        # Title section
        title_frame = tk.Frame(header, bg=self.colors['surface'])
        title_frame.pack(side=tk.LEFT, padx=20, pady=15)
        
        title = tk.Label(
            title_frame,
            text="AI Assistant",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors['surface'],
            fg=self.colors['text']
        )
        title.pack(side=tk.LEFT)
        
        self.status_indicator = tk.Label(
            title_frame,
            text="●",
            font=("Arial", 14),
            bg=self.colors['surface'],
            fg=self.colors['warning']
        )
        self.status_indicator.pack(side=tk.LEFT, padx=10)
        
        self.status_text = tk.Label(
            title_frame,
            text="Connecting...",
            font=("Segoe UI", 10),
            bg=self.colors['surface'],
            fg=self.colors['text_secondary']
        )
        self.status_text.pack(side=tk.LEFT)
        
        # Header controls
        controls_frame = tk.Frame(header, bg=self.colors['surface'])
        controls_frame.pack(side=tk.RIGHT, padx=20, pady=15)
        
        # Clear chat button
        self.clear_btn = tk.Button(
            controls_frame,
            text="🗑️ Clear",
            font=("Segoe UI", 10),
            bg=self.colors['surface_light'],
            fg=self.colors['text'],
            activebackground=self.colors['primary_hover'],
            activeforeground='white',
            relief=tk.FLAT,
            padx=15,
            pady=8,
            cursor="hand2",
            command=self.clear_chat
        )
        self.clear_btn.pack(side=tk.RIGHT, padx=5)
        
        # TTS toggle
        if VOICE_AVAILABLE:
            self.tts_btn = tk.Button(
                controls_frame,
                text="🔇 TTS",
                font=("Segoe UI", 10),
                bg=self.colors['surface_light'],
                fg=self.colors['text_secondary'],
                activebackground=self.colors['success'],
                activeforeground='white',
                relief=tk.FLAT,
                padx=15,
                pady=8,
                cursor="hand2",
                command=self.toggle_tts
            )
            self.tts_btn.pack(side=tk.RIGHT, padx=5)
            
            # Voice input button
            self.voice_btn = tk.Button(
                controls_frame,
                text="🎤 Voice",
                font=("Segoe UI", 10),
                bg=self.colors['surface_light'],
                fg=self.colors['text'],
                activebackground=self.colors['primary'],
                activeforeground='white',
                relief=tk.FLAT,
                padx=15,
                pady=8,
                cursor="hand2",
                command=self.toggle_voice_input
            )
            self.voice_btn.pack(side=tk.RIGHT, padx=5)
        
        # ============= CHAT AREA =============
        chat_container = tk.Frame(self.root, bg=self.colors['bg'])
        chat_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Chat display with custom scrollbar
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
            spacing1=5,
            spacing3=5
        )
        
        scrollbar = tk.Scrollbar(
            chat_container,
            command=self.chat_display.yview,
            bg=self.colors['surface'],
            troughcolor=self.colors['bg'],
            activebackground=self.colors['primary']
        )
        self.chat_display.configure(yscrollcommand=scrollbar.set)
        
        self.chat_display.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Configure text tags with modern styling
        self.chat_display.tag_config("timestamp", 
            foreground=self.colors['text_secondary'], 
            font=("Segoe UI", 9)
        )
        self.chat_display.tag_config("user_label", 
            foreground=self.colors['success'], 
            font=("Segoe UI", 11, "bold")
        )
        self.chat_display.tag_config("ai_label", 
            foreground=self.colors['ai_msg'], 
            font=("Segoe UI", 11, "bold")
        )
        self.chat_display.tag_config("user_msg", 
            foreground=self.colors['text']
        )
        self.chat_display.tag_config("ai_msg", 
            foreground=self.colors['text']
        )
        self.chat_display.tag_config("error", 
            foreground=self.colors['danger'], 
            font=("Segoe UI", 10, "italic")
        )
        self.chat_display.tag_config("system", 
            foreground=self.colors['warning'], 
            font=("Segoe UI", 10, "italic")
        )
        
        # ============= INPUT AREA =============
        input_container = tk.Frame(self.root, bg=self.colors['bg'])
        input_container.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        # Input frame with border effect
        input_frame = tk.Frame(
            input_container, 
            bg=self.colors['border'], 
            padx=2, 
            pady=2
        )
        input_frame.pack(fill=tk.X)
        
        inner_frame = tk.Frame(input_frame, bg=self.colors['surface'])
        inner_frame.pack(fill=tk.X)
        
        # Text input
        self.user_input = tk.Entry(
            inner_frame,
            font=("Segoe UI", 12),
            bg=self.colors['surface'],
            fg=self.colors['text'],
            insertbackground=self.colors['primary'],
            relief=tk.FLAT,
            insertwidth=2
        )
        self.user_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=15, pady=12)
        
        # Send button
        self.send_btn = tk.Button(
            inner_frame,
            text="Send",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['primary'],
            fg='white',
            activebackground=self.colors['primary_hover'],
            activeforeground='white',
            relief=tk.FLAT,
            padx=30,
            pady=10,
            cursor="hand2",
            command=self.send_message
        )
        self.send_btn.pack(side=tk.RIGHT, padx=10, pady=5)
        
        # Typing indicator (hidden by default)
        self.typing_indicator = tk.Label(
            input_container,
            text="AI is typing...",
            font=("Segoe UI", 9, "italic"),
            bg=self.colors['bg'],
            fg=self.colors['text_secondary']
        )
        # Don't pack it yet - show only when processing
    
    def _setup_bindings(self):
        """Setup keyboard shortcuts."""
        self.user_input.bind('<Return>', lambda e: self.send_message())
        self.user_input.bind('<Shift-Return>', lambda e: None)
        
        # Focus input on startup
        self.user_input.focus()
    
    def _initialize(self):
        """Initialize AI connection and voice."""
        try:
            # Test AI connection
            response = requests.get("http://192.168.56.1:1234/v1/models", timeout=3)
            if response.status_code == 200:
                self.status_indicator.config(fg=self.colors['success'])
                self.status_text.config(text="Connected")
                self.append_message("System", "AI Assistant ready! Type your message below.", "system")
            else:
                raise Exception("API not ready")
        except:
            self.status_indicator.config(fg=self.colors['danger'])
            self.status_text.config(text="Connection failed")
            self.append_message("System", "⚠️ Cannot connect to AI. Check if LM Studio is running.", "error")
        
        # Initialize voice agent
        if VOICE_AVAILABLE:
            try:
                self.voice_agent = VoiceAgent()
            except:
                pass
    
    def append_message(self, sender, message, tag="user_msg"):
        """Add message to chat display with modern styling."""
        self.chat_display.config(state='normal')
        
        # Timestamp
        timestamp = datetime.now().strftime("%H:%M")
        self.chat_display.insert(tk.END, f"[{timestamp}] ", "timestamp")
        
        # Sender
        if sender == "You":
            self.chat_display.insert(tk.END, f"{sender}\n", "user_label")
        elif sender == "AI":
            self.chat_display.insert(tk.END, f"{sender}\n", "ai_label")
        else:
            self.chat_display.insert(tk.END, f"{sender}\n", "system")
        
        # Message
        self.chat_display.insert(tk.END, f"{message}\n\n", tag)
        
        self.chat_display.config(state='disabled')
        self.chat_display.see(tk.END)
    
    def send_message(self):
        """Send user message and get AI response."""
        message = self.user_input.get().strip()
        if not message or self.is_processing:
            return
        
        # Clear input
        self.user_input.delete(0, tk.END)
        
        # Display user message
        self.append_message("You", message, "user_msg")
        
        # Show typing indicator
        self.is_processing = True
        self.typing_indicator.pack(pady=(5, 0))
        self.send_btn.config(state='disabled', bg=self.colors['surface_light'])
        self.user_input.config(state='disabled')
        
        # Get AI response in background
        threading.Thread(target=self._fetch_ai_response, args=(message,), daemon=True).start()
    
    def _fetch_ai_response(self, user_message):
        """Fetch AI response in background thread."""
        try:
            # Add to conversation
            self.messages.append({"role": "user", "content": user_message})
            
            # Prepare API request
            payload = {
                "model": MODEL_NAME,
                "messages": self.messages[-MAX_MESSAGES:],
                "temperature": 0.1,
                "max_tokens": 30,
                "top_p": 0.7,
                "stop": ["\n", ".", "!", "Let", "Okay"]
            }
            
            response = requests.post(API_URL, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                ai_message = data['choices'][0]['message']['content'].strip()
                
                # Clean response
                ai_message = self._clean_response(ai_message)
                
                # Add to conversation history
                self.messages.append({"role": "assistant", "content": ai_message})
                
                # Display response
                self.root.after(0, lambda: self._display_response(ai_message, True))
            else:
                error_msg = f"Error {response.status_code}: Could not get response"
                self.root.after(0, lambda: self._display_response(error_msg, False))
        
        except requests.exceptions.Timeout:
            error_msg = "Request timed out. Please try again."
            self.root.after(0, lambda: self._display_response(error_msg, False))
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            self.root.after(0, lambda: self._display_response(error_msg, False))
    
    def _display_response(self, message, success):
        """Display AI response on main thread."""
        # Hide typing indicator
        self.typing_indicator.pack_forget()
        
        # Display message
        if success:
            self.append_message("AI", message, "ai_msg")
            
            # Speak if TTS enabled
            if self.tts_enabled and self.voice_agent:
                try:
                    self.voice_agent.speak(message, block=False)
                except:
                    pass
        else:
            self.append_message("Error", message, "error")
        
        # Re-enable input
        self.is_processing = False
        self.send_btn.config(state='normal', bg=self.colors['primary'])
        self.user_input.config(state='normal')
        self.user_input.focus()
    
    def _clean_response(self, text):
        """Clean AI response from reasoning artifacts."""
        import re
        
        # Remove unclosed <think> tags
        if text.strip().startswith('<think>'):
            text = re.sub(r'^<think>.*?(?=\n\n|$)', '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # Remove closed think blocks
        text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # Remove LaTeX formatting
        text = re.sub(r'\\boxed\{([^}]+)\}', r'\1', text)
        text = re.sub(r'\$\$([^$]+)\$\$', r'\1', text)
        text = re.sub(r'\$([^$]+)\$', r'\1', text)
        
        # Clean whitespace
        text = re.sub(r'\n{2,}', '\n', text)
        text = text.strip()
        
        # Fallback if empty
        if not text or len(text) < 2:
            return "I'm here to help! Please try asking again."
        
        return text
    
    def clear_chat(self):
        """Clear chat history."""
        if messagebox.askyesno("Clear Chat", "Clear all messages?"):
            self.chat_display.config(state='normal')
            self.chat_display.delete(1.0, tk.END)
            self.chat_display.config(state='disabled')
            
            # Reset conversation
            self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            
            self.append_message("System", "Chat cleared. Ready for new conversation!", "system")
    
    def toggle_tts(self):
        """Toggle text-to-speech."""
        if not VOICE_AVAILABLE or not self.voice_agent:
            messagebox.showwarning("TTS Unavailable", "Voice features not available.")
            return
        
        self.tts_enabled = not self.tts_enabled
        
        if self.tts_enabled:
            self.tts_btn.config(
                text="🔊 TTS",
                bg=self.colors['success'],
                fg='white'
            )
        else:
            self.tts_btn.config(
                text="🔇 TTS",
                bg=self.colors['surface_light'],
                fg=self.colors['text_secondary']
            )
            # Stop any ongoing speech
            try:
                self.voice_agent.stop_speaking()
            except:
                pass
    
    def toggle_voice_input(self):
        """Toggle voice input mode."""
        if not VOICE_AVAILABLE or not self.voice_agent:
            messagebox.showwarning("Voice Unavailable", "Voice input not available.")
            return
        
        if not self.voice_listening:
            # Start listening
            if not self.voice_agent.test_microphone():
                messagebox.showerror("Microphone Error", "Microphone not available.")
                return
            
            self.voice_listening = True
            self.voice_btn.config(
                text="🎤 Listening...",
                bg=self.colors['danger']
            )
            self.voice_agent.start_continuous_listening(self._on_voice_command)
        else:
            # Stop listening
            self.voice_listening = False
            self.voice_btn.config(
                text="🎤 Voice",
                bg=self.colors['surface_light']
            )
            self.voice_agent.stop_listening()
    
    def _on_voice_command(self, command):
        """Handle voice command."""
        if command:
            self.user_input.delete(0, tk.END)
            self.user_input.insert(0, command)
            self.send_message()


# =============================================================================
# MAIN
# =============================================================================

def main():
    root = tk.Tk()
    app = ModernChatGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
