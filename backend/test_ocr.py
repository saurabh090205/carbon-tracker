import sys
import os

# Add current directory to path so we can import services
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from services.ocr_paddle import extract_text_bytes

def test_ocr(image_path):
    print(f"Testing OCR on: {image_path}")
    try:
        with open(image_path, 'rb') as f:
            file_bytes = f.read()
        
        result = extract_text_bytes(file_bytes)
        print("\n--- Final Result ---")
        print(result)
    except Exception as e:
        print(f"Test Failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # Use the path from the user's upload
    img_path = r"C:/Users/Saurabh/.gemini/antigravity/brain/dde8b2df-4c1c-4b6d-9b8b-a64fae19094d/uploaded_image_1764748495615.png"
    test_ocr(img_path)
