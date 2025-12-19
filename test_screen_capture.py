"""Test thread-safe screen capture and OCR"""
import cv2
import pytesseract
import mss
import numpy as np
import os

# Configure Tesseract
if os.path.exists(r'C:\Program Files\Tesseract-OCR\tesseract.exe'):
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def capture_screen():
    """Simple screen capture"""
    try:
        with mss.mss() as sct:
            monitor = sct.monitors[1]
            screenshot = sct.grab(monitor)
            img = np.array(screenshot)
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
            return img
    except Exception as e:
        print(f"Capture failed: {e}")
        return None

# Capture screen
print("Capturing screen...")
screenshot = capture_screen()

if screenshot is not None:
    print(f"✓ Captured: {screenshot.shape}")
    
    # Extract text
    print("\nExtracting text with OCR...")
    gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
    text = pytesseract.image_to_string(gray)
    
    print(f"\nExtracted {len(text)} characters")
    print("\nFirst 500 characters:")
    print(text[:500])
    
    # Find specific words
    print("\n" + "="*60)
    print("Looking for common UI elements...")
    
    targets = ['Chrome', 'File', 'Edit', 'View', 'Help', 'Compose', 'Gmail']
    for target in targets:
        if target.lower() in text.lower():
            print(f"✓ Found: {target}")
        else:
            print(f"✗ Not found: {target}")
    
    # Save screenshot
    cv2.imwrite('test_screen_capture.png', screenshot)
    print(f"\n✓ Screenshot saved to: test_screen_capture.png")
else:
    print("✗ Failed to capture screen")
