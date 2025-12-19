"""
Modern Enhanced GUI for  AI Assistant
Clean, professional design with smooth animations
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog
from datetime import datetime
import threading
import logging
from typing import Callable, Optional, List

logger = logging.getLogger(__name__)


class ModernEnhancedGUI:
    """Modern enhanced GUI with clean design"""
    
    def __init__(self, on_message_callback: Callable[[str], None]):
        self.on_message = on_message_callback
        self.stop_requested = False
        self.task_running = False
        self.window = tk.Tk()
        self.window.title("✨ JARVIS AI Assistant")
        self.window.geometry("1100x750")
        
        # Modern colors
        self.bg = "#1a1a2e"
        self.bg_light = "#16213e"
        self.accent = "#0f3460"
        self.accent_bright = "#533483"
        self.text = "#e0e0e0"
        self.text_dim = "#888888"
        self.success = "#00d9ff"
        self.error = "#ff6b6b"
        
        self.window.configure(bg=self.bg)
        
        self.voice_callback: Optional[Callable] = None
        self.command_history = []
        self.attached_files: List[str] = []
        
        self._create_ui()
        self._setup_bindings()
        logger.info("Modern Enhanced GUI initialized")
    
    def _create_ui(self):
        """Create modern UI"""
        # Header
        header = tk.Frame(self.window, bg=self.bg_light, height=70)
        header.pack(fill=tk.X, padx=0, pady=0)
        
        title_label = tk.Label(
            header,
            text="✨ JARVIS AI Assistant",
            font=('Segoe UI', 20, 'bold'),
            bg=self.bg_light,
            fg=self.text
        )
        title_label.pack(side=tk.LEFT, padx=20, pady=20)
        
        # Status
        self.status_label = tk.Label(
            header,
            text="● Ready",
            font=('Segoe UI', 11),
            bg=self.bg_light,
            fg=self.success
        )
        self.status_label.pack(side=tk.RIGHT, padx=20, pady=20)
        
        # Main container
        main = tk.Frame(self.window, bg=self.bg)
        main.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Chat area
        chat_frame = tk.Frame(main, bg=self.bg_light)
        chat_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            font=('Segoe UI', 11),
            bg=self.bg_light,
            fg=self.text,
            insertbackground=self.success,
            relief=tk.FLAT,
            padx=15,
            pady=15,
            spacing3=6
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Tags
        self.chat_display.tag_config('user', foreground='#00d9ff', font=('Segoe UI', 11, 'bold'))
        self.chat_display.tag_config('ai', foreground='#b388ff', font=('Segoe UI', 11, 'bold'))
        self.chat_display.tag_config('system', foreground='#ffa726', font=('Segoe UI', 10, 'italic'))
        self.chat_display.tag_config('error', foreground='#ff6b6b', font=('Segoe UI', 11))
        self.chat_display.tag_config('timestamp', foreground='#555555', font=('Segoe UI', 9))
        
        self.chat_display.config(state=tk.DISABLED)
        
        # Input frame
        input_frame = tk.Frame(main, bg=self.accent, height=70)
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Input text
        self.message_input = tk.Text(
            input_frame,
            height=2,
            font=('Segoe UI', 12),
            bg=self.accent,
            fg=self.text,
            insertbackground=self.success,
            relief=tk.FLAT,
            padx=15,
            pady=12,
            wrap=tk.WORD
        )
        self.message_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 5), pady=10)
        
        # Send button
        self.send_btn = tk.Button(
            input_frame,
            text="Send ▸",
            command=self._on_send,
            font=('Segoe UI', 11, 'bold'),
            bg=self.accent_bright,
            fg='#ffffff',
            activebackground='#6d44c7',
            activeforeground='#ffffff',
            relief=tk.FLAT,
            padx=25,
            pady=10,
            cursor='hand2',
            bd=0
        )
        self.send_btn.pack(side=tk.RIGHT, padx=(5, 10), pady=10)
        
        # Bottom controls
        controls = tk.Frame(main, bg=self.bg)
        controls.pack(fill=tk.X)
        
        # Voice button
        self.voice_btn = tk.Button(
            controls,
            text="🎤 Voice",
            command=self._on_voice,
            font=('Segoe UI', 10),
            bg=self.accent,
            fg=self.text,
            activebackground=self.accent_bright,
            activeforeground='#ffffff',
            relief=tk.FLAT,
            padx=15,
            pady=8,
            cursor='hand2',
            bd=0
        )
        self.voice_btn.pack(side=tk.LEFT, padx=(0, 8))
        
        # Attach button
        attach_btn = tk.Button(
            controls,
            text="📎 Attach",
            command=self._attach_file,
            font=('Segoe UI', 10),
            bg=self.accent,
            fg=self.text,
            activebackground=self.accent_bright,
            activeforeground='#ffffff',
            relief=tk.FLAT,
            padx=15,
            pady=8,
            cursor='hand2',
            bd=0
        )
        attach_btn.pack(side=tk.LEFT, padx=(0, 8))
        
        # Clear button
        clear_btn = tk.Button(
            controls,
            text="🗑 Clear",
            command=self._clear_chat,
            font=('Segoe UI', 10),
            bg=self.accent,
            fg=self.text,
            activebackground=self.accent_bright,
            activeforeground='#ffffff',
            relief=tk.FLAT,
            padx=15,
            pady=8,
            cursor='hand2',
            bd=0
        )
        clear_btn.pack(side=tk.LEFT)
        
        # Stop button (hidden initially)
        self.stop_btn = tk.Button(
            controls,
            text="⏹ Stop",
            command=self._on_stop,
            font=('Segoe UI', 10, 'bold'),
            bg='#ff6b6b',
            fg='#ffffff',
            activebackground='#ff5252',
            activeforeground='#ffffff',
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor='hand2',
            bd=0
        )
    
    def _setup_bindings(self):
        """Setup keyboard shortcuts"""
        self.message_input.bind('<Return>', lambda e: self._on_send() if not e.state & 1 else None)
        self.message_input.bind('<Shift-Return>', lambda e: None)
        self.window.bind('<Control-l>', lambda e: self._clear_chat())
    
    def _on_send(self):
        """Send message"""
        message = self.message_input.get('1.0', tk.END).strip()
        if message:
            self.message_input.delete('1.0', tk.END)
            self.add_message("You", message, "user")
            threading.Thread(target=self._safe_callback, args=(message,), daemon=True).start()
    
    def _safe_callback(self, message: str):
        """Execute callback safely"""
        try:
            self.on_message(message)
        except Exception as e:
            logger.error(f"Callback error: {e}")
            self.add_message("Error", str(e), "error")
    
    def _on_voice(self):
        """Voice input"""
        if self.voice_callback:
            self.voice_callback()
    
    def _on_stop(self):
        """Stop current task"""
        self.stop_requested = True
        self.add_message("System", "⚠️ Stop requested", "system")
    
    def _attach_file(self):
        """Attach files"""
        files = filedialog.askopenfilenames(title="Select files", filetypes=[("All files", "*.*")])
        if files:
            self.attached_files.extend(files)
            self.add_message("System", f"📎 Attached {len(files)} file(s)", "system")
    
    def _clear_chat(self):
        """Clear chat"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete('1.0', tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def add_message(self, sender: str, message: str, msg_type: str = "user"):
        """Add message to chat"""
        self.chat_display.config(state=tk.NORMAL)
        timestamp = datetime.now().strftime("%H:%M")
        self.chat_display.insert(tk.END, f"[{timestamp}] ", 'timestamp')
        self.chat_display.insert(tk.END, f"{sender}: ", msg_type)
        self.chat_display.insert(tk.END, f"{message}\n\n")
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def update_status(self, status: str, color: str = None):
        """Update status"""
        colors = {
            "#00ff00": self.success,
            "#ffaa00": "#ffa726",
            "#ff4444": self.error
        }
        final_color = colors.get(color, self.success) if color else self.success
        self.status_label.config(text=f"● {status}", fg=final_color)
    
    def task_started(self):
        """Show stop button"""
        self.task_running = True
        self.stop_requested = False
        self.stop_btn.pack(side=tk.RIGHT)
        self.send_btn.config(state=tk.DISABLED)
    
    def task_completed(self):
        """Hide stop button"""
        self.task_running = False
        self.stop_btn.pack_forget()
        self.send_btn.config(state=tk.NORMAL)
    
    def is_stop_requested(self) -> bool:
        """Check if stop requested"""
        return self.stop_requested
    
    def set_voice_callback(self, callback: Callable):
        """Set voice callback"""
        self.voice_callback = callback
    
    def confirm_action(self, message: str) -> bool:
        """Confirmation dialog"""
        return messagebox.askyesno("Confirm", message)
    
    def get_attached_files(self) -> List[str]:
        """Get attached files"""
        return self.attached_files.copy()
    
    def clear_attached_files(self):
        """Clear attached files"""
        self.attached_files.clear()
    
    def run(self):
        """Run GUI"""
        try:
            logger.info("Starting GUI mainloop...")
            self.window.mainloop()
            logger.info("GUI mainloop ended")
        except KeyboardInterrupt:
            logger.info("GUI closed by KeyboardInterrupt")
        except Exception as e:
            logger.error(f"GUI error: {e}", exc_info=True)
        finally:
            try:
                self.window.quit()
            except:
                pass
            logger.info("GUI closed")


# Test
if __name__ == "__main__":
    def test(msg):
        print(f"Got: {msg}")
    
    gui = ModernEnhancedGUI(test)
    gui.add_message("System", "Welcome! 🚀", "system")
    gui.run()
