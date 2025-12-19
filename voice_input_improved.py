"""
Improved Voice Input with Better Error Handling
Hotkey activation + continuous listening
"""

import logging
import threading
from typing import Optional, Callable
import time

logger = logging.getLogger(__name__)

# Try imports with graceful degradation
VOICE_AVAILABLE = False
recognizer = None
microphone = None

try:
    import speech_recognition as sr
    recognizer = sr.Recognizer()
    
    # Test microphone access without blocking
    try:
        # Try to initialize microphone (works even without PyAudio)
        microphone = sr.Microphone()
        
        # Quick non-blocking test
        with microphone as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.3)
        
        VOICE_AVAILABLE = True
        logger.info("✓ Voice input available and ready")
    except OSError as mic_error:
        # No PyAudio or microphone hardware issue
        logger.warning(f"⚠️ Microphone not accessible: {mic_error}")
        logger.info("Voice input disabled - install PyAudio or check microphone")
        VOICE_AVAILABLE = False
    except Exception as mic_error:
        logger.warning(f"⚠️ Voice setup issue: {mic_error}")
        VOICE_AVAILABLE = False
        
except ImportError as e:
    logger.warning(f"⚠️ Speech recognition module not installed: {e}")
    VOICE_AVAILABLE = False


class VoiceInput:
    """Voice input with hotkey activation"""
    
    def __init__(self):
        self.active = False
        self.listening = False
        self.callback: Optional[Callable[[str], None]] = None
        self.hotkey_thread = None
        
        if not VOICE_AVAILABLE:
            logger.warning("Voice input disabled - dependencies not available")
            return
        
        self.recognizer = recognizer
        self.microphone = microphone
        
        logger.info("Voice input initialized")
    
    def is_available(self) -> bool:
        """Check if voice is available"""
        return VOICE_AVAILABLE
    
    def set_callback(self, callback: Callable[[str], None]):
        """Set callback for voice commands"""
        self.callback = callback
    
    def listen_once(self) -> Optional[str]:
        """Listen for single command"""
        if not VOICE_AVAILABLE:
            return None
        
        try:
            with self.microphone as source:
                logger.info("🎤 Listening...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.3)
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                
            logger.info("🔄 Processing...")
            text = self.recognizer.recognize_google(audio)
            logger.info(f"✓ Heard: {text}")
            return text
            
        except sr.WaitTimeoutError:
            logger.warning("No speech detected")
            return None
        except sr.UnknownValueError:
            logger.warning("Could not understand")
            return None
        except Exception as e:
            logger.error(f"Voice error: {e}")
            return None
    
    def activate(self):
        """Activate voice listening"""
        if not VOICE_AVAILABLE:
            logger.warning("Voice not available")
            return
        
        logger.info("🎤 Voice activated")
        text = self.listen_once()
        
        if text and self.callback:
            self.callback(text)
    
    def start_hotkey_listener(self, hotkey: str = "ctrl+shift+v"):
        """Start background hotkey listener"""
        if not VOICE_AVAILABLE:
            return
        
        try:
            import keyboard
            
            def hotkey_handler():
                self.activate()
            
            keyboard.add_hotkey(hotkey, hotkey_handler)
            logger.info(f"✓ Voice hotkey set: {hotkey}")
            
        except ImportError:
            logger.warning("keyboard module not available - hotkey disabled")
        except Exception as e:
            logger.warning(f"Could not set hotkey: {e}")


# Global instance
_voice_instance = None


def get_voice() -> VoiceInput:
    """Get global voice instance"""
    global _voice_instance
    if _voice_instance is None:
        _voice_instance = VoiceInput()
    return _voice_instance
