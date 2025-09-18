import cv2 
import subprocess
import os
from svgpathtools import svg2paths, wsvg
from scipy.spatial import distance
import numpy as np

def vectorize_image(image_path: str, output_path: str):
    # Run potrace command line tool to vectorize the image
    # potrace -b svg -o output.svg

    # Check if the image exists
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found at {image_path}")
    
    # Check if the output path exists

    #if not os.path.exists(output_path):
        #raise FileNotFoundError(f"Output path not found at {output_path}")
    
    
    image = cv2.imread(image_path)

    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Convert to binary 
    _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

    # Save as bitmap
    temp_bitmath_path = "temp_bitmap.bmp"
    cv2.imwrite(temp_bitmath_path, binary)

    # Potrace subprocess
    subprocess.run(["potrace", "-b", "svg", "-o", output_path, temp_bitmath_path])

    # Remove the temporary bitmap file
    os.remove(temp_bitmath_path)



def ramer_douglas_peucker(points, epsilon):
    # Find the point with the maximum distance from the line
    dmax = 0.0
    index = 0
    for i in range(1, len(points) - 1):
        d = distance.euclidean(points[i], points[0] + (points[-1] - points[0]) * i / (len(points) - 1))
        if d > dmax:
            index = i
            dmax = d

    # If max distance is greater than epsilon, recursively simplify
    if dmax > epsilon:
        # Recursive call
        results1 = ramer_douglas_peucker(points[:index+1], epsilon)
        results2 = ramer_douglas_peucker(points[index:], epsilon)

        return np.concatenate((results1[:-1], results2))
    else:
        return np.array([points[0], points[-1]])



if __name__ == "__main__":
    image = "./test_images/banana.jpg"
    output = "./svgs/output.svg"
    vectorize_image(image, output)

    # Read the SVG file
    paths, _ = svg2paths(output)

    # Simplify each path
    simplified_paths = []
    epsilon = 1.0  # Set the approximation tolerance
    for path in paths:
        points = np.array([(seg.start.real, seg.start.imag) for seg in path])
        simplified_points = ramer_douglas_peucker(points, epsilon)
        simplified_paths.append(simplified_points)

    # Save the simplified paths back to SVG
    wsvg(simplified_paths, filename='output_simplified.svg')