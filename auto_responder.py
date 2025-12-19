"""
Auto Responder
Automatically responds to incoming messages in user's style
"""

import logging
from typing import Dict, Optional
from message_learner import MessageLearner
from llm_client import LLMClient

logger = logging.getLogger(__name__)

class AutoResponder:
    """Automatically respond to messages in user's style"""
    
    def __init__(self, learner: MessageLearner, llm: LLMClient):
        self.learner = learner
        self.llm = llm
        self.enabled = False
        logger.info("Auto responder initialized")
    
    def enable(self):
        """Enable auto-responding"""
        if not self.learner.can_auto_reply():
            logger.warning("Not enough message data to enable auto-reply")
            return False
        
        self.enabled = True
        logger.info("✓ Auto-reply enabled")
        return True
    
    def disable(self):
        """Disable auto-responding"""
        self.enabled = False
        logger.info("Auto-reply disabled")
    
    def is_enabled(self) -> bool:
        """Check if auto-reply is enabled"""
        return self.enabled
    
    def generate_reply(self, incoming_message: str, contact: str, 
                      platform: str = "unknown") -> Optional[str]:
        """
        Generate an automatic reply
        
        Args:
            incoming_message: The message to reply to
            contact: Who sent it
            platform: Platform (messenger, whatsapp, etc)
            
        Returns:
            Generated reply or None
        """
        if not self.enabled:
            return None
        
        if not self.learner.can_auto_reply():
            logger.warning("Not enough data for auto-reply")
            return None
        
        try:
            # Get style context from learner
            style_prompt = self.learner.generate_response(
                incoming_message, 
                contact, 
                platform
            )
            
            if not style_prompt:
                return None
            
            # Use LLM to generate reply
            response = self.llm.chat(style_prompt)
            
            # Extract the reply (handle if LLM returns JSON or text)
            if isinstance(response, dict):
                reply = response.get("response", response.get("message", ""))
            else:
                reply = response
            
            # Clean up reply
            reply = reply.strip()
            
            # Remove any "Assistant:", "Reply:", etc prefixes
            for prefix in ["Assistant:", "Reply:", "Response:", "User:"]:
                if reply.startswith(prefix):
                    reply = reply[len(prefix):].strip()
            
            logger.info(f"Generated auto-reply to {contact}: {reply[:50]}...")
            return reply
        
        except Exception as e:
            logger.error(f"Error generating auto-reply: {e}")
            return None
    
    def get_status(self) -> Dict:
        """Get auto-responder status"""
        stats = self.learner.get_stats()
        return {
            "enabled": self.enabled,
            "ready": self.learner.can_auto_reply(),
            "messages_learned": stats["total_messages"],
            "contacts": stats["contacts"],
            "avg_message_length": stats["avg_length"]
        }
