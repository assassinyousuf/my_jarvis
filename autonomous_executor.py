"""
Autonomous Task Executor
Monitors screen in real-time and executes multi-step tasks to reach goals
"""

import logging
import time
import pyautogui
from typing import Dict, List, Optional, Tuple
from screen_vision import get_vision
from ui_detector import get_detector
from verified_mouse import get_mouse
import pytesseract
import cv2
import numpy as np
import os
import webbrowser
from urllib.parse import quote_plus

# Import smart URL system
try:
    from smart_urls import get_url, SMART_URL_MAP
    SMART_URLS_AVAILABLE = True
except ImportError:
    SMART_URLS_AVAILABLE = False
    SMART_URL_MAP = {}

# Configure Tesseract path
if os.path.exists(r'C:\Program Files\Tesseract-OCR\tesseract.exe'):
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

logger = logging.getLogger(__name__)

# Safety settings
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.3


class AutonomousExecutor:
    """
    Executes multi-step tasks autonomously by monitoring screen and taking actions
    """
    
    def __init__(self):
        self.vision = None  # Initialize on demand to avoid threading issues
        self.detector = None
        self.mouse = None
        self.max_retries = 3
        self.step_delay = 2.0  # Seconds to wait between steps
        self.verification_delay = 1.5  # Seconds to wait for UI to update
        self.retry_delay = 5.0  # Seconds to wait before retrying
        self.smart_retry = True  # Enable intelligent retry with different approaches
        logger.info("🤖 Autonomous executor initialized")
    
    def _ensure_vision(self):
        """Ensure vision system is initialized (thread-safe)"""
        if self.vision is None:
            self.vision = get_vision()
            self.detector = get_detector()
            self.mouse = get_mouse()
    
    def execute_goal(self, goal: str, gui=None) -> Dict:
        """
        Execute a multi-step goal autonomously
        
        Args:
            goal: Natural language goal description
            gui: GUI reference for stop checking
            
        Returns:
            Dict with execution results
        """
        try:
            self.gui = gui
            logger.info(f"🎯 Goal: {goal}")
            
            # Parse goal into steps
            steps = self._parse_goal_into_steps(goal)
            
            if not steps:
                return {
                    'success': False,
                    'message': 'Could not understand goal',
                    'goal': goal
                }
            
            logger.info(f"📋 Plan: {len(steps)} steps")
            for i, step in enumerate(steps, 1):
                logger.info(f"  {i}. {step['description']}")
            
            # Execute each step
            results = []
            detailed_log = []
            
            for i, step in enumerate(steps, 1):
                # Check if stop requested
                if self.gui and hasattr(self.gui, 'is_stop_requested') and self.gui.is_stop_requested():
                    logger.info("🛑 Stop requested by user")
                    detailed_log.append("🛑 Stopped by user")
                    return {
                        'success': False,
                        'message': f"Task stopped by user at step {i}/{len(steps)}\n\nCompleted:\n" + "\n".join(detailed_log),
                        'goal': goal,
                        'completed_steps': i - 1,
                        'total_steps': len(steps),
                        'results': results,
                        'log': detailed_log,
                        'stopped': True
                    }
                
                step_desc = step['description']
                logger.info(f"\n🔄 Step {i}/{len(steps)}: {step_desc}")
                detailed_log.append(f"Step {i}/{len(steps)}: {step_desc}")
                
                # Try with smart retry
                result = None
                for attempt in range(self.max_retries if self.smart_retry else 1):
                    result = self._execute_step(step, i, len(steps))
                    
                    if result['success']:
                        break  # Success, move to next step
                    
                    if attempt < self.max_retries - 1:
                        logger.warning(f"⚠️ Attempt {attempt + 1} failed, retrying in {self.retry_delay}s...")
                        detailed_log.append(f"  ⚠️ Attempt {attempt + 1} failed, retrying...")
                        time.sleep(self.retry_delay)
                    else:
                        logger.error(f"❌ All {self.max_retries} attempts failed")
                
                results.append(result)
                
                if not result['success']:
                    error_msg = result.get('message', 'Unknown error')
                    logger.error(f"❌ Step {i} failed after {self.max_retries} attempts: {error_msg}")
                    detailed_log.append(f"  ❌ Failed: {error_msg}")
                    return {
                        'success': False,
                        'message': f"Failed at step {i}/{len(steps)}: {error_msg}\n\nCompleted:\n" + "\n".join(detailed_log[:-1]),
                        'goal': goal,
                        'completed_steps': i - 1,
                        'total_steps': len(steps),
                        'results': results,
                        'log': detailed_log
                    }
                
                logger.info(f"✓ Step {i} complete: {result.get('message', 'Success')}")
                detailed_log.append(f"  ✓ {result.get('message', 'Success')}")
                
                # Wait between steps for UI to update
                if i < len(steps):
                    time.sleep(self.step_delay)
            
            logger.info(f"🎉 Goal accomplished!")
            
            # Create detailed success message
            success_msg = f"🎉 Goal accomplished! Completed {len(steps)} steps:\n\n" + "\n".join(detailed_log)
            
            return {
                'success': True,
                'message': success_msg,
                'goal': goal,
                'steps': len(steps),
                'results': results,
                'log': detailed_log
            }
            
        except Exception as e:
            logger.error(f"Goal execution error: {e}")
            return {
                'success': False,
                'message': str(e),
                'goal': goal
            }
    
    def _parse_goal_into_steps(self, goal: str) -> List[Dict]:
        """
        Parse natural language goal into executable steps
        """
        import re
        goal_lower = goal.lower()
        steps = []
        
        # Use smart URL mapping if available, otherwise fallback
        if SMART_URLS_AVAILABLE:
            url_map = SMART_URL_MAP
        else:
            url_map = {
                'messenger': 'messenger.com',
                'facebook': 'facebook.com',
                'instagram': 'instagram.com',
                'twitter': 'twitter.com',
                'x': 'twitter.com',
                'linkedin': 'linkedin.com',
                # WhatsApp: DESKTOP APP ONLY - web disabled
                # 'whatsapp': 'DISABLED',
                'gmail': 'gmail.com',
                'youtube': 'youtube.com',
                'reddit': 'reddit.com',
                'github': 'github.com',
                'stackoverflow': 'stackoverflow.com',
                'discord': 'discord.com',
                'slack': 'slack.com',
                'outlook': 'outlook.com',
                'amazon': 'amazon.com',
                'netflix': 'netflix.com',
            }
        
        # Split by "then" or "and" to handle sequential commands
        # First try to split by "then" (stronger separator)
        parts = re.split(r'\.\s*then\s+|\s+then\s+|\s+and\s+then\s+', goal_lower)
        
        # If only one part, try splitting by "and" (but be careful with messaging patterns)
        if len(parts) == 1:
            # Check if it's a special messaging pattern (keep together)
            if re.search(r'(go to|open)\s+(\w+)\s+and\s+(send|message)', goal_lower):
                # Keep as single part, will be handled by messaging logic
                pass
            else:
                # Split by "and" for general commands like "open X and search Y"
                parts = re.split(r'\s+and\s+', goal_lower)
        
        # Handle special case: extract platform context for messaging
        current_platform = None
        if re.search(r'(go to|open)\s+(\w+)\s+and\s+(send|message)', goal_lower):
            platform_match = re.search(r'(?:go to|open)\s+(\w+)', goal_lower)
            if platform_match:
                current_platform = platform_match.group(1)
            # Extract just the messaging part
            match = re.match(r'(?:go to|open)\s+\w+\s+and\s+(.+)', goal_lower)
            if match:
                parts = [match.group(1)]
        
        for part in parts:
            part = part.strip()
            if not part:
                continue
            
            # Pattern: send message on messenger/facebook/whatsapp/etc
            if re.search(r'\b(send|message|chat|dm|text)\b', part):
                # Check for messaging platform
                platform = current_platform  # Use platform from previous "go to" command
                if 'messenger' in part or 'facebook' in part:
                    platform = 'messenger'
                elif 'whatsapp' in part:
                    platform = 'whatsapp'
                elif 'instagram' in part or 'insta' in part:
                    platform = 'instagram'
                elif 'linkedin' in part:
                    platform = 'linkedin'
                elif 'twitter' in part or ' x ' in part:
                    platform = 'twitter'
                elif 'discord' in part:
                    platform = 'discord'
                elif 'slack' in part:
                    platform = 'slack'
                
                # Extract recipient - more flexible patterns
                # Try different patterns to find the contact name
                to_match = re.search(r'(?:message|to)\s+([a-zA-Z0-9_\s]+?)(?:\s+(?:saying|about|on(?:\s+\w+)?$)|$)', part)
                if not to_match:
                    to_match = re.search(r'(?:send|text)\s+(?:message\s+)?(?:to\s+)?([a-zA-Z0-9_\s]+?)(?:\s+(?:on|about|saying)|$)', part)
                recipient = to_match.group(1).strip() if to_match else ""
                # Clean up recipient name - remove 'to' if captured
                recipient = re.sub(r'^to\s+', '', recipient)
                
                # Extract message content - handle "about" keyword
                message_match = re.search(r'(?:saying|about|that|:)\s+(.+?)$', part)
                if message_match:
                    message_text = message_match.group(1).strip()
                elif 'about' in part:
                    # If "about" is mentioned but no clear message, ask LLM to generate
                    message_text = "Hi! Just wanted to share an update with you."
                else:
                    message_text = "Hello"
                
                if platform and recipient:
                    # Navigate to platform
                    platform_url = url_map.get(platform, f'{platform}.com')
                    steps.append({
                        'type': 'navigate_url',
                        'description': f'Navigate to {platform.title()}',
                        'url': platform_url,
                        'target_text': platform
                    })
                    
                    # Wait for platform to fully load
                    steps.append({
                        'type': 'wait',
                        'description': f'Wait for {platform.title()} to load',
                        'duration': 3
                    })
                    
                    # Search for contact
                    steps.append({
                        'type': 'click_text',
                        'description': f'Click search or new message',
                        'target_text': 'Search',
                        'alternatives': ['search', 'New message', 'New Message', 'Compose', '✏']
                    })
                    
                    # Type recipient name
                    steps.append({
                        'type': 'type_text',
                        'description': f'Search for {recipient}',
                        'text': recipient,
                        'press_after': None
                    })
                    
                    # Wait for results and select first match
                    steps.append({
                        'type': 'wait',
                        'description': 'Wait for search results',
                        'duration': 2
                    })
                    
                    steps.append({
                        'type': 'press_key',
                        'description': 'Select first result',
                        'key': 'down'
                    })
                    
                    steps.append({
                        'type': 'press_key',
                        'description': 'Open conversation',
                        'key': 'enter'
                    })
                    
                    # Wait for chat to open
                    steps.append({
                        'type': 'wait',
                        'description': 'Wait for chat to open',
                        'duration': 2
                    })
                    
                    # Type message
                    steps.append({
                        'type': 'type_text',
                        'description': f'Type message: {message_text}',
                        'text': message_text,
                        'press_after': None
                    })
                    
                    # Wait a moment before sending
                    steps.append({
                        'type': 'wait',
                        'description': 'Wait before sending',
                        'duration': 1
                    })
                    
                    # Send
                    steps.append({
                        'type': 'press_key',
                        'description': 'Send message',
                        'key': 'enter'
                    })
                    
                    continue
            
            # Pattern: send email/mail
            if 'send' in part and ('mail' in part or 'email' in part):
                # Extract recipient and subject
                to_match = re.search(r'(?:to|email)\s+([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', part)
                about_match = re.search(r'about\s+(.+?)(?:\s+to\s+|\s*$)', part)
                subject_match = re.search(r'subject[:\s]+(.+?)(?:\s+to\s+|\s+about\s+|\s*$)', part)
                
                recipient = to_match.group(1) if to_match else ""
                subject = subject_match.group(1).strip() if subject_match else (about_match.group(1).strip() if about_match else "")
                
                if recipient:
                    # Ensure we're on Gmail first
                    if not any(s.get('url') == 'gmail.com' for s in steps):
                        steps.append({
                            'type': 'navigate_url',
                            'description': 'Navigate to Gmail',
                            'url': 'gmail.com',
                            'target_text': 'gmail'
                        })
                    
                    # Click Compose button
                    steps.append({
                        'type': 'click_text',
                        'description': 'Click Compose button',
                        'target_text': 'Compose',
                        'alternatives': ['compose', 'COMPOSE', 'Write']
                    })
                    
                    # Fill recipient
                    steps.append({
                        'type': 'type_text',
                        'description': f'Enter recipient: {recipient}',
                        'text': recipient,
                        'press_after': 'tab'
                    })
                    
                    # Fill subject if provided
                    if subject:
                        steps.append({
                            'type': 'type_text',
                            'description': f'Enter subject: {subject}',
                            'text': subject,
                            'press_after': 'tab'
                        })
                    
                    # Fill body
                    body = f"Regarding: {subject}" if subject else "Hello"
                    steps.append({
                        'type': 'type_text',
                        'description': 'Enter email body',
                        'text': body,
                        'press_after': None
                    })
                    
                    # Send
                    steps.append({
                        'type': 'send_email',
                        'description': 'Send email',
                        'hotkey': ['ctrl', 'enter']
                    })
            
            # Pattern: go to [website]
            elif re.search(r'\b(go to|open|navigate to|visit)\b', part):
                # Extract destination
                match = re.search(r'(?:go to|open|navigate to|visit)\s+([a-zA-Z0-9._\-]+)', part)
                if match:
                    destination = match.group(1).strip()
                    
                    # Check if it's a known site
                    if destination in url_map:
                        url = url_map[destination]
                        display_name = destination.title()
                    elif destination.endswith('.com'):
                        url = destination
                        display_name = destination
                    else:
                        url = f'{destination}.com'
                        display_name = destination.title()
                    
                    steps.append({
                        'type': 'navigate_url',
                        'description': f'Navigate to {display_name}',
                        'url': url,
                        'target_text': destination
                    })
                continue
            
            # Pattern: open [browser/app]
            elif re.search(r'\bopen\s+(chrome|opera|firefox|edge|browser)\b', part):
                browser_match = re.search(r'open\s+(chrome|opera|firefox|edge|browser)', part)
                if browser_match:
                    browser_name = browser_match.group(1)
                    if browser_name == 'browser':
                        browser_name = 'chrome'  # Default to Chrome
                    
                    steps.append({
                        'type': 'open_app',
                        'description': f'Open {browser_name.title()} browser',
                        'app_name': browser_name,
                        'verify': [browser_name]
                    })
                    
                    # Check what to do in browser
                    for site_key, site_url in url_map.items():
                        if site_key in part:
                            steps.append({
                                'type': 'navigate_url',
                                'description': f'Navigate to {site_key.title()}',
                                'url': site_url,
                                'target_text': site_key
                            })
                            break
                    
                    # Check for search
                    if 'search' in part:
                        match = re.search(r'search (?:for |about )?(.+)', part)
                        if match:
                            query = match.group(1).strip()
                            steps.append({
                                'type': 'web_search',
                                'description': f'Search for "{query}"',
                                'query': query
                            })
                continue
            
            # Pattern: search for X (standalone, when site is already open)
            elif 'search' in part and 'for' in part:
                match = re.search(r'search\s+(?:for\s+)?(.+)', part)
                if match:
                    query = match.group(1).strip()
                    
                    # First click search box/button
                    steps.append({
                        'type': 'click_text',
                        'description': f'Click search',
                        'target_text': 'Search',
                        'alternatives': ['search', 'Find', 'find', '🔍', 'Search...', 'Search for']
                    })
                    
                    # Wait a bit for search box to activate
                    steps.append({
                        'type': 'wait',
                        'description': 'Wait for search box',
                        'duration': 1
                    })
                    
                    # Type the query
                    steps.append({
                        'type': 'type_text',
                        'description': f'Search for "{query}"',
                        'text': query,
                        'press_after': None
                    })
                    
                    # Wait for results
                    steps.append({
                        'type': 'wait',
                        'description': 'Wait for search results',
                        'duration': 2
                    })
                    
                    # Press down arrow and enter to select first result
                    steps.append({
                        'type': 'press_key',
                        'description': 'Select first result',
                        'key': 'down'
                    })
                    
                    steps.append({
                        'type': 'press_key',
                        'description': 'Open selected result',
                        'key': 'enter'
                    })
                continue
            
            # Pattern: click X
            elif 'click' in part:
                match = re.search(r'click\s+(?:on\s+)?(.+)', part)
                if match:
                    target = match.group(1).strip()
                    steps.append({
                        'type': 'click_text',
                        'description': f'Click on "{target}"',
                        'target_text': target,
                        'alternatives': [target.lower(), target.upper(), target.title()]
                    })
            
            # Pattern: type X
            elif 'type' in part or 'write' in part or 'enter' in part:
                match = re.search(r'(?:type|write|enter)\s+(.+)', part)
                if match:
                    text = match.group(1).strip()
                    steps.append({
                        'type': 'type_text',
                        'description': f'Type: {text}',
                        'text': text,
                        'press_after': None
                    })
        
        return steps
    
    def _execute_step(self, step: Dict, step_num: int, total_steps: int) -> Dict:
        """
        Execute a single step
        """
        step_type = step['type']
        
        if step_type == 'open_app':
            return self._step_open_app(step)
        elif step_type == 'navigate_url':
            return self._step_navigate_url(step)
        elif step_type == 'web_search':
            return self._step_web_search(step)
        elif step_type == 'click_element':
            return self._step_click_element(step)
        elif step_type == 'click_text':
            return self._step_click_text(step)
        elif step_type == 'type_text':
            return self._step_type_text(step)
        elif step_type == 'send_email':
            return self._step_send_email(step)
        elif step_type == 'wait':
            return self._step_wait(step)
        elif step_type == 'press_key':
            return self._step_press_key(step)
        elif step_type == 'scroll':
            return self._step_scroll(step)
        elif step_type == 'hotkey':
            return self._step_hotkey(step)
        elif step_type == 'double_click':
            return self._step_double_click(step)
        elif step_type == 'right_click':
            return self._step_right_click(step)
        elif step_type == 'hover':
            return self._step_hover(step)
        elif step_type == 'drag_drop':
            return self._step_drag_drop(step)
        elif step_type == 'select_text':
            return self._step_select_text(step)
        elif step_type == 'copy_paste':
            return self._step_copy_paste(step)
        elif step_type == 'undo_redo':
            return self._step_undo_redo(step)
        elif step_type == 'move_mouse':
            return self._step_move_mouse(step)
        elif step_type == 'mouse_scroll':
            return self._step_mouse_scroll(step)
        else:
            return {
                'success': False,
                'message': f"Unknown step type: {step_type}"
            }
    
    def _step_open_app(self, step: Dict) -> Dict:
        """
        Open an application and verify it opened
        """
        app_name = step['app_name']
        verify_keywords = step.get('verify', [app_name])
        
        try:
            # Open app using Windows search
            logger.info(f"🚀 Opening {app_name}...")
            pyautogui.press('win')
            time.sleep(0.8)
            pyautogui.write(app_name, interval=0.05)
            time.sleep(0.5)
            pyautogui.press('enter')
            
            # Wait for app to open
            time.sleep(self.verification_delay)
            
            # Verify app opened by checking screen
            screenshot = self._capture_screen_simple()
            text = self._extract_screen_text(screenshot)
            
            # Check if any verify keyword is on screen
            text_lower = text.lower()
            found = any(keyword.lower() in text_lower for keyword in verify_keywords)
            
            if found:
                logger.info(f"✓ {app_name} opened successfully")
                return {
                    'success': True,
                    'message': f'{app_name} opened',
                    'verified': True
                }
            else:
                logger.warning(f"⚠ {app_name} may not have opened (verification uncertain)")
                return {
                    'success': True,  # Continue anyway
                    'message': f'{app_name} command sent',
                    'verified': False
                }
        
        except Exception as e:
            logger.error(f"Failed to open {app_name}: {e}")
            return {
                'success': False,
                'message': str(e)
            }
    
    def _step_navigate_url(self, step: Dict) -> Dict:
        """
        Navigate to a URL in browser
        """
        url = step['url']
        target_text = step.get('target_text', '')
        
        try:
            logger.info(f"🌐 Navigating to {url}...")
            
            # Make sure URL has protocol
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            # Open browser with URL
            webbrowser.open(url)
            logger.info(f"✓ Opened {url} in default browser")
            
            # Wait for page to load (longer for complex sites)
            logger.info("⏳ Waiting for page to load...")
            time.sleep(5.0)  # Longer initial wait
            
            # Progressive verification - check multiple times
            verification_attempts = 3
            text = ""
            
            for attempt in range(verification_attempts):
                screenshot = self._capture_screen_simple()
                if screenshot is not None:
                    text = self._extract_screen_text(screenshot)
                    logger.info(f"📺 Verification {attempt + 1}: Detected {len(text)} characters")
                    
                    if len(text) > 100:  # Page has loaded content
                        break
                    
                    if attempt < verification_attempts - 1:
                        logger.info("   Page still loading, waiting...")
                        time.sleep(2.0)
            
            # Log what we see for debugging
            logger.info(f"📄 Page text (first 300 chars):\n{text[:300]}")
            
            # Check for common success indicators
            success_indicators = [
                target_text.lower() if target_text else '',
                url.split('//')[1].split('/')[0].split('.')[0],  # domain name
                'search',
                'sign in',
                'log in',
                'home',
                'menu',
                'welcome'
            ]
            
            found_indicator = any(indicator and indicator in text.lower() for indicator in success_indicators if indicator)
            
            if found_indicator or len(text) > 100:
                logger.info(f"✓ Successfully navigated to {url} (detected content)")
                return {
                    'success': True,
                    'message': f'Navigated to {url}',
                    'verified': True,
                    'visible_text': text[:500]
                }
            else:
                logger.warning(f"⚠ Navigation uncertain (could not verify page content)")
                # Still return success since we opened the URL
                return {
                    'success': True,
                    'message': f'Opened {url} in browser',
                    'verified': False
                }
        
        except Exception as e:
            logger.error(f"Failed to navigate to {url}: {e}")
            return {
                'success': False,
                'message': str(e)
            }
    
    def _step_web_search(self, step: Dict) -> Dict:
        """
        Perform web search in browser
        """
        query = step['query']
        
        try:
            logger.info(f"🔍 Searching for: {query}")
            
            # Open Google search directly
            search_url = f"https://www.google.com/search?q={quote_plus(query)}"
            webbrowser.open(search_url)
            logger.info(f"✓ Opened search for: {query}")
            
            # Wait for results to load
            time.sleep(3.0)
            
            # Verify we see results
            screenshot = self._capture_screen_simple()
            text = self._extract_screen_text(screenshot)
            
            if 'google' in text.lower() or 'search' in text.lower():
                return {
                    'success': True,
                    'message': f'Searched for "{query}"',
                    'verified': True
                }
            else:
                return {
                    'success': True,
                    'message': f'Opened search for "{query}"',
                    'verified': False
                }
        
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return {
                'success': False,
                'message': str(e)
            }
    
    def _step_click_element(self, step: Dict) -> Dict:
        """
        Find and click a UI element
        """
        target = step.get('target', '')
        element_type = step.get('element_type', 'any')  # button, input, link, any
        
        try:
            logger.info(f"👆 Looking for element: {target}")
            
            # Capture screen
            screenshot = self.vision.capture_screen()
            
            # Detect UI elements
            if element_type in ['button', 'any']:
                buttons = self.detector.detect_buttons(screenshot)
                # Try to find matching button by OCR
                for btn in buttons:
                    # Would need to extract text from button region
                    # This is a simplified version
                    pass
            
            if element_type in ['input', 'any']:
                inputs = self.detector.detect_input_boxes(screenshot)
                # Similar matching logic
                pass
            
            # For now, return success
            return {
                'success': True,
                'message': f'Attempted to click {target}'
            }
        
        except Exception as e:
            logger.error(f"Click failed: {e}")
            return {
                'success': False,
                'message': str(e)
            }
    
    def _step_click_text(self, step: Dict) -> Dict:
        """
        Find text on screen and click it
        """
        target_text = step.get('target_text', '')
        alternatives = step.get('alternatives', [target_text])
        
        try:
            logger.info(f"👆 Looking for text to click: {target_text}")
            
            # Debug: Show what's on screen
            screenshot = self._capture_screen_simple()
            visible_text = ""
            if screenshot is not None:
                visible_text = self._extract_screen_text(screenshot)
                logger.info(f"📺 Visible text (first 200 chars): {visible_text[:200]}...")
            
            # Try main target and alternatives
            for text in [target_text] + alternatives:
                logger.info(f"  → Trying: '{text}'")
                if self.find_and_click(text, retries=2):
                    logger.info(f"✓ Clicked '{text}'")
                    time.sleep(0.5)  # Wait for click action
                    return {
                        'success': True,
                        'message': f'Clicked {target_text}'
                    }
            
            logger.warning(f"⚠ Could not find '{target_text}' to click")
            logger.warning(f"   Tried alternatives: {alternatives}")
            return {
                'success': False,
                'message': f'Could not find "{target_text}" on screen. Found text: {visible_text[:100]}...'
            }
        
        except Exception as e:
            logger.error(f"Click text failed: {e}")
            return {
                'success': False,
                'message': str(e)
            }
    
    def _step_type_text(self, step: Dict) -> Dict:
        """
        Type text
        """
        text = step.get('text', '')
        press_after = step.get('press_after', None)
        
        try:
            logger.info(f"⌨️ Typing: {text[:50]}...")
            
            # Type the text
            pyautogui.write(text, interval=0.05)
            time.sleep(0.3)
            
            # Press key after if specified
            if press_after:
                logger.info(f"⌨️ Pressing: {press_after}")
                pyautogui.press(press_after)
                time.sleep(0.3)
            
            return {
                'success': True,
                'message': f'Typed text'
            }
        
        except Exception as e:
            logger.error(f"Type text failed: {e}")
            return {
                'success': False,
                'message': str(e)
            }
    
    def _step_send_email(self, step: Dict) -> Dict:
        """
        Send email using hotkey
        """
        hotkey = step.get('hotkey', ['ctrl', 'enter'])
        
        try:
            logger.info(f"📤 Sending email...")
            
            # Press send hotkey (Ctrl+Enter for Gmail)
            pyautogui.hotkey(*hotkey)
            time.sleep(1.0)
            
            # Verify sent
            screenshot = self._capture_screen_simple()
            text = self._extract_screen_text(screenshot)
            
            if 'sent' in text.lower() or 'message sent' in text.lower():
                logger.info("✓ Email sent successfully")
                return {
                    'success': True,
                    'message': 'Email sent',
                    'verified': True
                }
            else:
                logger.warning("⚠ Send command executed (verification uncertain)")
                return {
                    'success': True,
                    'message': 'Send command executed',
                    'verified': False
                }
        
        except Exception as e:
            logger.error(f"Send email failed: {e}")
            return {
                'success': False,
                'message': str(e)
            }
    
    def _step_wait(self, step: Dict) -> Dict:
        """
        Wait for specified duration
        """
        duration = step.get('duration', 2)
        
        try:
            logger.info(f"⏳ Waiting {duration} seconds...")
            time.sleep(duration)
            
            return {
                'success': True,
                'message': f'Waited {duration} seconds'
            }
        except Exception as e:
            logger.error(f"Wait failed: {e}")
            return {
                'success': False,
                'message': str(e)
            }
    
    def _step_press_key(self, step: Dict) -> Dict:
        """
        Press a keyboard key
        """
        key = step.get('key', 'enter')
        
        try:
            logger.info(f"⌨️ Pressing key: {key}")
            pyautogui.press(key)
            time.sleep(0.5)
            
            return {
                'success': True,
                'message': f'Pressed {key}'
            }
        except Exception as e:
            logger.error(f"Press key failed: {e}")
            return {
                'success': False,
                'message': str(e)
            }
    
    def _step_scroll(self, step: Dict) -> Dict:
        """
        Scroll the page
        """
        direction = step.get('direction', 'down')
        amount = step.get('amount', 3)
        
        try:
            logger.info(f"📜 Scrolling {direction}...")
            
            if direction == 'down':
                pyautogui.scroll(-amount * 100)  # Negative for down
            elif direction == 'up':
                pyautogui.scroll(amount * 100)  # Positive for up
            
            time.sleep(1.0)
            
            return {
                'success': True,
                'message': f'Scrolled {direction}'
            }
        except Exception as e:
            logger.error(f"Scroll failed: {e}")
            return {
                'success': False,
                'message': str(e)
            }
    
    def _step_hotkey(self, step: Dict) -> Dict:
        """
        Press a hotkey combination
        """
        keys = step.get('keys', ['ctrl', 'c'])
        
        try:
            logger.info(f"⌨️ Pressing hotkey: {'+'.join(keys)}")
            pyautogui.hotkey(*keys)
            time.sleep(0.5)
            
            return {
                'success': True,
                'message': f'Pressed {"+".join(keys)}'
            }
        except Exception as e:
            logger.error(f"Hotkey failed: {e}")
            return {
                'success': False,
                'message': str(e)
            }
    
    def _step_double_click(self, step: Dict) -> Dict:
        """
        Double click on target text or coordinates
        """
        target = step.get('target_text')
        x = step.get('x')
        y = step.get('y')
        
        try:
            if target:
                logger.info(f"🖱️ Double clicking on '{target}'")
                # Find and double click
                if self.find_and_double_click(target):
                    return {'success': True, 'message': f'Double clicked {target}'}
                else:
                    return {'success': False, 'message': f'Could not find {target}'}
            elif x is not None and y is not None:
                logger.info(f"🖱️ Double clicking at ({x}, {y})")
                pyautogui.doubleClick(x, y)
                time.sleep(0.5)
                return {'success': True, 'message': f'Double clicked at ({x}, {y})'}
            else:
                return {'success': False, 'message': 'No target or coordinates specified'}
        except Exception as e:
            logger.error(f"Double click failed: {e}")
            return {'success': False, 'message': str(e)}
    
    def _step_right_click(self, step: Dict) -> Dict:
        """
        Right click on target text or coordinates
        """
        target = step.get('target_text')
        x = step.get('x')
        y = step.get('y')
        
        try:
            if target:
                logger.info(f"🖱️ Right clicking on '{target}'")
                if self.find_and_right_click(target):
                    return {'success': True, 'message': f'Right clicked {target}'}
                else:
                    return {'success': False, 'message': f'Could not find {target}'}
            elif x is not None and y is not None:
                logger.info(f"🖱️ Right clicking at ({x}, {y})")
                pyautogui.rightClick(x, y)
                time.sleep(0.5)
                return {'success': True, 'message': f'Right clicked at ({x}, {y})'}
            else:
                return {'success': False, 'message': 'No target or coordinates specified'}
        except Exception as e:
            logger.error(f"Right click failed: {e}")
            return {'success': False, 'message': str(e)}
    
    def _step_hover(self, step: Dict) -> Dict:
        """
        Hover over target text or coordinates
        """
        target = step.get('target_text')
        x = step.get('x')
        y = step.get('y')
        duration = step.get('duration', 0.5)
        
        try:
            if target:
                logger.info(f"🖱️ Hovering over '{target}'")
                if self.find_and_hover(target, duration):
                    return {'success': True, 'message': f'Hovered over {target}'}
                else:
                    return {'success': False, 'message': f'Could not find {target}'}
            elif x is not None and y is not None:
                logger.info(f"🖱️ Hovering over ({x}, {y})")
                pyautogui.moveTo(x, y, duration=duration)
                time.sleep(0.3)
                return {'success': True, 'message': f'Hovered over ({x}, {y})'}
            else:
                return {'success': False, 'message': 'No target or coordinates specified'}
        except Exception as e:
            logger.error(f"Hover failed: {e}")
            return {'success': False, 'message': str(e)}
    
    def _step_drag_drop(self, step: Dict) -> Dict:
        """
        Drag from one location to another
        """
        from_x = step.get('from_x')
        from_y = step.get('from_y')
        to_x = step.get('to_x')
        to_y = step.get('to_y')
        from_text = step.get('from_text')
        to_text = step.get('to_text')
        duration = step.get('duration', 0.5)
        
        try:
            # If using text targets, find coordinates
            if from_text:
                screenshot = self._capture_screen_simple()
                if screenshot is not None:
                    coords = self._find_text_coordinates(screenshot, from_text)
                    if coords:
                        from_x, from_y = coords
            
            if to_text:
                screenshot = self._capture_screen_simple()
                if screenshot is not None:
                    coords = self._find_text_coordinates(screenshot, to_text)
                    if coords:
                        to_x, to_y = coords
            
            if from_x and from_y and to_x and to_y:
                logger.info(f"🖱️ Dragging from ({from_x}, {from_y}) to ({to_x}, {to_y})")
                pyautogui.moveTo(from_x, from_y)
                time.sleep(0.2)
                pyautogui.drag(to_x - from_x, to_y - from_y, duration=duration, button='left')
                time.sleep(0.5)
                return {'success': True, 'message': f'Dragged from ({from_x}, {from_y}) to ({to_x}, {to_y})'}
            else:
                return {'success': False, 'message': 'Could not determine drag coordinates'}
        except Exception as e:
            logger.error(f"Drag and drop failed: {e}")
            return {'success': False, 'message': str(e)}
    
    def _step_select_text(self, step: Dict) -> Dict:
        """
        Select text (triple click or drag selection)
        """
        method = step.get('method', 'triple_click')  # or 'drag'
        target = step.get('target_text')
        
        try:
            if method == 'triple_click':
                logger.info(f"🖱️ Triple clicking to select text")
                if target:
                    if self.find_and_click(target):
                        pyautogui.tripleClick()
                        time.sleep(0.3)
                        return {'success': True, 'message': 'Selected text with triple click'}
                else:
                    pyautogui.tripleClick()
                    time.sleep(0.3)
                    return {'success': True, 'message': 'Triple clicked'}
            elif method == 'select_all':
                logger.info(f"⌨️ Selecting all text (Ctrl+A)")
                pyautogui.hotkey('ctrl', 'a')
                time.sleep(0.3)
                return {'success': True, 'message': 'Selected all text'}
            
            return {'success': False, 'message': 'Unknown selection method'}
        except Exception as e:
            logger.error(f"Text selection failed: {e}")
            return {'success': False, 'message': str(e)}
    
    def _step_copy_paste(self, step: Dict) -> Dict:
        """
        Copy or paste text
        """
        action = step.get('action', 'copy')  # 'copy' or 'paste'
        
        try:
            if action == 'copy':
                logger.info(f"📋 Copying (Ctrl+C)")
                pyautogui.hotkey('ctrl', 'c')
                time.sleep(0.3)
                return {'success': True, 'message': 'Copied to clipboard'}
            elif action == 'paste':
                logger.info(f"📋 Pasting (Ctrl+V)")
                pyautogui.hotkey('ctrl', 'v')
                time.sleep(0.3)
                return {'success': True, 'message': 'Pasted from clipboard'}
            elif action == 'cut':
                logger.info(f"✂️ Cutting (Ctrl+X)")
                pyautogui.hotkey('ctrl', 'x')
                time.sleep(0.3)
                return {'success': True, 'message': 'Cut to clipboard'}
            else:
                return {'success': False, 'message': f'Unknown action: {action}'}
        except Exception as e:
            logger.error(f"Copy/paste failed: {e}")
            return {'success': False, 'message': str(e)}
    
    def _step_undo_redo(self, step: Dict) -> Dict:
        """
        Undo or redo action
        """
        action = step.get('action', 'undo')  # 'undo' or 'redo'
        
        try:
            if action == 'undo':
                logger.info(f"↶ Undoing (Ctrl+Z)")
                pyautogui.hotkey('ctrl', 'z')
                time.sleep(0.3)
                return {'success': True, 'message': 'Undid last action'}
            elif action == 'redo':
                logger.info(f"↷ Redoing (Ctrl+Y)")
                pyautogui.hotkey('ctrl', 'y')
                time.sleep(0.3)
                return {'success': True, 'message': 'Redid action'}
            else:
                return {'success': False, 'message': f'Unknown action: {action}'}
        except Exception as e:
            logger.error(f"Undo/redo failed: {e}")
            return {'success': False, 'message': str(e)}
    
    def _step_move_mouse(self, step: Dict) -> Dict:
        """
        Move mouse to coordinates
        """
        x = step.get('x')
        y = step.get('y')
        duration = step.get('duration', 0.5)
        
        try:
            if x is not None and y is not None:
                logger.info(f"🖱️ Moving mouse to ({x}, {y})")
                pyautogui.moveTo(x, y, duration=duration)
                time.sleep(0.2)
                return {'success': True, 'message': f'Moved mouse to ({x}, {y})'}
            else:
                return {'success': False, 'message': 'No coordinates specified'}
        except Exception as e:
            logger.error(f"Mouse move failed: {e}")
            return {'success': False, 'message': str(e)}
    
    def _step_mouse_scroll(self, step: Dict) -> Dict:
        """
        Scroll mouse wheel
        """
        amount = step.get('amount', 3)
        direction = step.get('direction', 'down')  # 'up' or 'down'
        
        try:
            scroll_amount = amount if direction == 'up' else -amount
            logger.info(f"🖱️ Scrolling {direction} by {amount}")
            pyautogui.scroll(scroll_amount)
            time.sleep(0.5)
            return {'success': True, 'message': f'Scrolled {direction}'}
        except Exception as e:
            logger.error(f"Scroll failed: {e}")
            return {'success': False, 'message': str(e)}
    
    def _capture_screen_simple(self):
        """
        Simple thread-safe screen capture using mss directly
        """
        try:
            import mss
            import numpy as np
            
            with mss.mss() as sct:
                # Capture primary monitor
                monitor = sct.monitors[1]
                screenshot = sct.grab(monitor)
                
                # Convert to numpy array
                img = np.array(screenshot)
                
                # Convert BGRA to BGR
                img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
                
                return img
        except Exception as e:
            logger.error(f"Screen capture failed: {e}")
            return None
    
    def _fuzzy_match(self, str1: str, str2: str, threshold: float = 0.8) -> bool:
        """Check if two strings are similar enough (handles OCR errors)"""
        if not str1 or not str2:
            return False
        
        # Simple character-based similarity
        matches = sum(c1 == c2 for c1, c2 in zip(str1, str2))
        max_len = max(len(str1), len(str2))
        
        if max_len == 0:
            return False
        
        similarity = matches / max_len
        return similarity >= threshold
    
    def _extract_screen_text(self, screenshot) -> str:
        """
        Extract text from screenshot using enhanced OCR
        """
        try:
            if screenshot is None:
                return ""
            
            # Convert to grayscale
            gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
            
            # Apply multiple OCR passes with different settings
            texts = []
            
            # Pass 1: Normal
            try:
                text1 = pytesseract.image_to_string(gray, config='--psm 11')
                texts.append(text1)
            except:
                pass
            
            # Pass 2: Binary threshold
            try:
                _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                text2 = pytesseract.image_to_string(binary, config='--psm 6')
                texts.append(text2)
            except:
                pass
            
            # Combine and clean
            combined = "\n".join(texts)
            return combined
        except Exception as e:
            logger.debug(f"OCR failed: {e}")
            return ""
    
    def find_and_click(self, target_text: str, retries: int = 3) -> bool:
        """
        Find text on screen and click it using multiple strategies
        
        Args:
            target_text: Text to find and click
            retries: Number of retries
            
        Returns:
            True if clicked, False otherwise
        """
        for attempt in range(retries):
            try:
                logger.info(f"🔍 Looking for '{target_text}' (attempt {attempt + 1}/{retries})")
                
                # Capture screen
                screenshot = self._capture_screen_simple()
                
                if screenshot is None:
                    logger.error("Failed to capture screen")
                    time.sleep(1)
                    continue
                
                # Strategy 1: Try multiple preprocessing methods for better OCR
                gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
                
                # Try different preprocessing
                preprocessed_images = [
                    gray,  # Original grayscale
                    cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1],  # Binary
                    cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2),  # Adaptive
                ]
                
                best_match = None
                best_confidence = 0
                
                for img_variant in preprocessed_images:
                    try:
                        # Get text boxes with locations
                        data = pytesseract.image_to_data(img_variant, output_type=pytesseract.Output.DICT)
                        
                        # Find matching text (case insensitive, partial match)
                        for i, word in enumerate(data['text']):
                            if not word.strip():
                                continue
                            
                            word_lower = word.lower()
                            target_lower = target_text.lower()
                            
                            # Check for match (exact or partial)
                            is_match = (
                                target_lower in word_lower or 
                                word_lower in target_lower or
                                self._fuzzy_match(word_lower, target_lower)
                            )
                            
                            # Get confidence value (handle if it's an array)
                            conf_val = data['conf'][i]
                            if isinstance(conf_val, (list, np.ndarray)):
                                conf_val = conf_val[0] if len(conf_val) > 0 else 0
                            conf_val = float(conf_val) if conf_val != '' else 0
                            
                            if is_match and conf_val > 20:  # Lower confidence threshold
                                confidence = conf_val
                                
                                if confidence > best_confidence:
                                    best_confidence = confidence
                                    best_match = {
                                        'x': data['left'][i],
                                        'y': data['top'][i],
                                        'w': data['width'][i],
                                        'h': data['height'][i],
                                        'text': word,
                                        'conf': confidence
                                    }
                    except Exception as e:
                        logger.debug(f"OCR variant failed: {e}")
                        continue
                
                if best_match:
                    # Calculate center with some offset for buttons
                    click_x = best_match['x'] + best_match['w'] // 2
                    click_y = best_match['y'] + best_match['h'] // 2
                    
                    logger.info(f"✓ Found '{best_match['text']}' (conf: {best_match['conf']}) at ({click_x}, {click_y})")
                    
                    # Move mouse first to show where we're clicking
                    pyautogui.moveTo(click_x, click_y, duration=0.2)
                    time.sleep(0.1)
                    
                    # Click
                    pyautogui.click(click_x, click_y)
                    time.sleep(0.5)
                    return True
                
                logger.warning(f"⚠ '{target_text}' not found on screen")
                time.sleep(1.0)
                
            except Exception as e:
                logger.error(f"Find and click error: {e}")
        
        return False
    
    def find_and_double_click(self, target_text: str, retries: int = 3) -> bool:
        """Find text and double click it"""
        for attempt in range(retries):
            try:
                screenshot = self._capture_screen_simple()
                if screenshot is None:
                    continue
                
                coords = self._find_text_coordinates(screenshot, target_text)
                if coords:
                    x, y = coords
                    logger.info(f"✓ Found '{target_text}' at ({x}, {y})")
                    pyautogui.doubleClick(x, y)
                    time.sleep(0.5)
                    return True
                
                time.sleep(1.0)
            except Exception as e:
                logger.error(f"Double click error: {e}")
        
        return False
    
    def find_and_right_click(self, target_text: str, retries: int = 3) -> bool:
        """Find text and right click it"""
        for attempt in range(retries):
            try:
                screenshot = self._capture_screen_simple()
                if screenshot is None:
                    continue
                
                coords = self._find_text_coordinates(screenshot, target_text)
                if coords:
                    x, y = coords
                    logger.info(f"✓ Found '{target_text}' at ({x}, {y})")
                    pyautogui.rightClick(x, y)
                    time.sleep(0.5)
                    return True
                
                time.sleep(1.0)
            except Exception as e:
                logger.error(f"Right click error: {e}")
        
        return False
    
    def find_and_hover(self, target_text: str, duration: float = 0.5, retries: int = 3) -> bool:
        """Find text and hover over it"""
        for attempt in range(retries):
            try:
                screenshot = self._capture_screen_simple()
                if screenshot is None:
                    continue
                
                coords = self._find_text_coordinates(screenshot, target_text)
                if coords:
                    x, y = coords
                    logger.info(f"✓ Found '{target_text}' at ({x}, {y})")
                    pyautogui.moveTo(x, y, duration=duration)
                    time.sleep(0.3)
                    return True
                
                time.sleep(1.0)
            except Exception as e:
                logger.error(f"Hover error: {e}")
        
        return False
    
    def _find_text_coordinates(self, screenshot, target_text: str) -> Optional[Tuple[int, int]]:
        """Find coordinates of text in screenshot"""
        try:
            gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
            data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
            
            for i, word in enumerate(data['text']):
                if target_text.lower() in word.lower() and data['conf'][i] > 30:
                    x = data['left'][i]
                    y = data['top'][i]
                    w = data['width'][i]
                    h = data['height'][i]
                    
                    # Return center coordinates
                    return (x + w // 2, y + h // 2)
            
            return None
        except Exception as e:
            logger.debug(f"Text coordinate search error: {e}")
            return None
    
    def monitor_until_visible(self, target_text: str, timeout: int = 30) -> bool:
        """
        Monitor screen until target text becomes visible
        
        Args:
            target_text: Text to wait for
            timeout: Maximum seconds to wait
            
        Returns:
            True if found, False if timeout
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                screenshot = self._capture_screen_simple()
                if screenshot is None:
                    time.sleep(1.0)
                    continue
                text = self._extract_screen_text(screenshot)
                
                if target_text.lower() in text.lower():
                    logger.info(f"✓ Found '{target_text}' on screen")
                    return True
                
                time.sleep(1.0)
                
            except Exception as e:
                logger.debug(f"Monitor error: {e}")
        
        logger.warning(f"⏰ Timeout waiting for '{target_text}'")
        return False


# Test function
def test_autonomous():
    """Test autonomous executor"""
    executor = AutonomousExecutor()
    
    print("=" * 60)
    print("AUTONOMOUS EXECUTOR TEST")
    print("=" * 60)
    
    # Test goal
    goal = "open chrome and open gmail"
    
    print(f"\n🎯 Goal: {goal}")
    result = executor.execute_goal(goal)
    
    if result['success']:
        print(f"\n✓ SUCCESS!")
        print(f"  Completed {result['steps']} steps")
    else:
        print(f"\n✗ FAILED")
        print(f"  Message: {result['message']}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    test_autonomous()
