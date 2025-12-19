"""
Advanced Voice System for JARVIS - No PyAudio Required
Uses sounddevice + Google Speech Recognition + pyttsx3
"""

import logging
import threading
import time
import numpy as np
import wave
from io import BytesIO
from typing import Optional, Callable
import queue

logger = logging.getLogger(__name__)

# Check dependencies
VOICE_AVAILABLE = False
try:
    import sounddevice as sd
    import speech_recognition as sr
    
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


class CustomMicrophone:
    """Custom microphone class using sounddevice (replaces PyAudio)"""
    
    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate
        self.CHUNK = 1024
        self.audio_queue = queue.Queue()
        self.recording = False
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        pass
    
    def record(self, duration=5):
        """Record audio for specified duration"""
        frames = int(duration * self.sample_rate)
        recording = sd.rec(frames, samplerate=self.sample_rate, channels=1, dtype='int16')
        sd.wait()
        return recording.flatten()


class VoiceSystemAdvanced:
    """Advanced voice input/output system without PyAudio"""
    
    def __init__(self):
        self.available = VOICE_AVAILABLE
        self.listening = False
        self.callback: Optional[Callable[[str], None]] = None
        
        if not VOICE_AVAILABLE:
            logger.warning("Voice system disabled")
            return
        
        # Setup recognizer
        self.recognizer = sr.Recognizer()
        # Optimized for better recognition
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.dynamic_energy_adjustment_damping = 0.15
        self.recognizer.dynamic_energy_ratio = 1.5
        self.recognizer.pause_threshold = 0.8
        
        # Sample rate
        self.sample_rate = 16000
        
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
        
        logger.info("✓ Advanced voice system initialized (no PyAudio)")
    
    def is_available(self) -> bool:
        """Check if voice is available"""
        return self.available
    
    def set_callback(self, callback: Callable[[str], None]):
        """Set callback for voice commands"""
        self.callback = callback
    
    def listen_once(self, timeout: int = 5) -> Optional[str]:
        """Listen for a single voice command"""
        if not self.available:
            logger.error("Voice not available")
            return None
        
        try:
            logger.info("🎤 Listening (speak now)...")
            
            # Record audio using sounddevice
            duration = timeout
            recording = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=1,
                dtype='int16',
                blocking=False
            )
            
            # Wait for recording
            # Use energy detection to stop early if silent
            silence_duration = 0
            check_interval = 0.1
            silence_threshold = 1.5  # seconds of silence before stopping
            
            for i in range(int(duration / check_interval)):
                time.sleep(check_interval)
                
                # Check current audio level
                current_frame = int((i + 1) * check_interval * self.sample_rate)
                if current_frame < len(recording):
                    recent_audio = recording[max(0, current_frame - 1600):current_frame]
                    if len(recent_audio) > 0:
                        # Calculate energy with error handling for zero/nan values
                        with np.errstate(invalid='ignore'):
                            squared = recent_audio ** 2
                            mean_squared = np.mean(squared)
                            energy = np.sqrt(mean_squared) if mean_squared > 0 else 0
                        
                        if energy < 100:  # Silence threshold
                            silence_duration += check_interval
                            if silence_duration > silence_threshold and i > 10:  # At least 1 second recorded
                                logger.info("✓ Detected end of speech")
                                break
                        else:
                            silence_duration = 0  # Reset on sound
            
            # Wait for any remaining recording
            sd.wait()
            
            # Convert to AudioData
            audio_data = self._numpy_to_audiodata(recording)
            
            # Recognize speech
            logger.info("🔄 Processing speech...")
            text = self.recognizer.recognize_google(audio_data)
            
            logger.info(f"✓ Recognized: '{text}'")
            return text
            
        except sr.WaitTimeoutError:
            logger.warning("⚠️ Listening timed out")
            return None
        except sr.UnknownValueError:
            logger.warning("⚠️ Could not understand audio")
            return None
        except sr.RequestError as e:
            logger.error(f"❌ Speech recognition service error: {e}")
            return None
        except Exception as e:
            logger.error(f"❌ Voice error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _numpy_to_audiodata(self, recording):
        """Convert numpy array to speech_recognition AudioData"""
        # Flatten if needed
        if len(recording.shape) > 1:
            recording = recording.flatten()
        
        # Convert to bytes
        audio_bytes = recording.astype(np.int16).tobytes()
        
        # Create WAV file in memory
        wav_buffer = BytesIO()
        with wave.open(wav_buffer, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(self.sample_rate)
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
            recording = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=1,
                dtype='int16'
            )
            sd.wait()
            
            # Check if we got audio
            max_val = np.max(np.abs(recording))
            logger.info(f"Max audio level: {max_val}")
            
            if max_val > 50:
                logger.info("✓ Microphone working - audio detected")
                return True
            else:
                logger.warning("⚠️ Microphone very quiet - check volume or speak louder")
                return False
                
        except Exception as e:
            logger.error(f"❌ Microphone test failed: {e}")
            return False


# Global instance
_voice_system = None

def get_voice_system() -> VoiceSystemAdvanced:
    """Get global voice system instance"""
    global _voice_system
    if _voice_system is None:
        _voice_system = VoiceSystemAdvanced()
    return _voice_system


# Backward compatibility
def get_voice():
    """Backward compatible getter"""
    return get_voice_system()


if __name__ == "__main__":
    # Test voice system
    print("="*60)
    print("  JARVIS ADVANCED VOICE SYSTEM TEST")
    print("="*60)
    
    voice = VoiceSystemAdvanced()
    
    if voice.is_available():
        print("\n✓ Voice system available!")
        print("\nTesting microphone...")
        voice.test_microphone()
        
        print("\n🎤 Say something...")
        text = voice.listen_once(timeout=5)
        
        if text:
            print(f"\n✓ You said: '{text}'")
            if voice.tts_available:
                voice.speak(f"You said: {text}")
            else:
                print("(TTS not available)")
        else:
            print("\n⚠️ No speech detected")
    else:
        print("\n❌ Voice system not available")
        print("Install: pip install sounddevice soundfile SpeechRecognition pyttsx3 numpy")
    
    print("\n" + "="*60)
