# Test code for edge detection and sketch building

from typing import Any
import cv2
import numpy as np

class Sketcher:
    def __init__(self, canvas_coords: tuple, image_location: str, size: tuple = (500, 500)):
        self.canvas_coords = canvas_coords
        self.image_location = image_location
        self.image = cv2.imread(self.image_location)
        self.size = size

    def build_sketch(self):
        # Edge detection then create black and white sketch
        gray_img = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)

    def resize(self):
        self.image = cv2.resize(self.image, self.size)

        
    def create_drawing_from_image(self):
        # Read the image
        image = cv2.imread(self.image_location)

        # Resize the image
        image = cv2.resize(image, self.size)

        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        # Apply Gaussian blur
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply adaptive thresholding
        adaptive_thresh = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                                cv2.THRESH_BINARY, 81, 2)

        # Perform Canny edge detection with lower thresholds
        canny = cv2.Canny(adaptive_thresh, 30, 90)

        # Dilate the edges (optional)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
        dilated = cv2.dilate(canny, kernel, iterations=1)

        # Invert the colors to get white lines on a black background
        inverted = cv2.bitwise_not(dilated)

        # Display the result
        cv2.imshow('Detailed Drawing', inverted)
        cv2.waitKey(0) # Wait for key press
        cv2.destroyAllWindows()

        # Save the result (optional)
        cv2.imwrite('detailed_drawing.png', inverted)

    def photoshop_style_edge_detection(self):
        # Read the image
        image = cv2.imread(self.image_location)

        # Resize the image
        image = cv2.resize(image, self.size)

        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Apply bilateral filter
        bilateral = cv2.bilateralFilter(gray, 3, 75, 75)

        # Apply Median Blur
        median = cv2.medianBlur(bilateral, 3)

        # Sobel X and Y
        sobelx = cv2.Sobel(median, cv2.CV_64F, 1, 0, ksize=5)
        sobely = cv2.Sobel(median, cv2.CV_64F, 0, 1, ksize=5)

        # Magnitude of Sobel
        magnitude = np.sqrt(sobelx**2 + sobely**2)

        # Convert magnitude to 8-bit image
        magnitude = np.uint8(magnitude / magnitude.max() * 255)

        # Enhance edges by increasing intensity
        enhanced = cv2.multiply(magnitude, 1.5)

        # Apply thresholding for stylized effect
        _, thresh = cv2.threshold(enhanced, 50, 255, cv2.THRESH_BINARY_INV)

        # Display the result
        cv2.imshow('Photoshop-style Edges', thresh)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

        # Save the result (optional)
        cv2.imwrite('photoshop_style_edges.png', thresh)

    def combined_edge_detection(self):
        # Load the image
        image = cv2.imread(self.image_location)


        # Resize the image
        image = cv2.resize(image, self.size)

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Enhance image contrast
        equalized = cv2.equalizeHist(gray)

        # Apply bilateral filter
        bilateral = cv2.bilateralFilter(equalized, 3, 75, 75)

        # Apply median blur
        median = cv2.medianBlur(bilateral, 5)

        # Sobel edge detection
        sobelx = cv2.Sobel(median, cv2.CV_64F, 1, 0, ksize=5)
        sobely = cv2.Sobel(median, cv2.CV_64F, 0, 1, ksize=5)

        # Magnitude of Sobel
        magnitude = np.sqrt(sobelx**2 + sobely**2)
        magnitude = np.uint8(magnitude / magnitude.max() * 255)

        # Enhance edges
        enhanced = cv2.multiply(magnitude, 1.5)

        # Apply thresholding
        _, thresh = cv2.threshold(enhanced, 50, 255, cv2.THRESH_BINARY_INV)

        # Display and save results
        cv2.imshow('Combined Edge Detection', thresh)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
        cv2.imwrite('combined_edge_detection.png', thresh)

    def base_sketcher(self):
        # Read the image
        image = cv2.imread(self.image_location)

        # Resize the image
        image = cv2.resize(image, self.size)

        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Invert the grayscale image
        inverted = cv2.bitwise_not(gray)

        # Apply Gaussian blur
        blurred = cv2.GaussianBlur(inverted, (21, 21), 0)

        # Invert the blurred image
        inverted_blurred = cv2.bitwise_not(blurred)

        # Create the pencil sketch
        pencil_sketch = cv2.divide(gray, inverted_blurred, scale=256.0)

        # Display the result
        cv2.imshow('Pencil Sketch', pencil_sketch)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

        # Save the result (optional)
        #cv2.imwrite('pencil_sketch.png', pencil_sketch)

if __name__ == "__main__":
    
    sketch = Sketcher((0, 0, 100, 100), "../images/banana.jpg")
    sketch.base_sketcher()

    