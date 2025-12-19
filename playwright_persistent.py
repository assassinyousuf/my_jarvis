"""
Persistent Playwright Browser Manager
Keeps browser sessions alive, reuses logged-in state
"""

from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page, TimeoutError as PlaywrightTimeout
import logging
import os
from typing import Optional, Dict
import atexit

logger = logging.getLogger(__name__)


class PersistentBrowser:
    """Manages persistent Playwright browser sessions"""
    
    def __init__(self):
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.contexts: Dict[str, BrowserContext] = {}
        self.pages: Dict[str, Page] = {}
        self.user_data_dir = os.path.join(os.getcwd(), "browser_data")
        
        # Ensure data directory exists
        os.makedirs(self.user_data_dir, exist_ok=True)
        
        # Register cleanup
        atexit.register(self.cleanup)
    
    def start(self):
        """Start Playwright and browser"""
        if self.browser:
            return
        
        try:
            self.playwright = sync_playwright().start()
            logger.info("Starting persistent browser...")
            
            # Launch browser with persistent context
            self.browser = self.playwright.chromium.launch_persistent_context(
                user_data_dir=self.user_data_dir,
                headless=False,
                channel="chrome",  # Use system Chrome if available
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--disable-dev-shm-usage",
                ],
                viewport={"width": 1280, "height": 720},
            )
            
            logger.info("✓ Persistent browser started")
        except Exception as e:
            logger.error(f"Failed to start browser: {e}")
            # Fallback to regular launch
            try:
                self.playwright = sync_playwright().start()
                self.browser = self.playwright.chromium.launch(headless=False)
                logger.info("✓ Browser started (non-persistent)")
            except Exception as e2:
                logger.error(f"Complete browser launch failure: {e2}")
    
    def get_page(self, platform: str) -> Optional[Page]:
        """Get or create page for platform"""
        if not self.browser:
            self.start()
        
        if not self.browser:
            return None
        
        # Check if page exists and is valid
        if platform in self.pages:
            try:
                # Test if page is still alive
                self.pages[platform].title()
                return self.pages[platform]
            except:
                # Page is dead, remove it
                del self.pages[platform]
        
        # Create new page
        try:
            if hasattr(self.browser, 'new_page'):
                page = self.browser.new_page()
            else:
                # Persistent context
                page = self.browser.pages[0] if self.browser.pages else self.browser.new_page()
            
            self.pages[platform] = page
            logger.info(f"Created new page for {platform}")
            return page
        except Exception as e:
            logger.error(f"Failed to create page: {e}")
            return None
    
    def navigate_to(self, platform: str, url: str, timeout: int = 30000) -> bool:
        """Navigate to URL"""
        page = self.get_page(platform)
        if not page:
            return False
        
        try:
            page.goto(url, timeout=timeout, wait_until="domcontentloaded")
            return True
        except Exception as e:
            logger.error(f"Navigation failed: {e}")
            return False
    
    def cleanup(self):
        """Clean up resources"""
        try:
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
            logger.info("Browser cleanup complete")
        except:
            pass


# Global instance
_browser_instance = None


def get_browser() -> PersistentBrowser:
    """Get global browser instance"""
    global _browser_instance
    if _browser_instance is None:
        _browser_instance = PersistentBrowser()
    return _browser_instance


class PlaywrightMessengerPersistent:
    """Improved Messenger controller with persistent session"""
    
    @staticmethod
    def send_message(contact_name: str, message: str) -> bool:
        """Send Messenger message using persistent browser"""
        try:
            browser = get_browser()
            page = browser.get_page("messenger")
            
            if not page:
                logger.error("Failed to get browser page")
                return False
            
            # Navigate to Messenger if not already there
            current_url = page.url
            if "messenger.com" not in current_url:
                logger.info("Navigating to Messenger...")
                if not browser.navigate_to("messenger", "https://www.messenger.com"):
                    return False
                page.wait_for_timeout(5000)
            
            # Check if logged in
            try:
                page.wait_for_selector('[aria-label*="Search"]', timeout=3000)
                logger.info("✓ Logged into Messenger")
            except PlaywrightTimeout:
                logger.error("❌ Not logged into Messenger - please log in manually")
                return False
            
            # Search for contact
            logger.info(f"Searching for: {contact_name}")
            page.keyboard.press("Control+K")
            page.wait_for_timeout(500)
            
            # Clear search
            page.keyboard.press("Control+A")
            page.keyboard.press("Backspace")
            page.wait_for_timeout(300)
            
            # Type contact name
            page.keyboard.type(contact_name, delay=100)
            page.wait_for_timeout(1500)
            
            # Select first result
            page.keyboard.press("Enter")
            page.wait_for_timeout(2000)
            
            # Type and send message
            logger.info(f"Sending: {message}")
            page.keyboard.type(message, delay=50)
            page.wait_for_timeout(500)
            page.keyboard.press("Enter")
            
            logger.info("✅ Message sent successfully")
            return True
            
        except Exception as e:
            logger.error(f"Messenger error: {e}")
            return False


class PlaywrightWhatsAppPersistent:
    """Improved WhatsApp controller with persistent session"""
    
    @staticmethod
    def send_message(contact_name: str, message: str) -> bool:
        """Send WhatsApp message using persistent browser"""
        try:
            browser = get_browser()
            page = browser.get_page("whatsapp")
            
            if not page:
                logger.error("Failed to get browser page")
                return False
            
            # WhatsApp WEB is DISABLED - desktop app ONLY policy
            # Playwright WhatsApp is completely disabled
            logger.error("❌ WhatsApp WEB disabled - JARVIS only uses WhatsApp DESKTOP app")
            logger.error("❌ Playwright WhatsApp functionality disabled by policy")
            return False
            
            # Check if logged in
            try:
                # Wait for main UI (search box or chat list)
                page.wait_for_selector('[title="Search input textbox"]', timeout=5000)
                logger.info("✓ Logged into WhatsApp")
            except PlaywrightTimeout:
                logger.warning("WhatsApp may not be loaded - waiting longer...")
                page.wait_for_timeout(5000)
            
            # Search for contact
            logger.info(f"Searching for: {contact_name}")
            
            # Click search box
            try:
                search_box = page.locator('[title="Search input textbox"]')
                search_box.click()
                page.wait_for_timeout(500)
            except:
                # Fallback: use keyboard shortcut
                page.keyboard.press("Control+F")
                page.wait_for_timeout(500)
            
            # Type contact name
            page.keyboard.type(contact_name, delay=100)
            page.wait_for_timeout(2000)
            
            # Press Enter to open chat
            page.keyboard.press("Enter")
            page.wait_for_timeout(2000)
            
            # Type and send message
            logger.info(f"Sending: {message}")
            page.keyboard.type(message, delay=50)
            page.wait_for_timeout(500)
            page.keyboard.press("Enter")
            
            logger.info("✅ Message sent successfully")
            return True
            
        except Exception as e:
            logger.error(f"WhatsApp error: {e}")
            return False


# Backward compatibility
class PlaywrightMessenger:
    """Legacy wrapper"""
    @staticmethod
    def send_message(contact_name: str, message: str, timeout: int = 30000) -> bool:
        return PlaywrightMessengerPersistent.send_message(contact_name, message)


class PlaywrightWhatsApp:
    """Legacy wrapper"""
    @staticmethod
    def send_message(contact_name: str, message: str, timeout: int = 30000) -> bool:
        return PlaywrightWhatsAppPersistent.send_message(contact_name, message)
