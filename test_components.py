"""
JARVIS Component Test Suite
Verifies all multimodal components are working
"""

import sys
import os

print("="*70)
print(" "*20 + "JARVIS COMPONENT TEST SUITE")
print("="*70)
print()

results = {}

# Test 1: Voice System
print("[1/5] Testing Voice System...")
try:
    from voice_system_advanced import get_voice_system
    voice = get_voice_system()
    if voice.is_available():
        print("   ✅ Voice system available")
        print(f"   ✅ TTS: {'Available' if voice.tts_available else 'Not available'}")
        results['voice'] = True
    else:
        print("   ❌ Voice system not available")
        results['voice'] = False
except Exception as e:
    print(f"   ❌ Error: {e}")
    results['voice'] = False
print()

# Test 2: Wake Word Detector
print("[2/5] Testing Wake Word Detector...")
try:
    from wake_word_detector import get_wake_word_detector
    wake_word = get_wake_word_detector()
    if wake_word.is_available():
        print("   ✅ Wake word detector available")
        print("   ℹ️  Vosk model loaded successfully")
        results['wake_word'] = True
    else:
        print("   ⚠️  Wake word detector not available")
        print("   ℹ️  Download Vosk model: https://alphacephei.com/vosk/models")
        print("   ℹ️  Extract to: vosk-model-small-en-us-0.15/")
        results['wake_word'] = False
except Exception as e:
    print(f"   ⚠️  Not available: {e}")
    results['wake_word'] = False
print()

# Test 3: Gesture Detector
print("[3/5] Testing Gesture Detector...")
try:
    from gesture_detector import get_gesture_detector
    gesture = get_gesture_detector()
    if gesture.is_available():
        print("   ✅ Gesture detector available")
        print("   ✅ MediaPipe initialized")
        results['gesture'] = True
    else:
        print("   ❌ Gesture detector not available")
        results['gesture'] = False
except Exception as e:
    print(f"   ❌ Error: {e}")
    results['gesture'] = False
print()

# Test 4: Intent Classifier
print("[4/5] Testing Intent Classifier...")
try:
    from intent_classifier import get_intent_classifier
    classifier = get_intent_classifier()
    
    # Quick test
    test1 = classifier.classify("open chrome")
    test2 = classifier.classify("hello how are you")
    
    if test1 == "task" and test2 == "chat":
        print("   ✅ Intent classifier working")
        print(f"   ✅ 'open chrome' → {test1.upper()}")
        print(f"   ✅ 'hello' → {test2.upper()}")
        results['intent'] = True
    else:
        print("   ⚠️  Intent classifier giving unexpected results")
        results['intent'] = False
except Exception as e:
    print(f"   ❌ Error: {e}")
    results['intent'] = False
print()

# Test 5: Multimodal System
print("[5/5] Testing Multimodal Integration...")
try:
    # Check if all required modules exist
    modules_exist = all([
        os.path.exists('multimodal_live.py'),
        os.path.exists('voice_system_advanced.py'),
        os.path.exists('wake_word_detector.py'),
        os.path.exists('gesture_detector.py'),
        os.path.exists('intent_classifier.py')
    ])
    
    if modules_exist:
        from multimodal_live import MultimodalLiveSystem
        print("   ✅ All multimodal modules present")
        print("   ✅ MultimodalLiveSystem class available")
        results['multimodal'] = True
    else:
        print("   ❌ Some multimodal modules missing")
        results['multimodal'] = False
except Exception as e:
    print(f"   ❌ Error: {e}")
    results['multimodal'] = False
print()

# Summary
print("="*70)
print("SUMMARY")
print("="*70)

total = len(results)
passed = sum(1 for v in results.values() if v)

print(f"\nComponents Tested: {total}")
print(f"Passed: {passed}")
print(f"Failed: {total - passed}")
print()

print("Status:")
for component, status in results.items():
    icon = "✅" if status else "❌"
    print(f"  {icon} {component.replace('_', ' ').title()}")

print()

if passed == total:
    print("🎉 ALL COMPONENTS WORKING!")
    print()
    print("You can now:")
    print("  1. Start JARVIS: start.bat")
    print("  2. Enable live mode: 'enable live mode'")
    print("  3. Say 'Jarvis' to activate")
    print("  4. Use hand gestures anytime")
elif results.get('wake_word') == False:
    print("⚠️  ALMOST READY!")
    print()
    print("Wake word detector needs Vosk model:")
    print("  1. Download: https://alphacephei.com/vosk/models")
    print("  2. Get: vosk-model-small-en-us-0.15.zip")
    print("  3. Extract to project root")
    print()
    print("Other features work without it!")
else:
    print("⚠️  SOME COMPONENTS NOT AVAILABLE")
    print()
    print("Check the failed components above and:")
    print("  1. Install missing packages")
    print("  2. Check hardware (camera, microphone)")
    print("  3. Review error messages")

print()
print("="*70)

# Return exit code
sys.exit(0 if passed == total else 1)
