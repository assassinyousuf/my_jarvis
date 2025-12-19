"""
Message Style Learner
Learns user's messaging patterns and style from chat history
"""

import logging
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
from collections import Counter
import re

logger = logging.getLogger(__name__)

class MessageLearner:
    """Learn user's messaging style and patterns"""
    
    def __init__(self, profile_path: str = "message_style_profile.json"):
        self.profile_path = profile_path
        self.profile = self._load_profile()
        logger.info("Message learner initialized")
    
    def _load_profile(self) -> Dict:
        """Load existing style profile"""
        try:
            if Path(self.profile_path).exists():
                with open(self.profile_path, 'r', encoding='utf-8') as f:
                    profile = json.load(f)
                    logger.info(f"Loaded profile with {profile['stats']['total_messages']} messages")
                    return profile
        except Exception as e:
            logger.warning(f"Could not load profile: {e}")
        
        # Default profile
        return {
            "version": "1.0",
            "created": datetime.now().isoformat(),
            "stats": {
                "total_messages": 0,
                "contacts": {},
                "platforms": {}
            },
            "style": {
                "avg_length": 0,
                "common_words": [],
                "common_phrases": [],
                "greeting_style": [],
                "farewell_style": [],
                "uses_emojis": False,
                "emoji_frequency": 0.0,
                "punctuation_style": {},
                "capitalization": "normal",
                "tone": "neutral"
            },
            "patterns": {
                "response_templates": [],
                "question_responses": {},
                "topic_responses": {}
            },
            "messages": []
        }
    
    def learn_from_message(self, message: str, contact: str = "unknown", 
                          platform: str = "unknown", is_user: bool = True):
        """
        Learn from a message
        
        Args:
            message: The message text
            contact: Who the message is to/from
            platform: Platform (messenger, whatsapp, etc)
            is_user: True if this is user's message, False if received
        """
        if not is_user:
            return  # Only learn from user's own messages
        
        try:
            # Store message
            msg_data = {
                "text": message,
                "contact": contact,
                "platform": platform,
                "timestamp": datetime.now().isoformat(),
                "length": len(message)
            }
            
            self.profile["messages"].append(msg_data)
            
            # Update stats
            self.profile["stats"]["total_messages"] += 1
            
            if contact not in self.profile["stats"]["contacts"]:
                self.profile["stats"]["contacts"][contact] = 0
            self.profile["stats"]["contacts"][contact] += 1
            
            if platform not in self.profile["stats"]["platforms"]:
                self.profile["stats"]["platforms"][platform] = 0
            self.profile["stats"]["platforms"][platform] += 1
            
            # Analyze style
            self._analyze_style()
            
            # Save profile
            self._save_profile()
            
            logger.info(f"Learned from message to {contact} ({len(message)} chars)")
        
        except Exception as e:
            logger.error(f"Error learning from message: {e}")
    
    def _analyze_style(self):
        """Analyze messaging style from all messages"""
        if not self.profile["messages"]:
            return
        
        messages = [m["text"] for m in self.profile["messages"]]
        
        # Average length
        lengths = [len(m) for m in messages]
        self.profile["style"]["avg_length"] = sum(lengths) / len(lengths)
        
        # Common words (excluding common stop words)
        stop_words = {'the', 'a', 'an', 'is', 'it', 'to', 'of', 'and', 'in', 'i', 'you', 'we'}
        all_words = []
        for msg in messages:
            words = re.findall(r'\b\w+\b', msg.lower())
            all_words.extend([w for w in words if w not in stop_words and len(w) > 2])
        
        word_counts = Counter(all_words)
        self.profile["style"]["common_words"] = [w for w, c in word_counts.most_common(20)]
        
        # Detect greetings
        greetings = []
        for msg in messages:
            lower = msg.lower()
            if any(g in lower[:20] for g in ['hi', 'hey', 'hello', 'good morning', 'good evening']):
                greetings.append(msg.split('.')[0].split('!')[0].strip()[:50])
        
        if greetings:
            self.profile["style"]["greeting_style"] = list(set(greetings))[:10]
        
        # Detect farewells
        farewells = []
        for msg in messages:
            lower = msg.lower()
            if any(f in lower[-30:] for f in ['bye', 'see you', 'talk later', 'goodbye', 'ttyl']):
                farewells.append(msg.split('.')[-1].strip()[-50:])
        
        if farewells:
            self.profile["style"]["farewell_style"] = list(set(farewells))[:10]
        
        # Emoji usage
        emoji_count = sum(1 for msg in messages if any(c for c in msg if ord(c) > 127))
        self.profile["style"]["uses_emojis"] = emoji_count > len(messages) * 0.1
        self.profile["style"]["emoji_frequency"] = emoji_count / len(messages)
        
        # Capitalization style
        caps_count = sum(1 for msg in messages if msg and msg[0].isupper())
        if caps_count > len(messages) * 0.8:
            self.profile["style"]["capitalization"] = "proper"
        elif caps_count < len(messages) * 0.2:
            self.profile["style"]["capitalization"] = "lowercase"
        else:
            self.profile["style"]["capitalization"] = "mixed"
        
        # Detect common phrases (2-3 word combos)
        phrases = []
        for msg in messages:
            words = msg.lower().split()
            for i in range(len(words) - 1):
                phrases.append(f"{words[i]} {words[i+1]}")
        
        phrase_counts = Counter(phrases)
        self.profile["style"]["common_phrases"] = [p for p, c in phrase_counts.most_common(15) if c > 1]
    
    def generate_response(self, incoming_message: str, contact: str, 
                         platform: str, conversation_context: List[str] = None) -> str:
        """
        Generate a response in user's style
        
        Args:
            incoming_message: The message to respond to
            contact: Who sent it
            platform: Platform
            conversation_context: Recent messages in conversation
            
        Returns:
            Generated response
        """
        try:
            # Check if we have enough data
            if self.profile["stats"]["total_messages"] < 5:
                return None  # Not enough data to generate style
            
            style = self.profile["style"]
            
            # Build context for LLM
            context = f"""Generate a reply to this message in the user's style.

USER'S MESSAGING STYLE:
- Average message length: {int(style['avg_length'])} characters
- Common words: {', '.join(style['common_words'][:10])}
- Common phrases: {', '.join(style['common_phrases'][:5])}
- Uses emojis: {'Yes' if style['uses_emojis'] else 'No'}
- Capitalization: {style['capitalization']}
- Typical greetings: {', '.join(style['greeting_style'][:3]) if style['greeting_style'] else 'casual'}

RECENT MESSAGES FROM USER (for reference):
{self._get_recent_messages_with_contact(contact, limit=3)}

INCOMING MESSAGE:
From: {contact}
Message: {incoming_message}

Generate a natural reply that matches the user's style. Keep it around {int(style['avg_length'])} characters.
ONLY output the reply text, nothing else."""
            
            return context
        
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return None
    
    def _get_recent_messages_with_contact(self, contact: str, limit: int = 5) -> str:
        """Get recent messages with a specific contact"""
        contact_messages = [
            m for m in self.profile["messages"][-50:]  # Last 50 messages
            if m["contact"].lower() == contact.lower()
        ]
        
        if not contact_messages:
            return "(No previous messages with this contact)"
        
        recent = contact_messages[-limit:]
        result = []
        for msg in recent:
            result.append(f"User: {msg['text'][:100]}")
        
        return '\n'.join(result)
    
    def _save_profile(self):
        """Save profile to disk"""
        try:
            # Keep only last 200 messages to prevent file from growing too large
            if len(self.profile["messages"]) > 200:
                self.profile["messages"] = self.profile["messages"][-200:]
            
            with open(self.profile_path, 'w', encoding='utf-8') as f:
                json.dump(self.profile, f, indent=2, ensure_ascii=False)
        
        except Exception as e:
            logger.error(f"Error saving profile: {e}")
    
    def get_stats(self) -> Dict:
        """Get learning statistics"""
        return {
            "total_messages": self.profile["stats"]["total_messages"],
            "contacts": len(self.profile["stats"]["contacts"]),
            "platforms": list(self.profile["stats"]["platforms"].keys()),
            "avg_length": int(self.profile["style"]["avg_length"]),
            "has_style_data": self.profile["stats"]["total_messages"] >= 5
        }
    
    def can_auto_reply(self) -> bool:
        """Check if we have enough data to auto-reply"""
        return self.profile["stats"]["total_messages"] >= 5
