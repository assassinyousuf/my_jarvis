"""
Offline AI Chat - GUI Interface
Complete rewrite with clean responses and conversation context.

Requirements:
- Tkinter GUI with chat history
- LM Studio API integration (http://127.0.0.1:7860)
- System prompt for clean responses (no <think> blocks)
- Conversation context maintenance
- Modular, responsive design
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox
import requests
import threading
import json
from datetime import datetime


# =============================================================================
# CONFIGURATION
# =============================================================================

API_URL = "http://127.0.0.1:1234/v1/chat/completions"
MODEL_NAME = "Phi-3 Mini Q4_K_M"  # Adjust to your model name
MAX_MESSAGES = 50  # Maximum messages to keep in history

SYSTEM_PROMPT = """You are a helpful personal AI assistant.

IMPORTANT RULES:
- Give DIRECT, CONCISE answers only
- Do NOT show your thinking process or reasoning steps
- Do NOT use <think>, <thought>, or internal monologue tags
- Do NOT explain how you arrived at the answer unless asked
- For questions: give the answer immediately
- For math: just state the final answer
- For commands: acknowledge briefly and state what will be done

Be helpful, professional, and to the point."""


# =============================================================================
# CONVERSATION MANAGER
# =============================================================================

class ConversationManager:
    """Manages conversation history and context."""
    
    def __init__(self, max_messages=MAX_MESSAGES):
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.max_messages = max_messages
    
    def add_user_message(self, content):
        """Add user message to conversation history."""
        self.messages.append({"role": "user", "content": content})
        self._trim_history()
    
    def add_assistant_message(self, content):
        """Add assistant message to conversation history."""
        self.messages.append({"role": "assistant", "content": content})
        self._trim_history()
    
    def _trim_history(self):
        """Keep only the last N messages (plus system prompt)."""
        if len(self.messages) > self.max_messages + 1:  # +1 for system prompt
            # Keep system prompt and last max_messages
            self.messages = [self.messages[0]] + self.messages[-(self.max_messages):]
    
    def get_messages(self):
        """Get all messages for API request."""
        return self.messages
    
    def clear(self):
        """Clear conversation history but keep system prompt."""
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]


# =============================================================================
# API CLIENT
# =============================================================================

def fetch_ai_response(conversation_manager, user_message):
    """
    Fetch AI response from LM Studio API.
    
    Args:
        conversation_manager: ConversationManager instance
        user_message: User's input message
        
    Returns:
        Tuple of (success: bool, response: str)
    """
    try:
        # Add user message to history
        conversation_manager.add_user_message(user_message)
        
        # Prepare API payload
        payload = {
            "model": MODEL_NAME,
            "messages": conversation_manager.get_messages(),
            "temperature": 0.7,
            "max_tokens": 300,  # Shorter responses
            "top_p": 0.9,
            "stream": False
        }
        
        # Make API request
        response = requests.post(API_URL, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            ai_message = data['choices'][0]['message']['content'].strip()
            
            # Clean response (remove any <think> blocks or similar)
            ai_message = clean_response(ai_message)
            
            # Add to conversation history
            conversation_manager.add_assistant_message(ai_message)
            
            return True, ai_message
        else:
            error_msg = f"API Error {response.status_code}: {response.text}"
            return False, error_msg
            
    except requests.exceptions.ConnectionError:
        return False, "Connection Error: Cannot connect to LM Studio. Make sure it's running on port 7860."
    
    except requests.exceptions.Timeout:
        return False, "Timeout Error: Request took too long. Try again."
    
    except Exception as e:
        return False, f"Error: {str(e)}"


def clean_response(text):
    """
    Clean AI response by removing unwanted blocks.
    
    Args:
        text: Raw AI response
        
    Returns:
        Cleaned response text
    """
    import re
    
    # Remove all common thinking block patterns
    patterns = [
        r'<think>.*?</think>',
        r'<thought>.*?</thought>',
        r'\*\*Thought:\*\*.*?(?=\n\n|\Z)',
        r'\*\*Thinking:\*\*.*?(?=\n\n|\Z)',
        r'\*\*Reasoning:\*\*.*?(?=\n\n|\Z)',
        r'\[Internal.*?\]',
        r'\(Internal.*?\)',
        r'^Okay,.*?(?=\n)',  # Remove verbose starts
        r'^Let me think.*?(?=\n)',
        r'^So,.*?(?=\n)',
    ]
    
    for pattern in patterns:
        text = re.sub(pattern, '', text, flags=re.DOTALL | re.IGNORECASE)
    
    # Remove multiple consecutive line breaks
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Clean up extra whitespace but preserve structure
    lines = [line.rstrip() for line in text.split('\n')]
    text = '\n'.join(line for line in lines if line.strip())
    
    return text.strip()


def test_api_connection():
    """
    Test if LM Studio API is accessible.
    
    Returns:
        bool: True if connected, False otherwise
    """
    try:
        response = requests.get(API_URL.replace('/v1/chat/completions', '/v1/models'), timeout=2)
        return response.status_code == 200
    except:
        return False


# =============================================================================
# GUI APPLICATION
# =============================================================================

class ChatGUI:
    """Main chat GUI application."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Offline AI Chat - LM Studio")
        self.root.geometry("750x650")
        self.root.minsize(600, 500)
        
        # Conversation manager
        self.conversation = ConversationManager()
        
        # Colors
        self.bg_color = "#1e1e1e"
        self.fg_color = "#d4d4d4"
        self.input_bg = "#2d2d2d"
        self.user_color = "#569cd6"
        self.ai_color = "#4ec9b0"
        self.error_color = "#f48771"
        self.button_color = "#0e639c"
        
        self.root.configure(bg=self.bg_color)
        
        # Build GUI
        self._create_widgets()
        self._setup_bindings()
        
        # Check connection
        self.root.after(100, self._check_initial_connection)
    
    def _create_widgets(self):
        """Create all GUI widgets."""
        
        # Title frame
        title_frame = tk.Frame(self.root, bg=self.bg_color)
        title_frame.pack(fill=tk.X, padx=15, pady=(15, 5))
        
        title_label = tk.Label(
            title_frame,
            text="🤖 Offline AI Chat",
            font=("Segoe UI", 16, "bold"),
            bg=self.bg_color,
            fg=self.fg_color
        )
        title_label.pack(side=tk.LEFT)
        
        self.status_label = tk.Label(
            title_frame,
            text="● Checking...",
            font=("Segoe UI", 9),
            bg=self.bg_color,
            fg="#ffa500"
        )
        self.status_label.pack(side=tk.RIGHT)
        
        # Chat display frame
        chat_frame = tk.Frame(self.root, bg=self.bg_color)
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)
        
        # Chat history with scrollbar
        self.chat_display = tk.Text(
            chat_frame,
            wrap='word',
            font=("Consolas", 10),
            bg=self.input_bg,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            relief=tk.FLAT,
            padx=12,
            pady=12,
            state='disabled'
        )
        
        scrollbar = tk.Scrollbar(chat_frame, command=self.chat_display.yview)
        self.chat_display.configure(yscrollcommand=scrollbar.set)
        
        self.chat_display.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Configure text tags
        self.chat_display.tag_config("user", foreground=self.user_color, font=("Consolas", 10, "bold"))
        self.chat_display.tag_config("ai", foreground=self.ai_color)
        self.chat_display.tag_config("error", foreground=self.error_color)
        self.chat_display.tag_config("thinking", foreground="#ffa500", font=("Consolas", 10, "italic"))
        self.chat_display.tag_config("timestamp", foreground="#888888", font=("Consolas", 8))
        
        # Input frame
        input_frame = tk.Frame(self.root, bg=self.bg_color)
        input_frame.pack(fill=tk.X, padx=15, pady=(5, 10))
        
        # User input field
        self.user_input = tk.Entry(
            input_frame,
            font=("Segoe UI", 11),
            bg=self.input_bg,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            relief=tk.FLAT
        )
        self.user_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, ipady=10, padx=(0, 8))
        
        # Button frame
        button_frame = tk.Frame(input_frame, bg=self.bg_color)
        button_frame.pack(side=tk.RIGHT)
        
        # Send button
        self.send_button = tk.Button(
            button_frame,
            text="Send",
            font=("Segoe UI", 10, "bold"),
            bg=self.button_color,
            fg="#ffffff",
            relief=tk.FLAT,
            padx=20,
            pady=10,
            command=self.send_message,
            cursor="hand2"
        )
        self.send_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # Clear button
        self.clear_button = tk.Button(
            button_frame,
            text="Clear",
            font=("Segoe UI", 10),
            bg="#3e3e3e",
            fg=self.fg_color,
            relief=tk.FLAT,
            padx=15,
            pady=10,
            command=self.clear_chat,
            cursor="hand2"
        )
        self.clear_button.pack(side=tk.LEFT)
    
    def _setup_bindings(self):
        """Setup keyboard bindings."""
        self.user_input.bind("<Return>", lambda e: self.send_message())
        self.root.bind("<Control-l>", lambda e: self.clear_chat())
        self.root.bind("<Escape>", lambda e: self.root.quit())
    
    def _check_initial_connection(self):
        """Check API connection on startup."""
        if test_api_connection():
            self.status_label.config(text="● Online", fg="#4ec9b0")
            self.append_to_chat("System", "Connected to LM Studio. Start chatting!", "ai")
        else:
            self.status_label.config(text="● Offline", fg=self.error_color)
            self.append_to_chat(
                "System",
                "⚠️ Cannot connect to LM Studio.\nMake sure LM Studio is running on http://127.0.0.1:7860",
                "error"
            )
        
        self.user_input.focus()
    
    def append_to_chat(self, sender, message, tag=""):
        """
        Append message to chat display.
        
        Args:
            sender: Message sender name
            message: Message content
            tag: Text tag for styling
        """
        self.chat_display.config(state='normal')
        
        # Add timestamp
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.chat_display.insert(tk.END, f"[{timestamp}] ", "timestamp")
        
        # Add sender and message
        self.chat_display.insert(tk.END, f"{sender}: ", tag if tag else "")
        self.chat_display.insert(tk.END, f"{message}\n\n")
        
        self.chat_display.config(state='disabled')
        self.chat_display.see(tk.END)
    
    def send_message(self):
        """Handle sending user message."""
        message = self.user_input.get().strip()
        
        if not message:
            return
        
        # Display user message
        self.append_to_chat("You", message, "user")
        
        # Clear input
        self.user_input.delete(0, tk.END)
        
        # Disable input while processing
        self.user_input.config(state='disabled')
        self.send_button.config(state='disabled')
        
        # Show thinking indicator
        self.append_to_chat("AI", "Thinking...", "thinking")
        
        # Fetch response in background thread
        def fetch_response():
            success, response = fetch_ai_response(self.conversation, message)
            self.root.after(0, lambda: self._display_ai_response(success, response))
        
        thread = threading.Thread(target=fetch_response, daemon=True)
        thread.start()
    
    def _display_ai_response(self, success, response):
        """Display AI response and re-enable input."""
        
        # Remove "Thinking..." line
        self.chat_display.config(state='normal')
        content = self.chat_display.get("1.0", tk.END)
        if "Thinking..." in content:
            lines = content.split('\n')
            for i in range(len(lines) - 1, max(len(lines) - 5, 0), -1):
                if "Thinking..." in lines[i]:
                    # Calculate position to delete
                    line_num = i + 1
                    self.chat_display.delete(f"{line_num}.0", f"{line_num + 1}.0")
                    break
        self.chat_display.config(state='disabled')
        
        # Display response
        if success:
            self.append_to_chat("AI", response, "ai")
        else:
            self.append_to_chat("Error", response, "error")
        
        # Re-enable input
        self.user_input.config(state='normal')
        self.send_button.config(state='normal')
        self.user_input.focus()
    
    def clear_chat(self):
        """Clear chat history."""
        if messagebox.askyesno("Clear Chat", "Clear all conversation history?\n\nThis will reset the conversation context."):
            self.chat_display.config(state='normal')
            self.chat_display.delete('1.0', tk.END)
            self.chat_display.config(state='disabled')
            
            # Clear conversation context
            self.conversation.clear()
            
            self.append_to_chat("System", "Chat cleared. Context reset.", "ai")
    
    def run(self):
        """Start the GUI application."""
        self.root.mainloop()


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

def main():
    """Main entry point for the application."""
    root = tk.Tk()
    app = ChatGUI(root)
    app.run()


if __name__ == "__main__":
    main()
