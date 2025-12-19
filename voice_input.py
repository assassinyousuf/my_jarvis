"""
Voice Input
Speech recognition using sounddevice (no PyAudio needed)
"""

import logging
from typing import Optional
import tempfile
import os

logger = logging.getLogger(__name__)

try:
    import speech_recognition as sr
    import sounddevice as sd
    import soundfile as sf
    import numpy as np
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError as e:
    SPEECH_RECOGNITION_AVAILABLE = False
    logger.warning(f"Voice input dependencies not available: {e}")


class VoiceInput:
    """Voice input handler using sounddevice (no PyAudio compilation needed)"""
    
    def __init__(self):
        if not SPEECH_RECOGNITION_AVAILABLE:
            raise ImportError("speech_recognition, sounddevice, or soundfile module not available")
        
        self.recognizer = sr.Recognizer()
        self.sample_rate = 16000  # Standard rate for speech recognition
        
        # Check available audio devices
        try:
            devices = sd.query_devices()
            default_input = sd.query_devices(kind='input')
            logger.info(f"Voice input initialized - using: {default_input['name']}")
        except Exception as e:
            logger.warning(f"Could not query audio devices: {e}")
            logger.info("Voice input initialized (device check failed)")
    
    def listen_once(self, duration: int = 5) -> Optional[str]:
        """
        Listen for one command and return text.
        
        Args:
            duration: Recording duration in seconds (default 5)
        
        Returns:
            Recognized text or None
        """
        try:
            logger.info("🎤 Listening... (speak now)")
            
            # Record audio using sounddevice (no PyAudio needed!)
            recording = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=1,
                dtype='int16',
                blocking=True  # Wait until recording is finished
            )
            
            logger.info("Processing speech...")
            
            # Save to temporary WAV file
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                temp_path = temp_file.name
                sf.write(temp_path, recording, self.sample_rate)
            
            try:
                # Convert to AudioData for speech_recognition
                with sr.AudioFile(temp_path) as source:
                    audio = self.recognizer.record(source)
                
                # Try Google speech recognition (requires internet)
                try:
                    text = self.recognizer.recognize_google(audio)
                    logger.info(f"✓ Recognized: {text}")
                    return text
                except sr.UnknownValueError:
                    logger.warning("Could not understand audio")
                    return None
                except sr.RequestError as e:
                    logger.error(f"Google API error: {e}")
                    # Fallback to offline recognition if available
                    try:
                        text = self.recognizer.recognize_sphinx(audio)
                        logger.info(f"✓ Recognized (offline): {text}")
                        return text
                    except Exception as sphinx_error:
                        logger.error(f"Offline recognition not available: {sphinx_error}")
                        return None
            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_path)
                except:
                    pass
        
        except Exception as e:
            logger.error(f"Error listening for voice: {e}")
            return None
        except Exception as e:
            logger.error(f"Voice input error: {e}")
            return None
    
    @staticmethod
    def is_available() -> bool:
        """Check if voice input is available"""
        return SPEECH_RECOGNITION_AVAILABLE
