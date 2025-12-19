"""
Elegant Modern GUI for JARVIS AI Assistant
Professional, realistic design with smooth animations
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog, ttk
from datetime import datetime
import threading
import logging
from typing import Callable, Optional, List
import time

logger = logging.getLogger(__name__)


class ElegantGUI:
    """Modern elegant GUI with professional design"""
    
    def __init__(self, on_message_callback: Callable[[str], None]):
        self.on_message = on_message_callback
        self.stop_requested = False
        self.task_running = False
        self.window = tk.Tk()
        self.window.title("JARVIS AI Assistant")
        self.window.geometry("1200x800")
        
        # Elegant color scheme - inspired by modern apps
        self.bg_primary = "#f8f9fa"
        self.bg_secondary = "#ffffff"
        self.bg_tertiary = "#e9ecef"
        self.accent = "#4a90e2"
        self.accent_hover = "#357abd"
        self.accent_light = "#e3f2fd"
        self.text_primary = "#2c3e50"
        self.text_secondary = "#6c757d"
        self.text_light = "#95a5a6"
        self.success = "#27ae60"
        self.warning = "#f39c12"
        self.error = "#e74c3c"
        self.border = "#dee2e6"
        
        self.window.configure(bg=self.bg_primary)
        
        self.voice_callback: Optional[Callable] = None
        self.command_history = []
        self.attached_files: List[str] = []
        self.animation_running = False
        
        self._create_ui()
        self._setup_bindings()
        self._start_animations()
        logger.info("Elegant GUI initialized")
    
    def _create_ui(self):
        """Create elegant UI components"""
        # Main container with padding
        main_container = tk.Frame(self.window, bg=self.bg_primary)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # ===== HEADER =====
        header = tk.Frame(main_container, bg=self.bg_secondary, height=80)
        header.pack(fill=tk.X, pady=(0, 15))
        header.pack_propagate(False)
        
        # Add subtle shadow effect with multiple frames
        shadow_frame = tk.Frame(main_container, bg=self.border, height=1)
        shadow_frame.place(in_=header, relx=0, rely=1, relwidth=1)
        
        # Logo and title
        header_content = tk.Frame(header, bg=self.bg_secondary)
        header_content.pack(fill=tk.BOTH, expand=True, padx=25, pady=15)
        
        # Title with icon
        title_frame = tk.Frame(header_content, bg=self.bg_secondary)
        title_frame.pack(side=tk.LEFT)
        
        icon_label = tk.Label(
            title_frame,
            text="🤖",
            font=('Segoe UI', 28),
            bg=self.bg_secondary,
            fg=self.accent
        )
        icon_label.pack(side=tk.LEFT, padx=(0, 12))
        
        title_text_frame = tk.Frame(title_frame, bg=self.bg_secondary)
        title_text_frame.pack(side=tk.LEFT)
        
        title_label = tk.Label(
            title_text_frame,
            text="JARVIS AI",
            font=('Segoe UI', 20, 'bold'),
            bg=self.bg_secondary,
            fg=self.text_primary
        )
        title_label.pack(anchor=tk.W)
        
        subtitle_label = tk.Label(
            title_text_frame,
            text="Your Intelligent Assistant",
            font=('Segoe UI', 10),
            bg=self.bg_secondary,
            fg=self.text_secondary
        )
        subtitle_label.pack(anchor=tk.W)
        
        # Status indicator (right side)
        status_frame = tk.Frame(header_content, bg=self.bg_secondary)
        status_frame.pack(side=tk.RIGHT)
        
        self.status_dot = tk.Label(
            status_frame,
            text="●",
            font=('Segoe UI', 16),
            bg=self.bg_secondary,
            fg=self.success
        )
        self.status_dot.pack(side=tk.LEFT, padx=(0, 8))
        
        self.status_label = tk.Label(
            status_frame,
            text="Ready",
            font=('Segoe UI', 11),
            bg=self.bg_secondary,
            fg=self.text_secondary
        )
        self.status_label.pack(side=tk.LEFT)
        
        # ===== CHAT AREA =====
        chat_container = tk.Frame(main_container, bg=self.bg_secondary)
        chat_container.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Chat display with custom styling
        chat_frame = tk.Frame(chat_container, bg=self.bg_secondary)
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            font=('Segoe UI', 11),
            bg=self.bg_secondary,
            fg=self.text_primary,
            insertbackground=self.accent,
            relief=tk.FLAT,
            padx=20,
            pady=20,
            spacing3=8,
            borderwidth=0,
            highlightthickness=0
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # Configure tags with elegant styling
        self.chat_display.tag_config('user', 
            foreground=self.accent, 
            font=('Segoe UI', 11, 'bold'),
            spacing1=10
        )
        self.chat_display.tag_config('ai', 
            foreground=self.text_primary, 
            font=('Segoe UI', 11, 'bold'),
            spacing1=10
        )
        self.chat_display.tag_config('system', 
            foreground=self.text_secondary, 
            font=('Segoe UI', 10, 'italic'),
            spacing1=8
        )
        self.chat_display.tag_config('error', 
            foreground=self.error, 
            font=('Segoe UI', 11),
            spacing1=10
        )
        self.chat_display.tag_config('timestamp', 
            foreground=self.text_light, 
            font=('Segoe UI', 9),
            spacing1=5
        )
        self.chat_display.tag_config('message_bubble',
            background=self.accent_light,
            relief=tk.FLAT,
            borderwidth=0
        )
        
        self.chat_display.config(state=tk.DISABLED)
        
        # ===== INPUT AREA =====
        input_container = tk.Frame(main_container, bg=self.bg_secondary, height=100)
        input_container.pack(fill=tk.X, pady=(0, 10))
        input_container.pack_propagate(False)
        
        # Input frame with border
        input_frame = tk.Frame(input_container, bg=self.bg_secondary)
        input_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Text input
        self.message_input = tk.Text(
            input_frame,
            height=3,
            font=('Segoe UI', 12),
            bg=self.bg_tertiary,
            fg=self.text_primary,
            insertbackground=self.accent,
            relief=tk.FLAT,
            padx=15,
            pady=12,
            wrap=tk.WORD,
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=self.border,
            highlightcolor=self.accent
        )
        self.message_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Send button with hover effect
        button_frame = tk.Frame(input_frame, bg=self.bg_secondary)
        button_frame.pack(side=tk.RIGHT, padx=(10, 0))
        
        self.send_btn = tk.Button(
            button_frame,
            text="Send",
            command=self._on_send,
            font=('Segoe UI', 11, 'bold'),
            bg=self.accent,
            fg='white',
            activebackground=self.accent_hover,
            activeforeground='white',
            relief=tk.FLAT,
            padx=30,
            pady=12,
            cursor='hand2',
            borderwidth=0
        )
        self.send_btn.pack()
        
        # Bind hover effects
        self.send_btn.bind('<Enter>', lambda e: self.send_btn.config(bg=self.accent_hover))
        self.send_btn.bind('<Leave>', lambda e: self.send_btn.config(bg=self.accent))
        
        # ===== CONTROL BUTTONS =====
        controls = tk.Frame(main_container, bg=self.bg_primary)
        controls.pack(fill=tk.X)
        
        # Button style helper
        def create_control_button(parent, text, command, icon=""):
            btn = tk.Button(
                parent,
                text=f"{icon} {text}",
                command=command,
                font=('Segoe UI', 10),
                bg=self.bg_secondary,
                fg=self.text_primary,
                activebackground=self.bg_tertiary,
                activeforeground=self.text_primary,
                relief=tk.FLAT,
                padx=18,
                pady=10,
                cursor='hand2',
                borderwidth=1,
                highlightthickness=1,
                highlightbackground=self.border,
                highlightcolor=self.border
            )
            
            # Hover effect
            btn.bind('<Enter>', lambda e: btn.config(bg=self.bg_tertiary))
            btn.bind('<Leave>', lambda e: btn.config(bg=self.bg_secondary))
            
            return btn
        
        # Voice button
        self.voice_btn = create_control_button(controls, "Voice", self._on_voice, "🎤")
        self.voice_btn.pack(side=tk.LEFT, padx=(0, 8))
        
        # Attach button
        attach_btn = create_control_button(controls, "Attach", self._attach_file, "📎")
        attach_btn.pack(side=tk.LEFT, padx=(0, 8))
        
        # Clear button
        clear_btn = create_control_button(controls, "Clear", self._clear_chat, "🗑")
        clear_btn.pack(side=tk.LEFT)
        
        # Stop button (initially hidden)
        self.stop_btn = tk.Button(
            controls,
            text="⏹ Stop",
            command=self._on_stop,
            font=('Segoe UI', 10, 'bold'),
            bg=self.error,
            fg='white',
            activebackground='#c0392b',
            activeforeground='white',
            relief=tk.FLAT,
            padx=25,
            pady=10,
            cursor='hand2',
            borderwidth=0
        )
        
        # Version info
        version_label = tk.Label(
            controls,
            text="v2.0",
            font=('Segoe UI', 9),
            bg=self.bg_primary,
            fg=self.text_light
        )
        version_label.pack(side=tk.RIGHT, padx=5)
    
    def _setup_bindings(self):
        """Setup keyboard shortcuts"""
        self.message_input.bind('<Return>', lambda e: self._on_send() if not (e.state & 1) else None)
        self.message_input.bind('<Shift-Return>', lambda e: None)
        self.window.bind('<Control-l>', lambda e: self._clear_chat())
        self.window.bind('<Escape>', lambda e: self._on_stop())
    
    def _start_animations(self):
        """Start subtle animations"""
        self.animation_running = True
        self._animate_status_dot()
    
    def _animate_status_dot(self):
        """Animate status dot with pulse effect"""
        if not self.animation_running:
            return
        
        def pulse():
            if not self.animation_running:
                return
            
            # Pulse effect
            for size in [16, 17, 18, 17, 16]:
                if not self.animation_running:
                    break
                try:
                    self.status_dot.config(font=('Segoe UI', size))
                    self.window.update()
                    time.sleep(0.05)
                except:
                    break
            
            # Schedule next pulse
            if self.animation_running:
                self.window.after(3000, pulse)
        
        threading.Thread(target=pulse, daemon=True).start()
    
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
        if messagebox.askyesno("Clear Chat", "Clear all messages?"):
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.delete('1.0', tk.END)
            self.chat_display.config(state=tk.DISABLED)
    
    def add_message(self, sender: str, message: str, msg_type: str = "user"):
        """Add message to chat with elegant styling"""
        self.chat_display.config(state=tk.NORMAL)
        
        # Add spacing
        self.chat_display.insert(tk.END, "\n")
        
        # Timestamp
        timestamp = datetime.now().strftime("%I:%M %p")
        self.chat_display.insert(tk.END, f"{timestamp}\n", 'timestamp')
        
        # Sender with icon
        icon = "👤" if msg_type == "user" else ("🤖" if msg_type == "ai" else "ℹ️")
        self.chat_display.insert(tk.END, f"{icon} {sender}\n", msg_type)
        
        # Message content
        self.chat_display.insert(tk.END, f"{message}\n", 'message_text')
        
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def update_status(self, status: str, color: str = None):
        """Update status"""
        status_colors = {
            "#00ff00": self.success,
            "#ffaa00": self.warning,
            "#ff4444": self.error
        }
        final_color = status_colors.get(color, self.success) if color else self.success
        self.status_dot.config(fg=final_color)
        self.status_label.config(text=status)
    
    def task_started(self):
        """Show stop button"""
        self.task_running = True
        self.stop_requested = False
        self.stop_btn.pack(side=tk.RIGHT, padx=(10, 0))
        self.send_btn.config(state=tk.DISABLED, bg=self.text_light)
        self.update_status("Processing...", "#ffaa00")
    
    def task_completed(self):
        """Hide stop button"""
        self.task_running = False
        self.stop_btn.pack_forget()
        self.send_btn.config(state=tk.NORMAL, bg=self.accent)
        self.update_status("Ready")
    
    def is_stop_requested(self) -> bool:
        """Check if stop requested"""
        return self.stop_requested
    
    def set_voice_callback(self, callback: Callable):
        """Set voice callback"""
        self.voice_callback = callback
    
    def confirm_action(self, message: str) -> bool:
        """Confirmation dialog"""
        return messagebox.askyesno("Confirm Action", message)
    
    def get_attached_files(self) -> List[str]:
        """Get attached files"""
        return self.attached_files.copy()
    
    def clear_attached_files(self):
        """Clear attached files"""
        self.attached_files.clear()
    
    def run(self):
        """Run GUI"""
        try:
            self.window.mainloop()
        except KeyboardInterrupt:
            logger.info("GUI closed")
        finally:
            self.animation_running = False
            try:
                self.window.quit()
            except:
                pass
