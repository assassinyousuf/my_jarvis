"""
Advanced Voice System for JARVIS
Uses sounddevice (no PyAudio needed) + Google Speech Recognition
"""

import logging
import threading
import time
import numpy as np
from typing import Optional, Callable
import queue

logger = logging.getLogger(__name__)

# Check dependencies
VOICE_AVAILABLE = False
try:
    import sounddevice as sd
    import soundfile as sf
    import speech_recognition as sr
    from io import BytesIO
    import wave
    
    # Test if microphone is accessible
    try:
        devices = sd.query_devices()
        default_input = sd.query_devices(kind='input')
        if default_input:
            VOICE_AVAILABLE = True
            logger.info(f"✓ Voice available - Using: {default_input['name']}")
    except Exception as e:
        logger.warning(f"⚠️ Microphone not available: {e}")
        
except ImportError as e:
    logger.warning(f"⚠️ Voice libraries not installed: {e}")


class VoiceSystem:
    """Advanced voice input/output system"""
    
    def __init__(self):
        self.available = VOICE_AVAILABLE
        self.listening = False
        self.recording = False
        self.audio_queue = queue.Queue()
        self.callback: Optional[Callable[[str], None]] = None
        
        if not VOICE_AVAILABLE:
            logger.warning("Voice system disabled")
            return
        
        # Setup recognizer
        self.recognizer = sr.Recognizer()
        # More sensitive settings for better recognition
        self.recognizer.energy_threshold = 300  # Lower = more sensitive
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.dynamic_energy_adjustment_damping = 0.15
        self.recognizer.dynamic_energy_ratio = 1.5
        self.recognizer.pause_threshold = 0.8  # Shorter pause detection
        
        # Setup TTS
        try:
            import pyttsx3
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', 175)
            self.tts_engine.setProperty('volume', 0.9)
            self.tts_available = True
            logger.info("✓ Text-to-speech ready")
        except Exception as e:
            logger.warning(f"TTS not available: {e}")
            self.tts_available = False
        
        logger.info("✓ Voice system initialized")
    
    def is_available(self) -> bool:
        """Check if voice is available"""
        return self.available
    
    def set_callback(self, callback: Callable[[str], None]):
        """Set callback for voice commands"""
        self.callback = callback
    
    def listen_once(self, timeout: int = 5) -> Optional[str]:
        """Listen for a single voice command using microphone"""
        if not self.available:
            logger.error("Voice not available")
            return None
        
        try:
            logger.info("🎤 Listening...")
            
            # Use speech_recognition's built-in microphone handling
            with sr.Microphone() as source:
                # Adjust for ambient noise
                logger.info("Calibrating for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Listen for speech
                logger.info("✓ Ready - speak now!")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
            
            # Recognize speech
            logger.info("🔄 Processing speech...")
            text = self.recognizer.recognize_google(audio)
            
            logger.info(f"✓ Recognized: '{text}'")
            return text
            
        except sr.WaitTimeoutError:
            logger.warning("⚠️ Listening timed out - no speech detected")
            return None
        except sr.UnknownValueError:
            logger.warning("⚠️ Could not understand audio")
            return None
        except sr.RequestError as e:
            logger.error(f"❌ Speech recognition service error: {e}")
            return None
        except Exception as e:
            logger.error(f"❌ Voice error: {e}")
            return None
    
    def _numpy_to_audio(self, recording, sample_rate):
        """Convert numpy array to AudioData for speech recognition"""
        # Flatten and convert to bytes
        audio_bytes = recording.flatten().tobytes()
        
        # Create WAV file in memory
        wav_buffer = BytesIO()
        with wave.open(wav_buffer, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(audio_bytes)
        
        # Reset buffer position
        wav_buffer.seek(0)
        
        # Read as AudioData
        with sr.AudioFile(wav_buffer) as source:
            audio_data = self.recognizer.record(source)
        
        return audio_data
    
    def speak(self, text: str):
        """Speak text using TTS"""
        if not self.tts_available:
            logger.warning("TTS not available")
            return
        
        try:
            logger.info(f"🔊 Speaking: {text}")
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            logger.error(f"TTS error: {e}")
    
    def start_continuous_listening(self):
        """Start continuous listening in background"""
        if not self.available:
            return
        
        self.listening = True
        thread = threading.Thread(target=self._continuous_listen_loop, daemon=True)
        thread.start()
        logger.info("✓ Continuous listening started")
    
    def _continuous_listen_loop(self):
        """Continuous listening loop"""
        while self.listening:
            try:
                text = self.listen_once(timeout=3)
                if text and self.callback:
                    self.callback(text)
            except Exception as e:
                logger.error(f"Continuous listen error: {e}")
                time.sleep(1)
    
    def stop_listening(self):
        """Stop continuous listening"""
        self.listening = False
        logger.info("✓ Listening stopped")
    
    def test_microphone(self) -> bool:
        """Test if microphone is working"""
        try:
            logger.info("Testing microphone...")
            devices = sd.query_devices()
            logger.info(f"Available audio devices: {len(devices)}")
            
            default_input = sd.query_devices(kind='input')
            logger.info(f"Default input: {default_input['name']}")
            
            # Quick recording test
            duration = 1
            sample_rate = 16000
            recording = sd.rec(
                int(duration * sample_rate),
                samplerate=sample_rate,
                channels=1,
                dtype='int16'
            )
            sd.wait()
            
            # Check if we got audio
            if np.max(np.abs(recording)) > 100:
                logger.info("✓ Microphone working - audio detected")
                return True
            else:
                logger.warning("⚠️ Microphone very quiet - check volume")
                return False
                
        except Exception as e:
            logger.error(f"❌ Microphone test failed: {e}")
            return False


# Global instance
_voice_system = None

def get_voice_system() -> VoiceSystem:
    """Get global voice system instance"""
    global _voice_system
    if _voice_system is None:
        _voice_system = VoiceSystem()
    return _voice_system


# Backward compatibility
def get_voice():
    """Backward compatible getter"""
    return get_voice_system()


if __name__ == "__main__":
    # Test voice system
    print("="*60)
    print("  JARVIS VOICE SYSTEM TEST")
    print("="*60)
    
    voice = VoiceSystem()
    
    if voice.is_available():
        print("\n✓ Voice system available!")
        print("\nTesting microphone...")
        voice.test_microphone()
        
        print("\n🎤 Say something...")
        text = voice.listen_once()
        
        if text:
            print(f"\n✓ You said: '{text}'")
            voice.speak(f"You said: {text}")
        else:
            print("\n⚠️ No speech detected")
    else:
        print("\n❌ Voice system not available")
        print("Install: pip install sounddevice soundfile SpeechRecognition pyttsx3")
    
    print("\n" + "="*60)
