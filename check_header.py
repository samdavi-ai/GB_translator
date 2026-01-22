import cv2
import easyocr
import numpy as np
import os
import shutil
from pathlib import Path

# --- CONFIGURATION ---
# Path to your input image
ORIGINAL_IMAGE_PATH = r"D:\GB_translator\input_images\test_data.jpg" 

# Path for the output (text-free background)
OUTPUT_PATH = r"D:\GB_translator\input_images\cleaned_output.jpg"
# ---------------------

def generate_clean_background(image_path, output_path):
    print(f"Reading image from: {image_path}")
    
    if not os.path.exists(image_path):
        print(f"❌ Error: The file '{image_path}' does not exist.")
        return

    img = cv2.imread(image_path)
    if img is None:
        print(f"❌ Error: OpenCV could not read the file.")
        return

    # Create a copy for inpainting
    inpainted_img = img.copy()
    mask = np.zeros(img.shape[:2], dtype=np.uint8)

    print("Loading OCR model...")
    
    # --- FIX FOR SIZE MISMATCH ---
    # We use ONLY ['ta']. The Tamil model includes English/Numbers capability.
    # Including 'en' causes the 127 vs 143 tensor shape crash.
    try:
        reader = easyocr.Reader(['ta']) 
    except RuntimeError as e:
        print("⚠️ State Dict Error detected. Clearing cache one last time...")
        home_dir = Path.home()
        model_dir = home_dir / '.EasyOCR' / 'model'
        if model_dir.exists():
            shutil.rmtree(model_dir)
        reader = easyocr.Reader(['ta']) # Retry with clean slate

    print("Detecting text regions...")
    results = reader.readtext(img)

    print(f"Found a{len(results)} text regions. Creating mask...")
    for (bbox, text, prob) in results:
        (tl, tr, br, bl) = bbox
        top_left = (int(tl[0]), int(tl[1]))
        bottom_right = (int(br[0]), int(br[1]))
        
        cv2.rectangle(mask, top_left, bottom_right, (255), -1)

    # Dilate mask to cover edges
    kernel = np.ones((5, 5), np.uint8)
    dilated_mask = cv2.dilate(mask, kernel, iterations=3)

    print("Inpainting (removing text)...")
    cleaned_image = cv2.inpaint(inpainted_img, dilated_mask, 3, cv2.INPAINT_TELEA)

    cv2.imwrite(output_path, cleaned_image)
    print(f"✅ Success! Background saved to: {output_path}")

if __name__ == "__main__":
    generate_clean_background(ORIGINAL_IMAGE_PATH, OUTPUT_PATH)