"""
Memory System for JARVIS
Handles contact aliases, preferences, and learned behaviors
"""

import json
import logging
from pathlib import Path
from typing import Dict, Optional, List
from datetime import datetime

logger = logging.getLogger(__name__)


class MemorySystem:
    """Persistent memory for AI assistant"""
    
    def __init__(self, memory_file: str = "jarvis_memory.json"):
        self.memory_file = Path(memory_file)
        self.memory = self._load_memory()
        logger.info("Memory system initialized")
    
    def _load_memory(self) -> Dict:
        """Load memory from file"""
        if self.memory_file.exists():
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load memory: {e}")
                return self._default_memory()
        else:
            return self._default_memory()
    
    def _default_memory(self) -> Dict:
        """Create default memory structure"""
        return {
            "contacts": {},
            "aliases": {},
            "preferences": {
                "preferred_browser": "chrome",
                "preferred_messaging": "messenger",
                "message_style": "casual",
                "confirmation_enabled": True
            },
            "usage_stats": {
                "total_commands": 0,
                "favorite_commands": {},
                "last_used": {}
            },
            "permissions": {
                "file_access": True,
                "app_control": True,
                "internet_access": True,
                "system_control": False
            },
            "history": {
                "recent_contacts": [],
                "frequent_apps": []
            },
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat()
        }
    
    def save(self):
        """Save memory to file"""
        try:
            self.memory["last_updated"] = datetime.now().isoformat()
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.memory, f, indent=2, ensure_ascii=False)
            logger.info("Memory saved")
        except Exception as e:
            logger.error(f"Failed to save memory: {e}")
    
    # ==================== CONTACT MANAGEMENT ====================
    
    def add_contact(self, alias: str, real_name: str, platform: str = "messenger"):
        """Add contact alias"""
        alias = alias.lower()
        self.memory["contacts"][alias] = {
            "real_name": real_name,
            "platform": platform,
            "added_at": datetime.now().isoformat()
        }
        self.memory["aliases"][alias] = real_name
        self.save()
        logger.info(f"Added contact: {alias} -> {real_name}")
    
    def get_contact(self, alias: str) -> Optional[Dict]:
        """Get contact by alias"""
        return self.memory["contacts"].get(alias.lower())
    
    def resolve_contact(self, alias: str) -> Optional[str]:
        """Resolve alias to real name"""
        contact = self.get_contact(alias)
        if contact:
            return contact["real_name"]
        return None
    
    def list_contacts(self) -> List[str]:
        """List all contact aliases"""
        return list(self.memory["contacts"].keys())
    
    def remove_contact(self, alias: str):
        """Remove contact"""
        alias = alias.lower()
        if alias in self.memory["contacts"]:
            del self.memory["contacts"][alias]
            if alias in self.memory["aliases"]:
                del self.memory["aliases"][alias]
            self.save()
            logger.info(f"Removed contact: {alias}")
    
    # ==================== PREFERENCES ====================
    
    def set_preference(self, key: str, value):
        """Set user preference"""
        self.memory["preferences"][key] = value
        self.save()
        logger.info(f"Set preference: {key} = {value}")
    
    def get_preference(self, key: str, default=None):
        """Get user preference"""
        return self.memory["preferences"].get(key, default)
    
    def get_preferred_messaging(self) -> str:
        """Get preferred messaging platform"""
        return self.get_preference("preferred_messaging", "messenger")
    
    def get_preferred_browser(self) -> str:
        """Get preferred browser"""
        return self.get_preference("preferred_browser", "chrome")
    
    # ==================== PERMISSIONS ====================
    
    def has_permission(self, permission: str) -> bool:
        """Check if permission is granted"""
        return self.memory["permissions"].get(permission, False)
    
    def set_permission(self, permission: str, enabled: bool):
        """Set permission"""
        self.memory["permissions"][permission] = enabled
        self.save()
        logger.info(f"Permission {permission}: {enabled}")
    
    def get_all_permissions(self) -> Dict:
        """Get all permissions"""
        return self.memory["permissions"].copy()
    
    # ==================== USAGE TRACKING ====================
    
    def record_command(self, command: str):
        """Record command usage"""
        self.memory["usage_stats"]["total_commands"] += 1
        
        # Track favorite commands
        favorites = self.memory["usage_stats"]["favorite_commands"]
        favorites[command] = favorites.get(command, 0) + 1
        
        # Track last used
        self.memory["usage_stats"]["last_used"][command] = datetime.now().isoformat()
        
        self.save()
    
    def get_favorite_commands(self, limit: int = 5) -> List[tuple]:
        """Get most used commands"""
        favorites = self.memory["usage_stats"]["favorite_commands"]
        sorted_commands = sorted(favorites.items(), key=lambda x: x[1], reverse=True)
        return sorted_commands[:limit]
    
    def record_app_usage(self, app_name: str):
        """Record app usage"""
        frequent = self.memory["history"]["frequent_apps"]
        if app_name not in frequent:
            frequent.append(app_name)
        else:
            # Move to end (most recent)
            frequent.remove(app_name)
            frequent.append(app_name)
        
        # Keep only last 20
        self.memory["history"]["frequent_apps"] = frequent[-20:]
        self.save()
    
    def record_contact_interaction(self, contact: str):
        """Record contact interaction"""
        recent = self.memory["history"]["recent_contacts"]
        if contact not in recent:
            recent.append(contact)
        else:
            recent.remove(contact)
            recent.append(contact)
        
        # Keep only last 10
        self.memory["history"]["recent_contacts"] = recent[-10:]
        self.save()
    
    # ==================== LEARNING ====================
    
    def learn_platform_preference(self, contact: str, platform: str):
        """Learn which platform user prefers for a contact"""
        contact_data = self.get_contact(contact)
        if contact_data:
            contact_data["platform"] = platform
            self.save()
    
    def get_stats(self) -> Dict:
        """Get usage statistics"""
        return {
            "total_commands": self.memory["usage_stats"]["total_commands"],
            "total_contacts": len(self.memory["contacts"]),
            "favorite_commands": self.get_favorite_commands(3),
            "recent_contacts": self.memory["history"]["recent_contacts"][-5:],
            "frequent_apps": self.memory["history"]["frequent_apps"][-5:]
        }
    
    # ==================== UTILITY ====================
    
    def reset(self):
        """Reset memory to defaults"""
        self.memory = self._default_memory()
        self.save()
        logger.info("Memory reset to defaults")
    
    def export_memory(self, filename: str):
        """Export memory to file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.memory, f, indent=2, ensure_ascii=False)
            logger.info(f"Memory exported to {filename}")
            return True
        except Exception as e:
            logger.error(f"Export failed: {e}")
            return False
    
    def import_memory(self, filename: str):
        """Import memory from file"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                self.memory = json.load(f)
            self.save()
            logger.info(f"Memory imported from {filename}")
            return True
        except Exception as e:
            logger.error(f"Import failed: {e}")
            return False
