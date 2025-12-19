"""
GitHub-Inspired Animated GUI for JARVIS AI Assistant
Bold design with live animations and modern aesthetics
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog, ttk
from datetime import datetime
import threading
import logging
from typing import Callable, Optional, List
import time
import math

logger = logging.getLogger(__name__)


class GitHubInspiredGUI:
    """GitHub-inspired GUI with bold colors and live animations"""
    
    def __init__(self, on_message_callback: Callable[[str], None]):
        self.on_message = on_message_callback
        self.stop_requested = False
        self.task_running = False
        self.window = tk.Tk()
        self.window.title("JARVIS AI Assistant")
        self.window.geometry("1200x800")
        
        # Bold GitHub-inspired color scheme
        self.bg_dark = "#0d1117"
        self.bg_card = "#161b22"
        self.bg_elevated = "#1c2128"
        self.border_dark = "#30363d"
        self.accent_blue = "#58a6ff"
        self.accent_blue_bright = "#79c0ff"
        self.accent_green = "#3fb950"
        self.accent_purple = "#bc8cff"
        self.accent_orange = "#ff7b72"
        self.text_primary = "#e6edf3"
        self.text_secondary = "#7d8590"
        self.text_muted = "#484f58"
        self.success = "#3fb950"
        self.warning = "#d29922"
        self.error = "#f85149"
        
        self.window.configure(bg=self.bg_dark)
        
        self.voice_callback: Optional[Callable] = None
        self.command_history = []
        self.attached_files: List[str] = []
        self.animation_running = True
        self.animation_phase = 0
        
        # Animation state
        self.pulse_phase = 0
        self.gradient_offset = 0
        self.typing_dots = 0
        
        self._create_ui()
        self._setup_bindings()
        self._start_animations()
        logger.info("GitHub-inspired GUI initialized")
    
    def _create_ui(self):
        """Create GitHub-inspired UI components"""
        # Main container
        main_container = tk.Frame(self.window, bg=self.bg_dark)
        main_container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        # ===== ANIMATED HEADER =====
        header = tk.Frame(main_container, bg=self.bg_card, height=90)
        header.pack(fill=tk.X, pady=0)
        header.pack_propagate(False)
        
        # Accent bar (animated gradient effect)
        self.accent_bar = tk.Frame(header, bg=self.accent_blue, height=3)
        self.accent_bar.pack(fill=tk.X, side=tk.TOP)
        
        # Header content
        header_content = tk.Frame(header, bg=self.bg_card)
        header_content.pack(fill=tk.BOTH, expand=True, padx=30, pady=15)
        
        # Left side - Title with animated glow
        left_frame = tk.Frame(header_content, bg=self.bg_card)
        left_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        icon_label = tk.Label(
            left_frame,
            text="⚡",
            font=('Segoe UI', 32, 'bold'),
            bg=self.bg_card,
            fg=self.accent_blue_bright
        )
        icon_label.pack(side=tk.LEFT, padx=(0, 15))
        
        title_container = tk.Frame(left_frame, bg=self.bg_card)
        title_container.pack(side=tk.LEFT)
        
        self.title_label = tk.Label(
            title_container,
            text="JARVIS AI",
            font=('Segoe UI', 22, 'bold'),
            bg=self.bg_card,
            fg=self.text_primary
        )
        self.title_label.pack(anchor=tk.W)
        
        self.subtitle_label = tk.Label(
            title_container,
            text="Intelligent System Controller",
            font=('Segoe UI', 10),
            bg=self.bg_card,
            fg=self.text_secondary
        )
        self.subtitle_label.pack(anchor=tk.W)
        
        # Right side - Animated status indicator
        right_frame = tk.Frame(header_content, bg=self.bg_card)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        status_container = tk.Frame(right_frame, bg=self.bg_elevated, padx=15, pady=8)
        status_container.pack(side=tk.RIGHT)
        
        self.status_dot_canvas = tk.Canvas(
            status_container,
            width=20,
            height=20,
            bg=self.bg_elevated,
            highlightthickness=0
        )
        self.status_dot_canvas.pack(side=tk.LEFT, padx=(0, 8))
        self.status_dot = self.status_dot_canvas.create_oval(5, 5, 15, 15, fill=self.success, outline="")
        self.status_glow = self.status_dot_canvas.create_oval(3, 3, 17, 17, outline=self.success, width=2)
        
        self.status_label = tk.Label(
            status_container,
            text="READY",
            font=('Segoe UI', 9, 'bold'),
            bg=self.bg_elevated,
            fg=self.success
        )
        self.status_label.pack(side=tk.LEFT)
        
        # ===== CHAT AREA =====
        chat_container = tk.Frame(main_container, bg=self.bg_dark)
        chat_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=(15, 10))
        
        # Chat area with custom styling
        chat_frame = tk.Frame(chat_container, bg=self.bg_card, bd=1, relief=tk.SOLID, highlightbackground=self.border_dark, highlightthickness=1)
        chat_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create custom scrolled text
        self.chat_area = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            font=('Consolas', 11),
            bg=self.bg_card,
            fg=self.text_primary,
            insertbackground=self.accent_blue,
            selectbackground=self.accent_blue,
            selectforeground=self.bg_dark,
            relief=tk.FLAT,
            padx=20,
            pady=20,
            spacing1=5,
            spacing3=5
        )
        self.chat_area.pack(fill=tk.BOTH, expand=True)
        
        # Configure tags for different message types
        self.chat_area.tag_config("user", foreground=self.accent_blue_bright, font=('Consolas', 11, 'bold'))
        self.chat_area.tag_config("assistant", foreground=self.accent_green, font=('Consolas', 11, 'bold'))
        self.chat_area.tag_config("system", foreground=self.text_secondary, font=('Consolas', 10, 'italic'))
        self.chat_area.tag_config("error", foreground=self.error, font=('Consolas', 11, 'bold'))
        self.chat_area.tag_config("success", foreground=self.success, font=('Consolas', 11, 'bold'))
        self.chat_area.tag_config("timestamp", foreground=self.text_muted, font=('Consolas', 9))
        
        # ===== INPUT AREA =====
        input_container = tk.Frame(main_container, bg=self.bg_dark)
        input_container.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        # Input frame with animated border
        self.input_frame = tk.Frame(input_container, bg=self.border_dark, bd=0)
        self.input_frame.pack(fill=tk.X, pady=(0, 10))
        
        input_inner = tk.Frame(self.input_frame, bg=self.bg_elevated, bd=0)
        input_inner.pack(fill=tk.BOTH, padx=2, pady=2)
        
        # Input text area
        self.input_text = tk.Text(
            input_inner,
            height=3,
            wrap=tk.WORD,
            font=('Segoe UI', 11),
            bg=self.bg_elevated,
            fg=self.text_primary,
            insertbackground=self.accent_blue_bright,
            selectbackground=self.accent_blue,
            selectforeground=self.bg_dark,
            relief=tk.FLAT,
            padx=15,
            pady=12
        )
        self.input_text.pack(fill=tk.BOTH, expand=True)
        self.input_text.insert("1.0", "Type your command here...")
        self.input_text.bind("<FocusIn>", self._on_input_focus)
        self.input_text.bind("<FocusOut>", self._on_input_unfocus)
        
        # ===== CONTROL BUTTONS =====
        controls_frame = tk.Frame(input_container, bg=self.bg_dark)
        controls_frame.pack(fill=tk.X)
        
        # Left side buttons
        left_controls = tk.Frame(controls_frame, bg=self.bg_dark)
        left_controls.pack(side=tk.LEFT)
        
        # Send button (prominent)
        self.send_btn = tk.Button(
            left_controls,
            text="⚡ SEND",
            command=self._handle_send,
            font=('Segoe UI', 10, 'bold'),
            bg=self.accent_blue,
            fg=self.bg_dark,
            activebackground=self.accent_blue_bright,
            activeforeground=self.bg_dark,
            relief=tk.FLAT,
            padx=25,
            pady=10,
            cursor="hand2"
        )
        self.send_btn.pack(side=tk.LEFT, padx=(0, 10))
        self.send_btn.bind("<Enter>", lambda e: self.send_btn.configure(bg=self.accent_blue_bright))
        self.send_btn.bind("<Leave>", lambda e: self.send_btn.configure(bg=self.accent_blue))
        
        # Voice button
        self.voice_btn = tk.Button(
            left_controls,
            text="🎤 VOICE",
            command=self._handle_voice,
            font=('Segoe UI', 9, 'bold'),
            bg=self.bg_elevated,
            fg=self.accent_purple,
            activebackground=self.border_dark,
            activeforeground=self.accent_purple,
            relief=tk.FLAT,
            padx=15,
            pady=10,
            cursor="hand2"
        )
        self.voice_btn.pack(side=tk.LEFT, padx=(0, 10))
        self.voice_btn.bind("<Enter>", lambda e: self.voice_btn.configure(bg=self.border_dark))
        self.voice_btn.bind("<Leave>", lambda e: self.voice_btn.configure(bg=self.bg_elevated))
        
        # Attach button
        self.attach_btn = tk.Button(
            left_controls,
            text="📎 ATTACH",
            command=self._handle_attach,
            font=('Segoe UI', 9, 'bold'),
            bg=self.bg_elevated,
            fg=self.text_secondary,
            activebackground=self.border_dark,
            activeforeground=self.text_primary,
            relief=tk.FLAT,
            padx=15,
            pady=10,
            cursor="hand2"
        )
        self.attach_btn.pack(side=tk.LEFT)
        self.attach_btn.bind("<Enter>", lambda e: self.attach_btn.configure(bg=self.border_dark, fg=self.text_primary))
        self.attach_btn.bind("<Leave>", lambda e: self.attach_btn.configure(bg=self.bg_elevated, fg=self.text_secondary))
        
        # Right side buttons
        right_controls = tk.Frame(controls_frame, bg=self.bg_dark)
        right_controls.pack(side=tk.RIGHT)
        
        # Stop button
        self.stop_btn = tk.Button(
            right_controls,
            text="⏹ STOP",
            command=self._handle_stop,
            font=('Segoe UI', 9, 'bold'),
            bg=self.bg_elevated,
            fg=self.error,
            activebackground=self.border_dark,
            activeforeground=self.error,
            relief=tk.FLAT,
            padx=15,
            pady=10,
            cursor="hand2",
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Clear button
        self.clear_btn = tk.Button(
            right_controls,
            text="🗑 CLEAR",
            command=self._handle_clear,
            font=('Segoe UI', 9, 'bold'),
            bg=self.bg_elevated,
            fg=self.text_secondary,
            activebackground=self.border_dark,
            activeforeground=self.text_primary,
            relief=tk.FLAT,
            padx=15,
            pady=10,
            cursor="hand2"
        )
        self.clear_btn.pack(side=tk.LEFT)
        self.clear_btn.bind("<Enter>", lambda e: self.clear_btn.configure(bg=self.border_dark, fg=self.text_primary))
        self.clear_btn.bind("<Leave>", lambda e: self.clear_btn.configure(bg=self.bg_elevated, fg=self.text_secondary))
        
        # Attached files display
        self.files_label = tk.Label(
            input_container,
            text="",
            font=('Segoe UI', 9),
            bg=self.bg_dark,
            fg=self.text_secondary,
            anchor=tk.W
        )
        self.files_label.pack(fill=tk.X, pady=(5, 0))
    
    def _setup_bindings(self):
        """Setup keyboard bindings"""
        self.window.bind("<Return>", lambda e: self._handle_send() if e.state & 0x1 else None)  # Shift+Enter
        self.window.bind("<Control-Return>", lambda e: self._handle_send())
        self.input_text.bind("<Return>", self._handle_return)
    
    def _handle_return(self, event):
        """Handle Enter key in input"""
        if event.state & 0x1:  # Shift+Enter - send message
            self._handle_send()
            return "break"
        # Regular Enter - new line (default behavior)
        return None
    
    def _on_input_focus(self, event):
        """Handle input focus"""
        if self.input_text.get("1.0", tk.END).strip() == "Type your command here...":
            self.input_text.delete("1.0", tk.END)
            self.input_text.configure(fg=self.text_primary)
        # Animate border
        self.input_frame.configure(bg=self.accent_blue)
    
    def _on_input_unfocus(self, event):
        """Handle input unfocus"""
        if not self.input_text.get("1.0", tk.END).strip():
            self.input_text.insert("1.0", "Type your command here...")
            self.input_text.configure(fg=self.text_secondary)
        # Reset border
        self.input_frame.configure(bg=self.border_dark)
    
    def _start_animations(self):
        """Start live animations"""
        self.animation_running = True
        threading.Thread(target=self._animate_status, daemon=True).start()
        threading.Thread(target=self._animate_accent_bar, daemon=True).start()
        threading.Thread(target=self._animate_title, daemon=True).start()
    
    def _animate_status(self):
        """Animate status indicator with pulsing glow"""
        while self.animation_running:
            try:
                # Pulsing glow effect
                self.pulse_phase = (self.pulse_phase + 0.15) % (2 * math.pi)
                glow_size = 2 + int(2 * (1 + math.sin(self.pulse_phase)))
                
                if self.task_running:
                    # Spinning effect when task running
                    colors = [self.accent_blue, self.accent_purple, self.accent_blue_bright]
                    color_idx = int((self.pulse_phase / (2 * math.pi)) * len(colors))
                    color = colors[color_idx % len(colors)]
                    self.status_dot_canvas.itemconfig(self.status_dot, fill=color)
                    self.status_dot_canvas.itemconfig(self.status_glow, outline=color, width=glow_size)
                else:
                    # Gentle pulse when idle
                    self.status_dot_canvas.itemconfig(self.status_glow, width=glow_size)
                
                time.sleep(0.05)
            except Exception:
                break
    
    def _animate_accent_bar(self):
        """Animate accent bar with gradient effect"""
        colors = [self.accent_blue, self.accent_blue_bright, self.accent_purple, self.accent_blue_bright, self.accent_blue]
        while self.animation_running:
            try:
                self.gradient_offset = (self.gradient_offset + 1) % len(colors)
                color = colors[self.gradient_offset]
                self.accent_bar.configure(bg=color)
                time.sleep(0.5)
            except Exception:
                break
    
    def _animate_title(self):
        """Subtle title glow animation"""
        while self.animation_running:
            try:
                self.animation_phase = (self.animation_phase + 0.1) % (2 * math.pi)
                brightness = 0.8 + 0.2 * (1 + math.sin(self.animation_phase)) / 2
                
                # Subtle color shift
                if brightness > 0.9:
                    self.title_label.configure(fg=self.accent_blue_bright)
                else:
                    self.title_label.configure(fg=self.text_primary)
                
                time.sleep(0.1)
            except Exception:
                break
    
    def add_message(self, sender: str, message: str, message_type: str = "normal"):
        """Add message to chat with GitHub-style formatting"""
        self.chat_area.configure(state=tk.NORMAL)
        
        timestamp = datetime.now().strftime("%I:%M:%S %p")
        
        # Icon based on sender
        if sender.lower() == "you":
            icon = "👤"
            tag = "user"
        elif sender.lower() == "assistant":
            icon = "🤖"
            tag = "assistant"
        else:
            icon = "ℹ️"
            tag = "system"
        
        # Add message with styling
        self.chat_area.insert(tk.END, f"\n{icon} ", tag)
        self.chat_area.insert(tk.END, f"{sender.upper()}", tag)
        self.chat_area.insert(tk.END, f" • {timestamp}\n", "timestamp")
        
        if message_type == "error":
            self.chat_area.insert(tk.END, f"❌ {message}\n", "error")
        elif message_type == "success":
            self.chat_area.insert(tk.END, f"✅ {message}\n", "success")
        else:
            self.chat_area.insert(tk.END, f"{message}\n")
        
        self.chat_area.configure(state=tk.DISABLED)
        self.chat_area.see(tk.END)
    
    def set_status(self, status: str, status_type: str = "normal"):
        """Update status indicator"""
        status_map = {
            "idle": (self.success, "READY"),
            "thinking": (self.accent_blue, "THINKING..."),
            "working": (self.accent_purple, "WORKING..."),
            "error": (self.error, "ERROR"),
            "success": (self.success, "SUCCESS")
        }
        
        color, text = status_map.get(status, (self.text_secondary, status.upper()))
        
        try:
            self.status_dot_canvas.itemconfig(self.status_dot, fill=color)
            self.status_dot_canvas.itemconfig(self.status_glow, outline=color)
            self.status_label.configure(text=text, fg=color)
        except Exception:
            pass
    
    def task_started(self):
        """Handle task start"""
        self.task_running = True
        self.stop_requested = False
        self.stop_btn.configure(state=tk.NORMAL, bg=self.error, fg=self.bg_dark)
        self.send_btn.configure(state=tk.DISABLED)
        self.set_status("working")
    
    def task_completed(self):
        """Handle task completion"""
        self.task_running = False
        self.stop_btn.configure(state=tk.DISABLED, bg=self.bg_elevated, fg=self.text_secondary)
        self.send_btn.configure(state=tk.NORMAL)
        self.set_status("idle")
    
    def _handle_send(self):
        """Handle send button"""
        message = self.input_text.get("1.0", tk.END).strip()
        if message and message != "Type your command here...":
            self.input_text.delete("1.0", tk.END)
            self.command_history.append(message)
            
            # Add files if attached
            if self.attached_files:
                message += f"\n\nAttached files: {', '.join(self.attached_files)}"
                self.attached_files = []
                self.files_label.configure(text="")
            
            self.on_message(message)
    
    def _handle_voice(self):
        """Handle voice input"""
        if self.voice_callback:
            self.voice_callback()
        else:
            self.add_message("System", "Voice input not available", "error")
    
    def _handle_attach(self):
        """Handle file attachment"""
        files = filedialog.askopenfilenames(title="Select files to attach")
        if files:
            self.attached_files.extend(files)
            self.files_label.configure(
                text=f"📎 {len(self.attached_files)} file(s) attached: {', '.join([f.split('/')[-1] for f in self.attached_files])}"
            )
    
    def _handle_stop(self):
        """Handle stop button"""
        self.stop_requested = True
        self.add_message("System", "Stop requested...", "system")
    
    def _handle_clear(self):
        """Handle clear button"""
        if messagebox.askyesno("Clear Chat", "Are you sure you want to clear the chat history?"):
            self.chat_area.configure(state=tk.NORMAL)
            self.chat_area.delete("1.0", tk.END)
            self.chat_area.configure(state=tk.DISABLED)
            self.add_message("System", "Chat cleared", "system")
    
    def confirm_action(self, message: str) -> bool:
        """Show confirmation dialog"""
        return messagebox.askyesno("Confirm Action", message)
    
    def set_voice_callback(self, callback: Callable):
        """Set voice input callback"""
        self.voice_callback = callback
    
    def run(self):
        """Start the GUI"""
        self.window.mainloop()
    
    def stop(self):
        """Stop the GUI"""
        self.animation_running = False
        self.window.quit()


# For testing
if __name__ == "__main__":
    def test_callback(message):
        print(f"Message received: {message}")
        gui.add_message("You", message)
        gui.task_started()
        # Simulate processing
        import time
        time.sleep(2)
        gui.add_message("Assistant", f"Processed: {message}", "success")
        gui.task_completed()
    
    gui = GitHubInspiredGUI(test_callback)
    gui.add_message("System", "GitHub-inspired GUI initialized!", "success")
    gui.run()
