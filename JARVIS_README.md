# ⚡ JARVIS - Advanced AI Assistant

## Futuristic Offline AI Control System

**JARVIS** is an advanced, futuristic AI assistant that runs completely offline on your Windows PC. It features a cutting-edge neural interface design with real-time system monitoring and intelligent command execution.

---

## 🌟 Advanced Features

### 🎨 Futuristic UI Design
- **Dark cyberpunk theme** with cyan accents
- **Real-time system monitoring** (CPU, RAM, Commands)
- **Animated status indicators** with pulse effects
- **Quick command suggestions** panel
- **Neural interface** chat display
- **Modern typography** (Orbitron, Consolas fonts)
- **Glassmorphic panels** and smooth gradients

### 🤖 AI Capabilities
- **Natural language processing** via local LLM
- **JSON-based command system** for reliability
- **Smart automation** with PC control
- **Voice input support** (optional)
- **Safety confirmations** for critical actions
- **Command history tracking**

### ⚙️ System Control
- Open applications (Chrome, Messenger, WhatsApp, etc.)
- Send automated messages
- Search the web
- Take screenshots
- System information monitoring
- File operations
- Keyboard/mouse automation

---

## 🚀 Quick Start

### 1. Launch LM Studio
```
1. Open LM Studio
2. Load Qwen2.5-7B-Instruct (or similar)
3. Start server on http://127.0.0.1:1234
```

### 2. Run 
```bash
python app.py
```

### 3. Try Commands
```
⚡ "open chrome"
⚡ "what is 9+8"
⚡ "system info"
⚡ "search for AI news"
⚡ "open messenger"
```

---

## 🎮 Interface Guide

### Main Interface Layout

```
┌─────────────────────────────────────────┐
│  ⚡                              │
│  Advanced Offline AI Assistant          │
│  ● SYSTEM READY                         │
└─────────────────────────────────────────┘

┌──────────────────────┬──────────────────┐
│  ⚡ NEURAL INTERFACE  │  ⚙ SYSTEM STATUS │
│                      │                  │
│  Chat Messages...    │  CPU: 45%        │
│                      │  RAM: 62%        │
│                      │  COMMANDS: 12    │
│                      │                  │
│                      │  💡 QUICK        │
│                      │  COMMANDS        │
│                      │  ▸ open chrome   │
│                      │  ▸ take screenshot│
└──────────────────────┴──────────────────┘

┌─────────────────────────────────────────┐
│  [Type your command...]  ⚡EXECUTE  🎤 ⟲│
└─────────────────────────────────────────┘
```

### Color Coding

