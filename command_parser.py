"""
Command Parser
Validates and parses JSON commands from LLM
"""

import json
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class CommandParser:
    """Parses and validates JSON commands"""
    
    VALID_ACTIONS = [
        "open_app",
        "send_message",
        "wait",
        "confirm",
        "chat",
        "search_files",
        "open_folder",
        "adjust_volume",
        "screenshot",
        "close_app",
        "list_windows",
        "switch_window",
        "add_contact",
        "remember_contact",
        "error"
    ]
    
    @staticmethod
    def parse(json_string: str) -> Optional[Dict]:
        """Parse JSON string into command dict"""
        try:
            command = json.loads(json_string)
            
            # Validate structure
            if not isinstance(command, dict):
                logger.error("Command is not a dict")
                return None
            
            if "action" not in command:
                logger.error("Command missing 'action' field")
                return None
            
            # Validate action
            action = command["action"]
            if action not in CommandParser.VALID_ACTIONS:
                logger.warning(f"Unknown action: {action}")
            
            logger.info(f"Parsed command: {action}")
            return command
        
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON: {e}")
            logger.error(f"Received: {json_string[:100]}")
            return None
        except Exception as e:
            logger.error(f"Parse error: {e}")
            return None
    
    @staticmethod
    def validate_open_app(command: Dict) -> bool:
        """Validate open_app command"""
        return "app_name" in command
    
    @staticmethod
    def validate_send_message(command: Dict) -> bool:
        """Validate send_message command"""
        required = ["platform", "contact_name", "message"]
        return all(field in command for field in required)
    
    @staticmethod
    def validate_wait(command: Dict) -> bool:
        """Validate wait command"""
        return "seconds" in command and isinstance(command["seconds"], (int, float))
    
    @staticmethod
    def validate_chat(command: Dict) -> bool:
        """Validate chat command"""
        return "response" in command
    
    @staticmethod
    def is_dangerous(command: Dict) -> bool:
        """Check if command requires confirmation"""
        import config
        return command.get("action") in config.DANGEROUS_ACTIONS
