"""
Configuration for Offline AI Assistant
"""

# LM Studio API Configuration
LM_STUDIO_API_URL = "http://127.0.0.1:1234/v1/chat/completions"
LM_STUDIO_MODELS_URL = "http://127.0.0.1:1234/v1/models"

# Model Settings
MODEL_NAME = "qwen2.5-7b-instruct"  # Current model loaded in LM Studio
TEMPERATURE = 0.6
MAX_TOKENS = 300
TIMEOUT = 30  # seconds

# GUI Settings
WINDOW_TITLE = "JARVIS - Advanced AI Assistant"
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
THEME_BG = "#0a0e27"
THEME_PRIMARY = "#0d1b2a"
THEME_SECONDARY = "#1a1f3a"
THEME_TEXT = "#e0e0e0"
THEME_ACCENT = "#00ffff"

# Safety Settings
REQUIRE_CONFIRMATION = True  # Confirm dangerous actions
DANGEROUS_ACTIONS = ["send_message", "delete_file", "close_app", "run_command"]

# Automation Settings
DEFAULT_WAIT = 2  # seconds
TYPING_INTERVAL = 0.1  # seconds between keystrokes
SEARCH_WAIT = 3  # seconds to wait for search results

# App Mappings (for open_app command)
APP_MAPPINGS = {
    "messenger": "https://www.messenger.com",
    # WhatsApp: DESKTOP ONLY - web version disabled
    "browser": "default",
    "chrome": "Google Chrome",
    "edge": "Microsoft Edge",
    "firefox": "Mozilla Firefox",
    "notepad": "Notepad",
    "calculator": "Calculator"
}

# Voice Settings
VOICE_ENABLED = True  # Voice input with sounddevice (no PyAudio needed)
VOICE_LANGUAGE = "en-US"
