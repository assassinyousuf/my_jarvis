# 🤖 Auto-Reply System - User Guide

## Overview

The AI can now **learn your messaging style** and **automatically respond** to contacts on your behalf!

---

## 🎯 How It Works

### 1. **Learning Phase**
The system learns from every message you send:
- Message length patterns
- Common words and phrases
- Greeting/farewell style
- Emoji usage
- Punctuation and capitalization
- Tone and personality

### 2. **Style Analysis**
After analyzing your messages, the AI understands:
- How you typically start conversations
- Your average message length
- Words you use frequently
- Your communication tone

### 3. **Auto-Reply Generation**
When enabled, the AI:
- Monitors for incoming messages
- Generates replies in YOUR style
- Sends responses automatically
- Learns from new messages continuously

---

## 📝 Commands

### Enable Auto-Reply
```
"enable auto reply"
"turn on auto reply"
```
Requires at least 5 sent messages to learn your style.

### Disable Auto-Reply
```
"disable auto reply"
"turn off auto reply"
```

### Check Status
```
"auto reply status"
"check auto reply"
```
Shows:
- Enabled/disabled status
- Messages learned
- Contacts tracked
- Average message length

### Test Your Style
```
"test auto reply"
"show my style"
```
Generates a sample reply to see how the AI mimics you.

### Start Monitoring
```
"start monitoring"
"start watching"
```
Begins watching screen for incoming messages (requires auto-reply enabled).

### Stop Monitoring
```
"stop monitoring"
"stop watching"
```

---

## 🚀 Quick Start

### Step 1: Send Some Messages
Send at least 5 messages through the AI to different contacts:
```
"send hi to john on messenger"
"send message to sarah saying how's it going?"
"send hey what's up to alex on whatsapp"
```

The AI learns from each message you send!

### Step 2: Check If Ready
```
"auto reply status"
```

Look for:
- ✅ Ready: Yes
- Messages learned: 5+

### Step 3: Test It
```
"test auto reply"
```

See a sample reply generated in your style!

### Step 4: Enable Auto-Reply
```
"enable auto reply"
```

### Step 5: Start Monitoring (Optional)
```
"start monitoring"
```

Now the AI watches for incoming messages and replies automatically!

---

## 💡 Example Workflow

```
You: "send hey how are you to mike on messenger"
AI: ✓ Message sent: "hey how are you"
    📚 Learned from message

You: "send what's up to lisa on whatsapp"
AI: ✓ Message sent: "what's up"
    📚 Learned from message

... (send 3 more messages) ...

You: "auto reply status"
AI: 📊 Auto-Reply Status:
    • Enabled: ❌ No
    • Ready: ✅ Yes
    • Messages learned: 5
    • Contacts: 3
    • Avg message length: 45 chars

You: "test auto reply"
AI: 🧪 Test Reply (in your style):
    "hey! i'm doing good, what about you?"

You: "enable auto reply"
AI: ✅ Auto-reply ENABLED
    Learned from 5 messages
    Contacts: 3
    Avg length: 45 chars
    
    I will now respond to messages in your style!

You: "start monitoring"
AI: 👁️ Monitoring STARTED
    Watching for incoming messages...
    Will auto-reply in your style!

--- INCOMING MESSAGE DETECTED ---

AI: 📨 John
    Incoming: Hey, are you free tomorrow?
    
    🤖 Auto-Reply
    To John: yeah i'm free! what's up?
    
    ✓ Sent to John
```

---

## 🔧 Technical Details

### What Gets Learned

**Message Patterns:**
- Average length: 45 chars → AI keeps replies ~45 chars
- Common words: "hey", "yeah", "what's up"
- Common phrases: "how are you", "what about"

**Style Elements:**
- Greetings: "hey", "hi there", "what's up"
- Farewells: "ttyl", "see ya", "bye"
- Emoji usage: 20% → AI adds emojis 20% of the time
- Capitalization: mostly lowercase → AI uses lowercase

**Context Awareness:**
- Remembers recent messages with each contact
- Understands conversation flow
- Adapts tone based on message content

