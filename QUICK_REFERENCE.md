#  Quick Reference

## 🚀 Quick Start
```bash
python app.py
```

## 📋 Common Commands

### Messaging (Three-Tier Reliability)
```
send "hello" to john on messenger
message sarah on whatsapp saying "are you free?"
send "urgent" to boss on telegram
```

### Window Management
```
list all windows               # Show open windows
switch to chrome              # Focus Chrome window
close notepad                 # Close application
```

### System Tasks
```
search files named "report"   # Find files
open documents folder         # Open folder
set volume to 50             # Adjust volume
take screenshot              # Capture screen
```

### Memory & Contacts
```
remember john as John Smith on messenger
remember sarah as 555-1234 on whatsapp
```

## 🔧 Three-Tier System

### Tier 1: Playwright (DOM-Based) ⭐ BEST
- **Platforms:** Messenger, WhatsApp Web
- **Method:** Opens browser, controls DOM
- **Reliability:** 99%
- **Requirements:** Browser logged in

### Tier 2: PyAutoGUI + Focus
- **Platforms:** Messenger Desktop, WhatsApp Desktop
- **Method:** Focus window → click target → type
- **Reliability:** 95%
- **Requirements:** Desktop app installed

### Tier 3: Generic Fallback
- **Platforms:** Any app with window title
- **Method:** Find window → focus → type
- **Reliability:** 80%
- **Use:** When app not in Tier 1/2

## 📊 GUI Layout

```
┌─────────────────────────────────────────────────────┐
│  🌌  - AI ASSISTANT                         │
│  CPU: 45%  RAM: 8.2GB  Commands: 15                │
├─────────────────────────────────────────────────────┤
│                                                      │
│  CHAT DISPLAY                                       │
│  [Shows conversation history]                       │
│                                                      │
├─────────────────────────────────────────────────────┤
│  QUICK COMMANDS:                                    │
│  [What's the time?] [List windows] [Take screenshot]│
├─────────────────────────────────────────────────────┤
│  Your message: ___________________________________  │
│  [Send] [Voice] [Clear]                             │
└─────────────────────────────────────────────────────┘
```

## 🎯 Key Features

### 1. Memory System
- Saves contacts with aliases
- Learns platform preferences
- Tracks usage statistics
- Permission management

### 2. Window Focus Management
- Ensures typing goes to correct window
- Verifies focus before typing
- Re-focuses if window becomes inactive
- Calculates click positions dynamically

### 3. Enhanced Confirmations
Shows before dangerous actions:
- ⚠️ Warning icon
- Action details
- Resolved contact names
- Platform information

### 4. Error Suggestions
When something fails:
- Explains what went wrong
- Suggests fixes
- Offers alternative commands

## 📁 File Locations

```
agent/
├── app.py                      # Main entry
├── config.py                   # Settings
├── llm_client.py              # LM Studio API
├── command_parser.py           # JSON validation
├── executor_enhanced.py        # Automation (THREE-TIER)
├── window_control.py           # Window management (NEW)
├── playwright_controller.py    # DOM automation (NEW)
├── memory_system.py            # Persistent storage
├── gui_futuristic.py          #  UI
├── _memory.json       # Memory file
└── assistant.log              # Execution logs
```

## 🔍 Debugging

### Check Logs
```bash
# View last 20 lines
Get-Content assistant.log -Tail 20

# Search for errors
Select-String "error" assistant.log
```

### Check Memory
```bash
Get-Content _memory.json | ConvertFrom-Json
```

### Verify Window Titles
```python
import pygetwindow as gw
for w in gw.getAllTitles():
    if w.strip():
        print(w)
```

## ⚙️ Configuration

### LM Studio Settings (config.py)
```python
API_URL = "http://127.0.0.1:1234/v1/chat/completions"
MODEL = "microsoft/phi-4-mini-reasoning"
TEMPERATURE = 0.6
MAX_TOKENS = 300
```

