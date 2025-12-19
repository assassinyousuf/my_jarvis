"""
WhatsApp Web UI Profile
Detection patterns for WhatsApp Web interface
"""

import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class WhatsAppProfile:
    """WhatsApp Web-specific UI detection"""
    
    NAME = "whatsapp"
    
    # Common text patterns
    TEXT_PATTERNS = {
        'search': ['Search or start new chat', 'Search', 'Type to search'],
        'message_input': ['Type a message', 'Message'],
        'send': ['Send', '➤'],
        'new_chat': ['New chat', '+'],
    }
    
    @staticmethod
    def get_workflow(action_type: str) -> list:
        """Get workflow steps for WhatsApp actions"""
        workflows = {
            'send_message': [
                'Click search box at top',
                'Type contact name',
                'Wait 2 seconds for results',
                'Press Down arrow to select first contact',
                'Press Enter to open chat',
                'Type message in bottom input',
                'Press Enter to send',
            ],
        }
        return workflows.get(action_type, [])


class InstagramProfile:
    """Instagram Web-specific UI detection"""
    
    NAME = "instagram"
    
    TEXT_PATTERNS = {
        'search': ['Search', '🔍'],
        'message': ['Message', 'Send message'],
        'direct': ['Direct', 'Messages'],
        'new_message': ['New message', 'Send message'],
    }
    
    @staticmethod
    def get_workflow(action_type: str) -> list:
        workflows = {
            'send_dm': [
                'Click Direct messages icon (top right)',
                'Click New message button',
                'Type username in search',
                'Select user from results',
                'Type message',
                'Click Send',
            ],
        }
        return workflows.get(action_type, [])


class LinkedInProfile:
    """LinkedIn Web-specific UI detection"""
    
    NAME = "linkedin"
    
    TEXT_PATTERNS = {
        'messaging': ['Messaging', 'Messages'],
        'compose': ['Compose', 'New message'],
        'search_people': ['Search', 'Search for people'],
    }
    
    @staticmethod
    def get_workflow(action_type: str) -> list:
        workflows = {
            'send_message': [
                'Click Messaging icon',
                'Click Compose message',
                'Type recipient name',
                'Select from dropdown',
                'Type message',
                'Click Send',
            ],
        }
        return workflows.get(action_type, [])


class TwitterProfile:
    """Twitter/X Web-specific UI detection"""
    
    NAME = "twitter"
    
    TEXT_PATTERNS = {
        'compose': ['Post', 'Tweet', 'What is happening?!'],
        'dm': ['Messages', 'Direct messages'],
        'new_message': ['New message'],
    }
    
    @staticmethod
    def get_workflow(action_type: str) -> list:
        workflows = {
            'post_tweet': [
                'Click What is happening (compose box)',
                'Type tweet text',
                'Click Post button',
            ],
            'send_dm': [
                'Click Messages',
                'Click New message',
                'Search for user',
                'Select user',
                'Type message',
                'Press Enter to send',
            ],
        }
        return workflows.get(action_type, [])


class DiscordProfile:
    """Discord Web-specific UI detection"""
    
    NAME = "discord"
    
    TEXT_PATTERNS = {
        'message_input': ['Message', 'Message #'],
        'search': ['Find or start a conversation'],
    }


class SlackProfile:
    """Slack Web-specific UI detection"""
    
    NAME = "slack"
    
    TEXT_PATTERNS = {
        'message_input': ['Message', 'Jot something down'],
        'dm': ['Direct messages', 'DMs'],
        'new_message': ['New message', '+'],
    }


# Export all profiles
__all__ = [
    'WhatsAppProfile',
    'InstagramProfile', 
    'LinkedInProfile',
    'TwitterProfile',
    'DiscordProfile',
    'SlackProfile'
]