### Data Storage

All learning data stored in:
```
message_style_profile.json
```

Contains:
- Last 200 messages (auto-trimmed)
- Style analysis
- Contact statistics
- Learning patterns

### Privacy

✅ Everything is **LOCAL**
- No cloud storage
- No external APIs (except your LLM)
- Data stays on your machine
- You have full control

---

## ⚙️ Configuration

### Minimum Messages
- **5 messages** required to enable auto-reply
- More messages = better style matching
- Continuously learns from new messages

### Monitoring Interval
- Checks screen every **5 seconds**
- Detects new messages using vision + OCR
- Auto-replies immediately when detected

### Platform Detection
- Messenger: Blue UI detected
- WhatsApp: Green UI detected
- Generic: Works with any messaging app

---

## 🎨 Style Examples

### User sends:
```
"hey! how's it going?"
"what's up bro"
"yeah i'm down, when?"
"sounds good, see you later!"
```

### AI learns:
- Casual tone
- Uses "hey", "what's up", "yeah"
- Exclamation points
- Short messages (~20 chars)

### AI generates:
```
Incoming: "Want to grab lunch?"
Reply: "yeah sure! when?"

Incoming: "How was your day?"
Reply: "pretty good, what about you?"
```

---

## 📊 Statistics

Check your learning progress:

```
"auto reply status"
```

Displays:
- **Total messages learned**: How many messages analyzed
- **Contacts**: Number of unique contacts
- **Avg length**: Typical message length
- **Ready status**: Can auto-reply or needs more data

---

## 🐛 Troubleshooting

### "Not enough data for auto-reply"
**Solution:** Send at least 5 messages first
```
"send test message to john"
"send another test to sarah"
... (3 more messages)
```

### "Could not generate test reply"
**Solution:** Check if LLM is running
- Ensure LM Studio is active
- Model loaded properly

### Monitoring not working
**Solution:** Enable auto-reply first
```
"enable auto reply"
"start monitoring"
```

### Replies don't match my style
**Solution:** Send more messages
- Need 10-20 messages for better accuracy
- Continuously improves with use

---

## 🔐 Safety

### Full Permission Given
You've given the AI permission to:
- ✅ Learn from your messages
- ✅ Generate replies in your style
- ✅ Send auto-replies to contacts
- ✅ Monitor for incoming messages

### Controls Available
You can always:
- Disable auto-reply
- Stop monitoring
- Check what's been learned
- Test before enabling

---

## 🎯 Best Practices

1. **Send varied messages** - Include different types (questions, statements, casual, formal)
2. **Use multiple contacts** - Helps AI learn general style
3. **Test first** - Always test before enabling monitoring
4. **Review regularly** - Check generated replies to ensure quality
5. **Disable when not needed** - Turn off when you want to reply manually

---

## 📱 Use Cases

### 1. **Busy Times**
Enable when you're:
- In a meeting
- Driving
- Working on important task
- Sleeping (night mode)

### 2. **Consistent Responses**
Auto-reply for:
- "What's up?" → "hey! not much, you?"
- "Are you free?" → "yeah what's up?"
- "How are you?" → "good! how about you?"

### 3. **Quick Acknowledgments**
Automatically respond to:
- Greetings
- Simple questions
- Status updates

---

## 🚀 Future Enhancements

Potential additions:
- [ ] Import chat history for instant learning
- [ ] Different styles per contact
- [ ] Schedule-based auto-reply (work hours)
- [ ] Context-aware responses
- [ ] Multi-language support
- [ ] Advanced tone detection

---

## 📝 Summary

**Setup:**
1. Send 5+ messages to train
2. Check status
3. Test the style
4. Enable auto-reply
5. Start monitoring

**Commands:**
- `enable auto reply` - Turn on
- `disable auto reply` - Turn off
- `auto reply status` - Check stats
- `test auto reply` - See example
- `start monitoring` - Watch screen
- `stop monitoring` - Stop watching

**Status: PRODUCTION READY** 🚀

The AI is learning your style with every message you send!
