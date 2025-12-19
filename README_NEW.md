# Offline AI Assistant

A fully offline Windows AI assistant that can chat and control your PC using a local LLM (LM Studio).

## Features

- 💬 Chat with local AI (no internet required)
- 🤖 PC automation (open apps, send messages)
- 🎤 Voice input support
- 🔒 Safety confirmations for dangerous actions
- 📱 Messenger & WhatsApp integration
- 🎯 JSON-based command system

## Architecture

```
User → GUI → LLM Client → Command Parser → Executor → Windows PC
```

The LLM acts as a **planner** (decides what to do), while Python **executes** the actions.

## Requirements

1. **Python 3.8+**
2. **LM Studio** running locally on `http://127.0.0.1:1234`
3. **Recommended Model**: Qwen2.5-7B-Instruct

## Installation

### 1. Install LM Studio

Download from: https://lmstudio.ai/

Load a model (e.g., Qwen2.5-7B-Instruct)

Start the server on port 1234

### 2. Install Python Dependencies

```bash
pip install -r requirements_new.txt
```

**Note**: PyAudio may require Visual C++ Build Tools on Windows.

### 3. Run the Assistant

```bash
python app.py
```

## Usage

### Chat Examples

**Simple chat:**
```
You: hi
AI: Hello! How can I help you?
```

**Math:**
```
You: what is 9+8
AI: 17
```

**Open apps:**
```
You: open messenger
AI: Opening messenger...
```

**Send messages:**
```
You: open messenger and send hi to president
AI: [Confirmation dialog]
→ Sends message
```

## Configuration

Edit `config.py` to customize:

- **LM Studio URL** (default: http://127.0.0.1:1234)
- **Model settings** (temperature, max tokens)
- **App mappings** (add more apps)
- **Safety settings** (confirmation requirements)
- **GUI theme colors**

## Project Structure

```
agent/
├── app.py              # Main entry point
├── gui.py              # Tkinter interface
├── llm_client.py       # LM Studio API client
├── command_parser.py   # JSON validation
├── executor.py         # PC automation
├── voice_input.py      # Speech recognition
├── config.py           # Configuration
├── requirements_new.txt
└── README.md
```

## How It Works

### 1. User sends a message

### 2. LLM converts to JSON

Example input: "open messenger and send hi to president"

LLM outputs:
```json
{
  "action": "send_message",
  "platform": "messenger",
  "contact_name": "president",
  "message": "hi"
}
```

### 3. Parser validates JSON

### 4. Executor runs the action

- Opens Messenger
- Searches for contact
- Types message
- Sends

## Available Actions

| Action | Parameters | Example |
|--------|-----------|---------|
| `chat` | response | General conversation |
| `open_app` | app_name | Open Messenger, Chrome, etc. |
| `send_message` | platform, contact_name, message | Send on Messenger/WhatsApp |
| `wait` | seconds | Delay between actions |

## Safety

- **Confirmation dialogs** for dangerous actions (sending messages, etc.)
- **PyAutoGUI failsafe**: Move mouse to top-left corner to abort
- **Local only**: No data sent to cloud
- **Conversation history**: Limited to last 10 messages

## Troubleshooting

### "Cannot connect to LM Studio"
- Make sure LM Studio is running
- Check server is on `http://127.0.0.1:1234`
- Load a model in LM Studio

### "Invalid JSON" errors
- Model may be hallucinating
- Lower temperature in `config.py`
- Try a better model (Qwen2.5 recommended)

### PyAudio installation fails
- Install Visual C++ Build Tools
- Or disable voice input in `config.py`

### Actions not executing
- Check `assistant.log` for errors
- Ensure PyAutoGUI has permissions
- Some apps may block automation

## Future Enhancements

- ✅ Voice input
- 🔄 Gesture control (MediaPipe)
- 🔄 Screen reading (OCR)
- 🔄 File operations
- 🔄 Calendar integration
- 🔄 Memory of frequent contacts

## License

MIT License - Free to use and modify

## Credits

Built following clean architecture principles:
- LLM as planner
- Python as executor
- JSON for structured communication