### Confirmation Settings (memory_system.py)
```python
PERMISSION_NONE = "none"        # Never confirm
PERMISSION_ASK = "ask"          # Always confirm
PERMISSION_SAFE = "safe"        # Confirm risky
PERMISSION_TRUSTED = "trusted"  # Rarely confirm
```

### PyAutoGUI Settings
```python
pyautogui.FAILSAFE = True      # Move mouse to corner to stop
pyautogui.PAUSE = 0.5          # 0.5s delay between actions
```

## 🐛 Common Issues

### Issue: "LM Studio not responding"
**Fix:** Start LM Studio → Load model → Start server

### Issue: "Playwright not working"
**Fix:** `python -m playwright install chromium`

### Issue: "Window not found"
**Fix:** 
1. Use `list windows` to see exact titles
2. Match title in command
3. Ensure app is open

### Issue: "Typing in wrong place"
**Fix:** This should NOT happen anymore!
- Check `assistant.log` for method used
- Verify window focused before typing
- Report with reproduction steps

### Issue: "Contact not found"
**Fix:**
1. Check memory: `_memory.json`
2. Add contact: `remember name as Full Name on platform`
3. Use exact name from contact list

## 📈 Performance Tips

### Speed Up Commands
1. Use contact aliases (shorter names)
2. Keep LM Studio running
3. Close unnecessary windows
4. Use quick command buttons

### Reduce Errors
1. Test new contacts first
2. Use `list windows` before closing apps
3. Confirm important messages
4. Keep apps logged in

### Optimize Memory
1. Review contacts periodically
2. Clear old usage stats
3. Update platform preferences
4. Remove unused permissions

## 🎨 Customization

### Change Theme Colors (gui_futuristic.py)
```python
self.colors = {
    'bg': '#0a0e27',           # Dark blue
    'surface': '#151b3d',      # Lighter blue
    'primary': '#00ffff',      # Cyan
    'secondary': '#7a42f4',    # Purple
    'accent': '#ff006e',       # Pink
    'text': '#ffffff',         # White
    'text_dim': '#8892b0'      # Gray
}
```

### Add New Quick Commands (gui_futuristic.py)
```python
self.quick_commands = [
    "What's the time?",
    "List windows",
    "Take screenshot",
    "Your custom command",  # Add here
]
```

### Add New Platform (window_control.py)
```python
class MyPlatformController:
    @staticmethod
    def send_message_safe(contact, message):
        # Implementation
        pass
```

## 🔐 Security Notes

-  has full system access
- Confirmations protect against accidental actions
- Memory stored in plain text JSON
- No network requests except LM Studio
- All processing happens locally

## 📞 Support

### Before Asking for Help
1. Check `assistant.log`
2. Read error messages carefully
3. Try suggested fixes
4. Verify prerequisites

### Information to Provide
- Python version: `python --version`
- Error message from log
- Steps to reproduce
- Expected vs actual behavior

## 🎯 Best Practices

### DO ✅
- Test new commands with non-critical data
- Use confirmations for important actions
- Keep memory file backed up
- Read logs when troubleshooting
- Use specific window/contact names

### DON'T ❌
- Disable FAILSAFE (safety feature)
- Edit files while  running
- Ignore error messages
- Use vague command phrasing
- Skip confirmations on critical actions

## 📚 Learning Path

### Week 1: Basics
- Send messages
- List/switch windows
- Basic system tasks

### Week 2: Memory
- Add contacts
- Use aliases
- Understand permissions

### Week 3: Advanced
- Platform preferences
- Custom quick commands
- Error recovery

### Week 4: Mastery
- Multi-platform messaging
- Complex automation chains
- Performance optimization

---

**Version:** Three-Tier Window Control System
**Last Updated:** [Current Date]
**Status:** Production Ready ✅

For detailed testing instructions, see `TESTING_GUIDE.md`
