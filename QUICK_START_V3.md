# 🚀 QUICK START GUIDE -  v3.0

## ⚡ Instant Features Reference

### 🎨 Switch Themes
```python
from theme_manager import get_theme_manager
theme_mgr = get_theme_manager()
theme_mgr.set_theme('cyberpunk')  # or 'ocean', 'sunset', 'nord', etc.
```

### 📁 Read Any File
```python
from enhanced_file_handler import get_file_handler
handler = get_file_handler()
result = handler.read_file('myfile.json')
print(result['content'])
```

### 📊 Check Your Stats
```python
from analytics_tracker import get_analytics
analytics = get_analytics()
stats = analytics.get_statistics()
insights = analytics.get_insights()
score = analytics.get_productivity_score()
```

### 🌐 Use URL Shortcuts
```
Just type:
- "go to yt" → YouTube
- "go to gh" → GitHub
- "go to fb" → Facebook
- "go to ig" → Instagram
- "go to li" → LinkedIn
```

### 📸 Take & Annotate Screenshots
```python
from screenshot_annotator import get_screenshot_annotator
annotator = get_screenshot_annotator()
annotator.open_annotator()  # Opens full annotation tool
```

### 🔌 Create a Plugin
```python
from plugin_system import get_plugin_manager
pm = get_plugin_manager()
pm.create_plugin_template('my_plugin')  # Creates template
pm.load_plugin('my_plugin')  # Load it
```

### 💡 Get Command Suggestions
```python
from command_autocomplete import get_autocomplete
ac = get_autocomplete()
suggestions = ac.get_suggestions('open')  # Get suggestions for 'open'
```

### ⚡ Quick Actions
```python
from command_autocomplete import get_quick_actions
qa = get_quick_actions()
actions = qa.get_actions()  # List all quick actions
qa.add_action('Custom', '🔥', 'my command', 'tools')
```

## 🎯 Top 10 Commands to Try

1. **go to yt** - Opens YouTube instantly
2. **take screenshot** - Captures screen
3. **open chrome then go to gmail** - Multi-step automation
4. **send hi to john on messenger** - Send message
5. **go to gh** - Opens GitHub
6. **read my screen** - Analyzes screen content
7. **what is 15 + 27** - Quick calculations
8. **search youtube for python** - Search & open
9. **go to spotify** - Opens Spotify
10. **screenshot then annotate** - Capture & edit

## 🎨 All 8 Themes

1. **dark** - Default dark blue theme
2. **light** - Clean light theme
3. **dark_purple** - Purple accents
4. **dark_green** - GitHub-inspired
5. **ocean** - Deep ocean blue
6. **cyberpunk** - Neon pink accents
7. **sunset** - Warm orange tones
8. **nord** - Popular Nord palette

## 📊 Analytics Commands

```python
analytics = get_analytics()

# Get insights
analytics.get_insights()

# Export data
analytics.export_to_csv('my_stats.csv')

# Get productivity score
score = analytics.get_productivity_score()  # 0-100

# See most used commands
analytics.get_most_used_commands(10)

# Check peak hours
analytics.get_peak_hours(3)
```

## 🔌 Plugin Examples

### Create Plugin
```python
pm = get_plugin_manager()
pm.create_plugin_template('weather_plugin')
```

### Load Plugin
```python
pm.load_plugin('weather_plugin')
```

### Execute Plugin Command
```python
pm.execute_plugin_command('weather_plugin', 'get_weather', 'London')
```

## 🌐 URL Shortcut Categories

### Social Media
`fb`, `ig`, `tw`, `x`, `li`, `tiktok`, `reddit`, `pinterest`

### Communication
`gmail`, `outlook`, `yahoo`, `discord`, `slack`, `teams`, `zoom`

### Development
`gh`, `gl`, `so`, `codepen`, `replit`, `npm`, `pypi`, `docker`

### Video
`yt`, `vimeo`, `twitch`, `netflix`, `hulu`, `disney+`, `prime`

### Music
`spotify`, `soundcloud`, `applemusic`, `pandora`, `tidal`

### Productivity
`drive`, `gdrive`, `docs`, `sheets`, `notion`, `trello`, `asana`

### Education
`coursera`, `udemy`, `khan`, `codecademy`, `duolingo`, `wiki`

## 📸 Screenshot Tools

### Take Screenshot
```python
annotator = get_screenshot_annotator()
screenshot = annotator.capture_screen()
```

### Capture Region
```python
screenshot = annotator.capture_region()
```

### Open Annotator
```python
annotator.open_annotator()
```

### Tools Available
- ✋ Select
- ⬜ Rectangle
- ⚪ Circle
- 📏 Line
- ➡️ Arrow
- ✏️ Pen
- A Text
- 🎨 Color picker
- 📏 Width control

## 🎯 Command Templates

### Create Template
```python
from theme_manager import get_command_templates
ct = get_command_templates()
ct.add_template(
    'morning_routine',
    ['go to gmail', 'go to calendar', 'go to slack'],
    'Morning check'
)
```

### Use Template
```python
template = ct.get_template('morning_routine')
commands = template['commands']
```

### Add to Favorites
```python
ct.add_favorite('go to youtube')
favorites = ct.get_favorites()
```

## 📁 File Handler Examples

### Read JSON
```python
handler = get_file_handler()
result = handler.read_file('data.json')
print(result['content']['formatted'])  # Pretty printed JSON
```

### Read CSV
```python
result = handler.read_file('data.csv')
print(result['content']['formatted'])  # Table format
print(f"Rows: {result['content']['count']}")
```

### Analyze Code
```python
result = handler.read_file('script.py')
print(f"Functions: {result['content']['functions']}")
print(f"Classes: {result['content']['classes']}")
```

### Analyze File
```python
analysis = handler.analyze_file('document.pdf')
print(analysis['insights'])
```

## 🎮 Automation Step Examples

### Double Click
```python
{
    'type': 'double_click',
    'target_text': 'File'
}
```

### Right Click
```python
{
    'type': 'right_click',
    'target_text': 'Desktop'
}
```

### Drag and Drop
```python
{
    'type': 'drag_drop',
    'from_text': 'File',
    'to_text': 'Folder'
}
```

### Copy/Paste
```python
{
    'type': 'copy_paste',
    'action': 'copy'  # or 'paste' or 'cut'
}
```

## 💡 Tips & Tricks

1. **Use Tab** - Autocomplete will suggest commands
2. **Check Analytics** - Track your productivity
3. **Create Templates** - Save common workflows
4. **Try Themes** - Find your perfect style
5. **Use Shortcuts** - `yt`, `gh`, `fb` instead of full URLs
6. **Add Favorites** - Quick access to common commands
7. **Create Plugins** - Extend functionality
8. **Export Stats** - CSV for analysis
9. **Annotate Screenshots** - Better communication
10. **Check History** - Review past commands

## 🔥 Power User Commands

```bash
# Open multiple sites
open chrome then go to gmail then go to calendar

# Search and navigate
search youtube for python then play first video

# Multi-platform messaging
send hi to john on messenger then send hello to jane on whatsapp

# Screenshot workflow
take screenshot then annotate then save to desktop

# Research workflow
search google for AI then learn about machine learning

# Work setup
open vscode then open chrome then go to github then go to slack
```

## 📚 Learn More

- **ULTIMATE_FEATURES.md** - Complete feature list
- **IMPLEMENTATION_REPORT.txt** - Technical details
- **Code comments** - Inline documentation
- **Test files** - Usage examples

## 🎉 Have Fun!

Your AI assistant is now supercharged with 100+ new features!

---

*Version 3.0 - Ultimate Edition*  
*December 17, 2025*
