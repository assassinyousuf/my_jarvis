# 🚀  Startup Checklist

## Quick Start (First Time)

### Step 1: Install Playwright Browsers ⏱️ 2 minutes
```powershell
python -m playwright install chromium
```
**Why?** Enables Tier 1 (most reliable messaging)

---

### Step 2: Start LM Studio ⏱️ 1 minute
1. Open LM Studio
2. Load model: `microsoft/phi-4-mini-reasoning`
3. Click "Start Server"
4. Verify: `http://127.0.0.1:1234` shows in status bar

**Why?**  needs LM Studio for AI responses

---

### Step 3: Login to Web Apps ⏱️ 2 minutes (one-time)
Open browser and login to:
- [ ] https://www.messenger.com
- [ ] https://web.whatsapp.com (scan QR if needed)

**Why?** Enables Playwright automation (Tier 1)

**Note:** Stay logged in for best results

---

### Step 4: Launch  ⏱️ 5 seconds
```powershell
cd "e:\llm models\agent"
python app.py
```

**Expected:**
- GUI opens with futuristic cyberpunk theme
- Status shows: "🌌  - System Online"
- Real-time stats: CPU, RAM, Commands
- Chat ready for input

---

### Step 5: Test Basic Commands ⏱️ 1 minute

#### Test 1: List Windows
```
Type: "list all windows"
```
**Expected:** Shows all open applications

#### Test 2: System Status
```
Type: "What's the time?"
```
**Expected:** AI responds with current time

#### Test 3: Window Management
```
Type: "switch to chrome"
```
**Expected:** Chrome window comes to front

---

### Step 6: Test Messaging (If Ready) ⏱️ 2 minutes

#### Add Test Contact
```
Type: "remember test as Test Contact on messenger"
```
**Expected:** Saved to memory

#### Send Test Message
```
Type: "send hello world to test on messenger"
```
**Expected:**
1. Confirmation dialog appears:
   ```
   ⚠️ SEND MESSAGE CONFIRMATION
   
   Platform: MESSENGER
   Contact: Test Contact
   (Resolved from alias: test)
   Message: "hello world"
   
   This will open messenger and send the message.
   Continue?
   ```
2. Click "Confirm"
3. Browser opens/focuses messenger.com
4. Message sent successfully
5. Success message in GUI

---

## Daily Startup (After First Time)

### Quick 3-Step Start
1. **Start LM Studio** → Load model → Start server ⏱️ 30s
2. **Run ** → `python app.py` ⏱️ 5s
3. **Test** → `"list windows"` ⏱️ 2s

**Total Time: 37 seconds**

---

## Verification Checklist

### ✅ Everything Working If:
- [ ] GUI opens without errors
- [ ] Status shows "System Online"
- [ ] Real-time stats updating (CPU, RAM)
- [ ] `"list windows"` returns window list
- [ ] LM Studio responds to queries
- [ ] Memory file created: `_memory.json`
- [ ] Logs created: `assistant.log`

---

## Troubleshooting

### ❌ Problem: GUI Won't Open
**Check:**
```powershell
python --version  # Should be 3.14.0
pip list | Select-String tkinter
```
**Fix:** Tkinter should be included with Python

---

### ❌ Problem: "Cannot connect to AI"
**Check:**
```powershell
# Test LM Studio API
curl http://127.0.0.1:1234/v1/models
```
**Fix:**
1. Open LM Studio
2. Load model
3. Click "Start Server"
4. Check port is 1234 (not 192.168.56.1)

---

### ❌ Problem: "Playwright not found"
**Check:**
```powershell
pip list | Select-String playwright
```
**Fix:**
```powershell
pip install playwright
python -m playwright install chromium
```

---

### ❌ Problem: Messages Not Sending
**Check:**
1. Browser logged in? (messenger.com, web.whatsapp.com)
2. Desktop app open? (If not using browser)
3. Contact name correct?

**Debug:**
```powershell
Get-Content assistant.log -Tail 20
```

**Look for:**
- "Using method: playwright" (Tier 1)
- "Using method: messenger_controller" (Tier 2)
- "Using method: generic" (Tier 3)
- Any error messages

---

### ❌ Problem: Window Focus Issues
**This should NOT happen with new system!**

**If it does:**
1. Check `assistant.log` for focus verification
2. Verify window title matches: Use `"list windows"`
3. Try different tier:
   - Close browser → Forces Tier 2
   - Close desktop apps → Forces Tier 1

---

## Environment Check

### Before Starting, Verify:

#### Python Environment
```powershell
python --version           # Should be 3.14.0
pip list | Select-String tkinter, requests, pyautogui, playwright
```

#### Required Packages
```
✅ requests
✅ pyautogui
✅ pygetwindow
✅ pywinauto
✅ playwright
✅ psutil
✅ pyttsx3 (optional - voice)
✅ SpeechRecognition (optional - voice)
```

#### Optional Packages
```
⚠️ mediapipe (gesture - needs Python 3.12)
⚠️ opencv-python (gesture - needs Python 3.12)
```

---

## Files Created on First Run

When you start  for the first time:

```
_memory.json  ← Persistent memory
assistant.log         ← Execution logs
```

**Don't delete these!** They contain your:
- Contact aliases
- Platform preferences
- Usage statistics
- Command history

