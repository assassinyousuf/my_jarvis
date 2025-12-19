"""
Test Voice Input
Simple test for voice recognition with sounddevice
"""

import logging
from voice_input import VoiceInput

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def main():
    print("\n" + "="*60)
    print("VOICE INPUT TEST")
    print("="*60)
    
    try:
        # Initialize voice input
        print("\nInitializing voice input...")
        voice = VoiceInput()
        print("✓ Voice input initialized")
        
        # Test listening
        print("\n" + "-"*60)
        print("TEST: Voice Recognition")
        print("-"*60)
        print("\nSpeak a command when you hear the beep...")
        print("(The system will record for 5 seconds)")
        print("\nExample commands:")
        print("  - send message to john on messenger")
        print("  - open chrome")
        print("  - what time is it")
        
        input("\nPress ENTER to start recording...")
        
        # Listen for voice command
        text = voice.listen_once(duration=5)
        
        if text:
            print(f"\n✅ SUCCESS!")
            print(f"You said: \"{text}\"")
        else:
            print(f"\n❌ FAILED")
            print("Could not understand audio or no speech detected")
        
        print("\n" + "="*60)
        print("Test complete!")
        print("="*60)
        
    except ImportError as e:
        print(f"\n❌ ERROR: {e}")
        print("\nMake sure these packages are installed:")
        print("  - SpeechRecognition")
        print("  - sounddevice")
        print("  - soundfile")
        print("\nRun: pip install SpeechRecognition sounddevice soundfile")
    
    except Exception as e:
        logger.error(f"Test failed: {e}")
        print(f"\n❌ ERROR: {e}")

if __name__ == "__main__":
    main()
