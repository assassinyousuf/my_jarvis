"""
Playwright Messenger Controller
DOM-based automation (Most Reliable Method)
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class PlaywrightMessenger:
    """
    Playwright-based Messenger automation
    Most reliable method - interacts directly with DOM
    """
    
    @staticmethod
    def send_message(contact_name: str, message: str, timeout: int = 30000) -> bool:
        """
        Send message via Playwright (DOM-based)
        
        Args:
            contact_name: Contact to message
            message: Message text
            timeout: Maximum wait time in milliseconds
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with sync_playwright() as p:
                # Launch browser (visible)
                browser = p.chromium.launch(headless=False)
                context = browser.new_context()
                page = context.new_page()
                
                logger.info("Opening Messenger...")
                page.goto("https://www.messenger.com", timeout=timeout)
                
                # Wait for page load
                logger.info("Waiting for Messenger to load...")
                page.wait_for_timeout(10000)
                
                # Check if logged in (wait for search or login)
                try:
                    # Try to find search box (means logged in)
                    page.wait_for_selector('[aria-label="Search Messenger"]', timeout=5000)
                    logger.info("Already logged in")
                except PlaywrightTimeout:
                    logger.warning("Not logged in - user needs to log in manually")
                    logger.info("Waiting 20 seconds for manual login...")
                    page.wait_for_timeout(20000)
                
                # Open search
                logger.info(f"Searching for contact: {contact_name}")
                page.keyboard.press("Control+K")
                page.wait_for_timeout(1000)
                
                # Type contact name
                page.keyboard.type(contact_name, delay=100)
                page.wait_for_timeout(2000)
                
                # Select first result
                page.keyboard.press("Enter")
                page.wait_for_timeout(3000)
                
                # Type message
                logger.info(f"Typing message: {message}")
                page.keyboard.type(message, delay=50)
                page.wait_for_timeout(1000)
                
                # Send
                page.keyboard.press("Enter")
                logger.info("Message sent successfully")
                
                # Wait to see result
                page.wait_for_timeout(2000)
                
                # Close browser
                browser.close()
                
                return True
        
        except PlaywrightTimeout as e:
            logger.error(f"Timeout error: {e}")
            return False
        except Exception as e:
            logger.error(f"Playwright error: {e}")
            return False


class PlaywrightWhatsApp:
    """
    Playwright-based WhatsApp automation
    """
    
    @staticmethod
    def send_message(contact_name: str, message: str, timeout: int = 30000) -> bool:
        """
        WhatsApp Web is DISABLED - JARVIS only uses desktop app
        """
        logger.error("❌ WhatsApp WEB disabled - use desktop app ONLY")
        logger.error("❌ Playwright WhatsApp functionality disabled by policy")
        return False
                
                # Wait for QR code scan
                logger.info("Waiting for WhatsApp to load (scan QR if needed)...")
                page.wait_for_timeout(15000)
                
                # Search contact
                logger.info(f"Searching for contact: {contact_name}")
                page.keyboard.press("Control+F")
                page.wait_for_timeout(1000)
                
                page.keyboard.type(contact_name, delay=100)
                page.wait_for_timeout(2000)
                
                page.keyboard.press("Enter")
                page.wait_for_timeout(3000)
                
                # Type message
                logger.info(f"Typing message: {message}")
                page.keyboard.type(message, delay=50)
                page.wait_for_timeout(1000)
                
                # Send
                page.keyboard.press("Enter")
                logger.info("Message sent successfully")
                
                page.wait_for_timeout(2000)
                browser.close()
                
                return True
        
        except PlaywrightTimeout as e:
            logger.error(f"Timeout error: {e}")
            return False
        except Exception as e:
            logger.error(f"Playwright error: {e}")
            return False
