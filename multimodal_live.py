"""
JARVIS Multimodal Live System
Integrates: Camera, Gestures, Wake Word, Voice, and Actions
This is the MASTER CONTROLLER for all live features
"""

import logging
import threading
import time
from typing import Optional, Dict, Any
import pyautogui

logger = logging.getLogger(__name__)


class MultimodalLiveSystem:
    """
    Master controller for JARVIS live features
    Coordinates: camera, gestures, wake word, voice, and execution
    """
    
    def __init__(self, assistant_instance):
        self.assistant = assistant_instance
        self.running = False
        self.activated = False  # Set to True when wake word detected
        
        # Component references
        self.wake_word_detector = None
        self.gesture_detector = None
        self.voice_system = None
        
        # State tracking
        self.last_gesture = "none"
        self.emergency_stop = False
        self.cursor_control_active = False
        
        logger.info("✓ Multimodal live system initialized")
    
    def initialize_components(self):
        """Initialize all multimodal components"""
        logger.info("Initializing multimodal components...")
        
        # Wake word detector
        try:
            from wake_word_detector import get_wake_word_detector
            self.wake_word_detector = get_wake_word_detector()
            if self.wake_word_detector.is_available():
                logger.info("✓ Wake word detector ready")
            else:
                logger.warning("⚠️ Wake word detector not available")
        except Exception as e:
            logger.warning(f"Wake word detector initialization failed: {e}")
        
        # Gesture detector
        try:
            from gesture_detector import get_gesture_detector
            self.gesture_detector = get_gesture_detector()
            if self.gesture_detector.is_available():
                logger.info("✓ Gesture detector ready")
            else:
                logger.warning("⚠️ Gesture detector not available")
        except Exception as e:
            logger.warning(f"Gesture detector initialization failed: {e}")
        
        # Voice system
        try:
            from voice_system_advanced import get_voice_system
            self.voice_system = get_voice_system()
            if self.voice_system.is_available():
                logger.info("✓ Voice system ready")
            else:
                logger.warning("⚠️ Voice system not available")
        except Exception as e:
            logger.warning(f"Voice system initialization failed: {e}")
        
        # Intent classifier
        try:
            from intent_classifier import get_intent_classifier
            self.intent_classifier = get_intent_classifier()
            logger.info("✓ Intent classifier ready")
        except Exception as e:
            logger.warning(f"Intent classifier initialization failed: {e}")
            self.intent_classifier = None
    
    def start(self):
        """Start all multimodal systems"""
        if self.running:
            logger.warning("Already running")
            return
        
        logger.info("🚀 Starting multimodal live system...")
        
        self.initialize_components()
        self.running = True
        
        # Start wake word detection
        if self.wake_word_detector and self.wake_word_detector.is_available():
            self.wake_word_detector.set_callback(self._on_wake_word_detected)
            self.wake_word_detector.start()
            logger.info("✓ Wake word listening started")
        
        # Start gesture detection
        if self.gesture_detector and self.gesture_detector.is_available():
            self.gesture_detector.set_callback(self._on_gesture_detected)
            self.gesture_detector.start()
            logger.info("✓ Gesture detection started")
        
        logger.info("🎯 JARVIS LIVE MODE ACTIVE")
        logger.info("   - Say 'Jarvis' to activate")
        logger.info("   - Use hand gestures anytime")
        logger.info("   - Hold fist for 3s to emergency stop")
    
    def stop(self):
        """Stop all multimodal systems"""
        logger.info("Stopping multimodal live system...")
        self.running = False
        
        if self.wake_word_detector:
            self.wake_word_detector.stop()
        
        if self.gesture_detector:
            self.gesture_detector.stop()
        
        logger.info("✓ Multimodal live system stopped")
    
    def _on_wake_word_detected(self):
        """Callback when wake word 'Jarvis' is detected"""
        if not self.running or self.emergency_stop:
            return
        
        logger.info("🎯 JARVIS ACTIVATED by wake word!")
        self.activated = True
        
        # Update GUI status
        try:
            self.assistant.gui.update_status("Activated", "#00ff00")
            self.assistant.gui.add_message("JARVIS", "Yes? I'm listening...", "system")
        except:
            pass
        
        # Speak confirmation
        if self.voice_system and self.voice_system.tts_available:
            self.voice_system.speak("Yes?")
        
        # Start listening for command
        threading.Thread(target=self._listen_for_command, daemon=True).start()
    
    def _listen_for_command(self):
        """Listen for user command after activation"""
        try:
            if not self.voice_system:
                logger.error("Voice system not available")
                return
            
            # Update GUI
            try:
                self.assistant.gui.update_status("Listening", "#ffaa00")
            except:
                pass
            
            # Listen
            command_text = self.voice_system.listen_once(timeout=10)
            
            if command_text:
                logger.info(f"📝 Command received: '{command_text}'")
                
                # Classify intent
                if self.intent_classifier:
                    intent = self.intent_classifier.classify(command_text)
                    logger.info(f"🎯 Intent: {intent.upper()}")
                else:
                    intent = "task"  # Default to task mode
                
                # Process command
                if intent == "chat":
                    self._handle_chat(command_text)
                else:
                    self._handle_task(command_text)
            
            else:
                logger.info("No command detected")
                try:
                    self.assistant.gui.update_status("Ready", "#00ff00")
                except:
                    pass
            
            self.activated = False
            
        except Exception as e:
            logger.error(f"Error in command listening: {e}")
            self.activated = False
    
    def _handle_chat(self, text: str):
        """Handle conversational chat"""
        try:
            logger.info("💬 CHAT MODE")
            
            # Get response from LLM
            response = self.assistant.llm.generate_response(
                user_message=text,
                system_prompt="You are Jarvis, a friendly AI assistant. Talk naturally and briefly."
            )
            
            # Extract text response
            import json
            try:
                response_data = json.loads(response)
                reply_text = response_data.get("response", response)
            except:
                reply_text = response
            
            # Show in GUI
            try:
                self.assistant.gui.add_message("YOU", text, "user")
                self.assistant.gui.add_message("JARVIS", reply_text, "assistant")
            except:
                pass
            
            # Speak response
            if self.voice_system and self.voice_system.tts_available:
                self.voice_system.speak(reply_text)
            
            logger.info(f"💬 Response: {reply_text}")
            
        except Exception as e:
            logger.error(f"Chat handling error: {e}")
        finally:
            try:
                self.assistant.gui.update_status("Ready", "#00ff00")
            except:
                pass
    
    def _handle_task(self, text: str):
        """Handle task execution"""
        try:
            logger.info("⚙️ TASK MODE")
            
            # Show in GUI
            try:
                self.assistant.gui.add_message("YOU", text, "user")
                self.assistant.gui.update_status("Executing", "#ff6600")
            except:
                pass
            
            # Execute via existing assistant
            self.assistant.handle_message(text)
            
        except Exception as e:
            logger.error(f"Task handling error: {e}")
        finally:
            try:
                self.assistant.gui.update_status("Ready", "#00ff00")
            except:
                pass
    
    def _on_gesture_detected(self, gesture: str, data: Dict[str, Any]):
        """Callback when gesture is detected"""
        if not self.running:
            return
        
        self.last_gesture = gesture
        hold_duration = data.get("hold_duration", 0)
        
        # EMERGENCY STOP - Fist held for 3+ seconds
        if gesture == "fist" and hold_duration >= 3.0:
            if not self.emergency_stop:
                self._trigger_emergency_stop()
            return
        
        # Reset emergency stop if released
        if gesture != "fist" and self.emergency_stop:
            self._cancel_emergency_stop()
        
        # OPEN PALM - Cursor control
        if gesture == "open_palm":
            self._handle_cursor_control(data)
        
        # POINTING - Click
        elif gesture == "point" and hold_duration >= 1.0:
            self._handle_click()
        
        # PEACE - Scroll
        elif gesture == "peace":
            self._handle_scroll(data)
    
    def _trigger_emergency_stop(self):
        """Emergency stop all operations"""
        logger.warning("🚨 EMERGENCY STOP TRIGGERED!")
        self.emergency_stop = True
        self.cursor_control_active = False
        
        # Update GUI
        try:
            self.assistant.gui.update_status("EMERGENCY STOP", "#ff0000")
            self.assistant.gui.add_message("SYSTEM", "🚨 EMERGENCY STOP - All operations halted", "error")
        except:
            pass
        
        # Speak alert
        if self.voice_system and self.voice_system.tts_available:
            self.voice_system.speak("Emergency stop activated")
        
        # Stop any running tasks
        if hasattr(self.assistant, 'stop_requested'):
            self.assistant.stop_requested = True
    
    def _cancel_emergency_stop(self):
        """Cancel emergency stop"""
        if self.emergency_stop:
            logger.info("✓ Emergency stop cancelled")
            self.emergency_stop = False
            
            try:
                self.assistant.gui.update_status("Ready", "#00ff00")
                self.assistant.gui.add_message("SYSTEM", "✓ Emergency stop cancelled - resuming normal operation", "system")
            except:
                pass
    
    def _handle_cursor_control(self, data: Dict[str, Any]):
        """Control cursor with open palm"""
        if self.emergency_stop:
            return
        
        palm_x, palm_y = data["palm_pos"]
        
        # Map palm position to screen coordinates
        # This is a simple mapping - can be improved
        screen_width, screen_height = pyautogui.size()
        
        # Assuming camera resolution of 640x480
        camera_width = 640
        camera_height = 480
        
        # Map with some smoothing
        cursor_x = int((palm_x / camera_width) * screen_width)
        cursor_y = int((palm_y / camera_height) * screen_height)
        
        # Move cursor smoothly
        try:
            pyautogui.moveTo(cursor_x, cursor_y, duration=0.1)
        except:
            pass
    
    def _handle_click(self):
        """Handle click gesture"""
        if self.emergency_stop:
            return
        
        logger.info("👆 Click gesture detected")
        try:
            pyautogui.click()
        except:
            pass
    
    def _handle_scroll(self, data: Dict[str, Any]):
        """Handle scroll gesture"""
        if self.emergency_stop:
            return
        
        # Scroll based on hand position
        # Simple implementation - scroll up/down based on Y position
        palm_y = data["palm_pos"][1]
        
        if palm_y < 240:  # Upper half - scroll up
            pyautogui.scroll(5)
        else:  # Lower half - scroll down
            pyautogui.scroll(-5)
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status of all systems"""
        return {
            "running": self.running,
            "activated": self.activated,
            "emergency_stop": self.emergency_stop,
            "wake_word_available": self.wake_word_detector and self.wake_word_detector.is_available() if self.wake_word_detector else False,
            "gesture_available": self.gesture_detector and self.gesture_detector.is_available() if self.gesture_detector else False,
            "voice_available": self.voice_system and self.voice_system.is_available() if self.voice_system else False,
            "last_gesture": self.last_gesture
        }


if __name__ == "__main__":
    print("This module should be imported by app.py, not run directly.")
