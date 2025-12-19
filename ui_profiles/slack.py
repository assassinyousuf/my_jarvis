"""
Slack UI Profile
Detection patterns and strategies for Slack
"""

import logging
from typing import Dict, Optional
import numpy as np

logger = logging.getLogger(__name__)


class SlackProfile:
    """
    Slack-specific UI detection
    """
    
    NAME = "slack"
    
    # Color profiles (BGR format for OpenCV)
    COLORS = {
        'aubergine': ([75, 28, 74], [90, 40, 90]),  # Slack aubergine
        'green_active': ([100, 200, 0], [150, 255, 50]),
        'message_input_bg': ([240, 240, 240], [255, 255, 255]),
    }
    
    # UI Layout expectations
    LAYOUT = {
        'message_input_position': 'bottom',
        'sidebar_position': 'left',
        'channel_list_position': 'left-sidebar',
        'threads_position': 'right-panel',
    }
    
    # Size expectations (pixels)
    SIZES = {
        'message_input_height': 100,
        'sidebar_width': 260,
    }
    
    # Text patterns
    PATTERNS = {
        'message_placeholder': [
            'Message',
            'Jot something down',
            'Send a message'
        ],
        'channel_browser': [
            'Channels',
            'Browse channels',
            'Create channel'
        ],
        'dm_section': [
            'Direct messages',
            'DMs'
        ],
        'send_button': [
            'Send',
            'Send now'
        ]
    }
    
    @staticmethod
    def find_message_input(screenshot, screen_size):
        """Find Slack message input"""
        import pytesseract
        
        height = screenshot.shape[0]
        bottom_section = screenshot[int(height * 0.8):, :]
        
        text = pytesseract.image_to_string(bottom_section)
        
        for pattern in SlackProfile.PATTERNS['message_placeholder']:
            if pattern in text:
                return True
        return False
    
    @staticmethod
    def find_channel(screenshot, channel_name):
        """Find specific Slack channel"""
        import pytesseract
        
        width = screenshot.shape[1]
        left_section = screenshot[:, :int(width * 0.25)]
        
        text = pytesseract.image_to_string(left_section)
        
        if channel_name.lower() in text.lower():
            return True
        return False


# Export
profile = SlackProfile
