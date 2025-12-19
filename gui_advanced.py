"""
Advanced GUI - Multimodal AI Assistant

Integrated interface with:
- Text chat
- Voice commands
- Hand gesture recognition
- AI response with TTS
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
import requests
import threading
import json
import re
from datetime import datetime
from PIL import Image, ImageTk

# Optional: OpenCV for video display
try:
    import cv2
    import numpy as np
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False
    print("⚠️ OpenCV not available - video preview disabled")

# Import our modules
from agent import LocalAI
import auto_agent
from voice_agent import VoiceAgent

# Optional: gesture recognition (requires MediaPipe - Python 3.12 or lower)
try:
    from gesture_agent import GestureAgent
    GESTURE_AVAILABLE = True
except ImportError:
    GESTURE_AVAILABLE = False
    print("⚠️ Gesture recognition not available (MediaPipe requires Python <= 3.12)")


# =============================================================================
# CONFIGURATION
# =============================================================================

API_URL = "http://192.168.56.1:1234/v1/chat/completions"
MODEL_NAME = "microsoft/phi-4-mini-reasoning"
MAX_MESSAGES = 50

SYSTEM_PROMPT = """Answer in 5 words or less. NO explanations.

Examples:
User: hi
You: Hello!

User: what's 2+2?
You: 4

User: what's 9+8?
You: 17

User: what's 59+1?
You: 60

