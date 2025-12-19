"""
JARVIS - Advanced AI Assistant
Main Entry Point with Modern Professional UI
"""

import logging
from typing import Dict

# Use GUI
logger = logging.getLogger(__name__)
from gui_futuristic import FuturisticGUI as ChatGUI
logger.info("Using Futuristic GUI")

from llm_client import LLMClient
from command_parser import CommandParser
from executor_enhanced import EnhancedExecutor
from memory_system import MemorySystem
from file_reader import FileReader
from message_learner import MessageLearner
from auto_responder import AutoResponder
from message_monitor import MessageMonitor
import config

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('assistant.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Import advanced voice system (no PyAudio required)
try:
    from voice_system_advanced import get_voice_system, VOICE_AVAILABLE
    voice_system = get_voice_system() if VOICE_AVAILABLE else None
    if VOICE_AVAILABLE:
        logger.info("✓ Advanced voice system enabled (microphone + TTS, no PyAudio)")
    else:
        logger.info("⚠️ Voice system not available - voice button hidden")
except Exception as e:
    logger.warning(f"Voice system initialization failed: {e}")
    VOICE_AVAILABLE = False
    voice_system = None


class AIAssistant:
    """JARVIS - Main AI Assistant controller"""
    
    def __init__(self):
        logger.info("Initializing JARVIS AI Assistant...")
        
        # Initialize memory system
        self.memory = MemorySystem()
        logger.info(f"Memory loaded: {self.memory.memory['usage_stats']['total_commands']} commands recorded")
        
        # Initialize components with memory
        self.llm = LLMClient(memory_system=self.memory)
        self.parser = CommandParser()
        self.executor = EnhancedExecutor(memory_system=self.memory)
        self.file_reader = FileReader()
        self.message_learner = MessageLearner()
        self.auto_responder = AutoResponder(self.message_learner, self.llm)
        self.message_monitor = None  # Initialize after executor
        self.gui = ChatGUI(on_message_callback=self.handle_message)
        
        # Setup voice if available
        if VOICE_AVAILABLE and voice_system:
            self.gui.set_voice_callback(self.handle_voice_input)
            logger.info("✓ Voice button enabled in GUI")
        else:
            # Hide voice button if not available
            try:
                if hasattr(self.gui, 'voice_button'):
                    self.gui.voice_button.pack_forget()
                logger.info("ℹ️ Voice button hidden (system not available)")
            except Exception as e:
                logger.debug(f"Could not hide voice button: {e}")
        
        # Initialize message monitor
        self.message_monitor = MessageMonitor(
            self.auto_responder,
            self.executor,
            callback=self.handle_monitor_event
        )
        
        # Initialize task planner
        try:
            from task_planner import task_planner
            self.task_planner = task_planner
            logger.info("✓ Task planner loaded - intelligent task planning enabled")
        except ImportError:
            self.task_planner = None
            logger.warning("Task planner not available")
        
        # Show memory stats
        stats = self.memory.get_stats()
        learning_stats = self.message_learner.get_stats()
        
        if stats['total_commands'] > 0:
            welcome_msg = f"Welcome back! {stats['total_commands']} commands in memory. {stats['total_contacts']} contacts saved."
            
            if learning_stats['total_messages'] > 0:
                welcome_msg += f"\n📚 Learned from {learning_stats['total_messages']} messages."
                if learning_stats['has_style_data']:
                    welcome_msg += " Auto-reply ready! Say 'enable auto reply' to activate."
            
            self.gui.add_message("SYSTEM", welcome_msg, "system")
        
        # Setup safety confirmations
        try:
            from system_controller import system_controller
            system_controller.set_confirmation_callback(self.gui.confirm_action)
            logger.info("✓ Safety confirmations enabled")
        except Exception as e:
            logger.warning(f"Could not setup safety confirmations: {e}")
        
        # Initialize multimodal live system
        try:
            from multimodal_live import MultimodalLiveSystem
            self.multimodal = MultimodalLiveSystem(self)
            logger.info("✓ Multimodal live system ready")
        except Exception as e:
            logger.warning(f"Multimodal system not available: {e}")
            self.multimodal = None
        
        logger.info("JARVIS AI Assistant initialized successfully")
    
    def handle_message(self, user_message: str):
        """Handle incoming message from user"""
        try:
            # Check for auto-reply commands
            lower_msg = user_message.lower()
            
            if "enable auto reply" in lower_msg or "turn on auto reply" in lower_msg:
                if self.auto_responder.enable():
                    stats = self.message_learner.get_stats()
                    self.gui.add_message(
                        "SYSTEM",
                        f"✅ Auto-reply ENABLED\n"
                        f"Learned from {stats['total_messages']} messages\n"
                        f"Contacts: {stats['contacts']}\n"
                        f"Avg length: {stats['avg_length']} chars\n\n"
                        f"I will now respond to messages in your style!",
                        "system"
                    )
                else:
                    self.gui.add_message(
                        "SYSTEM",
                        "⚠️ Not enough data for auto-reply.\n"
                        "Send at least 5 messages first so I can learn your style.",
                        "system"
                    )
                return
            
            if "disable auto reply" in lower_msg or "turn off auto reply" in lower_msg:
                self.auto_responder.disable()
                self.gui.add_message("SYSTEM", "❌ Auto-reply DISABLED", "system")
                return
            
            # Multimodal live mode commands
            if ("enable live mode" in lower_msg or "start live mode" in lower_msg or 
                "activate multimodal" in lower_msg):
                if self.multimodal:
                    self.multimodal.start()
                    status = self.multimodal.get_status()
                    msg = "🚀 LIVE MODE ACTIVATED\n\n"
                    msg += f"✓ Wake word: {'Available' if status['wake_word_available'] else 'Not available'}\n"
                    msg += f"✓ Gestures: {'Available' if status['gesture_available'] else 'Not available'}\n"
                    msg += f"✓ Voice: {'Available' if status['voice_available'] else 'Not available'}\n\n"
                    msg += "Say 'Jarvis' to activate voice control\n"
                    msg += "Use hand gestures anytime (fist for 3s = emergency stop)"
                    self.gui.add_message("SYSTEM", msg, "system")
                else:
                    self.gui.add_message("SYSTEM", "⚠️ Multimodal system not available", "error")
                return
            
            if ("disable live mode" in lower_msg or "stop live mode" in lower_msg or
                "deactivate multimodal" in lower_msg):
                if self.multimodal:
                    self.multimodal.stop()
                    self.gui.add_message("SYSTEM", "✓ Live mode stopped", "system")
                else:
                    self.gui.add_message("SYSTEM", "⚠️ Multimodal system not available", "error")
                return
            
            if "live mode status" in lower_msg or "multimodal status" in lower_msg:
                if self.multimodal:
                    status = self.multimodal.get_status()
                    msg = "📊 Live Mode Status:\n"
                    msg += f"  • Running: {'✅ Yes' if status['running'] else '❌ No'}\n"
                    msg += f"  • Activated: {'✅ Yes' if status['activated'] else '❌ No'}\n"
                    msg += f"  • Emergency Stop: {'🚨 YES' if status['emergency_stop'] else '✅ No'}\n"
                    msg += f"  • Wake Word: {'✅' if status['wake_word_available'] else '❌'}\n"
                    msg += f"  • Gestures: {'✅' if status['gesture_available'] else '❌'}\n"
                    msg += f"  • Voice: {'✅' if status['voice_available'] else '❌'}\n"
                    msg += f"  • Last Gesture: {status['last_gesture']}"
                    self.gui.add_message("SYSTEM", msg, "system")
                else:
                    self.gui.add_message("SYSTEM", "⚠️ Multimodal system not available", "error")
                return
            
            if "auto reply status" in lower_msg or "check auto reply" in lower_msg:
                status = self.auto_responder.get_status()
                msg = f"📊 Auto-Reply Status:\n"
                msg += f"  • Enabled: {'✅ Yes' if status['enabled'] else '❌ No'}\n"
                msg += f"  • Ready: {'✅ Yes' if status['ready'] else '❌ No'}\n"
                msg += f"  • Messages learned: {status['messages_learned']}\n"
                msg += f"  • Contacts: {status['contacts']}\n"
                msg += f"  • Avg message length: {status['avg_message_length']} chars"
                self.gui.add_message("SYSTEM", msg, "system")
                return
            
            if "test auto reply" in lower_msg or "show my style" in lower_msg:
                if not self.message_learner.can_auto_reply():
                    self.gui.add_message("SYSTEM", "⚠️ Not enough messages to test. Send at least 5 messages first.", "system")
                    return
                
                test_reply = self.auto_responder.generate_reply(
                    "Hey! How are you doing?",
                    "TestContact",
                    "messenger"
                )
                
                if test_reply:
                    self.gui.add_message("SYSTEM", f"🧪 Test Reply (in your style):\n\n{test_reply}", "system")
                else:
                    self.gui.add_message("SYSTEM", "❌ Could not generate test reply", "error")
                return
            
            if "start monitoring" in lower_msg or "start watching" in lower_msg:
                if self.message_monitor.start_monitoring():
                    self.gui.add_message(
                        "SYSTEM",
                        "👁️ Monitoring STARTED\n"
                        "Watching for incoming messages...\n"
                        "Will auto-reply in your style!",
                        "system"
                    )
                else:
                    self.gui.add_message("SYSTEM", "⚠️ Enable auto-reply first", "system")
                return
            
            if "stop monitoring" in lower_msg or "stop watching" in lower_msg:
                self.message_monitor.stop_monitoring()
                self.gui.add_message("SYSTEM", "⏸️ Monitoring STOPPED", "system")
                return
            
            # Update status
            self.gui.update_status("Thinking...", "#ffaa00")
            
            # Check for attached files
            attached_files = self.gui.get_attached_files()
            full_message = user_message
            
            if attached_files:
                self.gui.update_status("Reading files...", "#ffaa00")
                file_contents = []
                
                for file_path in attached_files:
                    file_info = self.file_reader.read_file(file_path)
                    
                    if file_info['success']:
                        # Add file content to message
                        file_contents.append(
                            f"\n\n--- File: {file_info['name']} ---\n"
                            f"{file_info['content'][:5000]}"  # Limit to 5000 chars per file
                        )
                        
                        if len(file_info['content']) > 5000:
                            file_contents.append("\n[Content truncated...]")
                    else:
                        self.gui.add_message("System", f"❌ Error reading {file_path}: {file_info['error']}", "error")
                
                if file_contents:
                    full_message = user_message + "\n\n[Attached files:]" + "".join(file_contents)
                    self.gui.add_message("System", f"Read {len(attached_files)} file(s)", "system")
                
                # Clear attached files after reading
                self.gui.clear_attached_files()
            
            # Get LLM response
            self.gui.update_status("Thinking...", "#ffaa00")
            json_response = self.llm.chat(full_message)
            
            # Parse command
            command = self.parser.parse(json_response)
            
            if command is None:
                # Failed to parse - show raw response
                self.gui.add_message("AI", json_response, "error")
                self.gui.update_status("Parse Error", "#ff4444")
                return
            
            # Check if dangerous action
            if config.REQUIRE_CONFIRMATION and self.parser.is_dangerous(command):
                action = command.get("action")
                message = self._format_confirmation(command)
                
                if not self.gui.confirm_action(message):
                    self.gui.add_message("System", "Action cancelled by user", "system")
                    self.gui.update_status("Ready", "#00ff00")
                    return
            
            # Execute command
            result = self.executor.execute(command, gui=self.gui)
            
            # Check if stopped
            if self.gui.is_stop_requested():
                self.gui.add_message("SYSTEM", "⚠️ Task was stopped by user", "system")
                self.gui.task_completed()
                self.gui.update_status("Stopped", "#ff8800")
                return
            
            # Learn from sent messages
            if result.get("success") and command.get("action") == "send_message":
                self.message_learner.learn_from_message(
                    message=command.get("message", ""),
                    contact=command.get("contact_name", "unknown"),
                    platform=command.get("platform", "unknown"),
                    is_user=True
                )
                logger.info("Learned from sent message")
            
            # Display result
            if result.get("success"):
                # Display the message (already formatted nicely)
                self.gui.add_message("AI", result.get("message", "Done"), "ai")
                self.gui.update_status("Ready", "#00ff00")
            else:
                error_msg = result.get("message", "Failed")
                self.gui.add_message("Error", error_msg, "error")
                
                # Show suggestions if available
                suggestions = result.get("suggestions", [])
                if suggestions:
                    suggestion_text = "\n💡 Suggestions:\n" + "\n".join(f"  • {s}" for s in suggestions)
                    self.gui.add_message("SYSTEM", suggestion_text, "system")
                
                self.gui.update_status("Error", "#ff4444")
            
            # Mark task as completed
            self.gui.task_completed()
        
        except Exception as e:
            logger.error(f"Message handling error: {e}")
            self.gui.task_completed()
            self.gui.add_message("Error", str(e), "error")
            self.gui.update_status("Error", "#ff4444")
    
    def handle_voice_input(self):
        """Handle voice input with new voice system"""
        if not voice_system:
            self.gui.add_message("SYSTEM", "❌ Voice system not available", "error")
            return
        
        self.gui.add_message("SYSTEM", "🎤 Listening... (speak now)", "system")
        self.gui.update_status("Listening", "#ffaa00")
        
        try:
            text = voice_system.listen_once(timeout=5)
            
            if text:
                self.gui.add_message("YOU (voice)", text, "user")
                # Speak confirmation
                if voice_system.tts_available:
                    voice_system.speak("Understood")
                # Process command
                self.handle_message(text)
            else:
                self.gui.add_message("SYSTEM", "⚠️ No speech detected", "system")
                self.gui.update_status("Ready", "#00ff00")
        except Exception as e:
            logger.error(f"Voice error: {e}")
            self.gui.add_message("SYSTEM", f"❌ Voice error: {e}", "error")
            self.gui.update_status("Ready", "#00ff00")
    
    def handle_monitor_event(self, event_type: str, data):
        """Handle events from message monitor"""
        try:
            if event_type == "incoming_message":
                contact = data.get('contact', 'Unknown')
                message = data.get('message', '')
                self.gui.add_message(
                    f"📨 {contact}",
                    f"Incoming: {message[:100]}...",
                    "system"
                )
            
            elif event_type == "generated_reply":
                contact = data.get('contact', 'Unknown')
                reply = data.get('reply', '')
                self.gui.add_message(
                    "🤖 Auto-Reply",
                    f"To {contact}: {reply}",
                    "assistant"
                )
            
            elif event_type == "reply_sent":
                self.gui.add_message("SYSTEM", f"✓ Sent to {data}", "system")
        
        except Exception as e:
            logger.error(f"Monitor event error: {e}")
    
    def _format_confirmation(self, command: Dict) -> str:
        """Format detailed confirmation message"""
        action = command.get("action")
        
        if action == "send_message":
            platform = command.get('platform', 'unknown')
            contact = command.get('contact_name', 'unknown')
            message = command.get('message', '')
            
            # Check if contact is an alias
            resolved = ""
            if self.memory:
                real_name = self.memory.resolve_contact(contact)
                if real_name and real_name != contact:
                    resolved = f"\n(Resolved from alias: {contact})"
                    contact = real_name
            
            return (
                f"🎯 SEND MESSAGE CONFIRMATION (Vision-Guided)\n\n"
                f"Platform: {platform.upper()}\n"
                f"Contact: {contact}{resolved}\n"
                f"Message: \"{message}\"\n\n"
                f"This will open {platform} and send the message.\n"
                f"Continue?"
            )
        elif action == "close_app":
            app_name = command.get('app_name', 'unknown')
            return (
                f"⚠️ CLOSE APPLICATION\n\n"
                f"Close: {app_name}\n\n"
                f"This will terminate the application.\n"
                f"Continue?"
            )
        elif action == "run_command":
            cmd = command.get('command', 'unknown')
            return (
                f"⚠️ SYSTEM COMMAND\n\n"
                f"Execute: {cmd}\n\n"
                f"This will run a system command.\n"
                f"Continue?"
            )
        else:
            return f"Execute action: {action}?\n\nContinue?"
    
    def run(self):
        """Start JARVIS"""
        logger.info("Starting JARVIS AI Assistant GUI...")
        self.gui.run()


if __name__ == "__main__":
    try:
        print("=" * 60)
        print("⚡ JARVIS - Advanced AI Assistant")
        print("=" * 60)
        assistant = AIAssistant()
        assistant.run()
    except KeyboardInterrupt:
        logger.info("JARVIS stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
