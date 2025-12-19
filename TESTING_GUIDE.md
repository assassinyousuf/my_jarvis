#  Testing Guide

## Window Control & Messaging Reliability Testing

This guide will help you test the new three-tier window control system that ensures messages are sent to the correct location.

---

## Prerequisites

### 1. Check Playwright Installation
```bash
python -m playwright install chromium
```

### 2. Start LM Studio
- Open LM Studio
- Load model: `microsoft/phi-4-mini-reasoning`
- Start server at `http://127.0.0.1:1234`

### 3. Launch 
```bash
python app.py
```

---

## Testing Levels

### **Tier 1: Playwright DOM-Based (Most Reliable)**

#### Test 1: Facebook Messenger
1. **Setup:**
   - Open your browser manually
   - Go to messenger.com
   - Ensure you're logged in

2. **Test Command:**
   ```
   send "This is a test message" to [contact name] on messenger
   ```

3. **Expected Behavior:**
   -  shows confirmation dialog with:
     - Platform: MESSENGER
     - Contact name (with alias resolution if applicable)
     - Message text
   - Click "Confirm"
   - Browser opens/focuses messenger.com
   - Search opens automatically (Ctrl+K)
   - Contact name typed and selected
   - Message typed in chat box
   - Message sent with Enter

4. **Success Criteria:**
   ✅ Message appears in correct chat
   ✅ No typing in wrong locations
   ✅ Browser automation smooth and visible
   ✅ Check `assistant.log` for: `method: "playwright"`

#### Test 2: WhatsApp Web
1. **Setup:**
   - Open browser
   - Go to web.whatsapp.com
   - Ensure QR code scanned and logged in

2. **Test Command:**
   ```
   message [contact name] on whatsapp saying "Testing WhatsApp automation"
   ```

3. **Expected Behavior:**
   - Confirmation dialog shows
   - Browser opens WhatsApp Web
   - Search opens (Ctrl+F)
   - Contact found and selected
   - Message typed and sent

4. **Success Criteria:**
   ✅ Message in correct WhatsApp chat
   ✅ No typing errors
   ✅ Check log: `method: "playwright_whatsapp"`

---

### **Tier 2: PyAutoGUI with Window Focus**

#### Test 3: Messenger Desktop (If Playwright Fails)
1. **Setup:**
   - Close browser OR disable Playwright temporarily
   - Open Messenger desktop app

2. **Test Command:**
   ```
   send "Testing Tier 2 method" to [contact] on messenger
   ```

3. **Expected Behavior:**
   - Confirmation shown
   - Messenger window brought to front
   - Window focus verified
   - Search box clicked at calculated position
   - Contact name typed
   - Message input clicked and message typed
   - Enter pressed

4. **Success Criteria:**
   ✅ Messenger window focused before typing
   ✅ Cursor positioned correctly
   ✅ Message sent successfully
   ✅ Check log: `method: "messenger_controller"`

#### Test 4: WhatsApp Desktop
1. **Setup:**
   - WhatsApp desktop app open and logged in

2. **Test Command:**
   ```
   send "Tier 2 test" to [contact] on whatsapp
   ```

3. **Success Criteria:**
   ✅ WhatsApp focused properly
   ✅ Message in correct chat
   ✅ Check log: `method: "whatsapp_controller"`

---

### **Tier 3: Generic Fallback**

#### Test 5: Unknown Platform with Window Title
1. **Test Command:**
   ```
   send "Testing generic method" to friend on discord
   ```

2. **Expected Behavior:**
   - System searches for window with "discord" in title
   - Focuses that window
   - Clicks input area (bottom of screen)
   - Types message

3. **Success Criteria:**
   ✅ Window found and focused
   ✅ Typing happens in focused window
   ✅ Check log: `method: "generic"`

---

## Window Management Testing

### Test 6: List All Windows
**Command:**
```
list all windows
```

**Expected Output:**
- Shows up to 15 open windows
- Includes window titles
- Formatted as numbered list

### Test 7: Switch Window Focus
**Command:**
```
switch to chrome
```

**Expected Behavior:**
- Chrome window brought to front
- Becomes active window
- If not found, suggests similar matches

### Test 8: Close Application
**Command:**
```
close notepad
```

**Expected Behavior:**
- Confirmation dialog shown
- Notepad closes after confirmation
- If not found, suggests using "list windows"

---

## Memory & Contact Testing

### Test 9: Add Contact Alias
**Command:**
```
remember john as John Smith on messenger
```

**Expected Result:**
- Saved to `_memory.json`
- Future messages to "john" resolve to "John Smith"

### Test 10: Contact Resolution
**Command:**
```
send "hi" to john on messenger
```

**Expected Behavior:**
- Confirmation shows:
  - Contact: John Smith
  - (Resolved from alias: john)

### Test 11: Platform Learning
1. Send to same contact on different platforms multiple times
2. Check `_memory.json` → `preferences` section
3. Should see platform usage count

