"""
GUI - Tkinter Chat Interface
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox
from datetime import datetime
import threading
import logging
from typing import Callable, Optional

import config

logger = logging.getLogger(__name__)


class ChatGUI:
    """Modern chat GUI for AI Assistant"""
    
    def __init__(self, on_message_callback: Callable[[str], None]):
        """
        Initialize GUI
        
        Args:
            on_message_callback: Function to call when user sends message
        """
        self.on_message = on_message_callback
        self.window = tk.Tk()
        self.window.title(config.WINDOW_TITLE)
        self.window.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.window.configure(bg=config.THEME_BG)
        
        self.voice_callback: Optional[Callable] = None
        self._setup_gui()
        
        logger.info("GUI initialized")
    
    def _setup_gui(self):
        """Setup GUI components"""
        
        # Header Frame
        header = tk.Frame(self.window, bg=config.THEME_PRIMARY, height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        # Title
        title_label = tk.Label(
            header,
            text="🤖 Offline AI Assistant",
            font=('Segoe UI', 16, 'bold'),
            bg=config.THEME_PRIMARY,
            fg='white'
        )
        title_label.pack(pady=15)
        
        # Status indicator
        self.status_label = tk.Label(
            header,
            text="● Ready",
            font=('Segoe UI', 10),
            bg=config.THEME_PRIMARY,
            fg='#00ff00'
        )
        self.status_label.place(relx=0.95, rely=0.5, anchor='e')
        
        # Chat display area
        chat_frame = tk.Frame(self.window, bg=config.THEME_SECONDARY)
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            font=('Segoe UI', 11),
            bg=config.THEME_SECONDARY,
            fg=config.THEME_TEXT,
            insertbackground='white',
            relief=tk.FLAT,
            padx=15,
            pady=15,
            state=tk.DISABLED
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # Configure text tags for colors
        self.chat_display.tag_config("user", foreground="#00d4ff", font=('Segoe UI', 11, 'bold'))
        self.chat_display.tag_config("ai", foreground="#00ff88", font=('Segoe UI', 11))
        self.chat_display.tag_config("system", foreground="#ffaa00", font=('Segoe UI', 10, 'italic'))
        self.chat_display.tag_config("error", foreground="#ff4444", font=('Segoe UI', 10, 'bold'))
        self.chat_display.tag_config("success", foreground="#00ff00", font=('Segoe UI', 10))
        
        # Input area
        input_frame = tk.Frame(self.window, bg=config.THEME_BG, height=60)
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        input_frame.pack_propagate(False)
        
        # Text input
        self.input_box = tk.Entry(
            input_frame,
            font=('Segoe UI', 12),
            bg=config.THEME_SECONDARY,
            fg='white',
            insertbackground='white',
            relief=tk.FLAT,
            bd=5
        )
        self.input_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        self.input_box.bind('<Return>', lambda e: self._on_send())
        self.input_box.focus()
        
        # Send button
        self.send_button = tk.Button(
            input_frame,
            text="Send",
            command=self._on_send,
            bg=config.THEME_PRIMARY,
            fg='white',
            font=('Segoe UI', 11, 'bold'),
            relief=tk.FLAT,
            padx=25,
            cursor='hand2',
            activebackground='#1a5490',
            activeforeground='white'
        )
        self.send_button.pack(side=tk.LEFT, padx=5)
        
        # Voice button (if enabled)
        if config.VOICE_ENABLED:
            self.voice_button = tk.Button(
                input_frame,
                text="🎤",
                command=self._on_voice,
                bg=config.THEME_SECONDARY,
                fg='white',
                font=('Segoe UI', 14),
                relief=tk.FLAT,
                width=3,
                cursor='hand2'
            )
            self.voice_button.pack(side=tk.LEFT)
        
        # Welcome message
        self.add_message(
            "System",
            "AI Assistant ready! Try commands like:\n• 'hi'\n• 'what is 9+8'\n• 'open messenger and send hi to president'",
            "system"
        )
    
    def _on_send(self):
        """Handle send button click"""
        message = self.input_box.get().strip()
        if not message:
            return
        
        # Clear input
        self.input_box.delete(0, tk.END)
        
        # Display user message
        self.add_message("You", message, "user")
        
        # Process in background thread
        threading.Thread(
            target=self.on_message,
            args=(message,),
            daemon=True
        ).start()
    
    def _on_voice(self):
        """Handle voice button click"""
        if self.voice_callback:
            threading.Thread(
                target=self.voice_callback,
                daemon=True
            ).start()
    
    def add_message(self, sender: str, message: str, tag: str = ""):
        """Add message to chat display"""
        self.chat_display.config(state=tk.NORMAL)
        
        # Timestamp
        timestamp = datetime.now().strftime('%H:%M:%S')
        self.chat_display.insert(tk.END, f"[{timestamp}] ", "")
        
        # Sender
        self.chat_display.insert(tk.END, f"{sender}: ", tag)
        
        # Message
        self.chat_display.insert(tk.END, f"{message}\n\n", "")
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def update_status(self, status: str, color: str = "#00ff00"):
        """Update status indicator"""
        self.status_label.config(text=f"● {status}", fg=color)
    
    def confirm_action(self, message: str) -> bool:
        """Show confirmation dialog"""
        return messagebox.askyesno("Confirm Action", message)
    
    def set_voice_callback(self, callback: Callable):
        """Set callback for voice button"""
        self.voice_callback = callback
    
    def run(self):
        """Start GUI main loop"""
        self.window.mainloop()
