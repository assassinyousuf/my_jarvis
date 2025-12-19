"""
Teams UI Profile
Detection patterns and strategies for Microsoft Teams
"""

import logging
from typing import Dict, Optional
import numpy as np

logger = logging.getLogger(__name__)


class TeamsProfile:
    """
    Microsoft Teams-specific UI detection
    """
    
    NAME = "teams"
    ALIASES = ["microsoft teams", "ms teams"]
    
    # Color profiles (BGR format for OpenCV)
    COLORS = {
        'purple_primary': ([150, 70, 90], [180, 100, 120]),  # Teams purple
        'blue_accent': ([200, 100, 0], [255, 150, 50]),
        'white_bg': ([240, 240, 240], [255, 255, 255]),
    }
    
    # UI Layout expectations
    LAYOUT = {
        'message_input_position': 'bottom',
        'sidebar_position': 'left',
        'chat_position': 'center',
        'calendar_position': 'main-area',
    }
    
    # Size expectations (pixels)
    SIZES = {
        'message_input_height': 96,
        'sidebar_width': 68,
        'chat_width': 320,
    }
    
    # Text patterns
    PATTERNS = {
        'message_placeholder': [
            'Type a message',
            'Type a new message',
            'Start a new conversation'
        ],
        'send_button': [
            'Send',
            'Send message'
        ],
        'meeting_button': [
            'Meet now',
            'New meeting',
            'Schedule meeting'
        ],
        'call_button': [
            'Call',
            'Start call',
            'Audio call',
            'Video call'
        ]
    }
    
    @staticmethod
    def find_message_input(screenshot, screen_size):
        """Find Teams message input"""
        import pytesseract
        
        height = screenshot.shape[0]
        bottom_section = screenshot[int(height * 0.85):, :]
        
        text = pytesseract.image_to_string(bottom_section)
        
        for pattern in TeamsProfile.PATTERNS['message_placeholder']:
            if pattern in text:
                return True
        return False
    
    @staticmethod
    def find_chat_by_name(screenshot, chat_name):
        """Find specific chat by name"""
        import pytesseract
        
        text = pytesseract.image_to_string(screenshot)
        
        if chat_name.lower() in text.lower():
            return True
        return False


# Export
profile = TeamsProfile
