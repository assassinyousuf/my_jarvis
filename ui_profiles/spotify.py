"""
Spotify UI Profile
Detection patterns and strategies for Spotify
"""

import logging
from typing import Dict, Optional
import numpy as np

logger = logging.getLogger(__name__)


class SpotifyProfile:
    """
    Spotify-specific UI detection
    """
    
    NAME = "spotify"
    
    # Color profiles (BGR format for OpenCV)
    COLORS = {
        'green_primary': ([100, 215, 30], [130, 235, 40]),  # Spotify green
        'black_bg': ([10, 10, 10], [30, 30, 30]),
        'play_button': ([100, 215, 30], [130, 235, 40]),
    }
    
    # UI Layout expectations
    LAYOUT = {
        'sidebar_position': 'left',
        'player_position': 'bottom',
        'main_content_position': 'center',
        'search_position': 'top',
    }
    
    # Size expectations (pixels)
    SIZES = {
        'sidebar_width': 240,
        'player_height': 90,
    }
    
    # Text patterns
    PATTERNS = {
        'search': [
            'Search',
            'What do you want to listen to?',
            'Search for songs'
        ],
        'play': [
            'Play',
            'PLAY',
            'Resume'
        ],
        'pause': [
            'Pause',
            'PAUSE'
        ],
        'navigation': [
            'Home',
            'Search',
            'Your Library',
            'Create Playlist',
            'Liked Songs'
        ]
    }
    
    @staticmethod
    def find_search_bar(screenshot, screen_size):
        """Find Spotify search bar"""
        import pytesseract
        
        height = screenshot.shape[0]
        top_section = screenshot[:int(height * 0.15), :]
        
        text = pytesseract.image_to_string(top_section)
        
        for pattern in SpotifyProfile.PATTERNS['search']:
            if pattern in text:
                return True
        return False
    
    @staticmethod
    def find_play_button(screenshot, screen_size):
        """Find play button in player"""
        import pytesseract
        
        height = screenshot.shape[0]
        bottom_section = screenshot[int(height * 0.85):, :]
        
        text = pytesseract.image_to_string(bottom_section)
        
        for pattern in SpotifyProfile.PATTERNS['play']:
            if pattern in text:
                return True
        return False


# Export
profile = SpotifyProfile
