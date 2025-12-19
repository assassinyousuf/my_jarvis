"""
OFFLINE PERSONAL AI ASSISTANT
Main Integration Module

This module integrates all components:
- LocalAI (LM Studio)
- Desktop Automation (PyAutoGUI)
- Gmail Automation (Playwright)

User commands are interpreted by the AI and executed with confirmation.
"""

import logging
import re
from datetime import datetime
from typing import Optional, Dict, Any

# Import our modules
from agent import LocalAI
import auto_agent
import email_agent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('actions.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class OfflineAssistant:
    """
    Main assistant class that coordinates all modules.
    """
    
    def __init__(self):
        """Initialize the assistant."""
        self.ai = None
        self.gmail_open = False
        logger.info("=" * 60)
        logger.info("Offline Personal AI Assistant Starting...")
        logger.info("=" * 60)
    
    def start(self) -> bool:
        """
        Start the assistant and connect to LM Studio.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            print("\n🤖 Initializing AI assistant...")
            self.ai = LocalAI()
            
            if not self.ai.is_online():
                print("\n⚠️  WARNING: LM Studio API is not responding.")
                print("Make sure LM Studio is running on http://127.0.0.1:1234")
                response = input("Continue anyway? (y/n): ")
                if response.lower() != 'y':
                    return False
            
            print("\n✓ Assistant ready!")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start assistant: {e}")
            return False
    
    def parse_command(self, user_input: str, ai_response: str) -> Dict[str, Any]:
        """
        Parse AI response to extract commands.
        
        Args:
            user_input: Original user input
            ai_response: AI's response
            
        Returns:
            Dictionary with command type and parameters
        """
        lower_response = ai_response.lower()
        lower_input = user_input.lower()
        
        # Check for email commands
        if any(keyword in lower_input for keyword in ["email", "mail", "gmail"]):
            if "send" in lower_input or "write" in lower_input:
                return {"type": "email", "action": "compose"}
            if "open" in lower_input:
                return {"type": "email", "action": "open"}
        
        # Check for app opening
        if "open" in lower_input:
            # Extract app name
            match = re.search(r"open\s+([a-zA-Z0-9\s]+)", lower_input)
            if match:
                app_name = match.group(1).strip()
                if "gmail" in app_name:
                    return {"type": "email", "action": "open"}
                else:
                    return {"type": "open_app", "app_name": app_name}
        
        # Check for typing command
        if "type" in lower_input:
            match = re.search(r"type\s+[\"'](.+?)[\"']", user_input)
            if match:
                text = match.group(1)
                return {"type": "type_text", "text": text}
        
        # No specific command detected
        return {"type": "none"}
    
    def execute_command(self, command: Dict[str, Any], user_input: str) -> bool:
        """
        Execute a parsed command.
        
        Args:
            command: Parsed command dictionary
            user_input: Original user input
            
        Returns:
            True if command was executed, False otherwise
        """
        cmd_type = command.get("type")
        
        if cmd_type == "email":
            return self.handle_email_command(command, user_input)
        
        elif cmd_type == "open_app":
            app_name = command.get("app_name", "")
            return auto_agent.open_app(app_name, confirm=True)
        
        elif cmd_type == "type_text":
            text = command.get("text", "")
            return auto_agent.type_text(text, confirm=True)
        
        return False
    
    def handle_email_command(self, command: Dict[str, Any], user_input: str) -> bool:
        """
        Handle email-related commands.
        
        Args:
            command: Parsed command dictionary
            user_input: Original user input
            
        Returns:
            True if successful, False otherwise
        """
        action = command.get("action")
        
        if action == "open":
            if email_agent.open_gmail():
                self.gmail_open = True
                return True
            return False
        
        elif action == "compose":
            # Get email details from user
            print("\n📧 Email Composition")
            print("-" * 40)
            
            to = input("To: ").strip()
            if not to:
                print("❌ Recipient required")
                return False
            
            subject = input("Subject: ").strip()
            if not subject:
                print("❌ Subject required")
                return False
            
            print("Body (type 'END' on a new line when done):")
            body_lines = []
            while True:
                line = input()
                if line.strip().upper() == "END":
                    break
                body_lines.append(line)
            body = "\n".join(body_lines)
            
            if not body:
                print("❌ Email body required")
                return False
            
            # Ask AI to improve the email
            print("\n🤖 Would you like AI to improve this email?")
            improve = input("(y/n): ").lower() == 'y'
            
            if improve and self.ai:
                print("\n🤖 AI is improving your email...")
                prompt = f"Improve this email. Keep it professional and concise:\n\nTo: {to}\nSubject: {subject}\n\n{body}"
                improved_body = self.ai.ask(prompt)
                print(f"\n📧 Improved email:\n{improved_body}\n")
                use_improved = input("Use improved version? (y/n): ").lower() == 'y'
                if use_improved:
                    body = improved_body
            
            # Open Gmail if not already open
            if not self.gmail_open:
                print("\n🌐 Opening Gmail...")
                if not email_agent.open_gmail():
                    return False
                self.gmail_open = True
                print("✓ Please log in to Gmail if needed")
                input("Press Enter when ready to compose...")
            
            # Compose email
            return email_agent.write_email(to, subject, body)
        
        return False
    
    def run(self):
        """Main loop for the assistant."""
        print("\n" + "=" * 60)
        print("OFFLINE PERSONAL AI ASSISTANT")
        print("=" * 60)
        print("\nCapabilities:")
        print("  • Chat with local AI (LM Studio)")
        print("  • Open applications")
        print("  • Automate desktop tasks")
        print("  • Compose and send emails via Gmail")
        print("\nCommands:")
        print("  'help' - Show this help")
        print("  'status' - Check system status")
        print("  'exit' or 'quit' - Exit assistant")
        print("\nExamples:")
        print("  • Open Gmail")
        print("  • Write an email to my boss")
        print("  • Open notepad")
        print("  • What's the weather like?")
        print("\n" + "=" * 60 + "\n")
        
        while True:
            try:
                user_input = input("\n🗣️  You: ").strip()
                
                if not user_input:
                    continue
                
                # Handle special commands
                if user_input.lower() in ['exit', 'quit', 'q']:
                    print("\n👋 Goodbye!")
                    logger.info("Assistant shutting down")
                    break
                
                if user_input.lower() == 'help':
                    self.show_help()
                    continue
                
                if user_input.lower() == 'status':
                    self.show_status()
                    continue
                
                # Get AI response
                if self.ai:
                    print("\n🤖 Thinking...")
                    ai_response = self.ai.ask(user_input)
                    print(f"\n🤖 AI: {ai_response}")
                    
                    # Parse and execute commands
                    command = self.parse_command(user_input, ai_response)
                    if command["type"] != "none":
                        print(f"\n⚙️  Executing action...")
                        self.execute_command(command, user_input)
                else:
                    print("\n❌ AI not available. Start LM Studio first.")
                
            except KeyboardInterrupt:
                print("\n\n⚠️  Interrupted. Type 'exit' to quit or continue...")
                continue
            
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                print(f"\n❌ Error: {e}")
    
    def show_help(self):
        """Show help information."""
        print("\n" + "=" * 60)
        print("HELP - Available Commands")
        print("=" * 60)
        print("\n📧 Email Commands:")
        print("  • 'open gmail' - Open Gmail in browser")
        print("  • 'write an email' - Compose a new email")
        print("  • 'send email to [address]' - Compose and send email")
        print("\n🖥️  Desktop Automation:")
        print("  • 'open [app name]' - Open any Windows application")
        print("  • 'type \"text\"' - Type text at cursor position")
        print("\n🤖 AI Interaction:")
        print("  • Ask any question or give any instruction")
        print("  • The AI will respond and suggest actions")
        print("\n⚙️  System:")
        print("  • 'status' - Check system status")
        print("  • 'help' - Show this help")
        print("  • 'exit' - Exit the assistant")
        print("\n💡 Tips:")
        print("  • All risky actions require confirmation")
        print("  • The AI runs completely offline")
        print("  • Logs are saved to actions.log")
        print("=" * 60)
    
    def show_status(self):
        """Show system status."""
        print("\n" + "=" * 60)
        print("SYSTEM STATUS")
        print("=" * 60)
        
        # Check AI
        if self.ai and self.ai.is_online():
            print("✓ AI: Online (LM Studio connected)")
        else:
            print("❌ AI: Offline (LM Studio not responding)")
        
        # Check Gmail
        if self.gmail_open:
            print("✓ Gmail: Open")
        else:
            print("○ Gmail: Not open")
        
        print(f"\n📊 Session started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"📝 Logs: actions.log")
        print("=" * 60)
    
    def cleanup(self):
        """Clean up resources before exit."""
        try:
            if self.gmail_open:
                email_agent.close_gmail()
            logger.info("Cleanup complete")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")


def main():
    """Main entry point."""
    assistant = OfflineAssistant()
    
    try:
        if assistant.start():
            assistant.run()
        else:
            print("\n❌ Failed to start assistant")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"\n❌ Fatal error: {e}")
    
    finally:
        assistant.cleanup()


if __name__ == "__main__":
    main()
