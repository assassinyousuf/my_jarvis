"""
UI Profiles Package
App-specific UI detection strategies
"""

from .messenger import MessengerProfile
from .whatsapp_web import WhatsAppProfile
from .gmail import GmailProfile

__all__ = ['MessengerProfile', 'WhatsAppProfile', 'GmailProfile']
