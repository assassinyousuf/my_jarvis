"""
Voice Agent Module

Handles speech recognition (microphone input) and text-to-speech (AI responses).
Supports continuous listening and push-to-talk modes.
"""

import speech_recognition as sr
import pyttsx3
import threading
import logging
from typing import Optional, Callable
import queue

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VoiceAgent:
    """
    Voice interaction agent for speech recognition and text-to-speech.
    """
    
    def __init__(self, language="en-US"):
        """
        Initialize voice agent.
        
        Args:
            language: Language code for speech recognition (e.g., "en-US")
        """
        self.language = language
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.is_listening = False
        self.listen_thread = None
        self.callback = None
        
        # Text-to-speech engine
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', 175)  # Speed of speech
            self.tts_engine.setProperty('volume', 0.9)  # Volume (0.0 to 1.0)
            self.tts_available = True
        except Exception as e:
            logger.error(f"Failed to initialize TTS: {e}")
            self.tts_available = False
        
        # Audio queue for background processing
        self.audio_queue = queue.Queue()
        
        logger.info("VoiceAgent initialized")
    
    def test_microphone(self) -> bool:
        """
        Test if microphone is available.
        
        Returns:
            True if microphone works, False otherwise
        """
        try:
            with sr.Microphone() as source:
                logger.info("Microphone detected")
                return True
        except Exception as e:
            logger.error(f"Microphone not available: {e}")
            return False
    
    def calibrate_microphone(self):
        """Calibrate microphone for ambient noise."""
        try:
            with sr.Microphone() as source:
                logger.info("Calibrating microphone for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
                logger.info("✓ Microphone calibrated")
        except Exception as e:
            logger.error(f"Failed to calibrate microphone: {e}")
    
    def listen_once(self, timeout=5) -> Optional[str]:
        """
        Listen for a single voice command.
        
        Args:
            timeout: Maximum seconds to wait for speech
            
        Returns:
            Recognized text or None if failed
        """
        try:
            with sr.Microphone() as source:
                logger.info("Listening...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
                
                logger.info("Processing speech...")
                text = self.recognizer.recognize_google(audio, language=self.language)
                logger.info(f"Recognized: {text}")
                return text
                
        except sr.WaitTimeoutError:
            logger.warning("No speech detected within timeout")
            return None
        except sr.UnknownValueError:
            logger.warning("Could not understand audio")
            return None
        except sr.RequestError as e:
            logger.error(f"Speech recognition service error: {e}")
            return None
        except Exception as e:
            logger.error(f"Error during listening: {e}")
            return None
    
    def start_continuous_listening(self, callback: Callable[[str], None]):
        """
        Start continuous listening mode in background thread.
        
        Args:
            callback: Function to call with recognized text
        """
        if self.is_listening:
            logger.warning("Already listening")
            return
        
        self.callback = callback
        self.is_listening = True
        
        self.listen_thread = threading.Thread(target=self._continuous_listen_loop, daemon=True)
        self.listen_thread.start()
        
        logger.info("✓ Continuous listening started")
    
    def stop_continuous_listening(self):
        """Stop continuous listening mode."""
        if not self.is_listening:
            return
        
        self.is_listening = False
        if self.listen_thread:
            self.listen_thread.join(timeout=2)
        
        logger.info("✓ Continuous listening stopped")
    
    def _continuous_listen_loop(self):
        """Internal loop for continuous listening."""
        try:
            with sr.Microphone() as source:
                # Initial calibration
                logger.info("Calibrating for continuous listening...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                
                while self.is_listening:
                    try:
                        logger.info("🎤 Listening for voice command...")
                        audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=10)
                        
                        # Process in background to avoid blocking
                        threading.Thread(
                            target=self._process_audio,
                            args=(audio,),
                            daemon=True
                        ).start()
                        
                    except sr.WaitTimeoutError:
                        continue  # No speech detected, keep listening
                    except Exception as e:
                        logger.error(f"Error in listen loop: {e}")
                        
        except Exception as e:
            logger.error(f"Fatal error in continuous listening: {e}")
            self.is_listening = False
    
    def _process_audio(self, audio):
        """Process audio in background thread."""
        try:
            text = self.recognizer.recognize_google(audio, language=self.language)
            logger.info(f"Recognized: {text}")
            
            if self.callback:
                self.callback(text)
                
        except sr.UnknownValueError:
            logger.debug("Could not understand audio")
        except sr.RequestError as e:
            logger.error(f"Recognition service error: {e}")
        except Exception as e:
            logger.error(f"Error processing audio: {e}")
    
    def speak(self, text: str, block=False):
        """
        Speak text using text-to-speech.
        
        Args:
            text: Text to speak
            block: If True, wait for speech to finish before returning
        """
        if not self.tts_available:
            logger.warning("TTS not available")
            return
        
        try:
            logger.info(f"Speaking: {text[:50]}...")
            
            if block:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            else:
                # Speak in background thread
                threading.Thread(
                    target=self._speak_background,
                    args=(text,),
                    daemon=True
                ).start()
                
        except Exception as e:
            logger.error(f"Error during speech: {e}")
    
    def _speak_background(self, text):
        """Speak text in background thread."""
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            logger.error(f"Background speech error: {e}")
    
    def stop_speaking(self):
        """Stop current speech immediately."""
        if not self.tts_available:
            return
        
        try:
            self.tts_engine.stop()
            logger.info("Speech stopped")
        except Exception as e:
            logger.error(f"Error stopping speech: {e}")
    
    def set_voice_properties(self, rate=None, volume=None, voice_index=None):
        """
        Customize TTS voice properties.
        
        Args:
            rate: Speech rate (words per minute, default ~175)
            volume: Volume level (0.0 to 1.0)
            voice_index: Index of voice to use (0 = first available voice)
        """
        if not self.tts_available:
            return
        
        try:
            if rate is not None:
                self.tts_engine.setProperty('rate', rate)
            
            if volume is not None:
                self.tts_engine.setProperty('volume', volume)
            
            if voice_index is not None:
                voices = self.tts_engine.getProperty('voices')
                if 0 <= voice_index < len(voices):
                    self.tts_engine.setProperty('voice', voices[voice_index].id)
                    
            logger.info("✓ Voice properties updated")
            
        except Exception as e:
            logger.error(f"Failed to set voice properties: {e}")
    
    def list_available_voices(self):
        """List all available TTS voices."""
        if not self.tts_available:
            logger.warning("TTS not available")
            return []
        
        try:
            voices = self.tts_engine.getProperty('voices')
            logger.info(f"Available voices: {len(voices)}")
            for i, voice in enumerate(voices):
                logger.info(f"  {i}: {voice.name} ({voice.languages})")
            return voices
        except Exception as e:
            logger.error(f"Failed to list voices: {e}")
            return []
    
    def cleanup(self):
        """Clean up resources."""
        self.stop_continuous_listening()
        if self.tts_available:
            try:
                self.tts_engine.stop()
            except:
                pass
        logger.info("VoiceAgent cleaned up")


# =============================================================================
# STANDALONE FUNCTIONS
# =============================================================================

def voice_to_text(timeout=5) -> Optional[str]:
    """
    Simple function to convert voice to text once.
    
    Args:
        timeout: Maximum seconds to wait
        
    Returns:
        Recognized text or None
    """
    agent = VoiceAgent()
    return agent.listen_once(timeout)


def text_to_voice(text: str, block=True):
    """
    Simple function to speak text.
    
    Args:
        text: Text to speak
        block: Wait for speech to finish
    """
    agent = VoiceAgent()
    agent.speak(text, block)


# =============================================================================
# TEST / DEMO
# =============================================================================

if __name__ == "__main__":
    """Test voice agent functionality."""
    print("=" * 60)
    print("VOICE AGENT TEST")
    print("=" * 60)
    
    agent = VoiceAgent()
    
    # Test microphone
    print("\n1. Testing microphone...")
    if agent.test_microphone():
        print("✓ Microphone available")
    else:
        print("❌ Microphone not available")
        exit(1)
    
    # Test TTS
    print("\n2. Testing text-to-speech...")
    if agent.tts_available:
        agent.speak("Hello! Voice agent initialized successfully.", block=True)
        print("✓ TTS working")
    else:
        print("⚠️ TTS not available")
    
    # List voices
    print("\n3. Available voices:")
    agent.list_available_voices()
    
    # Test single recognition
    print("\n4. Testing single voice recognition...")
    print("Speak something (5 second timeout)...")
    text = agent.listen_once(timeout=5)
    if text:
        print(f"✓ Recognized: {text}")
        agent.speak(f"You said: {text}", block=True)
    else:
        print("❌ No speech recognized")
    
    # Test continuous listening
    print("\n5. Testing continuous listening (10 seconds)...")
    print("Speak multiple times...")
    
    def on_speech(text):
        print(f"📢 Heard: {text}")
        agent.speak(f"Got it: {text}")
    
    agent.start_continuous_listening(on_speech)
    
    import time
    time.sleep(10)
    
    agent.stop_continuous_listening()
    print("\n✓ Continuous listening test complete")
    
    agent.cleanup()
    print("\n" + "=" * 60)
    print("Test complete!")
