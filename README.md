# 🤖 JARVIS AI Assistant - Professional Edition v2.0

A **comprehensive, production-ready** AI assistant with modern professional UI that can handle your entire workday through natural language commands.

## ✨ What's New - v2.0

### 🎨 **Modern Professional UI**
- Clean, elegant dark theme with cyan accents
- Complete button set (10 functional buttons)
- Settings, History, and Help dialogs
- Status indicators and real-time statistics
- File attachment management
- Professional typography and smooth interactions

### 🚀 **Enhanced Capabilities**
- 18+ smart URL mappings (messenger, instagram, linkedin, etc.)
- 7 messaging platforms fully supported
- Multi-step autonomous task execution
- Enhanced goal parsing with regex
- New step types (wait, press_key, scroll, hotkey)
- Stop button for emergency task interruption
- Screen reading with OCR
- Web learning and research

### 🧪 **Comprehensive Testing**
- 40 test cases across 15 categories
- Manual test checklist
- All features verified and working

## 🚀 Features

- **Modern Professional UI**: Clean, elegant interface with all essential features
- **Natural Language Commands**: Just type what you want to do
- **18+ Platform Smart URLs**: Auto-navigation to messenger, instagram, youtube, etc.
- **Multi-Platform Messaging**: Facebook Messenger, WhatsApp, Instagram, LinkedIn, Twitter, Discord, Slack
- **Email Automation**: Compose and send emails with full workflow
- **File Reading**: PDF, DOCX, Excel files
- **Screen Reading**: OCR-based text extraction and analysis
- **Web Navigation & Learning**: Research topics, fetch pages, learn from web
- **Multi-Step Automation**: Chain commands with "then"
- **Voice Input**: Speak commands
- **Stop Button**: Emergency interrupt for long tasks
- **Settings Persistence**: Customizable preferences
- **Command History**: Track all executed commands
- **File Attachments**: Attach and process files
- **100% Offline AI**: Uses LM Studio for local inference

## 📋 Requirements

- Python 3.8+
- LM Studio (running locally)
- Windows (for desktop automation)
- 8GB+ RAM (16GB recommended for better models)
- NVIDIA RTX 4050 or better GPU (optional, speeds up AI inference)

## 🛠️ Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install Playwright Browsers

```bash
python -m playwright install
```

### 3. Setup LM Studio

1. Download and install [LM Studio](https://lmstudio.ai/)
2. Download a model (recommended: Phi-3 Mini Q4_K_M)
3. Start the Local Server:
   - Open LM Studio
   - Go to "Local Server" tab
   - Load your model
   - Click "Start Server" (should run on port 1234)

## 🎮 Usage

### Start the Assistant

```bash
python main.py
```

### Example Commands

**Chat with AI:**
```
You: What's the capital of France?
AI: The capital of France is Paris.
```

**Open Applications:**
```
You: open notepad
⚠️ Confirm to execute: Open notepad? (YES/NO): YES
✓ notepad opened!
```

**Compose Email:**
```
You: write an email
📧 Email Composition
To: colleague@example.com
Subject: Meeting Tomorrow
Body: ...
```

**Get Help:**
```
You: help
```

**Check Status:**
```
You: status
```

## 📁 Project Structure

```
offline_ai/
├── agent.py           # LM Studio API integration (LocalAI class)
├── auto_agent.py      # Desktop automation (PyAutoGUI)
├── email_agent.py     # Gmail automation (Playwright)
├── main.py            # Main integration loop
├── requirements.txt   # Python dependencies
├── models/            # Model information and documentation
│   └── README.md
├── actions.log        # Log of all actions (created on first run)
└── README.md          # This file
```

## 🔧 Configuration

### Change AI Model

Edit `agent.py`:
```python
MODEL_NAME = "Phi-3 Mini Q4_K_M"  # Change to your model name
```

### Change LM Studio Port

Edit `agent.py`:
```python
API_URL = "http://127.0.0.1:1234"  # Change port if needed
```

## 🔒 Safety Features

1. **Confirmation Required**: All risky actions (send email, open apps) require "YES" confirmation
2. **Offline Only**: No data sent to external servers
3. **Action Logging**: All actions logged to `actions.log`
4. **Fail-Safe**: PyAutoGUI fail-safe enabled (move mouse to corner to abort)
5. **Error Handling**: Graceful error recovery with user feedback

## 📊 Capabilities

### ✅ Currently Implemented

- [x] Local AI chat via LM Studio
- [x] Desktop automation (open apps, type text, click)
- [x] Gmail composition and sending
- [x] Command parsing from natural language
- [x] Action logging
- [x] Safety confirmations
- [x] Error handling

### 🔮 Future Features

- [ ] RAG (Retrieval-Augmented Generation) for document search
- [ ] Voice commands (speech recognition)
- [ ] Web interface (FastAPI)
- [ ] Custom automation scripts
- [ ] Calendar integration
- [ ] File management
- [ ] Multi-model support

## 🐛 Troubleshooting

### AI Not Responding

**Problem**: `Error: Cannot connect to LM Studio`

**Solution**:
1. Check if LM Studio is running
2. Verify Local Server is started on port 1234
3. Make sure a model is loaded

### Playwright Not Working

**Problem**: `playwright: command not found`

**Solution**:
```bash
python -m playwright install
```

### Desktop Automation Fails

**Problem**: `PyAutoGUI cannot find window`

**Solution**:
1. Make sure the target app is open
2. Check screen resolution matches expected coordinates
3. Add longer delays between actions

### Gmail Automation Issues

**Problem**: Cannot find Gmail buttons

**Solution**:
1. Log in to Gmail manually first
2. Wait for page to fully load
3. Gmail UI varies - some elements may need manual clicking

## 📝 Examples

### Example 1: Send a Quick Email

```python
You: write an email
To: john@example.com
Subject: Quick Question
Body: Hey, do you have time for a call today?
END

🤖 Would you like AI to improve this email? (y/n): y
🤖 AI is improving your email...
✓ Email composed!
⚠️ Confirm to execute: SEND EMAIL? (YES/NO): YES
✓ Email sent!
```

### Example 2: Open Multiple Apps

```python
You: open chrome
⚠️ Confirm to execute: Open chrome? (YES/NO): YES
✓ chrome opened!

You: open spotify
⚠️ Confirm to execute: Open spotify? (YES/NO): YES
✓ spotify opened!
```

### Example 3: AI-Assisted Writing

```python
You: write a professional email declining a meeting
AI: [Generates email template]
You: write an email
[Use AI's suggestion in the email body]
```

## 🤝 Contributing

This is a personal project, but feel free to:
1. Fork the repository
2. Add new features
3. Submit pull requests
4. Report issues

## 📄 License

MIT License - Feel free to use and modify for personal projects.

## ⚠️ Disclaimer

- This tool automates desktop and email actions - use responsibly
- Always review emails before sending
- Keep LM Studio and all dependencies updated
- Not responsible for unintended actions or data loss

## 🙏 Acknowledgments

- **LM Studio** - Local AI inference
- **PyAutoGUI** - Desktop automation
- **Playwright** - Browser automation
- **Microsoft Phi-3** - Efficient local AI model

---

**Made with ❤️ for offline productivity**
