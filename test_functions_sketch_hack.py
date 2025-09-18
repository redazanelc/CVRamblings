import cv2
import numpy as np
import os
import tkinter as tk
from tkinter import filedialog
import keyboard
import pyautogui
import time


#################################################### WIP ##################################################################

class SelectAreaController:
    def __init__(self, root):
        self.root = root
        self.start_x = None
        self.start_y = None
        self.rect = None
        self.canvas = tk.Canvas(root, cursor="cross", bg="grey", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_move_press)
        self.canvas.bind("<ButtonRelease-1>", self.on_button_release)
        self.root.attributes('-alpha', 0.3)  # Set transparency
        self.root.attributes('-fullscreen', True)  # Fullscreen mode
        self.selection_done = False

    def on_button_press(self, event):
        # Save starting point for rectangle
        self.start_x = event.x
        self.start_y = event.y
        self.rect = self.canvas.create_rectangle(self.start_x, self.start_y, 0, 0, outline='red')

    def on_move_press(self, event):
        curX, curY = (event.x, event.y)
        # Update the rectangle's size
        self.canvas.coords(self.rect, self.start_x, self.start_y, curX, curY)

    def on_button_release(self, event):
        self.selection_done = True
        # Get rectangle coordinates
        self.rect_coords = self.canvas.coords(self.rect)
        self.root.quit()

########################################################## END OF WIP ############################################

class Sketcher:
    def __init__(self, canvas_coords: tuple):
        self.canvas_coords = canvas_coords  # (x1, y1, x2, y2)
        self.image_location = self.locate_image()
        self.image = cv2.imread(self.image_location)

    def locate_image(self):
        root = tk.Tk()
        root.withdraw()  # Hide the main window
        file_path = filedialog.askopenfilename()
        return file_path

    def resize(self, image):
        img = cv2.imread(image)
        canvas_width = self.canvas_coords[2] - self.canvas_coords[0]
        canvas_height = self.canvas_coords[3] - self.canvas_coords[1]
        resized_img = cv2.resize(img, (canvas_width, canvas_height))
        return resized_img

    def build_sketch(self):
        resized_image = self.resize(self.image)
        gray_img = cv2.cvtColor(resized_image, cv2.COLOR_BGR2GRAY)
        inverted_img = cv2.bitwise_not(gray_img)
        blurred_img = cv2.GaussianBlur(inverted_img, (21, 21), 0)
        inverted_blurred_img = cv2.bitwise_not(blurred_img)
        pencil_sketch_img = cv2.divide(gray_img, inverted_blurred_img, scale=256.0)
        return pencil_sketch_img

    def process_sketch_for_drawing(self, sketch_img):
        # Convert image to binary (black and white)
        _, binary_img = cv2.threshold(sketch_img, 50, 255, cv2.THRESH_BINARY_INV)

        # Find points to draw
        points = np.column_stack(np.where(binary_img > 0))

        # Scale points to match canvas size
        x_scale = (self.canvas_coords[2] - self.canvas_coords[0]) / sketch_img.shape[1]
        y_scale = (self.canvas_coords[3] - self.canvas_coords[1]) / sketch_img.shape[0]
        scaled_points = [(int(x * x_scale) + self.canvas_coords[0], int(y * y_scale) + self.canvas_coords[1]) for x, y in points]

        return scaled_points

    def draw_on_screen(self, points):
        pyautogui.click()  # Focus on the drawing application
        time.sleep(1)  # Wait for the application to focus

        for point in points:
            pyautogui.moveTo(point[0], point[1], duration=0.01)
            pyautogui.click()

class Screen_Overlay:
    def __init__(self, canvas_coords):
        self.root = tk.Tk()
        self.root.overrideredirect
        self.root.geometry(f"{canvas_coords[2]}x{canvas_coords[3]}+{canvas_coords[0]}+{canvas_coords[1]}")
        self.root.lift()
        self.root.wm_attributes("-topmost", True)
        self.root.wm_attributes("-transparentcolor", "white")
        self.canvas = tk.Canvas(self.root, bg="white", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Draw a rectangle (or any other shape)
        self.canvas.create_rectangle(0, 0, canvas_coords[2], canvas_coords[3], outline="red", width=2)
        self.root.bind('<Escape>', self.close)

        self.root.after(5000, self.close)


    def show(self):
        self.root.mainloop()

    def close(self, event= None):
        self.root.destroy()
    


class AutoCanvasSearch:
    def __init__(self):
        pass

    def capture_screen(self):
        img = pyautogui.screenshot()
        img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        return img
    
    def canvas_search(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 250, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        max_area = 0
        canvas_coords = None
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            area = w * h
            if area > max_area:
                max_area = area
                canvas_coords = (x, y, w, h)

        return canvas_coords

    def draw_canvas_overlay(self, canvas_coords, img):
        if canvas_coords:
            x, y, w, h = canvas_coords
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
        return img

    def run(self):
        auto_canvas = AutoCanvasSearch()
        screen_img = auto_canvas.capture_screen()
        canvas_coords = auto_canvas.canvas_search(screen_img)
        visual_verification = Screen_Overlay(canvas_coords)
        visual_verification.show()
        return canvas_coords
    
        

def process_entry(auto_search):

    if auto_search:
        auto_canvas = AutoCanvasSearch()
        searching = True
        while searching:
            screen_img = auto_canvas.capture_screen()
            canvas_coords = auto_canvas.canvas_search(screen_img)
            visual_verification = Screen_Overlay(canvas_coords)
            visual_verification.show()


    # Create a window to select the area
    """root = tk.Tk()
    root.withdraw()  # Hide the main window
    selection_controller = SelectAreaController(root)
    root.mainloop()"""

    # Get the coordinates of the selected area
    #canvas_coords = selection_controller.rect_coords
    #print(canvas_coords)

    # Create a window to show the selected area
    # screen_overlay = Screen_Overlay(canvas_coords)
    # screen_overlay.show()

    # Capture the screen and search for the canvas

    # Draw a rectangle around the canvas
    #screen_img = auto_canvas.draw_canvas_overlay(canvas_coords, screen_img)
    #cv2.imshow("Canvas", screen_img)
    #cv2.waitKey(0)

    # Create a sketch
    sketcher = Sketcher(canvas_coords)
    sketch_img = sketcher.build_sketch()
    cv2.imshow("Sketch", sketch_img)
    cv2.waitKey(0)

    # Process the sketch for drawing
    points = sketcher.process_sketch_for_drawing(sketch_img)
    print(points)

    # Draw the sketch
    sketcher.draw_on_screen(points)

    # Close all windows
    cv2.destroyAllWindows()


def sketch_to_canvas(sketch):
    """Takes in a sketch and returns a sequence of mouse actions to draw the sketch within the canvas area"""
    pass

"""def await_initialization():
    print("Program running in background. Press CTRL+SHIFT+P to process an image.")
    keyboard.add_hotkey('ctrl+alt+shift+p', process_entry)
    keyboard.wait('esc')  # Use 'esc' key to stop the program"""


if __name__ == "__main__":
    auto_search= True
    process_entry(auto_search)