"""
Intent Classifier for JARVIS
Determines whether user input is CHAT or TASK mode
"""

import logging
import re
from typing import Literal

logger = logging.getLogger(__name__)

IntentType = Literal["chat", "task"]


class IntentClassifier:
    """
    Fast rule-based intent classification
    Determines if user wants to chat or execute a task
    """
    
    # Chat patterns - conversational, no actions needed
    CHAT_PATTERNS = [
        # Greetings
        r"\b(hi|hello|hey|greetings|good morning|good afternoon|good evening)\b",
        # Questions about AI
        r"\b(who are you|what are you|your name|tell me about yourself)\b",
        r"\b(how are you|how's it going|what's up|wassup)\b",
        # Small talk
        r"\b(nice to meet|thank you|thanks|you're welcome|no problem)\b",
        r"\b(i like|i love|i hate|i think|i feel)\b",
        # General questions (non-actionable)
        r"\b(what is|what's|tell me|explain|why|how does)\b.*\b(mean|definition|explanation)\b",
        r"\b(joke|story|fun fact|interesting)\b",
    ]
    
    # Task patterns - requires actions
    TASK_PATTERNS = [
        # Direct commands
        r"\b(open|close|launch|start|stop|quit|kill)\b",
        r"\b(click|press|type|scroll|move mouse)\b",
        r"\b(send message|send email|send|message)\b",
        r"\b(search|google|youtube|find)\b",
        r"\b(play|pause|volume|mute)\b",
        r"\b(create|make|write|delete|remove)\b",
        r"\b(take screenshot|screenshot|capture)\b",
        r"\b(read|show|display|get)\b.*\b(file|folder|document)\b",
        # System commands
        r"\b(system|shutdown|restart|sleep|lock)\b",
        r"\b(volume|brightness|wifi|bluetooth)\b",
        # Navigation
        r"\b(go to|navigate to|visit)\b",
        r"\b(next|previous|back|forward)\b",
        # Data operations
        r"\b(calculate|compute|what is \d|solve)\b",
    ]
    
    # Strong task indicators
    STRONG_TASK_WORDS = [
        "open", "close", "send", "message", "whatsapp", "messenger",
        "chrome", "firefox", "click", "type", "screenshot",
        "search", "google", "youtube", "play", "email"
    ]
    
    # Strong chat indicators
    STRONG_CHAT_WORDS = [
        "hello", "hi", "thanks", "thank you", "how are you",
        "who are you", "what's up", "nice", "joke", "story"
    ]
    
    def __init__(self):
        # Compile patterns for performance
        self.chat_regex = [re.compile(p, re.IGNORECASE) for p in self.CHAT_PATTERNS]
        self.task_regex = [re.compile(p, re.IGNORECASE) for p in self.TASK_PATTERNS]
        logger.info("✓ Intent classifier initialized")
    
    def classify(self, text: str) -> IntentType:
        """
        Classify user input as 'chat' or 'task'
        
        Args:
            text: User input text
            
        Returns:
            'chat' for conversational intent, 'task' for actionable intent
        """
        text_lower = text.lower().strip()
        
        # Empty or very short - assume chat
        if len(text_lower) < 3:
            return "chat"
        
        # Check for strong indicators first (fast path)
        task_score = sum(1 for word in self.STRONG_TASK_WORDS if word in text_lower)
        chat_score = sum(1 for word in self.STRONG_CHAT_WORDS if word in text_lower)
        
        if task_score > chat_score:
            logger.info(f"Intent: TASK (strong indicators: {task_score})")
            return "task"
        elif chat_score > task_score:
            logger.info(f"Intent: CHAT (strong indicators: {chat_score})")
            return "chat"
        
        # Pattern matching (slower but more accurate)
        task_matches = sum(1 for pattern in self.task_regex if pattern.search(text))
        chat_matches = sum(1 for pattern in self.chat_regex if pattern.search(text))
        
        if task_matches > chat_matches:
            logger.info(f"Intent: TASK (pattern matches: {task_matches})")
            return "task"
        elif chat_matches > task_matches:
            logger.info(f"Intent: CHAT (pattern matches: {chat_matches})")
            return "chat"
        
        # Heuristics for ambiguous cases
        
        # Questions without action verbs -> chat
        if text_lower.startswith(("what", "why", "how", "when", "where", "who")):
            # Check if it's asking for information retrieval (task)
            if any(word in text_lower for word in ["search", "find", "show", "get", "open"]):
                logger.info("Intent: TASK (question with action)")
                return "task"
            logger.info("Intent: CHAT (general question)")
            return "chat"
        
        # Contains URLs or file paths -> likely task
        if re.search(r"(https?://|www\.|\.com|\.org|[A-Z]:\\|/home/)", text):
            logger.info("Intent: TASK (contains URL/path)")
            return "task"
        
        # Contains programming/technical terms -> likely task
        if any(word in text_lower for word in ["python", "code", "script", "terminal", "command"]):
            logger.info("Intent: TASK (technical content)")
            return "task"
        
        # Default: if unsure, assume chat (safer)
        logger.info("Intent: CHAT (default)")
        return "chat"
    
    def classify_with_confidence(self, text: str) -> tuple[IntentType, float]:
        """
        Classify with confidence score
        
        Returns:
            (intent, confidence) where confidence is 0.0-1.0
        """
        text_lower = text.lower().strip()
        
        # Score calculation
        task_score = 0
        chat_score = 0
        
        # Strong indicators (weight: 3)
        for word in self.STRONG_TASK_WORDS:
            if word in text_lower:
                task_score += 3
        for word in self.STRONG_CHAT_WORDS:
            if word in text_lower:
                chat_score += 3
        
        # Pattern matches (weight: 2)
        task_score += 2 * sum(1 for p in self.task_regex if p.search(text))
        chat_score += 2 * sum(1 for p in self.chat_regex if p.search(text))
        
        # Determine intent and confidence
        total_score = task_score + chat_score
        
        if total_score == 0:
            return "chat", 0.5  # Uncertain, default to chat
        
        if task_score > chat_score:
            confidence = task_score / total_score
            return "task", confidence
        else:
            confidence = chat_score / total_score
            return "chat", confidence


