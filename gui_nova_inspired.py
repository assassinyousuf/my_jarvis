"""
JARVIS - Nova-Inspired Modern GUI
Enhanced design with smooth animations, blob visualization, and modern aesthetics
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog
from datetime import datetime
import threading
import logging
from typing import Callable, Optional, List
import math
import random

logger = logging.getLogger(__name__)


class AnimatedBlob:
    """Animated blob visualization inspired by Nova"""
    
    def __init__(self, canvas, x, y, radius=80):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.radius = radius
        self.points = 8
        self.offset = [random.uniform(0, 2*math.pi) for _ in range(self.points)]
        self.speed = [random.uniform(0.02, 0.05) for _ in range(self.points)]
        self.blob = None
        self.state = 'idle'  # idle, listening, thinking, speaking
        self.pulse_phase = 0
        self.colors = {
            'idle': '#667eea',
            'listening': '#f093fb',
            'thinking': '#4facfe',
            'speaking': '#43e97b'
        }
        self.create_blob()
        self.animate()
    
    def create_blob(self):
        """Create the blob shape"""
        points = []
        for i in range(self.points):
            angle = (2 * math.pi * i) / self.points
            offset_radius = self.radius + math.sin(self.offset[i]) * 20
            px = self.x + offset_radius * math.cos(angle)
            py = self.y + offset_radius * math.sin(angle)
            points.extend([px, py])
        
        if self.blob:
            self.canvas.delete(self.blob)
        
        color = self.colors.get(self.state, self.colors['idle'])
        self.blob = self.canvas.create_polygon(
            points,
            fill=color,
            outline='',
            smooth=True,
            tags='blob'
        )
    
    def animate(self):
        """Animate blob shape"""
        # Update offsets
        for i in range(self.points):
            self.offset[i] += self.speed[i]
        
        # Pulse effect
        self.pulse_phase += 0.05
        pulse = math.sin(self.pulse_phase) * 5
        
        # Recreate blob with new shape
        points = []
        for i in range(self.points):
            angle = (2 * math.pi * i) / self.points
            offset_radius = self.radius + math.sin(self.offset[i]) * 20 + pulse
            px = self.x + offset_radius * math.cos(angle)
            py = self.y + offset_radius * math.sin(angle)
            points.extend([px, py])
        
        if self.blob:
            self.canvas.coords(self.blob, *points)
            color = self.colors.get(self.state, self.colors['idle'])
            self.canvas.itemconfig(self.blob, fill=color)
        
        self.canvas.after(50, self.animate)
    
    def set_state(self, state: str):
        """Change blob state and color"""
        self.state = state


class FloatingParticles:
    """Floating particle effect"""
    
    def __init__(self, canvas, width, height, count=50):
        self.canvas = canvas
        self.width = width
        self.height = height
        self.particles = []
        
        for _ in range(count):
            x = random.randint(0, width)
            y = random.randint(0, height)
            size = random.randint(1, 3)
            speed = random.uniform(0.3, 1.5)
            opacity = random.uniform(0.2, 0.8)
            
            # Create gradient colors
            colors = ['#667eea', '#764ba2', '#f093fb', '#4facfe']
            color = random.choice(colors)
            
            particle = self.canvas.create_oval(
                x, y, x+size, y+size,
                fill=color,
                outline='',
                tags='particle'
            )
            
            self.particles.append({
                'id': particle,
                'x': x,
                'y': y,
                'speed': speed,
                'size': size,
                'direction': random.uniform(0, 2*math.pi)
            })
        
        self.animate()
    
    def animate(self):
        """Animate floating particles"""
        for p in self.particles:
            # Smooth floating motion
            p['x'] += math.cos(p['direction']) * p['speed']
            p['y'] += math.sin(p['direction']) * p['speed']
            
            # Gradually change direction
            p['direction'] += random.uniform(-0.1, 0.1)
            
            # Wrap around screen
            if p['x'] < 0:
                p['x'] = self.width
            elif p['x'] > self.width:
                p['x'] = 0
            if p['y'] < 0:
                p['y'] = self.height
            elif p['y'] > self.height:
                p['y'] = 0
            
            # Update position
            self.canvas.coords(
                p['id'],
                p['x'], p['y'],
                p['x'] + p['size'], p['y'] + p['size']
            )
        
        self.canvas.after(50, self.animate)


class ModernGUI:
    """Nova-inspired modern GUI for JARVIS"""
    
    def __init__(self, on_message_callback: Callable[[str], None]):
        self.on_message = on_message_callback
        self.stop_requested = False
        self.task_running = False
        self.window = tk.Tk()
        self.window.title("JARVIS AI - Modern Interface")
        self.window.geometry("1200x850")
        
        # Modern dark gradient background
        self.window.configure(bg='#0f0f1e')
        
        self.voice_callback: Optional[Callable] = None
        self.command_history = []
        self.attached_files: List[str] = []
        
        self._create_ui()
        self._setup_bindings()
        logger.info("Modern GUI initialized")
    
    def _create_ui(self):
        """Create the modern UI"""
        # Main container with gradient effect
        main_frame = tk.Frame(self.window, bg='#0f0f1e')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Top header with title and status
        self._create_header(main_frame)
        
        # Central area with blob visualization
        self._create_central_area(main_frame)
        
        # Chat area
        self._create_chat_area(main_frame)
        
        # Input area with modern styling
        self._create_input_area(main_frame)
        
        # Bottom controls
        self._create_controls(main_frame)
    
    def _create_header(self, parent):
        """Create header with title and status"""
        header = tk.Frame(parent, bg='#0f0f1e', height=80)
        header.pack(fill=tk.X, pady=(0, 10))
        
        # Title with gradient effect (simulated)
        title_frame = tk.Frame(header, bg='#1a1a2e', relief=tk.FLAT, bd=0)
        title_frame.pack(side=tk.LEFT, padx=20, pady=10)
        
        title = tk.Label(
            title_frame,
            text="✨ JARVIS AI",
            font=('Segoe UI', 28, 'bold'),
            bg='#1a1a2e',
            fg='#ffffff'
        )
        title.pack(padx=20, pady=10)
        
        # Status indicator
        self.status_frame = tk.Frame(header, bg='#1a1a2e', relief=tk.FLAT)
        self.status_frame.pack(side=tk.RIGHT, padx=20, pady=10)
        
        self.status_indicator = tk.Canvas(
            self.status_frame,
            width=12,
            height=12,
            bg='#1a1a2e',
            highlightthickness=0
        )
        self.status_indicator.pack(side=tk.LEFT, padx=(10, 5))
        self.status_dot = self.status_indicator.create_oval(2, 2, 10, 10, fill='#43e97b', outline='')
        
        self.status_label = tk.Label(
            self.status_frame,
            text="Ready",
            font=('Segoe UI', 11),
            bg='#1a1a2e',
            fg='#a0a0a0'
        )
        self.status_label.pack(side=tk.LEFT, padx=10)
    
    def _create_central_area(self, parent):
        """Create central visualization area"""
        central = tk.Frame(parent, bg='#0f0f1e', height=200)
        central.pack(fill=tk.X, pady=20)
        
        # Canvas for blob and particles
        self.viz_canvas = tk.Canvas(
            central,
            width=1160,
            height=180,
            bg='#0f0f1e',
            highlightthickness=0
        )
        self.viz_canvas.pack()
        
        # Create animated blob in center
        center_x = 580
        center_y = 90
        self.blob = AnimatedBlob(self.viz_canvas, center_x, center_y, radius=60)
        
        # Create floating particles
        self.particles = FloatingParticles(self.viz_canvas, 1160, 180, count=40)
    
    def _create_chat_area(self, parent):
        """Create chat display area"""
        chat_frame = tk.Frame(parent, bg='#1a1a2e', relief=tk.FLAT)
        chat_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Chat display with custom styling
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            font=('Segoe UI', 11),
            bg='#1a1a2e',
            fg='#e0e0e0',
            insertbackground='#667eea',
            relief=tk.FLAT,
            padx=20,
            pady=20,
            spacing3=8
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # Configure tags for different message types
        self.chat_display.tag_config('user', foreground='#667eea', font=('Segoe UI', 11, 'bold'))
        self.chat_display.tag_config('ai', foreground='#43e97b', font=('Segoe UI', 11, 'bold'))
        self.chat_display.tag_config('system', foreground='#f093fb', font=('Segoe UI', 10, 'italic'))
        self.chat_display.tag_config('error', foreground='#ff6b6b', font=('Segoe UI', 11))
        self.chat_display.tag_config('timestamp', foreground='#666666', font=('Segoe UI', 9))
        
        self.chat_display.config(state=tk.DISABLED)
    
    def _create_input_area(self, parent):
        """Create modern input area"""
        input_frame = tk.Frame(parent, bg='#1a1a2e', relief=tk.FLAT, height=80)
        input_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Input container
        input_container = tk.Frame(input_frame, bg='#252538', relief=tk.FLAT)
        input_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Text input
        self.message_input = tk.Text(
            input_container,
            height=2,
            font=('Segoe UI', 12),
            bg='#252538',
            fg='#ffffff',
            insertbackground='#667eea',
            relief=tk.FLAT,
            padx=15,
            pady=15,
            wrap=tk.WORD
        )
        self.message_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Send button with modern styling
        self.send_btn = tk.Button(
            input_container,
            text="Send ➤",
            command=self._on_send,
            font=('Segoe UI', 12, 'bold'),
            bg='#667eea',
            fg='#ffffff',
            activebackground='#7c8ef5',
            activeforeground='#ffffff',
            relief=tk.FLAT,
            padx=25,
            pady=15,
            cursor='hand2'
        )
        self.send_btn.pack(side=tk.RIGHT, padx=(10, 0))
    
    def _create_controls(self, parent):
        """Create bottom control buttons"""
        controls = tk.Frame(parent, bg='#0f0f1e')
        controls.pack(fill=tk.X)
        
        # Left controls
        left_controls = tk.Frame(controls, bg='#0f0f1e')
        left_controls.pack(side=tk.LEFT)
        
        # Voice button
        self.voice_btn = tk.Button(
            left_controls,
            text="🎤 Voice",
            command=self._on_voice,
            font=('Segoe UI', 10),
            bg='#252538',
            fg='#ffffff',
            activebackground='#353548',
            relief=tk.FLAT,
            padx=15,
            pady=8,
            cursor='hand2'
        )
        self.voice_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Attach file button
        attach_btn = tk.Button(
            left_controls,
            text="📎 Attach",
            command=self._attach_file,
            font=('Segoe UI', 10),
            bg='#252538',
            fg='#ffffff',
            activebackground='#353548',
            relief=tk.FLAT,
            padx=15,
            pady=8,
            cursor='hand2'
        )
        attach_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Clear button
        clear_btn = tk.Button(
            left_controls,
            text="🗑️ Clear",
            command=self._clear_chat,
            font=('Segoe UI', 10),
            bg='#252538',
            fg='#ffffff',
            activebackground='#353548',
            relief=tk.FLAT,
            padx=15,
            pady=8,
            cursor='hand2'
        )
        clear_btn.pack(side=tk.LEFT)
        
        # Right controls
        right_controls = tk.Frame(controls, bg='#0f0f1e')
        right_controls.pack(side=tk.RIGHT)
        
        # Stop button (only shown during tasks)
        self.stop_btn = tk.Button(
            right_controls,
            text="⏹ Stop",
            command=self._on_stop,
            font=('Segoe UI', 10, 'bold'),
            bg='#ff6b6b',
            fg='#ffffff',
            activebackground='#ff5252',
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor='hand2'
        )
        # Initially hidden
        self.stop_btn.pack_forget()
    
    def _setup_bindings(self):
        """Setup keyboard shortcuts"""
        self.message_input.bind('<Return>', lambda e: self._on_send() if not e.state & 1 else None)
        self.message_input.bind('<Shift-Return>', lambda e: None)
        self.window.bind('<Control-l>', lambda e: self._clear_chat())
        self.window.bind('<Control-q>', lambda e: self.window.quit())
    
    def _on_send(self):
        """Handle send button click"""
        message = self.message_input.get('1.0', tk.END).strip()
        if message:
            self.message_input.delete('1.0', tk.END)
            self.add_message("You", message, "user")
            self.blob.set_state('thinking')
            
            # Run callback in thread
            threading.Thread(
                target=self._safe_callback,
                args=(message,),
                daemon=True
            ).start()
    
    def _safe_callback(self, message: str):
        """Safely execute callback"""
        try:
            self.on_message(message)
        except Exception as e:
            logger.error(f"Callback error: {e}")
            self.add_message("Error", str(e), "error")
        finally:
            self.blob.set_state('idle')
    
    def _on_voice(self):
        """Handle voice button"""
        if self.voice_callback:
            self.blob.set_state('listening')
            self.voice_callback()
            self.window.after(2000, lambda: self.blob.set_state('idle'))
    
    def _on_stop(self):
        """Handle stop button"""
        self.stop_requested = True
        self.blob.set_state('idle')
        self.add_message("System", "⚠️ Stop requested...", "system")
    
    def _attach_file(self):
        """Handle file attachment"""
        files = filedialog.askopenfilenames(
            title="Select files to attach",
            filetypes=[("All files", "*.*")]
        )
        if files:
            self.attached_files.extend(files)
            self.add_message("System", f"📎 Attached {len(files)} file(s)", "system")
    
    def _clear_chat(self):
        """Clear chat display"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete('1.0', tk.END)
        self.chat_display.config(state=tk.DISABLED)
        self.blob.set_state('idle')
    
    def add_message(self, sender: str, message: str, msg_type: str = "user"):
        """Add message to chat display"""
        self.chat_display.config(state=tk.NORMAL)
        
        # Add timestamp
        timestamp = datetime.now().strftime("%H:%M")
        self.chat_display.insert(tk.END, f"[{timestamp}] ", 'timestamp')
        
        # Add sender and message
        self.chat_display.insert(tk.END, f"{sender}: ", msg_type)
        self.chat_display.insert(tk.END, f"{message}\n\n")
        
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
        
        # Update blob state
        if msg_type == 'ai':
            self.blob.set_state('speaking')
            self.window.after(1500, lambda: self.blob.set_state('idle'))
    
    def update_status(self, status: str, color: str = "#43e97b"):
        """Update status indicator"""
        self.status_label.config(text=status)
        self.status_indicator.itemconfig(self.status_dot, fill=color)
        
        # Update blob state based on status
        if "Thinking" in status:
            self.blob.set_state('thinking')
        elif "Processing" in status:
            self.blob.set_state('thinking')
        else:
            self.blob.set_state('idle')
    
    def task_started(self):
        """Show stop button when task starts"""
        self.task_running = True
        self.stop_requested = False
        self.stop_btn.pack(side=tk.RIGHT)
        self.send_btn.config(state=tk.DISABLED)
    
    def task_completed(self):
        """Hide stop button when task completes"""
        self.task_running = False
        self.stop_btn.pack_forget()
        self.send_btn.config(state=tk.NORMAL)
        self.blob.set_state('idle')
    
    def is_stop_requested(self) -> bool:
        """Check if stop was requested"""
        return self.stop_requested
    
    def set_voice_callback(self, callback: Callable):
        """Set voice input callback"""
        self.voice_callback = callback
    
    def confirm_action(self, message: str) -> bool:
        """Show confirmation dialog"""
        return messagebox.askyesno("Confirm Action", message)
    
    def get_attached_files(self) -> List[str]:
        """Get list of attached files"""
        return self.attached_files.copy()
    
    def clear_attached_files(self):
        """Clear attached files list"""
        self.attached_files.clear()
    
    def run(self):
        """Start the GUI main loop"""
        try:
            self.window.mainloop()
        except KeyboardInterrupt:
            logger.info("GUI closed by user")
        finally:
            self.window.quit()


# For testing
if __name__ == "__main__":
    def test_callback(msg):
        print(f"Received: {msg}")
    
    gui = ModernGUI(test_callback)
    gui.add_message("System", "Welcome to JARVIS AI! 🚀", "system")
    gui.run()
