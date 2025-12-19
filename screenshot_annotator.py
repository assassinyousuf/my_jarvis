"""
Advanced Screenshot Tool with Annotations
Region selection, drawing tools, text annotations
"""

import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, ttk
from PIL import Image, ImageDraw, ImageFont, ImageGrab, ImageTk
import pyautogui
from datetime import datetime
import os
import logging

logger = logging.getLogger(__name__)


class ScreenshotAnnotator:
    """Advanced screenshot tool with annotation capabilities"""
    
    def __init__(self):
        self.window = None
        self.canvas = None
        self.image = None
        self.photo = None
        self.drawing = False
        self.current_tool = 'select'  # select, rectangle, circle, line, arrow, text, pen
        self.current_color = '#ff0000'
        self.line_width = 3
        self.annotations = []
        self.start_x = 0
        self.start_y = 0
        self.temp_item = None
    
    def capture_screen(self):
        """Capture entire screen"""
        try:
            screenshot = ImageGrab.grab()
            return screenshot
        except Exception as e:
            logger.error(f"Screen capture error: {e}")
            return None
    
    def capture_region(self):
        """Capture selected region"""
        try:
            # Hide window temporarily
            if self.window:
                self.window.withdraw()
            
            # Wait a moment
            import time
            time.sleep(0.2)
            
            # Create region selector
            selector = RegionSelector()
            region = selector.select_region()
            
            if region:
                x1, y1, x2, y2 = region
                screenshot = ImageGrab.grab(bbox=(x1, y1, x2, y2))
                return screenshot
            
            return None
        
        except Exception as e:
            logger.error(f"Region capture error: {e}")
            return None
    
    def open_annotator(self, screenshot: Image.Image = None):
        """Open annotation window"""
        if screenshot is None:
            screenshot = self.capture_screen()
        
        if screenshot is None:
            return
        
        self.image = screenshot.copy()
        
        # Create window
        self.window = tk.Toplevel()
        self.window.title("Screenshot Annotator")
        self.window.geometry("1200x800")
        self.window.configure(bg='#2a2a3e')
        
        # Create toolbar
        self._create_toolbar()
        
        # Create canvas with scrollbars
        self._create_canvas()
        
        # Display image
        self._display_image()
        
        # Bind events
        self._bind_events()
    
    def _create_toolbar(self):
        """Create annotation toolbar"""
        toolbar = tk.Frame(self.window, bg='#1e1e2e', height=60)
        toolbar.pack(side=tk.TOP, fill=tk.X)
        
        # Tool buttons
        tools = [
            ('✋ Select', 'select'),
            ('⬜ Rectangle', 'rectangle'),
            ('⚪ Circle', 'circle'),
            ('📏 Line', 'line'),
            ('➡️ Arrow', 'arrow'),
            ('✏️ Pen', 'pen'),
            ('A Text', 'text'),
            ('❌ Clear', 'clear')
        ]
        
        for text, tool in tools:
            btn = tk.Button(
                toolbar,
                text=text,
                command=lambda t=tool: self._set_tool(t),
                bg='#3a3a4e',
                fg='#e0e0e0',
                relief=tk.FLAT,
                padx=10,
                pady=5
            )
            btn.pack(side=tk.LEFT, padx=5, pady=10)
        
        # Color picker
        color_btn = tk.Button(
            toolbar,
            text="🎨 Color",
            command=self._pick_color,
            bg='#3a3a4e',
            fg='#e0e0e0',
            relief=tk.FLAT,
            padx=10,
            pady=5
        )
        color_btn.pack(side=tk.LEFT, padx=5, pady=10)
        
        # Line width
        tk.Label(toolbar, text="Width:", bg='#1e1e2e', fg='#e0e0e0').pack(side=tk.LEFT, padx=(20, 5))
        width_scale = tk.Scale(
            toolbar,
            from_=1,
            to=10,
            orient=tk.HORIZONTAL,
            bg='#2a2a3e',
            fg='#e0e0e0',
            command=self._set_width,
            length=100
        )
        width_scale.set(3)
        width_scale.pack(side=tk.LEFT, padx=5)
        
        # Save buttons
        save_btn = tk.Button(
            toolbar,
            text="💾 Save",
            command=self._save_screenshot,
            bg='#00d4ff',
            fg='#1e1e2e',
            relief=tk.FLAT,
            padx=15,
            pady=5,
            font=('Segoe UI', 10, 'bold')
        )
        save_btn.pack(side=tk.RIGHT, padx=5, pady=10)
        
        copy_btn = tk.Button(
            toolbar,
            text="📋 Copy",
            command=self._copy_to_clipboard,
            bg='#3a3a4e',
            fg='#e0e0e0',
            relief=tk.FLAT,
            padx=10,
            pady=5
        )
        copy_btn.pack(side=tk.RIGHT, padx=5, pady=10)
    
    def _create_canvas(self):
        """Create canvas with scrollbars"""
        # Frame for canvas
        canvas_frame = tk.Frame(self.window, bg='#2a2a3e')
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbars
        h_scrollbar = tk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)
        v_scrollbar = tk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
        
        # Canvas
        self.canvas = tk.Canvas(
            canvas_frame,
            bg='#2a2a3e',
            xscrollcommand=h_scrollbar.set,
            yscrollcommand=v_scrollbar.set
        )
        
        h_scrollbar.config(command=self.canvas.xview)
        v_scrollbar.config(command=self.canvas.yview)
        
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    
    def _display_image(self):
        """Display image on canvas"""
        self.photo = ImageTk.PhotoImage(self.image)
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.photo)
        self.canvas.config(scrollregion=self.canvas.bbox(tk.ALL))
    
    def _bind_events(self):
        """Bind mouse events"""
        self.canvas.bind('<Button-1>', self._on_mouse_down)
        self.canvas.bind('<B1-Motion>', self._on_mouse_move)
        self.canvas.bind('<ButtonRelease-1>', self._on_mouse_up)
    
    def _set_tool(self, tool):
        """Set current tool"""
        if tool == 'clear':
            self._clear_annotations()
        else:
            self.current_tool = tool
            logger.info(f"Tool: {tool}")
    
    def _pick_color(self):
        """Pick color"""
        color = colorchooser.askcolor(initialcolor=self.current_color)
        if color[1]:
            self.current_color = color[1]
    
    def _set_width(self, value):
        """Set line width"""
        self.line_width = int(value)
    
    def _on_mouse_down(self, event):
        """Mouse button pressed"""
        self.drawing = True
        self.start_x = self.canvas.canvasx(event.x)
        self.start_y = self.canvas.canvasy(event.y)
        
        if self.current_tool == 'text':
            self._add_text(self.start_x, self.start_y)
            self.drawing = False
    
    def _on_mouse_move(self, event):
        """Mouse moved while drawing"""
        if not self.drawing or self.current_tool == 'select':
            return
        
        current_x = self.canvas.canvasx(event.x)
        current_y = self.canvas.canvasy(event.y)
        
        # Remove temporary item
        if self.temp_item:
            self.canvas.delete(self.temp_item)
        
        # Draw temporary shape
        if self.current_tool == 'rectangle':
            self.temp_item = self.canvas.create_rectangle(
                self.start_x, self.start_y, current_x, current_y,
                outline=self.current_color, width=self.line_width
            )
        elif self.current_tool == 'circle':
            self.temp_item = self.canvas.create_oval(
                self.start_x, self.start_y, current_x, current_y,
                outline=self.current_color, width=self.line_width
            )
        elif self.current_tool == 'line':
            self.temp_item = self.canvas.create_line(
                self.start_x, self.start_y, current_x, current_y,
                fill=self.current_color, width=self.line_width
            )
        elif self.current_tool == 'arrow':
            self.temp_item = self.canvas.create_line(
                self.start_x, self.start_y, current_x, current_y,
                fill=self.current_color, width=self.line_width, arrow=tk.LAST
            )
        elif self.current_tool == 'pen':
            self.canvas.create_line(
                self.start_x, self.start_y, current_x, current_y,
                fill=self.current_color, width=self.line_width, smooth=True
            )
            self.start_x = current_x
            self.start_y = current_y
    
    def _on_mouse_up(self, event):
        """Mouse button released"""
        if not self.drawing:
            return
        
        self.drawing = False
        
        current_x = self.canvas.canvasx(event.x)
        current_y = self.canvas.canvasy(event.y)
        
        # Finalize shape
        annotation = {
            'tool': self.current_tool,
            'start': (self.start_x, self.start_y),
            'end': (current_x, current_y),
            'color': self.current_color,
            'width': self.line_width
        }
        
        if self.current_tool != 'pen':
            self.annotations.append(annotation)
        
        self.temp_item = None
    
    def _add_text(self, x, y):
        """Add text annotation"""
        # Create text input dialog
        dialog = tk.Toplevel(self.window)
        dialog.title("Add Text")
        dialog.geometry("400x150")
        dialog.configure(bg='#2a2a3e')
        
        tk.Label(dialog, text="Enter text:", bg='#2a2a3e', fg='#e0e0e0').pack(pady=10)
        
        text_entry = tk.Entry(dialog, width=50, bg='#3a3a4e', fg='#e0e0e0', font=('Segoe UI', 10))
        text_entry.pack(pady=10)
        text_entry.focus()
        
        def add_text():
            text = text_entry.get()
            if text:
                self.canvas.create_text(
                    x, y,
                    text=text,
                    fill=self.current_color,
                    font=('Segoe UI', self.line_width * 4),
                    anchor=tk.NW
                )
                self.annotations.append({
                    'tool': 'text',
                    'position': (x, y),
                    'text': text,
                    'color': self.current_color,
                    'size': self.line_width * 4
                })
            dialog.destroy()
        
        btn = tk.Button(dialog, text="Add", command=add_text, bg='#00d4ff', fg='#1e1e2e')
        btn.pack(pady=10)
        
        text_entry.bind('<Return>', lambda e: add_text())
    
    def _clear_annotations(self):
        """Clear all annotations"""
        if messagebox.askyesno("Clear", "Clear all annotations?"):
            self.canvas.delete('all')
            self.annotations = []
            self._display_image()
    
    def _save_screenshot(self):
        """Save annotated screenshot"""
        try:
            # Get save location
            filename = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[
                    ("PNG files", "*.png"),
                    ("JPEG files", "*.jpg"),
                    ("All files", "*.*")
                ],
                initialfile=f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            )
            
            if filename:
                # Render annotations on image
                annotated = self.image.copy()
                draw = ImageDraw.Draw(annotated)
                
                for ann in self.annotations:
                    if ann['tool'] == 'rectangle':
                        draw.rectangle(
                            [ann['start'], ann['end']],
                            outline=ann['color'],
                            width=ann['width']
                        )
                    elif ann['tool'] == 'circle':
                        draw.ellipse(
                            [ann['start'], ann['end']],
                            outline=ann['color'],
                            width=ann['width']
                        )
                    elif ann['tool'] in ['line', 'arrow']:
                        draw.line(
                            [ann['start'], ann['end']],
                            fill=ann['color'],
                            width=ann['width']
                        )
                    elif ann['tool'] == 'text':
                        try:
                            font = ImageFont.truetype("segoeui.ttf", ann['size'])
                        except:
                            font = ImageFont.load_default()
                        draw.text(
                            ann['position'],
                            ann['text'],
                            fill=ann['color'],
                            font=font
                        )
                
                # Save
                annotated.save(filename)
                messagebox.showinfo("Success", f"Saved to {filename}")
                logger.info(f"Screenshot saved: {filename}")
        
        except Exception as e:
            logger.error(f"Save error: {e}")
            messagebox.showerror("Error", str(e))
    
    def _copy_to_clipboard(self):
        """Copy screenshot to clipboard"""
        try:
            # Render annotations
            annotated = self.image.copy()
            draw = ImageDraw.Draw(annotated)
            
            for ann in self.annotations:
                if ann['tool'] == 'rectangle':
                    draw.rectangle([ann['start'], ann['end']], outline=ann['color'], width=ann['width'])
                elif ann['tool'] == 'circle':
                    draw.ellipse([ann['start'], ann['end']], outline=ann['color'], width=ann['width'])
                elif ann['tool'] in ['line', 'arrow']:
                    draw.line([ann['start'], ann['end']], fill=ann['color'], width=ann['width'])
            
            # Copy to clipboard (Windows only for now)
            import win32clipboard
            from io import BytesIO
            
            output = BytesIO()
            annotated.convert('RGB').save(output, 'BMP')
            data = output.getvalue()[14:]  # Remove BMP header
            output.close()
            
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
            win32clipboard.CloseClipboard()
            
            messagebox.showinfo("Success", "Copied to clipboard")
        
        except Exception as e:
            logger.error(f"Clipboard error: {e}")
            messagebox.showerror("Error", "Could not copy to clipboard")


