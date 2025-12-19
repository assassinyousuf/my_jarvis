"""
Twitter/X UI Profile
Detection patterns and strategies for Twitter/X
"""

import logging
from typing import Dict, Optional
import numpy as np

logger = logging.getLogger(__name__)


class TwitterProfile:
    """
    Twitter/X-specific UI detection
    """
    
    NAME = "twitter"
    ALIASES = ["x", "x.com"]
    
    # Color profiles (BGR format for OpenCV)
    COLORS = {
        'blue_primary': ([200, 150, 0], [255, 200, 50]),  # Twitter blue
        'tweet_button': ([200, 150, 0], [255, 200, 50]),
        'dm_button': ([200, 150, 0], [255, 200, 50]),
    }
    
    # UI Layout expectations
    LAYOUT = {
        'compose_position': 'center-modal',
        'dm_position': 'right-panel',
        'search_position': 'top-right',
        'tweet_input_position': 'modal-center',
    }
    
    # Size expectations (pixels)
    SIZES = {
        'compose_modal_width': 600,
        'compose_modal_height': 300,
        'tweet_max_chars': 280,
    }
    
    # Text patterns
    PATTERNS = {
        'compose_tweet': [
            'What is happening',
            'What\'s happening',
            'Tweet',
            'Post'
        ],
        'send_tweet': [
            'Tweet',
            'Post',
            'Reply'
        ],
        'dm_button': [
            'Messages',
            'Direct messages',
            'DMs'
        ]
    }
    
    @staticmethod
    def find_compose_area(screenshot, screen_size):
        """Find Twitter compose area"""
        # Look for "What's happening" text
        import pytesseract
        text = pytesseract.image_to_string(screenshot)
        
        if any(pattern in text for pattern in TwitterProfile.PATTERNS['compose_tweet']):
            # Compose modal is likely visible
            return True
        return False
    
    @staticmethod
    def find_dm_button(screenshot, screen_size):
        """Find DM/Messages button"""
        import pytesseract
        text = pytesseract.image_to_string(screenshot)
        
        for pattern in TwitterProfile.PATTERNS['dm_button']:
            if pattern in text:
                return True
        return False


# Export
profile = TwitterProfile
