"""
Smart URL Mapping System
Provides extensive URL shortcuts and abbreviations for quick navigation
"""

# Comprehensive URL mapping with 100+ shortcuts
SMART_URL_MAP = {
    # Social Media
    'facebook': 'facebook.com',
    'fb': 'facebook.com',
    'messenger': 'messenger.com',
    'msg': 'messenger.com',
    'instagram': 'instagram.com',
    'insta': 'instagram.com',
    'ig': 'instagram.com',
    'twitter': 'twitter.com',
    'x': 'twitter.com',
    'tweet': 'twitter.com',
    'linkedin': 'linkedin.com',
    'li': 'linkedin.com',
    # WhatsApp: DESKTOP APP ONLY - web URLs disabled
    # 'whatsapp': 'DISABLED - use desktop app',
    # 'wa': 'DISABLED - use desktop app',
    'telegram': 'web.telegram.org',
    'tg': 'web.telegram.org',
    'snapchat': 'web.snapchat.com',
    'snap': 'web.snapchat.com',
    'tiktok': 'tiktok.com',
    'reddit': 'reddit.com',
    'pinterest': 'pinterest.com',
    'tumblr': 'tumblr.com',
    
    # Communication
    'gmail': 'gmail.com',
    'mail': 'gmail.com',
    'outlook': 'outlook.com',
    'yahoo': 'mail.yahoo.com',
    'protonmail': 'proton.me/mail',
    'discord': 'discord.com',
    'slack': 'slack.com',
    'teams': 'teams.microsoft.com',
    'zoom': 'zoom.us',
    'skype': 'web.skype.com',
    'telegram': 'web.telegram.org',
    
    # Development
    'github': 'github.com',
    'gh': 'github.com',
    'gitlab': 'gitlab.com',
    'gl': 'gitlab.com',
    'bitbucket': 'bitbucket.org',
    'stackoverflow': 'stackoverflow.com',
    'so': 'stackoverflow.com',
    'stackexchange': 'stackexchange.com',
    'codepen': 'codepen.io',
    'replit': 'replit.com',
    'glitch': 'glitch.com',
    'codesandbox': 'codesandbox.io',
    'jsfiddle': 'jsfiddle.net',
    'npm': 'npmjs.com',
    'pypi': 'pypi.org',
    'docker': 'hub.docker.com',
    'dockerhub': 'hub.docker.com',
    
    # Video & Streaming
    'youtube': 'youtube.com',
    'yt': 'youtube.com',
    'vimeo': 'vimeo.com',
    'dailymotion': 'dailymotion.com',
    'twitch': 'twitch.tv',
    'netflix': 'netflix.com',
    'hulu': 'hulu.com',
    'disney+': 'disneyplus.com',
    'disneyplus': 'disneyplus.com',
    'hbo': 'hbomax.com',
    'prime': 'primevideo.com',
    'primevideo': 'primevideo.com',
    
    # Music
    'spotify': 'open.spotify.com',
    'soundcloud': 'soundcloud.com',
    'applemusic': 'music.apple.com',
    'pandora': 'pandora.com',
    'tidal': 'tidal.com',
    'deezer': 'deezer.com',
    
    # Shopping
    'amazon': 'amazon.com',
    'amzn': 'amazon.com',
    'ebay': 'ebay.com',
    'etsy': 'etsy.com',
    'aliexpress': 'aliexpress.com',
    'walmart': 'walmart.com',
    'target': 'target.com',
    'bestbuy': 'bestbuy.com',
    'newegg': 'newegg.com',
    
    # News & Media
    'nytimes': 'nytimes.com',
    'ny': 'nytimes.com',
    'washingtonpost': 'washingtonpost.com',
    'wp': 'washingtonpost.com',
    'cnn': 'cnn.com',
    'bbc': 'bbc.com',
    'reuters': 'reuters.com',
    'ap': 'apnews.com',
    'bloomberg': 'bloomberg.com',
    'techcrunch': 'techcrunch.com',
    'theverge': 'theverge.com',
    'ars': 'arstechnica.com',
    'arstechnica': 'arstechnica.com',
    'hackernews': 'news.ycombinator.com',
    'hn': 'news.ycombinator.com',
    
    # Productivity
    'google': 'google.com',
    'drive': 'drive.google.com',
    'gdrive': 'drive.google.com',
    'docs': 'docs.google.com',
    'sheets': 'sheets.google.com',
    'slides': 'slides.google.com',
    'forms': 'forms.google.com',
    'calendar': 'calendar.google.com',
    'keep': 'keep.google.com',
    'notion': 'notion.so',
    'trello': 'trello.com',
    'asana': 'asana.com',
    'monday': 'monday.com',
    'jira': 'atlassian.net',
    'confluence': 'atlassian.net',
    'evernote': 'evernote.com',
    'onenote': 'onenote.com',
    'dropbox': 'dropbox.com',
    'box': 'box.com',
    'onedrive': 'onedrive.live.com',
    
    # Education
    'coursera': 'coursera.org',
    'udemy': 'udemy.com',
    'edx': 'edx.org',
    'khanacademy': 'khanacademy.org',
    'khan': 'khanacademy.org',
    'codecademy': 'codecademy.com',
    'duolingo': 'duolingo.com',
    'quizlet': 'quizlet.com',
    'wikipedia': 'wikipedia.org',
    'wiki': 'wikipedia.org',
    
    # Finance
    'paypal': 'paypal.com',
    'venmo': 'venmo.com',
    'cashapp': 'cash.app',
    'mint': 'mint.com',
    'coinbase': 'coinbase.com',
    'binance': 'binance.com',
    'robinhood': 'robinhood.com',
    
    # Travel
    'google maps': 'maps.google.com',
    'maps': 'maps.google.com',
    'booking': 'booking.com',
    'airbnb': 'airbnb.com',
    'expedia': 'expedia.com',
    'tripadvisor': 'tripadvisor.com',
    'uber': 'uber.com',
    'lyft': 'lyft.com',
    
    # Games
    'steam': 'store.steampowered.com',
    'epicgames': 'epicgames.com',
    'epic': 'epicgames.com',
    'gog': 'gog.com',
    'itch': 'itch.io',
    'chess': 'chess.com',
    'lichess': 'lichess.org',
    
    # Design
    'figma': 'figma.com',
    'canva': 'canva.com',
    'adobe': 'adobe.com',
    'behance': 'behance.net',
    'dribbble': 'dribbble.com',
    'unsplash': 'unsplash.com',
    'pexels': 'pexels.com',
    
    # Other
    'translate': 'translate.google.com',
    'weather': 'weather.com',
    'imdb': 'imdb.com',
    'yelp': 'yelp.com',
    'craigslist': 'craigslist.org',
}

