"""
Zoom UI Profile
Detection patterns and strategies for Zoom
"""

import logging
from typing import Dict, Optional
import numpy as np

logger = logging.getLogger(__name__)


class ZoomProfile:
    """
    Zoom-specific UI detection
    """
    
    NAME = "zoom"
    
    # Color profiles (BGR format for OpenCV)
    COLORS = {
        'blue_primary': ([200, 150, 45], [255, 180, 80]),  # Zoom blue
        'green_active': ([100, 200, 0], [150, 255, 50]),
        'red_record': ([0, 0, 200], [30, 30, 255]),
    }
    
    # UI Layout expectations
    LAYOUT = {
        'controls_position': 'bottom',
        'gallery_position': 'center',
        'chat_position': 'right-panel',
        'participants_position': 'right-panel',
    }
    
    # Size expectations (pixels)
    SIZES = {
        'control_bar_height': 90,
        'side_panel_width': 300,
    }
    
    # Text patterns
    PATTERNS = {
        'meeting_controls': [
            'Mute',
            'Stop Video',
            'Security',
            'Participants',
            'Chat',
            'Share Screen',
            'Record',
            'Reactions',
            'End Meeting'
        ],
        'chat_input': [
            'Type message here',
            'Send a message',
            'Chat'
        ],
        'meeting_id': [
            'Meeting ID',
            'Personal Meeting ID',
            'PMI'
        ]
    }
    
    @staticmethod
    def find_chat_button(screenshot, screen_size):
        """Find Zoom chat button"""
        import pytesseract
        
        height = screenshot.shape[0]
        bottom_section = screenshot[int(height * 0.85):, :]
        
        text = pytesseract.image_to_string(bottom_section)
        
        if 'Chat' in text or 'chat' in text:
            return True
        return False
    
    @staticmethod
    def find_mute_button(screenshot, screen_size):
        """Find mute button"""
        import pytesseract
        
        height = screenshot.shape[0]
        bottom_section = screenshot[int(height * 0.85):, :]
        
        text = pytesseract.image_to_string(bottom_section)
        
        if 'Mute' in text or 'Unmute' in text:
            return True
        return False
    
    @staticmethod
    def in_meeting(screenshot, screen_size):
        """Check if in active meeting"""
        import pytesseract
        
        text = pytesseract.image_to_string(screenshot)
        
        # Check for meeting controls
        control_count = sum(1 for pattern in ZoomProfile.PATTERNS['meeting_controls'] if pattern in text)
        
        return control_count >= 3  # If we see at least 3 controls, we're in a meeting


# Export
profile = ZoomProfile