---

## Error Handling Testing

### Test 12: Invalid Contact
**Command:**
```
send "test" to nonexistentperson123 on messenger
```

**Expected:**
- Graceful error
- Suggests checking contact name
- Offers to list contacts

### Test 13: App Not Running
**Command:**
```
close calculatorxyz
```

**Expected:**
- Error message: "Could not find window"
- Suggests: "Use 'list windows' to see available apps"

### Test 14: Focus Lost During Typing
1. Start sending message
2. Manually click another window during execution
3. System should detect and re-focus

---

## Confirmation Dialog Testing

### Test 15: Detailed Confirmations
Each command should show:
- ⚠️ Warning icon
- Action type (SEND MESSAGE, CLOSE APP, etc.)
- All relevant details
- Clear "Continue?" prompt

**Test Commands:**
```
send "test" to friend on messenger
close chrome
```

---

## Log Analysis

### Check `assistant.log`
After each test, verify:
```python
# What to look for:
- "Using method: playwright" or "messenger_controller" or "generic"
- "Window focused: [app name]"
- "Window still active: True"
- Error messages if any
```

---

## Performance Testing

### Test 16: Rapid Commands
Send 5 commands quickly:
```
list windows
send "msg1" to contact1 on messenger
list windows
send "msg2" to contact2 on whatsapp
list windows
```

**Expected:**
- Each command processed in order
- No interference between commands
- Memory updates correctly

---

## Troubleshooting

### Problem: Playwright Fails
**Solution:**
- Ensure browsers installed: `python -m playwright install chromium`
- Check browser is logged in
- System falls back to Tier 2 automatically

### Problem: Wrong Window Focused
**Solution:**
- Check `assistant.log` for window name used
- Use `list windows` to see exact titles
- Adjust window title in command

### Problem: Typing in Wrong Location
**Solution:**
- This should NOT happen with new system
- Check which tier was used (log file)
- Verify window focus before typing
- Report issue with specific steps

### Problem: Confirmation Not Showing
**Solution:**
- Check `app.py` permission system
- Verify action requires confirmation
- Check `memory_system.py` permission levels

---

## Success Metrics

After testing, you should verify:

✅ **Reliability:** 95%+ messages sent correctly
✅ **Focus Management:** Window always focused before typing
✅ **Method Selection:** Playwright preferred, graceful degradation
✅ **Error Handling:** Clear messages and suggestions
✅ **Confirmations:** Detailed info before dangerous actions
✅ **Memory:** Aliases resolve, platforms learned
✅ **Logging:** All actions tracked in assistant.log

---

## Next Steps After Testing

1. **If all tests pass:**
   - System is production-ready
   - Document any edge cases found
   - Train yourself on preferred commands

2. **If Playwright tier works best:**
   - Set `use_playwright=True` as default
   - Consider adding more platforms

3. **If Tier 2 needed:**
   - Fine-tune click positions for your screen resolution
   - Add more app-specific controllers

4. **If issues found:**
   - Check logs first
   - Verify window titles match
   - Adjust timing (PAUSE settings)

---

## Advanced Testing

### Test 17: Multi-Monitor Setup
If you have multiple monitors:
- Test window focus across screens
- Verify click positions calculate correctly

### Test 18: Different Screen Resolutions
Change display resolution and test:
- Click positions still accurate
- Window detection still works

### Test 19: Background Execution
Minimize  and test:
- Commands still execute
- Windows brought to front properly

---

## Report Template

After testing, fill this out:

```
 TESTING REPORT
Date: [Date]
Version: Three-Tier Window Control

TIER 1 (Playwright):
- Messenger: [ Pass / Fail / Not Tested ]
- WhatsApp: [ Pass / Fail / Not Tested ]

TIER 2 (PyAutoGUI + Focus):
- Messenger Desktop: [ Pass / Fail / Not Tested ]
- WhatsApp Desktop: [ Pass / Fail / Not Tested ]
- Generic Platform: [ Pass / Fail / Not Tested ]

WINDOW MANAGEMENT:
- List Windows: [ Pass / Fail ]
- Switch Window: [ Pass / Fail ]
- Close App: [ Pass / Fail ]

MEMORY & CONTACTS:
- Add Alias: [ Pass / Fail ]
- Resolve Alias: [ Pass / Fail ]
- Platform Learning: [ Pass / Fail ]

ERROR HANDLING:
- Invalid Contact: [ Pass / Fail ]
- App Not Found: [ Pass / Fail ]
- Focus Recovery: [ Pass / Fail ]

CONFIRMATIONS:
- Detailed Info: [ Pass / Fail ]
- Permission System: [ Pass / Fail ]

ISSUES FOUND:
[List any issues]

RECOMMENDATIONS:
[List suggestions]
```

---

## Contact

If you find issues or have questions about the testing:
- Check `assistant.log` for detailed execution info
- Verify all prerequisites are met
- Try each tier independently to isolate issues

Happy testing! 🚀
