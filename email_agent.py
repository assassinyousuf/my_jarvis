"""
Gmail Automation Module

This module provides functions to automate Gmail using Playwright.
All actions require user confirmation for safety.
"""

import logging
import time
from typing import Optional, List
from playwright.sync_api import sync_playwright, Page, Browser

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def confirm_action(action_desc: str) -> bool:
    """
    Ask user to confirm before executing an action.
    
    Args:
        action_desc: Description of the action to confirm
        
    Returns:
        True if user confirms, False otherwise
    """
    try:
        response = input(f"\n⚠️  Confirm to execute: {action_desc}? (YES/NO): ")
        return response.strip().upper() == "YES"
    except KeyboardInterrupt:
        logger.info("Action cancelled by user")
        return False


class GmailAutomation:
    """
    Gmail automation using Playwright.
    
    Handles opening Gmail, writing emails, and sending them safely.
    """
    
    def __init__(self, headless: bool = False):
        """
        Initialize Gmail automation.
        
        Args:
            headless: Whether to run browser in headless mode (not visible)
        """
        self.headless = headless
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        logger.info("GmailAutomation initialized")
    
    def start(self) -> bool:
        """
        Start the browser and navigate to Gmail.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if not confirm_action("Start browser and open Gmail"):
                return False
            
            logger.info("Starting Playwright browser...")
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(headless=self.headless)
            self.page = self.browser.new_page()
            
            logger.info("Navigating to Gmail...")
            self.page.goto("https://mail.google.com", wait_until="domcontentloaded")
            time.sleep(2)
            
            logger.info("✓ Gmail opened successfully")
            logger.info("⚠️  Please log in manually if needed")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start browser: {e}")
            self.cleanup()
            return False
    
    def compose_email(self, to: str, subject: str, body: str, confirm: bool = True) -> bool:
        """
        Compose a new email in Gmail.
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body content
            confirm: Whether to ask for confirmation
            
        Returns:
            True if successful, False otherwise
        """
        if not self.page:
            logger.error("Browser not started. Call start() first.")
            return False
        
        if confirm and not confirm_action(f"Compose email to {to}"):
            logger.info("Email composition cancelled")
            return False
        
        try:
            logger.info(f"Composing email to: {to}")
            
            # Click Compose button
            logger.info("Looking for Compose button...")
            self.page.wait_for_selector("div[role='button']", timeout=10000)
            
            # Try multiple selectors for Compose button (Gmail UI varies)
            compose_selectors = [
                "div[gh='cm']",  # Common Gmail compose button
                "div[role='button']:has-text('Compose')",
                "div.T-I.T-I-KE.L3"
            ]
            
            composed = False
            for selector in compose_selectors:
                try:
                    self.page.click(selector, timeout=2000)
                    composed = True
                    logger.info("✓ Compose button clicked")
                    break
                except:
                    continue
            
            if not composed:
                logger.warning("Could not find Compose button automatically")
                input("\n⚠️  Please click the Compose button manually and press Enter...")
            
            time.sleep(2)
            
            # Fill recipient
            logger.info("Filling recipient field...")
            try:
                self.page.fill("input[name='to']", to, timeout=5000)
            except:
                self.page.fill("textarea[name='to']", to, timeout=5000)
            logger.info(f"✓ Recipient: {to}")
            time.sleep(0.5)
            
            # Fill subject
            logger.info("Filling subject field...")
            self.page.fill("input[name='subjectbox']", subject, timeout=5000)
            logger.info(f"✓ Subject: {subject}")
            time.sleep(0.5)
            
            # Fill body
            logger.info("Filling email body...")
            self.page.fill("div[aria-label='Message Body']", body, timeout=5000)
            logger.info("✓ Email body filled")
            
            logger.info("✓ Email composed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to compose email: {e}")
            logger.info("⚠️  You may need to fill the fields manually")
            return False
    
    def send_email(self, confirm: bool = True) -> bool:
        """
        Send the currently composed email.
        
        Args:
            confirm: Whether to ask for confirmation (HIGHLY RECOMMENDED)
            
        Returns:
            True if successful, False otherwise
        """
        if not self.page:
            logger.error("Browser not started. Call start() first.")
            return False
        
        if confirm and not confirm_action("SEND EMAIL (this will actually send it!)"):
            logger.info("Email send cancelled - email saved as draft")
            return False
        
        try:
            logger.info("Looking for Send button...")
            
            # Multiple selectors for Send button
            send_selectors = [
                "div[role='button'][aria-label*='Send']",
                "div[aria-label='Send ‪(Ctrl-Enter)‬']",
                "div.T-I.J-J5-Ji.aoO.v7.T-I-atl.L3"
            ]
            
            sent = False
            for selector in send_selectors:
                try:
                    self.page.click(selector, timeout=2000)
                    sent = True
                    logger.info("✓ Send button clicked")
                    break
                except:
                    continue
            
            if not sent:
                logger.warning("Could not find Send button automatically")
                if confirm_action("Click Send button manually"):
                    input("\n⚠️  Please click the Send button manually and press Enter...")
                    logger.info("✓ Email sent (manually)")
                    return True
                else:
                    logger.info("Email not sent - saved as draft")
                    return False
            
            time.sleep(2)
            logger.info("✓ Email sent successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            logger.info("Email may be saved as draft")
            return False
    
    def write_and_send_email(self, to: str, subject: str, body: str) -> bool:
        """
        Convenience method to compose and send an email in one call.
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body content
            
        Returns:
            True if successful, False otherwise
        """
        if not self.page:
            if not self.start():
                return False
        
        if self.compose_email(to, subject, body, confirm=True):
            return self.send_email(confirm=True)
        return False
    
    def cleanup(self):
        """Close browser and clean up resources."""
        try:
            if self.page:
                self.page.close()
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
            logger.info("✓ Browser closed")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")


# Standalone functions for simpler usage
_gmail_instance: Optional[GmailAutomation] = None


def open_gmail(headless: bool = False) -> bool:
    """
    Open Gmail in a browser.
    
    Args:
        headless: Whether to run browser in headless mode
        
    Returns:
        True if successful, False otherwise
    """
    global _gmail_instance
    _gmail_instance = GmailAutomation(headless=headless)
    return _gmail_instance.start()


def write_email(to: str, subject: str, body: str) -> bool:
    """
    Write an email (without sending).
    
    Args:
        to: Recipient email address
        subject: Email subject
        body: Email body content
        
    Returns:
        True if successful, False otherwise
    """
    global _gmail_instance
    if not _gmail_instance:
        logger.error("Gmail not opened. Call open_gmail() first.")
        return False
    return _gmail_instance.compose_email(to, subject, body)


def send_email() -> bool:
    """
    Send the currently composed email.
    
    Returns:
        True if successful, False otherwise
    """
    global _gmail_instance
    if not _gmail_instance:
        logger.error("Gmail not opened. Call open_gmail() first.")
        return False
    return _gmail_instance.send_email()


def close_gmail():
    """Close Gmail and browser."""
    global _gmail_instance
    if _gmail_instance:
        _gmail_instance.cleanup()
        _gmail_instance = None


if __name__ == "__main__":
    """Test Gmail automation"""
    print("=" * 60)
    print("GMAIL AUTOMATION TEST")
    print("=" * 60)
    print("\nThis will:")
    print("1. Open Gmail in a browser")
    print("2. Allow you to log in")
    print("3. Compose a test email (not sent)")
    print("\nPress Ctrl+C to cancel at any time\n")
    
    try:
        # Test opening Gmail
        if open_gmail():
            input("\n✓ Gmail opened. Press Enter after logging in...")
            
            # Test composing email
            test_to = input("Enter test recipient email: ")
            if test_to:
                write_email(
                    to=test_to,
                    subject="Test Email from Automation",
                    body="This is a test email from the Gmail automation system.\n\nIt was composed but not sent automatically."
                )
                print("\n✓ Test email composed (NOT SENT)")
                print("You can manually send it or close the browser.")
                input("\nPress Enter to close browser...")
            
            close_gmail()
            
    except KeyboardInterrupt:
        print("\n\nTest cancelled")
        close_gmail()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        close_gmail()
