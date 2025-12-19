"""
Wake Word Detection System for JARVIS
Uses Vosk for fast, offline wake word detection
"""

import logging
import threading
import queue
import json
from typing import Optional, Callable
import time

logger = logging.getLogger(__name__)

WAKE_WORD_AVAILABLE = False
try:
    import sounddevice as sd
    import vosk
    WAKE_WORD_AVAILABLE = True
    logger.info("✓ Wake word detection libraries available")
except ImportError as e:
    logger.warning(f"⚠️ Wake word detection not available: {e}")


class WakeWordDetector:
    """
    Always-on wake word detection system
    Listens for "jarvis" continuously in background
    """
    
    def __init__(self, wake_words=None, model_path=None):
        self.available = WAKE_WORD_AVAILABLE
        self.listening = False
        self.wake_words = wake_words or ["jarvis", "jarvis"]
        self.callback: Optional[Callable] = None
        self.audio_queue = queue.Queue()
        self.model = None
        self.recognizer = None
        
        if not self.available:
            logger.warning("Wake word detection disabled")
            return
        
        # Try to load Vosk model
        if model_path is None:
            # Try common model locations
            import os
            possible_paths = [
                "vosk-model-small-en-us-0.15",
                "models/vosk-model-small-en-us-0.15",
                os.path.expanduser("~/vosk-models/vosk-model-small-en-us-0.15"),
            ]
            for path in possible_paths:
                if os.path.exists(path):
                    model_path = path
                    break
        
        if model_path and os.path.exists(model_path):
            try:
                self.model = vosk.Model(model_path)
                self.recognizer = vosk.KaldiRecognizer(self.model, 16000)
                self.recognizer.SetWords(True)
                logger.info(f"✓ Vosk model loaded from: {model_path}")
            except Exception as e:
                logger.error(f"Failed to load Vosk model: {e}")
                self.available = False
        else:
            logger.warning("⚠️ Vosk model not found - wake word detection disabled")
            logger.warning("Download model: https://alphacephei.com/vosk/models")
            logger.warning("Extract to: vosk-model-small-en-us-0.15")
            self.available = False
    
    def is_available(self) -> bool:
        """Check if wake word detection is available"""
        return self.available and self.model is not None
    
    def set_callback(self, callback: Callable):
        """Set callback to call when wake word detected"""
        self.callback = callback
    
    def start(self):
        """Start listening for wake word in background"""
        if not self.is_available():
            logger.error("Cannot start - wake word detection not available")
            return False
        
        if self.listening:
            logger.warning("Already listening")
            return True
        
        self.listening = True
        
        # Start audio capture thread
        self.audio_thread = threading.Thread(target=self._audio_capture_loop, daemon=True)
        self.audio_thread.start()
        
        # Start detection thread
        self.detect_thread = threading.Thread(target=self._detection_loop, daemon=True)
        self.detect_thread.start()
        
        logger.info("✓ Wake word detector started - listening for 'Jarvis'...")
        return True
    
    def stop(self):
        """Stop listening for wake word"""
        self.listening = False
        logger.info("✓ Wake word detector stopped")
    
    def _audio_capture_loop(self):
        """Capture audio continuously"""
        try:
            with sd.RawInputStream(
                samplerate=16000,
                blocksize=8000,
                dtype='int16',
                channels=1,
                callback=self._audio_callback
            ):
                while self.listening:
                    time.sleep(0.1)
        except Exception as e:
            logger.error(f"Audio capture error: {e}")
            self.listening = False
    
    def _audio_callback(self, indata, frames, time_info, status):
        """Callback for audio stream"""
        if status:
            logger.warning(f"Audio status: {status}")
        self.audio_queue.put(bytes(indata))
    
    def _detection_loop(self):
        """Process audio and detect wake words"""
        while self.listening:
            try:
                # Get audio data
                data = self.audio_queue.get(timeout=1)
                
                # Feed to recognizer
                if self.recognizer.AcceptWaveform(data):
                    result = json.loads(self.recognizer.Result())
                    text = result.get("text", "").lower()
                    
                    # Check for wake word
                    if text and any(word in text for word in self.wake_words):
                        logger.info(f"🎯 WAKE WORD DETECTED: '{text}'")
                        
                        # Call callback
                        if self.callback:
                            try:
                                self.callback()
                            except Exception as e:
                                logger.error(f"Callback error: {e}")
                
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Detection error: {e}")
                time.sleep(0.5)
    
    def test(self, duration=10):
        """Test wake word detection for specified duration"""
        if not self.is_available():
            print("❌ Wake word detection not available")
            return
        
        print(f"🎤 Listening for wake word(s): {', '.join(self.wake_words)}")
        print(f"⏱️  Test duration: {duration} seconds")
        print("🗣️  Say 'Jarvis' to test...\n")
        
        detected = []
        
        def test_callback():
            detected.append(time.time())
            print(f"✅ Wake word detected! ({len(detected)} times)")
        
        self.set_callback(test_callback)
        self.start()
        
        time.sleep(duration)
        self.stop()
        
        print(f"\n📊 Results: {len(detected)} wake word detections in {duration}s")
        return len(detected) > 0


# Global instance
_wake_word_detector = None

def get_wake_word_detector() -> WakeWordDetector:
    """Get global wake word detector instance"""
    global _wake_word_detector
    if _wake_word_detector is None:
        _wake_word_detector = WakeWordDetector()
    return _wake_word_detector


if __name__ == "__main__":
    # Test wake word detection
    print("="*60)
    print("  JARVIS WAKE WORD DETECTION TEST")
    print("="*60)
    print()
    
    detector = WakeWordDetector()
    
    if detector.is_available():
        print("✓ Wake word detection available!")
        print()
        detector.test(duration=10)
    else:
        print("❌ Wake word detection not available")
        print()
        print("To enable wake word detection:")
        print("1. Download Vosk model:")
        print("   https://alphacephei.com/vosk/models")
        print("   (Use 'vosk-model-small-en-us-0.15' - ~40MB)")
        print("2. Extract to project root:")
        print("   vosk-model-small-en-us-0.15/")
        print("3. Restart JARVIS")
    
    print()
    print("="*60)
