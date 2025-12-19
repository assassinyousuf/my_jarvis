"""
Smart Command Autocomplete and Search System
Provides intelligent command suggestions and history search
"""

import logging
from typing import List, Dict, Tuple
from difflib import SequenceMatcher
import json
import os

logger = logging.getLogger(__name__)


class CommandAutocomplete:
    """Smart command autocomplete system"""
    
    def __init__(self):
        self.history_file = 'command_history.json'
        self.command_history = self._load_history()
        self.command_patterns = self._load_patterns()
        self.common_commands = self._get_common_commands()
    
    def _load_history(self) -> List[str]:
        """Load command history"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r') as f:
                    return json.load(f)
        except:
            pass
        return []
    
    def _save_history(self):
        """Save command history"""
        try:
            # Keep last 1000 commands
            history = self.command_history[-1000:]
            with open(self.history_file, 'w') as f:
                json.dump(history, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving history: {e}")
    
    def _load_patterns(self) -> Dict[str, List[str]]:
        """Load command patterns"""
        return {
            'open': [
                'open chrome',
                'open firefox',
                'open edge',
                'open notepad',
                'open calculator',
                'open file explorer',
                'open vscode',
                'open word',
                'open excel',
            ],
            'go to': [
                'go to gmail',
                'go to youtube',
                'go to messenger',
                'go to github',
                'go to linkedin',
                'go to twitter',
                'go to instagram',
                'go to facebook',
            ],
            'send': [
                'send message to',
                'send email to',
                'send file to',
            ],
            'search': [
                'search for',
                'search google for',
                'search youtube for',
            ],
            'take': [
                'take screenshot',
                'take screenshot of',
            ],
            'read': [
                'read screen',
                'read file',
                'read document',
            ],
            'what': [
                'what is',
                'what time is it',
                'what\'s the weather',
                'what\'s on my screen',
            ],
            'how': [
                'how to',
                'how do I',
            ],
        }
    
    def _get_common_commands(self) -> List[str]:
        """Get list of common commands"""
        commands = []
        for pattern_list in self.command_patterns.values():
            commands.extend(pattern_list)
        return sorted(set(commands))
    
    def add_to_history(self, command: str):
        """Add command to history"""
        if command and command not in self.command_history[-5:]:  # Avoid immediate duplicates
            self.command_history.append(command)
            self._save_history()
    
    def get_suggestions(self, partial_command: str, limit: int = 10) -> List[Dict]:
        """
        Get command suggestions based on partial input
        
        Returns list of dicts with:
            - command: Full command
            - score: Relevance score (0-100)
            - source: 'history', 'pattern', or 'common'
        """
        if not partial_command:
            # Return recent history
            recent = self.command_history[-limit:]
            return [{'command': cmd, 'score': 100, 'source': 'history'} for cmd in reversed(recent)]
        
        partial_lower = partial_command.lower()
        suggestions = []
        
        # 1. Check history (highest priority)
        for cmd in reversed(self.command_history):
            if partial_lower in cmd.lower():
                score = self._calculate_score(partial_lower, cmd.lower())
                suggestions.append({
                    'command': cmd,
                    'score': score + 20,  # Bonus for history
                    'source': 'history'
                })
        
        # 2. Check patterns
        for pattern_list in self.command_patterns.values():
            for cmd in pattern_list:
                if partial_lower in cmd.lower():
                    score = self._calculate_score(partial_lower, cmd.lower())
                    suggestions.append({
                        'command': cmd,
                        'score': score + 10,  # Bonus for patterns
                        'source': 'pattern'
                    })
        
        # 3. Check common commands
        for cmd in self.common_commands:
            if partial_lower in cmd.lower() and cmd not in [s['command'] for s in suggestions]:
                score = self._calculate_score(partial_lower, cmd.lower())
                suggestions.append({
                    'command': cmd,
                    'score': score,
                    'source': 'common'
                })
        
        # Remove duplicates
        seen = set()
        unique_suggestions = []
        for sugg in suggestions:
            if sugg['command'] not in seen:
                seen.add(sugg['command'])
                unique_suggestions.append(sugg)
        
        # Sort by score
        unique_suggestions.sort(key=lambda x: x['score'], reverse=True)
        
        return unique_suggestions[:limit]
    
    def _calculate_score(self, partial: str, full: str) -> int:
        """Calculate relevance score"""
        # Exact match at start gets highest score
        if full.startswith(partial):
            return 100
        
        # Contains as whole word
        if f' {partial}' in f' {full}':
            return 90
        
        # Contains anywhere
        if partial in full:
            return 80
        
        # Similar using SequenceMatcher
        ratio = SequenceMatcher(None, partial, full).ratio()
        return int(ratio * 70)
    
    def search_history(self, query: str, limit: int = 50) -> List[Dict]:
        """
        Search command history
        
        Returns list of matching commands with metadata
        """
        if not query:
            return [{'command': cmd, 'index': i} for i, cmd in enumerate(reversed(self.command_history[-limit:]))]
        
        query_lower = query.lower()
        matches = []
        
        for i, cmd in enumerate(reversed(self.command_history)):
            if query_lower in cmd.lower():
                score = self._calculate_score(query_lower, cmd.lower())
                matches.append({
                    'command': cmd,
                    'index': i,
                    'score': score
                })
        
        # Sort by score
        matches.sort(key=lambda x: x['score'], reverse=True)
        
        return matches[:limit]
    
    def get_recent_history(self, limit: int = 20) -> List[str]:
        """Get recent command history"""
        return list(reversed(self.command_history[-limit:]))
    
    def clear_history(self):
        """Clear command history"""
        self.command_history = []
        self._save_history()
    
    def get_command_frequency(self) -> Dict[str, int]:
        """Get command frequency statistics"""
        from collections import Counter
        return dict(Counter(self.command_history).most_common(20))
    
    def get_similar_commands(self, command: str, limit: int = 5) -> List[str]:
        """Find similar commands in history"""
        similar = []
        
        for cmd in set(self.command_history):
            if cmd != command:
                ratio = SequenceMatcher(None, command.lower(), cmd.lower()).ratio()
                if ratio > 0.5:  # At least 50% similar
                    similar.append((cmd, ratio))
        
        # Sort by similarity
        similar.sort(key=lambda x: x[1], reverse=True)
        
        return [cmd for cmd, ratio in similar[:limit]]


class QuickActionsPanel:
    """Quick actions for common tasks"""
    
    def __init__(self):
        self.actions = self._get_default_actions()
        self.custom_actions_file = 'quick_actions.json'
        self._load_custom_actions()
    
    def _get_default_actions(self) -> List[Dict]:
        """Get default quick actions"""
        return [
            {
                'name': 'Email',
                'icon': '📧',
                'command': 'go to gmail',
                'category': 'communication'
            },
            {
                'name': 'YouTube',
                'icon': '📺',
                'command': 'go to youtube',
                'category': 'entertainment'
            },
            {
                'name': 'Screenshot',
                'icon': '📸',
                'command': 'take screenshot',
                'category': 'tools'
            },
            {
                'name': 'Messenger',
                'icon': '💬',
                'command': 'go to messenger',
                'category': 'communication'
            },
            {
                'name': 'GitHub',
                'icon': '🐙',
                'command': 'go to github',
                'category': 'development'
            },
            {
                'name': 'Calendar',
                'icon': '📅',
                'command': 'go to calendar',
                'category': 'productivity'
            },
            {
                'name': 'Music',
                'icon': '🎵',
                'command': 'go to spotify',
                'category': 'entertainment'
            },
            {
                'name': 'Drive',
                'icon': '📁',
                'command': 'go to drive',
                'category': 'productivity'
            },
        ]
    
    def _load_custom_actions(self):
        """Load custom actions"""
        try:
            if os.path.exists(self.custom_actions_file):
                with open(self.custom_actions_file, 'r') as f:
                    custom = json.load(f)
                    self.actions.extend(custom)
        except:
            pass
    
    def _save_custom_actions(self):
        """Save custom actions"""
        try:
            custom = [a for a in self.actions if a.get('custom', False)]
            with open(self.custom_actions_file, 'w') as f:
                json.dump(custom, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving custom actions: {e}")
    
    def get_actions(self, category: str = None) -> List[Dict]:
        """Get quick actions, optionally filtered by category"""
        if category:
            return [a for a in self.actions if a['category'] == category]
        return self.actions
    
    def add_action(self, name: str, icon: str, command: str, category: str = 'custom'):
        """Add custom quick action"""
        action = {
            'name': name,
            'icon': icon,
            'command': command,
            'category': category,
            'custom': True
        }
        self.actions.append(action)
        self._save_custom_actions()
    
    def remove_action(self, name: str):
        """Remove custom action"""
        self.actions = [a for a in self.actions if a['name'] != name or not a.get('custom', False)]
        self._save_custom_actions()
    
    def get_categories(self) -> List[str]:
        """Get all categories"""
        return sorted(set(a['category'] for a in self.actions))


# Global instances
_autocomplete = None
_quick_actions = None

def get_autocomplete() -> CommandAutocomplete:
    """Get autocomplete singleton"""
    global _autocomplete
    if _autocomplete is None:
        _autocomplete = CommandAutocomplete()
    return _autocomplete

def get_quick_actions() -> QuickActionsPanel:
    """Get quick actions singleton"""
    global _quick_actions
    if _quick_actions is None:
        _quick_actions = QuickActionsPanel()
    return _quick_actions
