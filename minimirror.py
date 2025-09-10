#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk
import mss
from PIL import Image, ImageTk
import threading
import time

class MiniMirror:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("MiniMirror")
        self.root.geometry("400x300")
        
        self.sct = mss.mss()
        self.monitors = self.sct.monitors
        
        self.capture_area = None
        self.is_capturing = False
        self.mirror_thread = None
        
        self.setup_ui()
        
    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        ttk.Label(main_frame, text="Monitor:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.monitor_var = tk.StringVar()
        monitor_combo = ttk.Combobox(main_frame, textvariable=self.monitor_var, state="readonly")
        
        monitor_names = ["All Monitors"]
        for i, m in enumerate(self.monitors):
            if i > 0:
                monitor_names.append(f"Monitor {i} ({m['width']}x{m['height']} at {m['left']},{m['top']})")
        
        monitor_combo['values'] = monitor_names
        monitor_combo.current(0)
        monitor_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=1, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="Select Area", 
                  command=self.select_area).pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(button_frame, text="Stop", 
                                     command=self.stop_mirroring, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        size_frame = ttk.Frame(main_frame)
        size_frame.grid(row=2, column=0, columnspan=2, pady=5)
        
        ttk.Label(size_frame, text="Mirror size:").pack(side=tk.LEFT)
        self.size_var = tk.IntVar(value=300)
        size_scale = ttk.Scale(size_frame, from_=100, to=800, variable=self.size_var, 
                              orient=tk.HORIZONTAL, length=200)
        size_scale.pack(side=tk.LEFT, padx=10)
        
        self.size_label = ttk.Label(size_frame, text="300px")
        self.size_label.pack(side=tk.LEFT, padx=5)
        size_scale.configure(command=self.update_size_label)
        
        self.status_label = ttk.Label(main_frame, text="Ready to select area")
        self.status_label.grid(row=3, column=0, columnspan=2, pady=5)
        
        self.image_label = ttk.Label(main_frame)
        self.image_label.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        main_frame.rowconfigure(4, weight=1)
    
    def update_size_label(self, value):
        self.size_label.config(text=f"{int(float(value))}px")
        
    def stop_mirroring(self):
        self.is_capturing = False
        self.stop_button.config(state=tk.DISABLED)
        self.status_label.config(text="Mirroring stopped")
        
    def select_area(self):
        if self.is_capturing:
            self.is_capturing = False
            
        self.root.withdraw()
        
        selected_monitor = self.monitor_var.get()
        self.selection_windows = []
        
        if selected_monitor == "All Monitors":
            # Create overlay on all monitors
            for i, monitor in enumerate(self.monitors):
                if i == 0:  # Skip the "all monitors" entry
                    continue
                self.create_monitor_overlay(monitor)
        else:
            monitor_index = int(selected_monitor.split()[1])
            monitor = self.monitors[monitor_index]
            self.create_monitor_overlay(monitor)
        
        self.start_x = None
        self.start_y = None
        self.rect_id = None
        self.info_id = None
        self.active_canvas = None
    
    def create_monitor_overlay(self, monitor):
        selection_window = tk.Toplevel()
        selection_window.geometry(f"{monitor['width']}x{monitor['height']}+{monitor['left']}+{monitor['top']}")
        selection_window.attributes('-alpha', 0.01)  # Nearly invisible
        selection_window.attributes('-topmost', True)
        selection_window.configure(bg='gray', cursor='crosshair')
        selection_window.overrideredirect(True)  # Remove window decorations
        
        canvas = tk.Canvas(selection_window, highlightthickness=0, bg='gray')
        canvas.pack(fill=tk.BOTH, expand=True)
        
        # Add instructions only on the first monitor
        if len(self.selection_windows) == 0:
            instructions = tk.Label(selection_window, 
                                   text="Click and drag to select area • Press ESC to cancel",
                                   fg='red', bg='gray', font=('Arial', 16, 'bold'))
            instructions.place(x=20, y=20)
        
        canvas.bind('<Button-1>', self.start_selection)
        canvas.bind('<B1-Motion>', self.update_selection)
        canvas.bind('<ButtonRelease-1>', self.end_selection)
        canvas.bind('<Escape>', self.cancel_selection)
        
        selection_window.bind('<Escape>', self.cancel_selection)
        selection_window.focus_set()
        
        self.selection_windows.append((selection_window, canvas))
        
    def start_selection(self, event):
        self.start_x = event.x_root
        self.start_y = event.y_root
        self.active_canvas = event.widget
        
        # Clear any existing selection rectangles from all canvases
        for window, canvas in self.selection_windows:
            canvas.delete("selection_rect")
            canvas.delete("selection_info")
        
    def update_selection(self, event):
        if self.start_x and self.start_y and self.active_canvas:
            # Clear previous rectangles from all canvases
            for window, canvas in self.selection_windows:
                canvas.delete("selection_rect")
                canvas.delete("selection_info")
            
            x1, y1 = min(self.start_x, event.x_root), min(self.start_y, event.y_root)
            x2, y2 = max(self.start_x, event.x_root), max(self.start_y, event.y_root)
            width, height = x2 - x1, y2 - y1
            
            # Draw selection rectangle on the active canvas (where mouse started)
            canvas_x1 = x1 - self.active_canvas.winfo_rootx()
            canvas_y1 = y1 - self.active_canvas.winfo_rooty()
            canvas_x2 = x2 - self.active_canvas.winfo_rootx()
            canvas_y2 = y2 - self.active_canvas.winfo_rooty()
            
            self.active_canvas.create_rectangle(
                canvas_x1, canvas_y1, canvas_x2, canvas_y2,
                outline='#ff4444', width=3, fill='red', stipple='gray25',
                tags="selection_rect"
            )
            
            info_text = f"{width} × {height}"
            self.active_canvas.create_text(
                canvas_x2 + 10, canvas_y1, text=info_text, fill='red',
                font=('Arial', 14, 'bold'), anchor='w', tags="selection_info"
            )
    
    def end_selection(self, event):
        if self.start_x and self.start_y:
            x1, y1 = min(self.start_x, event.x_root), min(self.start_y, event.y_root)
            x2, y2 = max(self.start_x, event.x_root), max(self.start_y, event.y_root)
            
            self.capture_area = {
                "left": x1, "top": y1,
                "width": x2 - x1, "height": y2 - y1
            }
            
            # Close all selection windows
            for window, canvas in self.selection_windows:
                window.destroy()
            self.selection_windows = []
            
            self.root.deiconify()
            
            if self.capture_area['width'] > 10 and self.capture_area['height'] > 10:
                self.status_label.config(text=f"Area selected: {self.capture_area['width']}x{self.capture_area['height']}")
                self.start_mirroring()
            else:
                self.status_label.config(text="Selected area too small, please try again")
    
    def cancel_selection(self, event):
        # Close all selection windows
        for window, canvas in self.selection_windows:
            window.destroy()
        self.selection_windows = []
        self.root.deiconify()
        
    def start_mirroring(self):
        if self.capture_area and not self.is_capturing:
            self.is_capturing = True
            self.stop_button.config(state=tk.NORMAL)
            self.status_label.config(text="Mirroring active...")
            self.mirror_thread = threading.Thread(target=self.mirror_loop, daemon=True)
            self.mirror_thread.start()
            
    def mirror_loop(self):
        while self.is_capturing:
            try:
                screenshot = self.sct.grab(self.capture_area)
                img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
                
                max_width = self.size_var.get()
                aspect_ratio = img.height / img.width
                display_size = (max_width, int(max_width * aspect_ratio))
                img_resized = img.resize(display_size, Image.Resampling.LANCZOS)
                
                photo = ImageTk.PhotoImage(img_resized)
                
                self.root.after(0, self.update_display, photo)
                
                time.sleep(1/30)
                
            except Exception as e:
                print(f"Error in mirror loop: {e}")
                self.root.after(0, lambda: self.status_label.config(text=f"Error: {e}"))
                break
    
    def update_display(self, photo):
        self.image_label.configure(image=photo)
        self.image_label.image = photo
        
    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()
        
    def on_closing(self):
        self.is_capturing = False
        if self.mirror_thread:
            self.mirror_thread.join(timeout=1)
        self.root.destroy()

if __name__ == "__main__":
    app = MiniMirror()
    app.run()