Just the answer. Nothing else."""


# =============================================================================
# ADVANCED GUI
# =============================================================================

class AdvancedChatGUI:
    """Advanced multimodal AI assistant GUI."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🤖 Advanced AI Assistant - Voice & Gestures")
        self.root.geometry("900x750")
        self.root.minsize(800, 600)
        
        # AI and agents
        self.ai = None
        self.voice_agent = None
        self.gesture_agent = None if not GESTURE_AVAILABLE else None
        
        # Conversation history
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        
        # Mode states
        self.voice_mode = False
        self.gesture_mode = False
        self.tts_enabled = True
        
        # Colors
        self.bg_color = "#1e1e1e"
        self.fg_color = "#d4d4d4"
        self.input_bg = "#2d2d2d"
        self.user_color = "#569cd6"
        self.ai_color = "#4ec9b0"
        self.voice_color = "#ce9178"
        self.gesture_color = "#dcdcaa"
        self.button_color = "#0e639c"
        
        self.root.configure(bg=self.bg_color)
        
        # Build GUI
        self._create_widgets()
        self._setup_bindings()
        
        # Initialize
        self.root.after(100, self._initialize_systems)
    
    def _create_widgets(self):
        """Create all GUI widgets."""
        
        # Top frame - Title and controls
        top_frame = tk.Frame(self.root, bg=self.bg_color)
        top_frame.pack(fill=tk.X, padx=15, pady=(15, 5))
        
        title_label = tk.Label(
            top_frame,
            text="🤖 Advanced AI Assistant",
            font=("Segoe UI", 16, "bold"),
            bg=self.bg_color,
            fg=self.fg_color
        )
        title_label.pack(side=tk.LEFT)
        
        # Status indicators
        status_frame = tk.Frame(top_frame, bg=self.bg_color)
        status_frame.pack(side=tk.RIGHT)
        
        self.ai_status = tk.Label(
            status_frame,
            text="AI: ●",
            font=("Segoe UI", 9),
            bg=self.bg_color,
            fg="#ffa500"
        )
        self.ai_status.pack(side=tk.LEFT, padx=5)
        
        self.voice_status = tk.Label(
            status_frame,
            text="🎤 Voice",
            font=("Segoe UI", 9),
            bg=self.bg_color,
            fg="#666666"
        )
        self.voice_status.pack(side=tk.LEFT, padx=5)
        
        self.gesture_status = tk.Label(
            status_frame,
            text="✋ Gesture",
            font=("Segoe UI", 9),
            bg=self.bg_color,
            fg="#666666"
        )
        self.gesture_status.pack(side=tk.LEFT, padx=5)
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg=self.bg_color)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)
        
        # Left side - Chat
        chat_frame = tk.Frame(content_frame, bg=self.bg_color)
        chat_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Chat display
        self.chat_display = tk.Text(
            chat_frame,
            wrap='word',
            font=("Consolas", 10),
            bg=self.input_bg,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            relief=tk.FLAT,
            padx=12,
            pady=12,
            state='disabled'
        )
        
        chat_scroll = tk.Scrollbar(chat_frame, command=self.chat_display.yview)
        self.chat_display.configure(yscrollcommand=chat_scroll.set)
        
        self.chat_display.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        chat_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Configure text tags
        self.chat_display.tag_config("user", foreground=self.user_color, font=("Consolas", 10, "bold"))
        self.chat_display.tag_config("ai", foreground=self.ai_color)
        self.chat_display.tag_config("voice", foreground=self.voice_color, font=("Consolas", 10, "italic"))
        self.chat_display.tag_config("gesture", foreground=self.gesture_color, font=("Consolas", 10, "italic"))
        self.chat_display.tag_config("error", foreground="#f48771")
        self.chat_display.tag_config("timestamp", foreground="#888888", font=("Consolas", 8))
        
        # Right side - Video preview and controls
        right_frame = tk.Frame(content_frame, bg=self.bg_color, width=320)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        right_frame.pack_propagate(False)
        
        # Video preview label
        video_label = tk.Label(
            right_frame,
            text="Camera Preview",
            font=("Segoe UI", 11, "bold"),
            bg=self.bg_color,
            fg=self.fg_color
        )
        video_label.pack(pady=(0, 10))
        
        # Video canvas
        self.video_canvas = tk.Label(
            right_frame,
            bg="#000000",
            width=320,
            height=240
        )
        self.video_canvas.pack()
        
        # Mode controls
        controls_frame = tk.Frame(right_frame, bg=self.bg_color)
        controls_frame.pack(fill=tk.X, pady=20)
        
        # Voice mode toggle
        self.voice_toggle = tk.Button(
            controls_frame,
            text="🎤 Voice Mode: OFF",
            font=("Segoe UI", 10, "bold"),
            bg="#3e3e3e",
            fg=self.fg_color,
            relief=tk.FLAT,
            padx=15,
            pady=10,
            command=self.toggle_voice_mode,
            cursor="hand2"
        )
        self.voice_toggle.pack(fill=tk.X, pady=5)
        
        # Gesture mode toggle
        self.gesture_toggle = tk.Button(
            controls_frame,
            text="✋ Gesture Mode: OFF",
            font=("Segoe UI", 10, "bold"),
            bg="#3e3e3e",
            fg=self.fg_color,
            relief=tk.FLAT,
            padx=15,
            pady=10,
            command=self.toggle_gesture_mode,
            cursor="hand2"
        )
        self.gesture_toggle.pack(fill=tk.X, pady=5)
        
        # TTS toggle
        self.tts_toggle = tk.Button(
            controls_frame,
            text="🔊 TTS: ON",
            font=("Segoe UI", 10),
            bg="#3e3e3e",
            fg=self.fg_color,
            relief=tk.FLAT,
            padx=15,
            pady=8,
            command=self.toggle_tts,
            cursor="hand2"
        )
        self.tts_toggle.pack(fill=tk.X, pady=5)
        
        # Stop Speech button
        self.stop_speech_button = tk.Button(
            controls_frame,
            text="🛑 Stop Speech",
            font=("Segoe UI", 10),
            bg="#8b0000",
            fg="#ffffff",
            relief=tk.FLAT,
            padx=15,
            pady=8,
            command=self.stop_speech,
            cursor="hand2"
        )
        self.stop_speech_button.pack(fill=tk.X, pady=5)
        
        # Help text
        help_text = tk.Label(
            right_frame,
            text="Voice: Say commands\nGestures:\n• Open hand = Open Gmail\n• Fist = Close\n• Peace = Screenshot\n• OK = Send email\n• Thumbs up/down",
            font=("Segoe UI", 8),
            bg=self.bg_color,
            fg="#888888",
            justify=tk.LEFT
        )
        help_text.pack(pady=10)
        
        # Bottom frame - Input
        input_frame = tk.Frame(self.root, bg=self.bg_color)
        input_frame.pack(fill=tk.X, padx=15, pady=(5, 15))
        
        self.user_input = tk.Entry(
            input_frame,
            font=("Segoe UI", 11),
            bg=self.input_bg,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            relief=tk.FLAT
        )
        self.user_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, ipady=10, padx=(0, 8))
        
        button_frame = tk.Frame(input_frame, bg=self.bg_color)
        button_frame.pack(side=tk.RIGHT)
        
        self.send_button = tk.Button(
            button_frame,
            text="Send",
            font=("Segoe UI", 10, "bold"),
            bg=self.button_color,
            fg="#ffffff",
            relief=tk.FLAT,
            padx=20,
            pady=10,
            command=self.send_message,
            cursor="hand2"
        )
        self.send_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.clear_button = tk.Button(
            button_frame,
            text="Clear",
            font=("Segoe UI", 10),
            bg="#3e3e3e",
            fg=self.fg_color,
            relief=tk.FLAT,
            padx=15,
            pady=10,
            command=self.clear_chat,
            cursor="hand2"
        )
        self.clear_button.pack(side=tk.LEFT)
    
    def _setup_bindings(self):
        """Setup keyboard bindings."""
        self.user_input.bind("<Return>", lambda e: self.send_message())
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def _initialize_systems(self):
        """Initialize AI and agents."""
        try:
            # Initialize AI
            self.ai = LocalAI()
            if self.ai.is_online():
                self.ai_status.config(text="AI: ●", fg="#4ec9b0")
                self.append_to_chat("System", "AI connected", "ai")
            else:
                self.ai_status.config(text="AI: ●", fg="#f48771")
                self.append_to_chat("System", "⚠️ AI offline", "error")
            
            # Initialize voice agent
            self.voice_agent = VoiceAgent()
            
            # Initialize gesture agent
            if GESTURE_AVAILABLE:
                self.gesture_agent = GestureAgent()
            else:
                self.gesture_toggle.config(state='disabled', text="✋ Gesture: Unavailable")
            
            self.append_to_chat("System", "Advanced AI Assistant ready!\nType, speak, or use gestures.", "ai")
            
        except Exception as e:
            self.append_to_chat("System", f"Error initializing: {e}", "error")
        
        self.user_input.focus()
    
    def append_to_chat(self, sender, message, tag=""):
        """Append message to chat display."""
        self.chat_display.config(state='normal')
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.chat_display.insert(tk.END, f"[{timestamp}] ", "timestamp")
        self.chat_display.insert(tk.END, f"{sender}: ", tag)
        self.chat_display.insert(tk.END, f"{message}\n\n")
        
        self.chat_display.config(state='disabled')
        self.chat_display.see(tk.END)
    
    def send_message(self, message=None, source="user"):
        """Send message to AI."""
        if message is None:
            message = self.user_input.get().strip()
            self.user_input.delete(0, tk.END)
        
        if not message:
            return
        
        # Display message
        tag = "user" if source == "user" else source
        sender_name = {"user": "You", "voice": "🎤 Voice", "gesture": "✋ Gesture"}.get(source, "You")
        self.append_to_chat(sender_name, message, tag)
        
        # Disable input
        self.user_input.config(state='disabled')
        self.send_button.config(state='disabled')
        
        # Get AI response
        def fetch_response():
            try:
                self.messages.append({"role": "user", "content": message})
                
                payload = {
                    "model": MODEL_NAME,
                    "messages": self.messages[-MAX_MESSAGES:],
                    "temperature": 0.1,  # Very low for concise responses
                    "max_tokens": 30,    # Force SHORT responses only
                    "top_p": 0.7,
                    "stop": ["\n", ".", "!</think>", "Let", "Okay", "Hmm"]  # Stop at first sentence
                }
                
                response = requests.post(API_URL, json=payload, timeout=30)
                
                if response.status_code == 200:
                    data = response.json()
                    ai_message = data['choices'][0]['message']['content'].strip()
                    
                    # DEBUG: Log raw response
                    print(f"\n=== RAW RESPONSE ===\n{ai_message}\n===================\n")
                    
                    ai_message = self.clean_response(ai_message)
                    
                    # DEBUG: Log cleaned response
                    print(f"\n=== CLEANED ===\n{ai_message}\n===================\n")
                    
                    self.messages.append({"role": "assistant", "content": ai_message})
                    success = True
                else:
                    ai_message = f"Error: {response.status_code}"
                    success = False
                    
            except Exception as e:
                ai_message = f"Error: {str(e)}"
                success = False
            
            self.root.after(0, lambda: self._display_response(ai_message, success))
        
        threading.Thread(target=fetch_response, daemon=True).start()
    
    def _display_response(self, response, success):
        """Display AI response."""
        if success:
            self.append_to_chat("AI", response, "ai")
            
            # Speak response if TTS enabled
            if self.tts_enabled and self.voice_agent:
                self.voice_agent.speak(response, block=False)
        else:
            self.append_to_chat("Error", response, "error")
        
        # Re-enable input
        self.user_input.config(state='normal')
        self.send_button.config(state='normal')
        self.user_input.focus()
    
    def clean_response(self, text):
        """Remove unwanted blocks from AI response - minimal cleaning."""
        import re
        
        original = text
        
        # Critical: Remove UNCLOSED <think> tags first (they appear at the start)
        # If response starts with <think>, remove everything until we find actual content
        if text.strip().startswith('<think>'):
            # Remove from <think> to end OR to next clear sentence
            text = re.sub(r'^<think>.*?(?=\n\n|$)', '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # Remove closed <think> blocks
        text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # Remove LaTeX formatting (common in reasoning models)
        text = re.sub(r'\\boxed\{([^}]+)\}', r'\1', text)  # \boxed{17} -> 17
        text = re.sub(r'\$\$([^$]+)\$\$', r'\1', text)     # $$17$$ -> 17
        text = re.sub(r'\$([^$]+)\$', r'\1', text)         # $17$ -> 17
        
        # Clean whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = text.strip()
        
        # If nothing left after cleaning the garbage, return helpful message
        if not text or len(text) < 5:
            return "Sorry, I encountered an error. Please try again."
        
        return text
    
    def toggle_voice_mode(self):
        """Toggle voice recognition mode."""
        if not self.voice_mode:
            # Start voice mode
            try:
                if not self.voice_agent.test_microphone():
                    messagebox.showerror("Error", "Microphone not available")
                    return
                
                self.voice_agent.start_continuous_listening(self.on_voice_command)
                self.voice_mode = True
                self.voice_toggle.config(text="🎤 Voice Mode: ON", bg=self.voice_color)
                self.voice_status.config(fg=self.voice_color)
                self.append_to_chat("System", "Voice mode activated", "voice")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to start voice mode: {e}")
        else:
            # Stop voice mode
            self.voice_agent.stop_continuous_listening()
            self.voice_mode = False
            self.voice_toggle.config(text="🎤 Voice Mode: OFF", bg="#3e3e3e")
            self.voice_status.config(fg="#666666")
            self.append_to_chat("System", "Voice mode deactivated", "voice")
    
    def toggle_gesture_mode(self):
        """Toggle gesture recognition mode."""
        if not GESTURE_AVAILABLE or not self.gesture_agent:
            messagebox.showwarning("Unavailable", "Gesture recognition requires MediaPipe\n(Python 3.12 or lower)")
            return
        
        if not self.gesture_mode:
            # Start gesture mode
            try:
                if not self.gesture_agent.test_camera():
                    messagebox.showerror("Error", "Camera not available")
                    return
                
                self.gesture_agent.start_gesture_recognition(self.on_gesture_detected)
                self.gesture_mode = True
                self.gesture_toggle.config(text="✋ Gesture Mode: ON", bg=self.gesture_color)
                self.gesture_status.config(fg=self.gesture_color)
                self.append_to_chat("System", "Gesture mode activated", "gesture")
                
                # Start video update loop
                self.update_video_preview()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to start gesture mode: {e}")
        else:
            # Stop gesture mode
            self.gesture_agent.stop_gesture_recognition()
            self.gesture_mode = False
            self.gesture_toggle.config(text="✋ Gesture Mode: OFF", bg="#3e3e3e")
            self.gesture_status.config(fg="#666666")
            self.append_to_chat("System", "Gesture mode deactivated", "gesture")
            self.video_canvas.config(image='', bg='#000000')
    
    def toggle_tts(self):
        """Toggle text-to-speech."""
        self.tts_enabled = not self.tts_enabled
        status = "ON" if self.tts_enabled else "OFF"
        self.tts_toggle.config(text=f"🔊 TTS: {status}")
    
    def stop_speech(self):
        """Stop AI from speaking."""
        if self.voice_agent:
            self.voice_agent.stop_speaking()
            self.append_to_chat("System", "Speech stopped", "ai")
    
    def on_voice_command(self, text):
        """Handle voice command."""
        self.root.after(0, lambda: self.send_message(text, source="voice"))
    
    def on_gesture_detected(self, gesture, command_desc):
        """Handle gesture detection."""
        message = f"{command_desc}"
        self.root.after(0, lambda: self.send_message(message, source="gesture"))
    
    def update_video_preview(self):
        """Update video preview from gesture agent."""
        if not OPENCV_AVAILABLE:
            return
            
        if self.gesture_mode and self.gesture_agent:
            frame = self.gesture_agent.get_current_frame()
            if frame is not None:
                # Resize frame
                frame = cv2.resize(frame, (320, 240))
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Convert to PhotoImage
                img = Image.fromarray(frame)
                imgtk = ImageTk.PhotoImage(image=img)
                
                self.video_canvas.imgtk = imgtk
                self.video_canvas.config(image=imgtk)
            
            # Schedule next update
            self.root.after(30, self.update_video_preview)
    
    def clear_chat(self):
        """Clear chat history."""
        if messagebox.askyesno("Clear", "Clear chat history?"):
            self.chat_display.config(state='normal')
            self.chat_display.delete('1.0', tk.END)
            self.chat_display.config(state='disabled')
            self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            self.append_to_chat("System", "Chat cleared", "ai")
    
    def on_closing(self):
        """Handle window close."""
        if self.voice_mode:
            self.voice_agent.stop_continuous_listening()
        if self.gesture_mode:
            self.gesture_agent.stop_gesture_recognition()
        self.root.destroy()
    
    def run(self):
        """Start the GUI."""
        self.root.mainloop()


# =============================================================================
# MAIN
# =============================================================================

def main():
    """Main entry point."""
    root = tk.Tk()
    app = AdvancedChatGUI(root)
    app.run()


if __name__ == "__main__":
    main()