# Global instance
_intent_classifier = None

def get_intent_classifier() -> IntentClassifier:
    """Get global intent classifier instance"""
    global _intent_classifier
    if _intent_classifier is None:
        _intent_classifier = IntentClassifier()
    return _intent_classifier


def classify_intent(text: str) -> IntentType:
    """Quick access function for intent classification"""
    return get_intent_classifier().classify(text)


if __name__ == "__main__":
    # Test intent classifier
    print("="*60)
    print("  JARVIS INTENT CLASSIFIER TEST")
    print("="*60)
    print()
    
    classifier = IntentClassifier()
    
    test_cases = [
        # Chat examples
        ("Hello! How are you?", "chat"),
        ("What's your name?", "chat"),
        ("Tell me a joke", "chat"),
        ("Thanks for your help", "chat"),
        
        # Task examples
        ("Open Chrome", "task"),
        ("Send message to John on WhatsApp", "task"),
        ("Take a screenshot", "task"),
        ("Search YouTube for python tutorials", "task"),
        ("What is 25 * 47?", "task"),
        ("Close all windows", "task"),
        
        # Ambiguous cases
        ("What is Python?", "chat"),  # General question
        ("What files are in my Downloads folder?", "task"),  # Action needed
        ("How do I open Chrome?", "chat"),  # Asking for instructions
    ]
    
    correct = 0
    total = len(test_cases)
    
    for text, expected in test_cases:
        result, confidence = classifier.classify_with_confidence(text)
        is_correct = result == expected
        correct += is_correct
        
        status = "✓" if is_correct else "✗"
        print(f"{status} '{text}'")
        print(f"   Result: {result.upper()} (confidence: {confidence:.2f})")
        print(f"   Expected: {expected.upper()}")
        print()
    
    accuracy = (correct / total) * 100
    print("="*60)
    print(f"Accuracy: {correct}/{total} ({accuracy:.1f}%)")
    print("="*60)