---

## Configuration Files

### config.py
```python
# LM Studio API
API_URL = "http://127.0.0.1:1234/v1/chat/completions"
MODEL = "microsoft/phi-4-mini-reasoning"

# GUI Theme
COLORS = {
    'bg': '#0a0e27',      # Dark blue
    'primary': '#00ffff',  # Cyan
    # ... more colors
}
```

**Customize:** Change colors, API URL, model name

### memory_system.py
```python
# Permission levels
PERMISSION_NONE = "none"
PERMISSION_SAFE = "safe"
PERMISSION_ASK = "ask"
PERMISSION_TRUSTED = "trusted"
```

**Customize:** Change default permissions

---

## Performance Optimization

### For Faster Responses
1. **Keep LM Studio running** - Avoid restarts
2. **Use contact aliases** - Shorter names
3. **Stay logged in** - Browsers/desktop apps
4. **Pre-load model** - Before heavy usage

### For Lower Resource Usage
1. **Close unused windows** - Reduces list_windows time
2. **Use Tier 2 when possible** - No browser launch
3. **Disable voice** - If not using (optional)

---

## Advanced Configuration

### Change Tier Preferences
Edit `executor_enhanced.py`:
```python
def _send_message(self, command, use_playwright=True):  # ← Change default
```
- `True` = Prefer Playwright (best reliability)
- `False` = Prefer PyAutoGUI (faster)

### Adjust Click Positions (For Your Screen)
Edit `window_control.py`:
```python
@staticmethod
def click_input_box():
    screen_width, screen_height = pyautogui.size()
    x = screen_width // 2
    y = screen_height - 120  # ← Adjust this for your screen
    pyautogui.click(x, y)
```

### Change Confirmation Behavior
Edit `app.py`:
```python
def _format_confirmation(self, command: Dict) -> str:
    # Customize confirmation messages here
```

---

## Logging Configuration

### View Logs
```powershell
# Last 20 lines
Get-Content assistant.log -Tail 20

# Follow live
Get-Content assistant.log -Wait -Tail 10

# Search errors
Select-String "error" assistant.log
```

### Log Levels (executor_enhanced.py)
```python
logging.basicConfig(
    level=logging.INFO,  # Change to DEBUG for more detail
    format='%(asctime)s - %(levelname)s - %(message)s'
)
```

---

## Memory Management

### View Memory
```powershell
Get-Content _memory.json | ConvertFrom-Json | ConvertTo-Json -Depth 10
```

### Backup Memory
```powershell
Copy-Item _memory.json _memory.backup.json
```

### Reset Memory
```powershell
Remove-Item _memory.json
# Fresh memory created on next start
```

---

## Testing Checklist (After Setup)

### Basic Functions
- [ ] GUI opens
- [ ] LM Studio responds
- [ ] List windows works
- [ ] Switch window works
- [ ] Memory saves contacts

### Messaging Tests
- [ ] Add test contact
- [ ] Send test message
- [ ] Verify message in correct chat
- [ ] Check log for method used
- [ ] Try all three tiers

### Error Handling
- [ ] Invalid command shows error
- [ ] Invalid contact shows suggestion
- [ ] App not found shows help
- [ ] Confirmations work

---

## Documentation Quick Links

| Document | Purpose | When to Use |
|----------|---------|-------------|
| **IMPLEMENTATION_SUMMARY.md** | Overview of what was built | Understanding the system |
| **QUICK_REFERENCE.md** | Common commands and tips | Daily usage |
| **TESTING_GUIDE.md** | Detailed test procedures | First-time testing |
| **ARCHITECTURE.md** | Technical deep-dive | Development/debugging |
| **THIS FILE** | Startup procedures | Every time you start |

---

## Ready to Go! 🎉

### Your 5-Minute Startup:
1. **Install Playwright** (first time only): `python -m playwright install chromium`
2. **Start LM Studio**: Load model + Start server
3. **Login browsers** (stay logged in): messenger.com, web.whatsapp.com
4. **Run **: `python app.py`
5. **Test**: `"list windows"`

---

## Support

### If You Get Stuck:
1. **Check logs**: `assistant.log`
2. **Read error carefully**: Usually tells you what's wrong
3. **Follow suggestions**:  provides helpful hints
4. **Consult docs**: See documentation links above

### Common First-Time Issues:
| Problem | Solution |
|---------|----------|
| GUI won't open | Check Python version (3.14.0) |
| AI not responding | Start LM Studio and load model |
| Playwright fails | `python -m playwright install chromium` |
| Messages wrong place | **Should NOT happen!** Check logs |

---

## Success Indicators

You know everything is working when:
- ✅ GUI shows "System Online"
- ✅ Stats update in real-time
- ✅ Commands execute successfully
- ✅ Messages go to correct contacts
- ✅ Confirmations show before risky actions
- ✅ Logs show clean execution
- ✅ Memory persists between sessions

---

**Current Status: Ready to Launch! 🚀**

**Next Step:** Follow this checklist, then see `TESTING_GUIDE.md` for comprehensive testing.

---

**Version:** 1.0.0 - Three-Tier Window Control
**Last Updated:** [Current Date]
**Status:** Production Ready ✅
