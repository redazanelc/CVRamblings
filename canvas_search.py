import cv2
import numpy as np
import os
import tkinter as tk
from tkinter import filedialog
import pyautogui
import time
from pynput import keyboard
import threading

class EffTime:
    def __init__(self):
        self.history = {}
        self.start_times = {}

    def start(self, key):
        self.start_times[key] = time.time()

    def stop(self, key):
        end_time = time.time()
        if key not in self.start_times:
            raise ValueError(f"No start time recorded for key '{key}'")
        elapsed = end_time - self.start_times[key]
        if key in self.history:
            self.history[key].append(elapsed)
        else:
            self.history[key] = [elapsed]

    def publish_times(self):
        for key, times in self.history.items():
            avg_time = sum(times) / len(times)
            print(f"{key}: {times}, Average: {avg_time:.4f} seconds")

    def reset(self):
        self.history = {}
        self.start_times = {}

    

class AutoCanvasSearch:
    def __init__(self, timer = True, min_canvas_area = 10000, color_threshold = 230):
        self.timer = EffTime() if timer else None
        self.min_canvas_area = min_canvas_area
        self.color_threshold = color_threshold


    def capture_screen(self): # Simple screen capture, if using multiple monitors th screen shot stitches together all monitors
        img = pyautogui.screenshot()
        img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        return img
    
    def canvas_search(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, self.color_threshold, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        max_area = 0
        canvas_coords = None
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            area = w * h
            if area > max_area and area >= self.min_canvas_area:
                max_area = area
                canvas_coords = (x, y, w, h)
        
        if max_area == 0:
            print("No viable canvas found, try to adjust the color_threshold and min_canvas_area parameters.")
            canvas_coords = None
        return canvas_coords

    def draw_canvas_overlay(self, canvas_coords, img):
        if canvas_coords:
            x, y, w, h = canvas_coords
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
        return img

    def run(self): # Basic Run function, captures screen, searches for canvas, and returns the coordinates
        screen_img = self.capture_screen()
        canvas_coords = self.canvas_search(screen_img)
        if canvas_coords is None:
            print("Canvas not found")
            return None
        else:
            print(f"Found canvas at {canvas_coords}")
            visual_verification = Screen_Overlay(canvas_coords)
            visual_verification.show()
        return canvas_coords
    

class Screen_Overlay:
    def __init__(self, canvas_coords):
        self.root = tk.Tk()
        self.root.overrideredirect(1)
        self.root.geometry(f"{canvas_coords[2]}x{canvas_coords[3]}+{canvas_coords[0]}+{canvas_coords[1]}")
        self.root.lift()
        self.root.wm_attributes("-topmost", True)

        # Set window transparency (1.0 is fully opaque, 0.0 is fully transparent)
        self.root.wm_attributes("-alpha", 0.3)

        self.canvas = tk.Canvas(self.root, bg="white", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Draw a rectangle
        self.canvas.create_rectangle(0, 0, canvas_coords[2], canvas_coords[3], outline="red", width=10)
        #self.root.bind('<Escape>', self.close)

        self.root.after(3000, self.close)


    def show(self):
        self.root.mainloop()

    def close(self, event= None):
        self.root.destroy()

class base_controller():
    def __init__(self, settings=None):
        self.scan_combination = {keyboard.Key.ctrl, keyboard.Key.alt, keyboard.KeyCode.from_char('v')}
        self.quit_combination = {keyboard.Key.ctrl, keyboard.Key.alt, keyboard.KeyCode.from_char('q')}
        self.currently_pressed = set()
        self.scanning = False
        self.listener = keyboard.Listener(on_press=self.on_press, on_release=self.on_release)
        self.auto_canvas = AutoCanvasSearch()
        self.listener.start()

    def on_press(self, key):
        if key == keyboard.Key.esc:

            if self.scanning:
                print("Escape key pressed, stopping scan...")
                self.scanning = False  # Stop scanning, but don't exit the program

            self.rest_listener()
            self.run()

        elif key in self.scan_combination:
            self.currently_pressed.add(key)
            if self.scan_combination.issubset(self.currently_pressed):
                if not self.scanning:
                    self.scanning = True  # Start scanning
                    print("Scan combination pressed, starting scan...")
                    threading.Thread(target=self.run_scan).start()
                else:
                    print("Scan already in progress")
                    print("Press Esc to stop")

        elif key in self.quit_combination:
            self.currently_pressed.add(key)
            if self.quit_combination.issubset(self.currently_pressed):
                print("Quit combination pressed, quitting program...")
                if threading.active_count() > 1:
                    print("Waiting for scan to finish...")
                    self.scanning = False
                    self.listener.stop()
                    os._exit(0)
                self.scanning = False
                self.listener.stop()
                os._exit(0)

    def on_release(self, key):
        if key in self.currently_pressed:
            self.currently_pressed.remove(key)

    def print_controls(self):
        print("Press Ctrl+Alt+V to start scanning, Esc to stop.")
        print("Press Ctrl+Alt+Q to quit the program.")

    def rest_listener(self):
        self.listener = keyboard.Listener(on_press=self.on_press, on_release=self.on_release)
        self.listener.start()

    def run_scan(self):
        while self.scanning:
            canvas_coords = self.auto_canvas.run()
            self.canvas_coords = canvas_coords
            time.sleep(0.5)  # Add a delay to avoid excessive CPU usage

    def run(self):
        print("Controller running... Press Ctrl+Alt+V to start scanning, Esc to stop.")
        self.listener.join()  # Wait for the listener thread to finish

if __name__ == "__main__":
    controller = base_controller()
    try:
        controller.print_controls()
        controller.run()
    except SystemExit:
        print("Program terminated safely")