class RegionSelector:
    """Select screen region"""
    
    def __init__(self):
        self.start_x = 0
        self.start_y = 0
        self.end_x = 0
        self.end_y = 0
        self.window = None
        self.canvas = None
        self.rect = None
    
    def select_region(self):
        """Select region on screen"""
        # Create fullscreen window
        self.window = tk.Toplevel()
        self.window.attributes('-fullscreen', True)
        self.window.attributes('-alpha', 0.3)
        self.window.configure(bg='black')
        
        # Create canvas
        self.canvas = tk.Canvas(
            self.window,
            bg='black',
            highlightthickness=0,
            cursor='crosshair'
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Bind events
        self.canvas.bind('<Button-1>', self._on_press)
        self.canvas.bind('<B1-Motion>', self._on_drag)
        self.canvas.bind('<ButtonRelease-1>', self._on_release)
        self.window.bind('<Escape>', lambda e: self.window.destroy())
        
        # Wait for selection
        self.window.wait_window()
        
        if self.start_x and self.end_x:
            return (
                min(self.start_x, self.end_x),
                min(self.start_y, self.end_y),
                max(self.start_x, self.end_x),
                max(self.start_y, self.end_y)
            )
        return None
    
    def _on_press(self, event):
        self.start_x = event.x
        self.start_y = event.y
        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y,
            outline='red', width=2
        )
    
    def _on_drag(self, event):
        if self.rect:
            self.canvas.coords(
                self.rect,
                self.start_x, self.start_y, event.x, event.y
            )
    
    def _on_release(self, event):
        self.end_x = event.x
        self.end_y = event.y
        self.window.destroy()


# Global instance
_annotator = None

def get_screenshot_annotator() -> ScreenshotAnnotator:
    """Get screenshot annotator singleton"""
    global _annotator
    if _annotator is None:
        _annotator = ScreenshotAnnotator()
    return _annotator