# Platform-specific messaging URLs
MESSAGING_URLS = {
    'messenger': 'messenger.com',
    # WhatsApp: DESKTOP APP ONLY - web disabled
    # 'whatsapp': 'DISABLED',
    'instagram': 'instagram.com/direct',
    'linkedin': 'linkedin.com/messaging',
    'twitter': 'twitter.com/messages',
    'discord': 'discord.com/channels/@me',
    'slack': 'slack.com',
    'telegram': 'web.telegram.org',
}

# Quick action URLs
QUICK_ACTIONS = {
    'email': 'gmail.com',
    'mail': 'gmail.com',
    'video call': 'meet.google.com',
    'meet': 'meet.google.com',
    'chat': 'messenger.com',
    'music': 'open.spotify.com',
    'news': 'news.google.com',
    'search': 'google.com',
}

def get_url(shortcut: str) -> str:
    """
    Get full URL from shortcut
    
    Args:
        shortcut: Short form (e.g., 'gh', 'yt', 'fb')
        
    Returns:
        Full URL or None if not found
    """
    shortcut = shortcut.lower().strip()
    
    # Check smart URL map
    if shortcut in SMART_URL_MAP:
        return SMART_URL_MAP[shortcut]
    
    # Check messaging URLs
    if shortcut in MESSAGING_URLS:
        return MESSAGING_URLS[shortcut]
    
    # Check quick actions
    if shortcut in QUICK_ACTIONS:
        return QUICK_ACTIONS[shortcut]
    
    # If ends with .com, use as-is
    if shortcut.endswith('.com') or shortcut.endswith('.org') or shortcut.endswith('.net'):
        return shortcut
    
    # Try adding .com
    return f"{shortcut}.com"

def expand_url(text: str) -> str:
    """
    Expand URLs in text
    
    Args:
        text: Text with potential shortcuts
        
    Returns:
        Text with expanded URLs
    """
    words = text.split()
    expanded = []
    
    for word in words:
        if word.lower() in SMART_URL_MAP:
            expanded.append(SMART_URL_MAP[word.lower()])
        else:
            expanded.append(word)
    
    return ' '.join(expanded)

def get_all_shortcuts() -> dict:
    """Get all available shortcuts"""
    return {
        'urls': SMART_URL_MAP,
        'messaging': MESSAGING_URLS,
        'quick_actions': QUICK_ACTIONS
    }

def search_shortcut(query: str) -> list:
    """
    Search for shortcuts matching query
    
    Args:
        query: Search query
        
    Returns:
        List of matching shortcuts
    """
    query = query.lower()
    matches = []
    
    for shortcut, url in SMART_URL_MAP.items():
        if query in shortcut or query in url:
            matches.append({
                'shortcut': shortcut,
                'url': url
            })
    
    return matches