- 🔵 **Cyan (#00ffff)** - User input, system accents
- 🟢 **Green (#00ff88)** - AI responses, success
- 🟠 **Orange (#ff9500)** - System messages
- 🔴 **Red (#ff4444)** - Errors, warnings
- ⚪ **Gray (#888888)** - Timestamps, labels

---

## 💡 Example Commands

### Basic Chat
```
User: hi there
AI: Hello! How can I help you?
```

### Math & Knowledge
```
User: what is 25 * 4
AI: 100

User: explain quantum computing
AI: [Detailed explanation]
```

### System Control
```
User: open chrome
✓ Success: Opening Google Chrome

User: take a screenshot
✓ Success: Screenshot saved as screenshot_20251216_053012.png

User: system info
✓ Success: CPU: 45% | RAM: 62% | Disk: 38%
```

### Automation
```
User: open messenger and send hello to john
⚠ Confirmation: Send message to john on messenger?
Message: hello
[YES] → ✓ Success: Sent 'hello' to john on messenger
```

---

## 🎯 Advanced Features

### Quick Commands Panel
Click any suggestion to instantly execute:
- ▸ open chrome
- ▸ take screenshot
- ▸ what is 9+8
- ▸ open messenger
- ▸ search for AI news
- ▸ system info

### Real-Time System Monitoring
Live updates every 2 seconds:
- **CPU Usage** - Current processor load
- **RAM Usage** - Memory consumption
- **Commands** - Total commands executed

### Status Indicators
- 🟢 **Green Pulse** - System ready
- 🟠 **Orange Pulse** - Processing command
- 🔴 **Red** - Error state

---

## ⚙️ Configuration

Edit **config.py** to customize:

```python
# LM Studio API
LM_STUDIO_API_URL = "http://127.0.0.1:1234/v1/chat/completions"

# Model Settings
TEMPERATURE = 0.6
MAX_TOKENS = 300

# GUI Theme
THEME_BG = "#0a0e27"
THEME_ACCENT = "#00ffff"

# Safety
REQUIRE_CONFIRMATION = True
DANGEROUS_ACTIONS = ["send_message", "delete_file", ...]
```

---

## 🔧 Customization

### Add New Quick Commands
Edit **gui_futuristic.py**:
```python
self.suggestions = [
    "your custom command",
    "another command",
    ...
]
```

### Change Theme Colors
Edit **config.py**:
```python
THEME_BG = "#0a0e27"          # Background
THEME_PRIMARY = "#0d1b2a"     # Panels
THEME_ACCENT = "#00ffff"      # Highlights
```

### Add New Actions
Edit **executor.py** and **command_parser.py** to add custom actions.

---

## 🔒 Security & Privacy

### Fully Offline
- ✅ No internet required
- ✅ No cloud API calls
- ✅ All data stays local
- ✅ Complete privacy

### Safety Features
- ⚠️ Confirmation dialogs for dangerous actions
- 🛡️ PyAutoGUI failsafe (move mouse to corner)
- 📝 Action logging
- 🚫 No file deletion without confirmation

---

## 🐛 Troubleshooting

### "Cannot connect to LM Studio"
```
✓ Ensure LM Studio is running
✓ Check server is on port 1234
✓ Load a model in LM Studio
```

### Actions not executing
```
✓ Check assistant.log for errors
✓ Ensure PyAutoGUI permissions
✓ Try running as administrator
```

### UI not displaying correctly
```
✓ Update Tkinter
✓ Check screen resolution
✓ Adjust WINDOW_WIDTH/HEIGHT in config.py
```

---

## 📊 Performance

**Recommended Specs:**
- **CPU**: 4+ cores
- **RAM**: 8GB+ (16GB recommended)
- **GPU**: Optional (for faster LLM inference)
- **Storage**: 10GB+ free space

**LLM Performance:**
- Qwen2.5-7B: ~2-5 seconds per response
- Smaller models: <1 second per response
- Larger models (13B+): 5-10 seconds per response

---

## 🎨 Design Philosophy

 follows a **cyberpunk/futuristic aesthetic**:

- **Dark backgrounds** for reduced eye strain
- **Cyan accents** for high-tech feel
- **Monospace fonts** for terminal authenticity
- **Real-time data** for system awareness
- **Minimal clicks** for efficiency
- **Clear status** for transparency

---

## 📝 Development Roadmap

### Phase 1 - Complete ✅
- [x] Core AI integration
- [x] Futuristic UI design
- [x] Basic automation
- [x] System monitoring

### Phase 2 - In Progress 🔄
- [ ] Gesture control (MediaPipe)
- [ ] Screen reading (OCR)
- [ ] Advanced file operations
- [ ] Calendar integration

### Phase 3 - Planned 📋
- [ ] Multi-monitor support
- [ ] Plugin system
- [ ] Custom themes
- [ ] Voice feedback
- [ ] Memory persistence

---

## 🤝 Contributing

Want to enhance ? Areas for contribution:
- New automation actions
- UI themes and animations
- Performance optimizations
- Documentation improvements
- Bug fixes

---

## 📄 License

MIT License - Free to use and modify

---

## 🌟 Credits

**Built with:**
- Python 3.8+
- Tkinter (GUI)
- LM Studio (LLM backend)
- PyAutoGUI (Automation)
- psutil (System monitoring)

**Design inspired by:**
- Cyberpunk aesthetics
- Sci-fi interfaces
- Neural network visualizations

---

## 💬 Support

**Issues?** Check:
1. assistant.log file
2. Terminal output
3. LM Studio status

**Questions?** The AI is here to help - just ask !

---

⚡ **** - Where AI meets the future ⚡
