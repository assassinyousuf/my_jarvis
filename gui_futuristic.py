"""
JARVIS - Futuristic AI Assistant GUI
Advanced UI with animations and modern design
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk, filedialog
from datetime import datetime
import threading
import logging
from typing import Callable, Optional, List
import random

import config

logger = logging.getLogger(__name__)


class ParticleCanvas:
    """Animated particle background"""
    
    def __init__(self, canvas, width, height):
        self.canvas = canvas
        self.width = width
        self.height = height
        self.particles = []
        self.create_particles()
        self.animate()
    
    def create_particles(self):
        """Create floating particles"""
        for _ in range(30):
            x = random.randint(0, self.width)
            y = random.randint(0, self.height)
            size = random.randint(2, 4)
            speed = random.uniform(0.5, 2)
            particle = self.canvas.create_oval(
                x, y, x+size, y+size,
                fill='#00ffff',
                outline='',
                tags='particle'
            )
            self.particles.append({
                'id': particle,
                'x': x,
                'y': y,
                'speed': speed,
                'size': size
            })
    
    def animate(self):
        """Animate particles"""
        for p in self.particles:
            # Move particle
            p['y'] -= p['speed']
            
            # Reset if off screen
            if p['y'] < -10:
                p['y'] = self.height + 10
                p['x'] = random.randint(0, self.width)
            
            # Update position
            self.canvas.coords(
                p['id'],
                p['x'], p['y'],
                p['x'] + p['size'], p['y'] + p['size']
            )
        
        # Continue animation
        self.canvas.after(50, self.animate)


class FuturisticGUI:
    """Advanced futuristic GUI for JARVIS AI Assistant"""
    
    def __init__(self, on_message_callback: Callable[[str], None]):
        self.on_message = on_message_callback
        self.stop_requested = False
        self.task_running = False
        self.window = tk.Tk()
        self.window.title("JARVIS - Advanced AI Assistant")
        self.window.geometry("1000x800")
        self.window.configure(bg='#000000')
        # Make window semi-transparent
        self.window.attributes('-alpha', 0.95)
        # Try to make window frameless and always on top (optional)
        try:
            self.window.overrideredirect(False)  # Keep window controls
            self.window.attributes('-topmost', False)
        except:
            pass
        
        self.voice_callback: Optional[Callable] = None
        self.command_history = []
        self.attached_files: List[str] = []  # List of attached file paths
        self.suggestions = [
            "open chrome",
            "take screenshot",
            "what is 9+8",
            "open messenger",
            "search for AI news",
            "system info"
        ]
        
        self._setup_gui()
        self._start_animations()
        
        logger.info("Futuristic GUI initialized")
    
    def _setup_gui(self):
        """Setup advanced GUI components"""
        
        # Main container with gradient effect
        main_frame = tk.Frame(self.window, bg='#000000')
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # ==================== TOP PANEL ====================
        top_panel = tk.Frame(main_frame, bg='#0a0a1a', height=100, highlightbackground='#00ffff', highlightthickness=1)
        top_panel.pack(fill=tk.X, padx=10, pady=(10, 0))
        top_panel.pack_propagate(False)
        
        # Animated canvas background for top panel
        self.header_canvas = tk.Canvas(
            top_panel,
            bg='#0a0a1a',
            highlightthickness=0
        )
        self.header_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        
        # Title with glow effect
        title_frame = tk.Frame(top_panel, bg='#0a0a1a')
        title_frame.place(relx=0.5, rely=0.3, anchor='center')
        
        title_label = tk.Label(
            title_frame,
            text="⚡ JARVIS",
            font=('Orbitron', 28, 'bold'),
            bg='#0a0a1a',
            fg='#00ffff'
        )
        title_label.pack()
        
        subtitle = tk.Label(
            title_frame,
            text="Advanced Offline AI Assistant",
            font=('Segoe UI', 10, 'italic'),
            bg='#0a0a1a',
            fg='#00ffaa'
        )
        subtitle.pack()
        
        # Status bar with animated indicator
        status_frame = tk.Frame(top_panel, bg='#0a0a1a')
        status_frame.place(relx=0.5, rely=0.75, anchor='center')
        
        self.status_indicator = tk.Canvas(
            status_frame,
            width=12,
            height=12,
            bg='#0a0a1a',
            highlightthickness=0
        )
        self.status_indicator.pack(side=tk.LEFT, padx=5)
        self.status_circle = self.status_indicator.create_oval(
            2, 2, 10, 10,
            fill='#00ff00',
            outline=''
        )
        
        self.status_label = tk.Label(
            status_frame,
            text="SYSTEM READY",
            font=('Consolas', 10, 'bold'),
            bg='#0a0a1a',
            fg='#00ff00'
        )
        self.status_label.pack(side=tk.LEFT)
        
        # ==================== MIDDLE SECTION ====================
        middle_frame = tk.Frame(main_frame, bg='#000000')
        middle_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Chat
        left_panel = tk.Frame(middle_frame, bg='#0a0a1a', width=700, highlightbackground='#00ffff', highlightthickness=1)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Chat header
        chat_header = tk.Frame(left_panel, bg='#0f0f1f', height=35, highlightbackground='#00ffff', highlightthickness=1)
        chat_header.pack(fill=tk.X)
        chat_header.pack_propagate(False)
        
        tk.Label(
            chat_header,
            text="⚡ NEURAL INTERFACE",
            font=('Consolas', 10, 'bold'),
            bg='#0f0f1f',
            fg='#00ffff'
        ).pack(pady=8)
        
        # Chat display with custom scrollbar
        chat_container = tk.Frame(left_panel, bg='#050510')
        chat_container.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        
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
            state=tk.DISABLED,
            borderwidth=0
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # Configure text tags
        self.chat_display.tag_config("user", foreground="#00d4ff", font=('Consolas', 11, 'bold'))
        self.chat_display.tag_config("ai", foreground="#00ff88", font=('Consolas', 11))
        self.chat_display.tag_config("system", foreground="#ff9500", font=('Consolas', 10, 'italic'))
        self.chat_display.tag_config("error", foreground="#ff4444", font=('Consolas', 10, 'bold'))
        self.chat_display.tag_config("success", foreground="#00ff00", font=('Consolas', 10))
        self.chat_display.tag_config("timestamp", foreground="#666666", font=('Consolas', 9))
        
        # Right panel - System info & suggestions
        right_panel = tk.Frame(middle_frame, bg='#0a0a1a', width=250, highlightbackground='#ff00ff', highlightthickness=1)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(5, 0))
        right_panel.pack_propagate(False)
        
        # System stats
        stats_header = tk.Frame(right_panel, bg='#0f0f1f', height=35, highlightbackground='#ff00ff', highlightthickness=1)
        stats_header.pack(fill=tk.X)
        stats_header.pack_propagate(False)
        
        tk.Label(
            stats_header,
            text="⚙ SYSTEM STATUS",
            font=('Consolas', 9, 'bold'),
            bg='#0f0f1f',
            fg='#ff00ff'
        ).pack(pady=8)
        
        # Stats display
        stats_frame = tk.Frame(right_panel, bg='#0a0a1a')
        stats_frame.pack(fill=tk.BOTH, padx=10, pady=10)
        
        self.cpu_label = self._create_stat_label(stats_frame, "CPU", "0%")
        self.ram_label = self._create_stat_label(stats_frame, "RAM", "0%")
        self.commands_label = self._create_stat_label(stats_frame, "COMMANDS", "0")
        
        # Suggestions
        suggestions_header = tk.Frame(right_panel, bg='#0f0f1f', height=35, highlightbackground='#ff00ff', highlightthickness=1)
        suggestions_header.pack(fill=tk.X, pady=(10, 0))
        suggestions_header.pack_propagate(False)
        
        tk.Label(
            suggestions_header,
            text="💡 QUICK COMMANDS",
            font=('Consolas', 9, 'bold'),
            bg='#0f0f1f',
            fg='#ffaa00'
        ).pack(pady=8)
        
        # Suggestion buttons
        suggestions_container = tk.Frame(right_panel, bg='#0a0a1a')
        suggestions_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        for suggestion in self.suggestions:
            btn = tk.Button(
                suggestions_container,
                text=f"▸ {suggestion}",
                command=lambda s=suggestion: self._send_suggestion(s),
                bg='#0f0f2a',
                fg='#00ffaa',
                font=('Consolas', 9),
                relief=tk.FLAT,
                anchor='w',
                padx=10,
                pady=8,
                cursor='hand2',
                activebackground='#1a1f4a',
                activeforeground='#00ffff',
                highlightbackground='#00ffaa',
                highlightthickness=1
            )
            btn.pack(fill=tk.X, pady=2)
            btn.bind('<Enter>', lambda e, b=btn: b.config(bg='#1a1f4a', fg='#00ffff'))
            btn.bind('<Leave>', lambda e, b=btn: b.config(bg='#0f0f2a', fg='#00ffaa'))
        
        # ==================== BOTTOM PANEL ====================
        bottom_panel = tk.Frame(main_frame, bg='#0a0a1a', height=80, highlightbackground='#00ffff', highlightthickness=2)
        bottom_panel.pack(fill=tk.X, padx=10, pady=(0, 10))
        bottom_panel.pack_propagate(False)
        
        # Input container
        input_container = tk.Frame(bottom_panel, bg='#0a0a1a')
        input_container.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        # Input box with futuristic styling
        input_frame = tk.Frame(input_container, bg='#0f0f2a', bd=0, highlightbackground='#00ffff', highlightthickness=2)
        input_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.input_box = tk.Entry(
            input_frame,
            font=('Consolas', 12),
            bg='#0f0f2a',
            fg='#00ffff',
            insertbackground='#00ffff',
            relief=tk.FLAT,
            bd=10
        )
        self.input_box.pack(fill=tk.BOTH, expand=True)
        self.input_box.bind('<Return>', lambda e: self._on_send())
        self.input_box.focus()
        
        # Control buttons
        btn_container = tk.Frame(input_container, bg='#0a0a1a')
        btn_container.pack(side=tk.RIGHT)
        
        # Send button
        self.send_button = tk.Button(
            btn_container,
            text="⚡ EXECUTE",
            command=self._on_send,
            bg='#00ffff',
            fg='#000000',
            font=('Consolas', 11, 'bold'),
            relief=tk.FLAT,
            padx=20,
            pady=15,
            cursor='hand2',
            activebackground='#00ffff',
            activeforeground='#000000',
            highlightbackground='#00ffff',
            highlightthickness=2
        )
        self.send_button.pack(side=tk.LEFT, padx=5)
        
        # Voice button
        if config.VOICE_ENABLED:
            self.voice_button = tk.Button(
                btn_container,
                text="🎤",
                command=self._on_voice,
                bg='#0f0f2a',
                fg='#00ffaa',
                font=('Segoe UI', 14),
                relief=tk.FLAT,
                width=3,
                pady=15,
                cursor='hand2',
                activebackground='#1a1f4a',
                activeforeground='#00ffff',
                highlightbackground='#00ffaa',
                highlightthickness=2
            )
            self.voice_button.pack(side=tk.LEFT, padx=5)
        
        # File attach button
        self.attach_button = tk.Button(
            btn_container,
            text="📎",
            command=self._on_attach_file,
            bg='#0f0f2a',
            fg='#ffaa00',
            font=('Segoe UI', 14),
            relief=tk.FLAT,
            width=3,
            pady=15,
            cursor='hand2',
            activebackground='#1a1f4a',
            activeforeground='#ffff00',
            highlightbackground='#ffaa00',
            highlightthickness=2
        )
        self.attach_button.pack(side=tk.LEFT, padx=5)
        
        # Clear button
        clear_button = tk.Button(
            btn_container,
            text="⟲",
            command=self._clear_chat,
            bg='#0f0f2a',
            fg='#ff4444',
            font=('Segoe UI', 14),
            relief=tk.FLAT,
            width=3,
            pady=15,
            cursor='hand2',
            activebackground='#1a1f4a',
            activeforeground='#ff4444',
            highlightbackground='#ff4444',
            highlightthickness=2
        )
        clear_button.pack(side=tk.LEFT, padx=5)
        
        # Stop button
        self.stop_button = tk.Button(
            btn_container,
            text="⛔",
            command=self._on_stop,
            bg='#0f0f2a',
            fg='#ff0000',
            font=('Segoe UI', 14),
            relief=tk.FLAT,
            width=3,
            pady=15,
            cursor='hand2',
            activebackground='#1a1f4a',
            activeforeground='#ff0000',
            highlightbackground='#ff0000',
            highlightthickness=2,
            state=tk.DISABLED
        )
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        # Welcome message
        self.add_message(
            "SYSTEM",
            "✦ JARVIS AI Assistant Online ✦\n\nAdvanced neural interface ready for commands.\nTry: 'open chrome', 'what is 9+8', 'system info'",
            "system"
        )
    
    def _create_stat_label(self, parent, name, value):
        """Create a stat display label"""
        frame = tk.Frame(parent, bg='#0f0f2a', height=40, highlightbackground='#ff00ff', highlightthickness=1)
        frame.pack(fill=tk.X, pady=5)
        frame.pack_propagate(False)
        
        tk.Label(
            frame,
            text=name,
            font=('Consolas', 9),
            bg='#0f0f2a',
            fg='#ff00ff'
        ).pack(anchor='w', padx=10, pady=(5, 0))
        
        value_label = tk.Label(
            frame,
            text=value,
            font=('Consolas', 12, 'bold'),
            bg='#0f0f2a',
            fg='#00ffff'
        )
        value_label.pack(anchor='w', padx=10)
        
        return value_label
    
    def _start_animations(self):
        """Start UI animations"""
        self._animate_status()
        self._update_stats()
    
    def _animate_status(self):
        """Animate status indicator"""
        # Pulse effect
        current_color = self.status_indicator.itemcget(self.status_circle, 'fill')
        if current_color == '#00ff00':
            self.status_indicator.itemconfig(self.status_circle, fill='#00dd00')
        else:
            self.status_indicator.itemconfig(self.status_circle, fill='#00ff00')
        
        self.window.after(1000, self._animate_status)
    
    def _update_stats(self):
        """Update system stats"""
        try:
            import psutil
            cpu = psutil.cpu_percent(interval=0.1)
            ram = psutil.virtual_memory().percent
            
            self.cpu_label.config(text=f"{cpu:.1f}%")
            self.ram_label.config(text=f"{ram:.1f}%")
            self.commands_label.config(text=str(len(self.command_history)))
        except:
            pass
        
        self.window.after(2000, self._update_stats)
    
    def _send_suggestion(self, suggestion):
        """Send a suggested command"""
        self.input_box.delete(0, tk.END)
        self.input_box.insert(0, suggestion)
        self._on_send()
    
    def _clear_chat(self):
        """Clear chat history"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete(1.0, tk.END)
        self.chat_display.config(state=tk.DISABLED)
        self.add_message("SYSTEM", "Chat history cleared", "system")
    
    def _on_send(self):
        """Handle send button"""
        message = self.input_box.get().strip()
        if not message:
            return
        
        self.input_box.delete(0, tk.END)
        self.command_history.append(message)
        self.add_message("USER", message, "user")
        
        # Enable stop button, disable send
        self.task_running = True
        self.stop_requested = False
        self.stop_button.config(state=tk.NORMAL, bg='#ff0000')
        self.send_button.config(state=tk.DISABLED)
        
        threading.Thread(
            target=self.on_message,
            args=(message,),
            daemon=True
        ).start()
    
    def _on_stop(self):
        """Handle stop button"""
        self.stop_requested = True
        self.add_message("SYSTEM", "🛑 Stop requested - terminating current task...", "system")
        logger.info("User requested task stop")
        
        # Disable stop button
        self.stop_button.config(state=tk.DISABLED, bg='#0f0f2a')
    
    def task_completed(self):
        """Called when task is completed"""
        self.task_running = False
        self.stop_requested = False
        self.stop_button.config(state=tk.DISABLED, bg='#0f0f2a')
        self.send_button.config(state=tk.NORMAL)
    
    def _on_voice(self):
        """Handle voice button"""
        if self.voice_callback:
            threading.Thread(
                target=self.voice_callback,
                daemon=True
            ).start()
    
    def _on_attach_file(self):
        """Handle file attachment"""
        file_types = [
            ("All Files", "*.*"),
            ("Text Files", "*.txt *.md *.log"),
            ("Code Files", "*.py *.js *.java *.cpp *.c"),
            ("Documents", "*.pdf *.docx *.doc *.xlsx *.xls"),
            ("Images", "*.png *.jpg *.jpeg *.bmp *.tiff"),
            ("Data Files", "*.json *.csv *.xml")
        ]
        
        files = filedialog.askopenfilenames(
            title="Select files to attach",
            filetypes=file_types
        )
        
        if files:
            for file_path in files:
                if file_path not in self.attached_files:
                    self.attached_files.append(file_path)
                    # Show in chat
                    from pathlib import Path
                    file_name = Path(file_path).name
                    self.add_message("System", f"📎 Attached: {file_name}", "system")
            
            # Update attach button to show count
            count = len(self.attached_files)
            if count > 0:
                self.attach_button.config(text=f"📎({count})")
    
    def get_attached_files(self) -> List[str]:
        """Get list of attached files"""
        return self.attached_files.copy()
    
    def clear_attached_files(self):
        """Clear attached files"""
        self.attached_files.clear()
        self.attach_button.config(text="📎")    
    def is_stop_requested(self) -> bool:
        """Check if user requested to stop current task"""
        return self.stop_requested    
    def add_message(self, sender: str, message: str, tag: str = ""):
        """Add message to chat"""
        self.chat_display.config(state=tk.NORMAL)
        
        timestamp = datetime.now().strftime('%H:%M:%S')
        self.chat_display.insert(tk.END, f"[{timestamp}] ", "timestamp")
        self.chat_display.insert(tk.END, f"{sender}: ", tag)
        self.chat_display.insert(tk.END, f"{message}\n\n", "")
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def update_status(self, status: str, color: str = "#00ff00"):
        """Update status"""
        self.status_label.config(text=status.upper(), fg=color)
        
        # Update status indicator color
        self.status_indicator.itemconfig(self.status_circle, fill=color)
    
    def confirm_action(self, message: str) -> bool:
        """Voice-triggered confirmation dialog"""
        try:
            # Try voice confirmation first
            from voice_system_advanced import get_voice_system, VOICE_AVAILABLE
            
            if VOICE_AVAILABLE:
                voice_system = get_voice_system()
                
                # Speak the confirmation request
                voice_system.speak(message)
                voice_system.speak("Say yes to confirm, or no to cancel.")
                
                # Listen for response
                self.add_message("JARVIS", "🎤 Listening for confirmation...", "assistant")
                response = voice_system.listen_once(timeout=10)
                
                if response:
                    response_lower = response.lower().strip()
                    self.add_message("USER", f"🎤 {response}", "user")
                    
                    # Check for affirmative responses
                    yes_words = ['yes', 'yeah', 'yep', 'sure', 'okay', 'ok', 'confirm', 'proceed', 'continue', 'do it', 'go ahead']
                    no_words = ['no', 'nope', 'cancel', 'stop', 'don\'t', 'abort', 'negative']
                    
                    if any(word in response_lower for word in yes_words):
                        voice_system.speak("Confirmed. Proceeding.")
                        return True
                    elif any(word in response_lower for word in no_words):
                        voice_system.speak("Cancelled.")
                        return False
                    else:
                        voice_system.speak("I didn't understand. Please use the dialog.")
                        return messagebox.askyesno("⚡ JARVIS - Confirm Action", message)
                else:
                    # No voice input, fall back to dialog
                    voice_system.speak("No response heard. Using dialog.")
                    return messagebox.askyesno("⚡ JARVIS - Confirm Action", message)
            else:
                # Voice not available, use dialog
                return messagebox.askyesno("⚡ JARVIS - Confirm Action", message)
                
        except Exception as e:
            # Fallback to GUI dialog on any error
            import logging
            logging.getLogger(__name__).warning(f"Voice confirmation failed: {e}")
            return messagebox.askyesno("⚡ JARVIS - Confirm Action", message)
    
    def set_voice_callback(self, callback: Callable):
        """Set voice callback"""
        self.voice_callback = callback
    
    def run(self):
        """Start GUI"""
        self.window.mainloop()


# Keep compatibility with old interface
ChatGUI = FuturisticGUI
