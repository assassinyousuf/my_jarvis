"""
LM Studio Local AI Integration Module

This module provides a class to interact with LM Studio's local API
for offline AI inference using models like Phi-3 Mini.
"""

import requests
import logging
from typing import Optional
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

class LocalAI:
    """
    Local AI assistant using LM Studio API.
    
    Connects to LM Studio running locally and provides methods to
    send prompts and receive AI-generated responses.
    """
    
    def __init__(self, api_url: str = "http://192.168.56.1:1234", 
                 model_name: str = "microsoft/phi-4-mini-reasoning",
                 log_prompts: bool = True):
        """
        Initialize LocalAI connection.
        
        Args:
            api_url: Base URL of LM Studio API
            model_name: Name of the model to use
            log_prompts: Whether to log prompts and responses
        """
        self.api_url = f"{api_url}/v1/chat/completions"
        self.model_name = model_name
        self.log_prompts = log_prompts
        self.logger = logging.getLogger(__name__)
        
        # Test connection
        self._test_connection()
    
    def _test_connection(self) -> bool:
        """Test if LM Studio API is accessible."""
        try:
            response = requests.get(self.api_url.replace('/v1/chat/completions', '/v1/models'), 
                                   timeout=2)
            if response.status_code == 200:
                self.logger.info("✓ Successfully connected to LM Studio API")
                return True
            else:
                self.logger.warning(f"⚠ LM Studio API responded with status {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            self.logger.warning(f"⚠ Could not connect to LM Studio API: {e}")
            self.logger.info("Make sure LM Studio is running on http://127.0.0.1:1234")
            return False
    
    def _clean_response(self, text: str) -> str:
        """
        Clean AI response by removing thinking blocks and verbose patterns.
        
        Args:
            text: Raw AI response
            
        Returns:
            Cleaned response text
        """
        import re
        
        # Remove all thinking patterns
        patterns = [
            r'<think>.*?</think>',
            r'<thought>.*?</thought>',
            r'\*\*Thought:\*\*.*?(?=\n\n|\Z)',
            r'\*\*Thinking:\*\*.*?(?=\n\n|\Z)',
            r'\*\*Reasoning:\*\*.*?(?=\n\n|\Z)',
            r'\[Internal.*?\]',
            r'^Okay,.*?Let me.*?(?=\n)',
            r'^Let me think.*?(?=\n)',
        ]
        
        for pattern in patterns:
            text = re.sub(pattern, '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # Remove LaTeX formatting (reasoning models often use this)
        text = re.sub(r'\\boxed\{([^}]+)\}', r'\1', text)  # \boxed{17} -> 17
        text = re.sub(r'\$\$([^$]+)\$\$', r'\1', text)     # $$17$$ -> 17
        text = re.sub(r'\$([^$]+)\$', r'\1', text)         # $17$ -> 17
        
        # Clean up whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        lines = [line.rstrip() for line in text.split('\n')]
        text = '\n'.join(line for line in lines if line.strip())
        
        return text.strip()
    
    def ask(self, prompt: str, max_retries: int = 3) -> str:
        """
        Send a prompt to the AI and get a response.
        
        Args:
            prompt: The question or instruction to send to the AI
            max_retries: Number of times to retry on failure
            
        Returns:
            AI-generated response text
        """
        if not prompt or not prompt.strip():
            return "Error: Empty prompt provided"
        
        # Build system message for cleaner responses
        system_msg = """You are a helpful AI assistant.
        
⚠️ CRITICAL: Respond with FINAL ANSWERS ONLY - NO reasoning process.

FORBIDDEN:
- NO <think> tags or reasoning blocks
- NO step-by-step work or explanations
- NO equations or problem-solving shown

REQUIRED:
- Give the direct final answer immediately
- 1-2 sentences maximum
- Conversational and helpful tone

Example: For "what is 9+8?" respond "9+8 equals 17" (NOT reasoning steps)"""
        
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": system_msg},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 300,
            "top_p": 0.9
        }
        
        for attempt in range(max_retries):
            try:
                if self.log_prompts:
                    self.logger.info(f"Sending prompt: {prompt[:100]}...")
                
                response = requests.post(self.api_url, json=payload, timeout=30)
                
                if response.status_code == 200:
                    data = response.json()
                    ai_response = data['choices'][0]['message']['content']
                    
                    # Clean the response
                    ai_response = self._clean_response(ai_response)
                    
                    if self.log_prompts:
                        self.logger.info(f"Received response: {ai_response[:100]}...")
                    
                    return ai_response.strip()
                else:
                    self.logger.error(f"API Error {response.status_code}: {response.text}")
                    if attempt < max_retries - 1:
                        self.logger.info(f"Retrying... (attempt {attempt + 2}/{max_retries})")
                        continue
                    return f"Error: {response.status_code} - {response.text}"
                    
            except requests.exceptions.Timeout:
                self.logger.error(f"Request timeout (attempt {attempt + 1}/{max_retries})")
                if attempt < max_retries - 1:
                    continue
                return "Error: Request timed out. The model may be processing. Try again."
                
            except requests.exceptions.ConnectionError:
                self.logger.error("Connection error: Is LM Studio running?")
                return "Error: Cannot connect to LM Studio. Make sure it's running on port 1234."
                
            except Exception as e:
                self.logger.error(f"Unexpected error: {e}")
                return f"Error: {str(e)}"
        
        return "Error: Max retries reached"
    
    def is_online(self) -> bool:
        """Check if LM Studio API is currently accessible."""
        return self._test_connection()


# Legacy function for backward compatibility
def ask_ai(prompt: str) -> str:
    """
    Legacy function for backward compatibility.
    Creates a new LocalAI instance and sends prompt.
    """
    ai = LocalAI()
    return ai.ask(prompt)


# Test the agent
if __name__ == "__main__":
    print("=" * 60)
    print("OFFLINE AI ASSISTANT - LM Studio Integration")
    print("=" * 60)
    print("Type your questions or commands. Type 'exit' to quit.\n")
    
    ai = LocalAI()
    
    while True:
        try:
            user_input = input("\n🗣️  You: ")
            if user_input.lower() in ["exit", "quit", "q"]:
                print("Goodbye! 👋")
                break
            
            if not user_input.strip():
                continue
                
            answer = ai.ask(user_input)
            print(f"\n🤖 AI: {answer}")
            
        except KeyboardInterrupt:
            print("\n\nInterrupted. Goodbye! 👋")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
