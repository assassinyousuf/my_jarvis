"""
Simple JARVIS GUI Test - Standalone Version
Tests the GUI without requiring LM Studio
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SimpleJarvisGUI:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("JARVIS - Test Mode")
        self.window.geometry("1000x700")
        self.window.configure(bg='#0a0a1a')
        
        self.create_ui()
        logger.info("Simple GUI initialized")
        
    def create_ui(self):
        # Header
        header = tk.Frame(self.window, bg='#00ffff', height=5)
        header.pack(fill=tk.X)
        
        title_frame = tk.Frame(self.window, bg='#0a0a1a', height=80)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        tk.Label(
            title_frame,
            text="⚡ JARVIS AI ASSISTANT",
            font=('Orbitron', 24, 'bold'),
            bg='#0a0a1a',
            fg='#00ffff'
        ).pack(pady=20)
        
        # Status
        status_frame = tk.Frame(self.window, bg='#0f0f1f')
        status_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.status_label = tk.Label(
            status_frame,
            text="● SYSTEM ONLINE - TEST MODE",
            font=('Consolas', 11, 'bold'),
            bg='#0f0f1f',
            fg='#00ff00',
            padx=15,
            pady=10
        )
        self.status_label.pack()
        
        # Chat display
        chat_container = tk.Frame(self.window, bg='#0a0a1a')
        chat_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_container,
            wrap=tk.WORD,
            font=('Consolas', 11),
            bg='#050510',
            fg='#e0e0e0',
            insertbackground='#00ffff',
            relief=tk.FLAT,
            padx=15,
            pady=15,
            state=tk.DISABLED
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # Configure tags
        self.chat_display.tag_config("user", foreground="#00d4ff", font=('Consolas', 11, 'bold'))
        self.chat_display.tag_config("ai", foreground="#00ff88", font=('Consolas', 11))
        self.chat_display.tag_config("system", foreground="#ff9500", font=('Consolas', 10, 'italic'))
        
        # Input area
        input_frame = tk.Frame(self.window, bg='#0a0a1a')
        input_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        input_container = tk.Frame(input_frame, bg='#0f0f2a', bd=2, relief=tk.SOLID, highlightbackground='#00ffff', highlightthickness=2)
        input_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.input_box = tk.Entry(
            input_container,
            font=('Consolas', 12),
            bg='#0f0f2a',
            fg='#00ffff',
            insertbackground='#00ffff',
            relief=tk.FLAT,
            bd=10
        )
        self.input_box.pack(fill=tk.BOTH, expand=True)
        self.input_box.bind('<Return>', lambda e: self.send_message())
        self.input_box.focus()
        
        # Buttons
        btn_frame = tk.Frame(input_frame, bg='#0a0a1a')
        btn_frame.pack(side=tk.RIGHT)
        
        # Send button
        tk.Button(
            btn_frame,
            text="⚡ SEND",
            command=self.send_message,
            bg='#00ffff',
            fg='#000000',
            font=('Consolas', 11, 'bold'),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor='hand2'
        ).pack(side=tk.LEFT, padx=5)
        
        # Voice button
        tk.Button(
            btn_frame,
            text="🎤",
            command=self.voice_test,
            bg='#0f0f2a',
            fg='#00ffaa',
            font=('Segoe UI', 14),
            relief=tk.FLAT,
            width=3,
            pady=10,
            cursor='hand2'
        ).pack(side=tk.LEFT, padx=5)
        
        # File button
        tk.Button(
            btn_frame,
            text="📎",
            command=self.file_test,
            bg='#0f0f2a',
            fg='#ffaa00',
            font=('Segoe UI', 14),
            relief=tk.FLAT,
            width=3,
            pady=10,
            cursor='hand2'
        ).pack(side=tk.LEFT, padx=5)
        
        # Clear button
        tk.Button(
            btn_frame,
            text="🗑",
            command=self.clear_chat,
            bg='#0f0f2a',
            fg='#ff4444',
            font=('Segoe UI', 14),
            relief=tk.FLAT,
            width=3,
            pady=10,
            cursor='hand2'
        ).pack(side=tk.LEFT, padx=5)
        
        # Welcome message
        self.add_message("SYSTEM", "✦ JARVIS AI Assistant - TEST MODE ✦\n\nAll UI features are functional!\n\n✅ Chat display\n✅ Input box\n✅ Send button (⚡)\n✅ Voice button (🎤)\n✅ File attach (📎)\n✅ Clear chat (🗑)\n\nType a message and press SEND or hit Enter to test!", "system")
    
    def add_message(self, sender, text, msg_type="user"):
        """Add message to chat display"""
        self.chat_display.config(state=tk.NORMAL)
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if sender:
            self.chat_display.insert(tk.END, f"[{timestamp}] ", "timestamp")
            self.chat_display.insert(tk.END, f"{sender}: ", msg_type)
        
        self.chat_display.insert(tk.END, f"{text}\n\n")
        
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def send_message(self):
        """Handle send button"""
        message = self.input_box.get().strip()
        
        if not message:
            return
        
        self.input_box.delete(0, tk.END)
        
        # Add user message
        self.add_message("YOU", message, "user")
        
        # Simulated AI response
        responses = {
            "hello": "Hello! I'm JARVIS, your AI assistant. All features are working!",
            "test": "✅ All systems operational! UI is fully functional.",
            "help": "Available features:\n• Chat interface\n• Voice input (🎤)\n• File attachments (📎)\n• Clear chat (🗑)\n• Real-time messaging",
            "status": "🟢 Status: ONLINE\n⚡ Power: FULL\n🎯 Features: ALL ACTIVE",
        }
        
        response = responses.get(message.lower(), f"Message received: '{message}'\n\nIn full mode, I would process this command with LM Studio!")
        
        self.add_message("JARVIS", response, "ai")
        
        # Update status
        self.status_label.config(text=f"● Last message: {datetime.now().strftime('%H:%M:%S')}")
    
    def voice_test(self):
        """Test voice button"""
        self.add_message("SYSTEM", "🎤 Voice button clicked!\n\nIn full mode: This would activate voice recognition.", "system")
        messagebox.showinfo("Voice Test", "🎤 Voice button is working!\n\nIn production mode, this activates speech recognition.")
    
    def file_test(self):
        """Test file button"""
        self.add_message("SYSTEM", "📎 File attach button clicked!\n\nIn full mode: This would open file browser.", "system")
        messagebox.showinfo("File Test", "📎 File button is working!\n\nIn production mode, this opens a file picker.")
    
    def clear_chat(self):
        """Clear chat history"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete(1.0, tk.END)
        self.chat_display.config(state=tk.DISABLED)
        
        self.add_message("SYSTEM", "Chat cleared! Type a message to test again.", "system")
    
    def run(self):
        """Start the GUI"""
        logger.info("Starting JARVIS Test GUI...")
        self.window.mainloop()
        logger.info("GUI closed")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("  ⚡ JARVIS AI ASSISTANT - GUI TEST MODE")
    print("="*60)
    print("\nLaunching GUI test...\n")
    
    gui = SimpleJarvisGUI()
    gui.run()
    
    print("\n" + "="*60)
    print("  GUI Test Complete")
    print("="*60)
