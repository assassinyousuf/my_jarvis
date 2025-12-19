"""
Vision System Test - Milestone 1
Test: Capture screen → Detect input box → Move cursor → Click → Type
"""

import logging
import time
from screen_vision import get_vision
from ui_detector import get_detector
from verified_mouse import get_mouse

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def test_milestone_1():
    """
    Test Milestone 1: Basic vision-guided typing
    
    Steps:
    1. Capture screen
    2. Detect input boxes
    3. Find the best input box
    4. Move cursor to it
    5. Click it
    6. Type test message
    """
    logger.info("=" * 60)
    logger.info("MILESTONE 1 TEST: Vision-Guided Typing")
    logger.info("=" * 60)
    
    # Initialize systems
    vision = get_vision()
    detector = get_detector()
    mouse = get_mouse()
    
    # Step 1: Capture screen
    logger.info("\nStep 1: Capturing screen...")
    screenshot = vision.capture_screen()
    
    if screenshot is None:
        logger.error("❌ Failed to capture screen")
        return False
    
    logger.info("✓ Screen captured successfully")
    time.sleep(1)
    
    # Step 2: Detect input boxes
    logger.info("\nStep 2: Detecting input boxes...")
    input_boxes = vision.detect_input_boxes(screenshot)
    
    if not input_boxes:
        logger.error("❌ No input boxes detected")
        logger.info("Make sure you have an application open with a visible input box")
        return False
    
    logger.info(f"✓ Detected {len(input_boxes)} input boxes")
    for i, box in enumerate(input_boxes[:3]):  # Show top 3
        logger.info(f"   Box {i+1}: ({box['x']}, {box['y']}) {box['width']}x{box['height']}")
    time.sleep(1)
    
    # Step 3: Select the best input box
    logger.info("\nStep 3: Selecting target input box...")
    target_box = input_boxes[0]  # Use the largest (first) detected box
    logger.info(f"✓ Target: ({target_box['center_x']}, {target_box['center_y']})")
    time.sleep(1)
    
    # Step 4: Move cursor to input box
    logger.info("\nStep 4: Moving cursor to input box...")
    if not mouse.move_to_element(target_box, duration=0.5):
        logger.error("❌ Failed to move cursor")
        return False
    
    logger.info("✓ Cursor moved successfully")
    time.sleep(1)
    
    # Step 5: Click the input box
    logger.info("\nStep 5: Clicking input box...")
    if not mouse.click_element(target_box, verify=True):
        logger.error("❌ Failed to click")
        return False
    
    logger.info("✓ Input box clicked")
    time.sleep(1)
    
    # Step 6: Type test message
    logger.info("\nStep 6: Typing test message...")
    test_message = "Hello! This is a vision-guided test message from JARVIS AI."
    
    if not mouse.type_text(test_message, verify_before=True):
        logger.error("❌ Failed to type")
        return False
    
    logger.info("✓ Test message typed successfully")
    
    # Success!
    logger.info("\n" + "=" * 60)
    logger.info("✅ MILESTONE 1 TEST PASSED")
    logger.info("=" * 60)
    logger.info("\nVerify:")
    logger.info("1. The cursor moved to an input box")
    logger.info("2. The input box was clicked")
    logger.info("3. The test message was typed correctly")
    logger.info("\nDebug screenshots saved to: vision_debug/")
    
    return True


def test_find_message_input():
    """
    Test finding message input for different apps
    """
    logger.info("\n" + "=" * 60)
    logger.info("TEST: Find Message Input")
    logger.info("=" * 60)
    
    detector = get_detector()
    
    # Test different app types
    for app_name in ["generic", "messenger", "whatsapp", "gmail"]:
        logger.info(f"\nSearching for {app_name} message input...")
        
        input_box = detector.find_message_input(app_name)
        
        if input_box:
            logger.info(f"✓ Found {app_name} input at ({input_box['center_x']}, {input_box['center_y']})")
        else:
            logger.warning(f"✗ Could not find {app_name} input")
        
        time.sleep(0.5)


def test_find_buttons():
    """
    Test finding buttons on screen
    """
    logger.info("\n" + "=" * 60)
    logger.info("TEST: Find Buttons")
    logger.info("=" * 60)
    
    vision = get_vision()
    detector = get_detector()
    
    logger.info("Detecting buttons...")
    screenshot = vision.capture_screen()
    buttons = vision.detect_buttons(screenshot)
    
    if buttons:
        logger.info(f"✓ Found {len(buttons)} buttons")
        for i, btn in enumerate(buttons[:3]):
            logger.info(f"   Button {i+1}: ({btn['center_x']}, {btn['center_y']})")
    else:
        logger.info("✗ No buttons detected")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("JARVIS VISION SYSTEM TEST SUITE")
    print("=" * 60)
    print("\nThis will test the computer vision system.")
    print("Make sure you have an application open with a visible input box.")
    print("\nPress ENTER to start (move mouse to corner to abort)...")
    input()
    
    # Run main test
    try:
        test_milestone_1()
        
        # Additional tests
        print("\n\nPress ENTER for additional tests (or Ctrl+C to exit)...")
        input()
        
        test_find_message_input()
        test_find_buttons()
        
    except KeyboardInterrupt:
        print("\n\nTest aborted by user")
    except Exception as e:
        logger.error(f"Test error: {e}", exc_info=True)
    
    print("\n\nTest complete. Check vision_debug/ folder for screenshots.")
