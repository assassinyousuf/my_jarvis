# Quick Start Guide -  AI Assistant

## 🚀 Launch the Assistant

```bash
python app.py
```

The futuristic GUI will open with:
- Glass-morphism transparent panels
- Neon cyan/magenta borders
- 🎤 Voice button (if available)
- Chat interface

---

## 💬 Using Text Commands

Simply type your command in the input box and press Enter or click Send:

### Examples:
```
✓ "send message to john on messenger saying hello"
✓ "open chrome"
✓ "what time is it"
✓ "open notepad"
✓ "take screenshot"
✓ "what's 25 times 8"
```

---

## 🎤 Using Voice Commands

1. Click the **🎤 button** in the GUI
2. Wait for "Listening..." status
3. Speak your command clearly
4. The system will:
   - Record for 5 seconds
   - Convert speech to text
   - Process the command
   - Execute the action

### Examples:
```
🎤 "send message to sarah on whatsapp saying I'll be late"
🎤 "open notepad"
🎤 "what's the weather"
```

---

## 👁️ Vision-Guided Messaging (Automatic)

When you send a message command, the system will:

### Step 1: Screen Analysis
- Captures the entire screen
- Detects message input boxes using OpenCV
- Handles 125% Windows display scaling automatically

### Step 2: Cursor Movement
- Moves cursor to detected input box
- Applies DPI scaling correction
- Verifies position (within 10px tolerance)

### Step 3: Click Verification
- Clicks the input box
- Verifies cursor is inside box bounds
- Aborts if verification fails (safety)

### Step 4: Type with Verification
- Checks cursor still in input box
- Types the message character by character
- Verifies input box focus

### Step 5: Send
- Detects send button (color-based)
- OR presses Enter key
- Confirms message sent

### Debug:
Screenshots saved to `vision_debug/` folder with bounding boxes drawn.

---

## ⚙️ Configuration

Edit `config.py` to customize:

### Voice Input:
```python
VOICE_ENABLED = True  # Show 🎤 button
```

### Safety:
```python
REQUIRE_CONFIRMATION = True  # Confirm dangerous actions
```

### Vision Debug:
```python
VISION_DEBUG_MODE = True  # Save debug screenshots
```

### LLM Model:
```python
MODEL_NAME = "qwen2.5-7b-instruct"
LM_STUDIO_BASE_URL = "http://127.0.0.1:1234/v1"
```

---

## 🧪 Testing

### Test Vision System:
```bash
python test_vision.py
```

Output:
```
✓ Screen captured successfully
✓ Detected 1 input boxes
✓ Cursor moved successfully
✓ Input box clicked
✓ Test message typed successfully
✅ MILESTONE 1 TEST PASSED
```

### Test Voice Recognition:
```bash
python test_voice.py
```

Output:
```
🎤 Listening... (speak now)
Processing speech...
✓ Recognized: hello can you hear me
✅ SUCCESS!
```

---

## 🎯 Supported Messaging Platforms

The vision system has specialized profiles for:

### Facebook Messenger
- Detects blue UI elements
- Bottom 40% screen priority
- Blue send button detection

### WhatsApp Web
- Detects green/teal UI
- Bottom 75% screen priority
- Wide input box preference

### Gmail
- Detects compose window
- Subject line vs body detection
- Red send button

### Generic (Fallback)
- Works with any messaging app
- Edge detection for input boxes
- Adaptive button detection

---

## 🔧 Troubleshooting

### Voice Not Working?
1. Check microphone is connected
2. Run `python test_voice.py`
3. Check `config.py`: `VOICE_ENABLED = True`

### Vision System Not Clicking Right Spot?
1. Check display scaling: Windows Settings → Display
2. System auto-detects 125%, 150%, 200% scaling
3. Check debug screenshots in `vision_debug/` folder
4. Green boxes show detected input areas

### LLM Not Responding?
1. Make sure LM Studio is running
2. Model loaded: qwen2.5-7b-instruct
3. Check URL: http://127.0.0.1:1234/v1

---

## 📝 Example Workflow

### Sending a Message:

**You say/type:**
```
"send message to alex on messenger saying let's meet at 5pm"
```

**System does:**
```
1. LLM parses: {action: "send_message", platform: "messenger", ...}
2. Shows confirmation dialog (if REQUIRE_CONFIRMATION=True)
3. Captures screen → 2400x1350 screenshot
4. Detects input box → (2127, 1057) in messenger
5. Adjusts for 125% scaling → cursor to (1701, 845)
6. Clicks input box → verified ✓
7. Types message → "let's meet at 5pm"
8. Sends message → Enter key or button click
9. Confirms success → "Message sent!"
```

**Debug output:**
```
INFO - Display scaling detected: 125% (120 DPI)
INFO - Screen captured: 2400x1350
INFO - Detected 1 potential input boxes
INFO - Found Messenger input at (2127, 1057)
INFO - Adjusted for 125% scaling: (1701, 845)
INFO - ✓ Cursor moved successfully to (1701, 845)
INFO - ✓ Cursor verified inside box
INFO - ✓ Click successful
INFO - ✓ Text typed successfully
INFO - ✓ Message sent
```

---

## 🎉 Tips & Tricks

### Voice Commands:
- Speak clearly and naturally
- System records for 5 seconds
- If not understood, try typing instead
- Works online (Google) and offline (Sphinx)

### Vision System:
- Works best with messaging apps open
- Detects standard input boxes automatically
- Adapts to different screen resolutions
- Handles multi-monitor setups

### Safety:
- Move mouse to corner → Abort failsafe
- Confirmation dialogs for dangerous actions
- Triple verification (move → click → type)
- Debug screenshots saved for review

---

## 📚 Documentation

- `VISION_SYSTEM.md` - Complete vision system technical docs
- `SYSTEM_STATUS.md` - Current status and test results
- `README.md` - General project overview

---

## 🆘 Support

### Logs:
Check `assistant.log` for detailed execution logs.

### Debug Screenshots:
Check `vision_debug/` folder for captured screenshots with bounding boxes.

### Test Scripts:
- `test_vision.py` - Test vision detection
- `test_voice.py` - Test speech recognition

---

**Happy Assisting! 🤖✨**
