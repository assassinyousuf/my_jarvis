"""
Discord UI Profile
Detection patterns and strategies for Discord
"""

import logging
from typing import Dict, Optional
import numpy as np

logger = logging.getLogger(__name__)


class DiscordProfile:
    """
    Discord-specific UI detection
    """
    
    NAME = "discord"
    
    # Color profiles (BGR format for OpenCV)
    COLORS = {
        'blurple': ([210, 120, 70], [255, 160, 100]),  # Discord blurple
        'message_input_dark': ([54, 54, 54], [60, 60, 60]),
        'send_button': ([210, 120, 70], [255, 160, 100]),
    }
    
    # UI Layout expectations
    LAYOUT = {
        'message_input_position': 'bottom',
        'channel_list_position': 'left',
        'members_list_position': 'right',
        'chat_position': 'center',
    }
    
    # Size expectations (pixels)
    SIZES = {
        'message_input_height': 44,
        'channel_sidebar_width': 240,
        'members_sidebar_width': 240,
    }
    
    # Text patterns
    PATTERNS = {
        'message_input': [
            'Message',
            'Message @',
            'Message #'
        ],
        'channel_types': [
            'TEXT CHANNELS',
            'VOICE CHANNELS',
            'STAGE CHANNELS'
        ],
        'dm_button': [
            'Direct Messages',
            'Friends'
        ]
    }
    
    @staticmethod
    def find_message_input(screenshot, screen_size):
        """Find Discord message input at bottom"""
        import pytesseract
        
        # Check bottom portion of screen
        height = screenshot.shape[0]
        bottom_section = screenshot[int(height * 0.85):, :]
        
        text = pytesseract.image_to_string(bottom_section)
        
        for pattern in DiscordProfile.PATTERNS['message_input']:
            if pattern in text:
                return True
        return False
    
    @staticmethod
    def find_channel_by_name(screenshot, channel_name):
        """Find specific channel by name"""
        import pytesseract
        
        # Check left sidebar
        width = screenshot.shape[1]
        left_section = screenshot[:, :int(width * 0.2)]
        
        text = pytesseract.image_to_string(left_section)
        
        if channel_name.lower() in text.lower():
            return True
        return False


# Export
profile = DiscordProfile
