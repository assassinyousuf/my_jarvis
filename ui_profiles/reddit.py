"""
Reddit UI Profile
Detection patterns and strategies for Reddit
"""

import logging
from typing import Dict, Optional
import numpy as np

logger = logging.getLogger(__name__)


class RedditProfile:
    """
    Reddit-specific UI detection
    """
    
    NAME = "reddit"
    
    # Color profiles (BGR format for OpenCV)
    COLORS = {
        'orange_primary': ([0, 69, 255], [10, 100, 255]),  # Reddit orange
        'upvote_orange': ([0, 69, 255], [10, 100, 255]),
        'create_post_blue': ([200, 100, 0], [255, 150, 50]),
    }
    
    # UI Layout expectations
    LAYOUT = {
        'create_post_position': 'center-top',
        'comment_position': 'below-post',
        'search_position': 'top-center',
    }
    
    # Size expectations (pixels)
    SIZES = {
        'post_box_width': 800,
        'post_box_height': 400,
    }
    
    # Text patterns
    PATTERNS = {
        'create_post': [
            'Create Post',
            'Create a post',
            'Submit',
            'Post'
        ],
        'comment': [
            'Add a comment',
            'Comment',
            'Reply'
        ],
        'search': [
            'Search Reddit',
            'Search'
        ]
    }
    
    @staticmethod
    def find_create_post_button(screenshot, screen_size):
        """Find create post button"""
        import pytesseract
        text = pytesseract.image_to_string(screenshot)
        
        for pattern in RedditProfile.PATTERNS['create_post']:
            if pattern in text:
                return True
        return False
    
    @staticmethod
    def find_comment_box(screenshot, screen_size):
        """Find comment input box"""
        import pytesseract
        text = pytesseract.image_to_string(screenshot)
        
        for pattern in RedditProfile.PATTERNS['comment']:
            if pattern in text:
                return True
        return False


# Export
profile = RedditProfile
