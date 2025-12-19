"""
Theme Manager - Multiple Themes and Customization
"""

import json
import os
from typing import Dict

class ThemeManager:
    """Manage GUI themes and customization"""
    
    def __init__(self):
        self.themes_file = 'themes.json'
        self.current_theme = 'dark'
        self.themes = self._load_themes()
    
    def _load_themes(self) -> Dict:
        """Load themes from file or use defaults"""
        default_themes = {
            'dark': {
                'name': 'Dark Blue',
                'bg': '#1e1e2e',
                'secondary_bg': '#2a2a3e',
                'accent': '#00d4ff',
                'accent_hover': '#00b8e6',
                'text': '#e0e0e0',
                'text_dim': '#8a8a9e',
                'success': '#00ff88',
                'warning': '#ffaa00',
                'error': '#ff3366',
                'border': '#3a3a4e',
                'input_bg': '#252535',
                'button_bg': '#3a3a4e',
                'button_hover': '#4a4a5e',
            },
            'light': {
                'name': 'Light',
                'bg': '#ffffff',
                'secondary_bg': '#f5f5f5',
                'accent': '#0078d4',
                'accent_hover': '#006cc7',
                'text': '#1a1a1a',
                'text_dim': '#666666',
                'success': '#107c10',
                'warning': '#f7630c',
                'error': '#d83b01',
                'border': '#e0e0e0',
                'input_bg': '#fafafa',
                'button_bg': '#f0f0f0',
                'button_hover': '#e5e5e5',
            },
            'dark_purple': {
                'name': 'Dark Purple',
                'bg': '#1a1a2e',
                'secondary_bg': '#16213e',
                'accent': '#9d4edd',
                'accent_hover': '#8b3cc7',
                'text': '#e0e0e0',
                'text_dim': '#8a8a9e',
                'success': '#10b981',
                'warning': '#f59e0b',
                'error': '#ef4444',
                'border': '#3a3a5e',
                'input_bg': '#1f1f3e',
                'button_bg': '#2a2a4e',
                'button_hover': '#3a3a5e',
            },
            'dark_green': {
                'name': 'Dark Green',
                'bg': '#0d1117',
                'secondary_bg': '#161b22',
                'accent': '#2ea043',
                'accent_hover': '#26803a',
                'text': '#c9d1d9',
                'text_dim': '#8b949e',
                'success': '#3fb950',
                'warning': '#d29922',
                'error': '#f85149',
                'border': '#30363d',
                'input_bg': '#0d1117',
                'button_bg': '#21262d',
                'button_hover': '#30363d',
            },
            'ocean': {
                'name': 'Ocean Blue',
                'bg': '#001f3f',
                'secondary_bg': '#003366',
                'accent': '#39cccc',
                'accent_hover': '#2eb8b8',
                'text': '#e0f0ff',
                'text_dim': '#7faacc',
                'success': '#2ecc71',
                'warning': '#f39c12',
                'error': '#e74c3c',
                'border': '#004466',
                'input_bg': '#002244',
                'button_bg': '#003d5c',
                'button_hover': '#004d73',
            },
            'cyberpunk': {
                'name': 'Cyberpunk',
                'bg': '#0a0e27',
                'secondary_bg': '#1a1e37',
                'accent': '#ff2a6d',
                'accent_hover': '#d91559',
                'text': '#d1f7ff',
                'text_dim': '#7a8aa0',
                'success': '#05d9e8',
                'warning': '#ff6c11',
                'error': '#ff2a6d',
                'border': '#2a2e47',
                'input_bg': '#151937',
                'button_bg': '#2a2e57',
                'button_hover': '#3a3e67',
            },
            'sunset': {
                'name': 'Sunset',
                'bg': '#1a0f0f',
                'secondary_bg': '#2a1f1f',
                'accent': '#ff6b35',
                'accent_hover': '#e65a2f',
                'text': '#ffe5d9',
                'text_dim': '#b8a89f',
                'success': '#52b788',
                'warning': '#f4a261',
                'error': '#e76f51',
                'border': '#3a2f2f',
                'input_bg': '#251a1a',
                'button_bg': '#3a2f2f',
                'button_hover': '#4a3f3f',
            },
            'nord': {
                'name': 'Nord',
                'bg': '#2e3440',
                'secondary_bg': '#3b4252',
                'accent': '#88c0d0',
                'accent_hover': '#75b0c0',
                'text': '#eceff4',
                'text_dim': '#d8dee9',
                'success': '#a3be8c',
                'warning': '#ebcb8b',
                'error': '#bf616a',
                'border': '#4c566a',
                'input_bg': '#2e3440',
                'button_bg': '#434c5e',
                'button_hover': '#4c566a',
            },
        }
        
        try:
            if os.path.exists(self.themes_file):
                with open(self.themes_file, 'r') as f:
                    loaded = json.load(f)
                    # Merge with defaults
                    default_themes.update(loaded)
        except:
            pass
        
        return default_themes
    
    def save_themes(self):
        """Save themes to file"""
        try:
            with open(self.themes_file, 'w') as f:
                json.dump(self.themes, f, indent=2)
        except Exception as e:
            print(f"Error saving themes: {e}")
    
    def get_theme(self, theme_name: str = None) -> Dict:
        """Get theme colors"""
        if theme_name is None:
            theme_name = self.current_theme
        
        return self.themes.get(theme_name, self.themes['dark'])
    
    def set_theme(self, theme_name: str):
        """Set current theme"""
        if theme_name in self.themes:
            self.current_theme = theme_name
            return True
        return False
    
    def get_available_themes(self) -> list:
        """Get list of available themes"""
        return [(name, theme['name']) for name, theme in self.themes.items()]
    
    def create_custom_theme(self, name: str, colors: Dict):
        """Create a custom theme"""
        self.themes[name] = colors
        self.save_themes()
    
    def delete_theme(self, name: str) -> bool:
        """Delete a custom theme"""
        if name in ['dark', 'light']:  # Protect default themes
            return False
        
        if name in self.themes:
            del self.themes[name]
            self.save_themes()
            return True
        return False


class FontManager:
    """Manage font settings"""
    
    def __init__(self):
        self.settings_file = 'font_settings.json'
        self.settings = self._load_settings()
    
    def _load_settings(self) -> Dict:
        """Load font settings"""
        defaults = {
            'family': 'Segoe UI',
            'size_normal': 10,
            'size_small': 9,
            'size_large': 12,
            'size_title': 16,
            'mono_family': 'Consolas',
        }
        
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r') as f:
                    loaded = json.load(f)
                    defaults.update(loaded)
        except:
            pass
        
        return defaults
    
    def save_settings(self):
        """Save font settings"""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except Exception as e:
            print(f"Error saving font settings: {e}")
    
    def get_size(self, size_type: str = 'normal') -> int:
        """Get font size"""
        key = f'size_{size_type}'
        return self.settings.get(key, 10)
    
    def set_size(self, size_type: str, size: int):
        """Set font size"""
        key = f'size_{size_type}'
        self.settings[key] = size
        self.save_settings()
    
    def increase_size(self, size_type: str = 'normal'):
        """Increase font size"""
        key = f'size_{size_type}'
        self.settings[key] = min(self.settings.get(key, 10) + 1, 24)
        self.save_settings()
    
    def decrease_size(self, size_type: str = 'normal'):
        """Decrease font size"""
        key = f'size_{size_type}'
        self.settings[key] = max(self.settings.get(key, 10) - 1, 8)
        self.save_settings()
    
    def reset_sizes(self):
        """Reset to default sizes"""
        self.settings['size_normal'] = 10
        self.settings['size_small'] = 9
        self.settings['size_large'] = 12
        self.settings['size_title'] = 16
        self.save_settings()


class CommandTemplates:
    """Manage command templates and favorites"""
    
    def __init__(self):
        self.templates_file = 'command_templates.json'
        self.templates = self._load_templates()
    
    def _load_templates(self) -> Dict:
        """Load command templates"""
        defaults = {
            'templates': {
                'daily_check': {
                    'name': 'Daily Check',
                    'commands': [
                        'open chrome then go to gmail',
                        'open calendar',
                        'check weather'
                    ],
                    'description': 'Morning routine check'
                },
                'work_setup': {
                    'name': 'Work Setup',
                    'commands': [
                        'open vscode',
                        'open chrome then go to github',
                        'open slack'
                    ],
                    'description': 'Start work environment'
                },
                'social_media': {
                    'name': 'Social Media',
                    'commands': [
                        'go to twitter',
                        'go to instagram',
                        'go to linkedin'
                    ],
                    'description': 'Social media check'
                }
            },
            'favorites': []
        }
        
        try:
            if os.path.exists(self.templates_file):
                with open(self.templates_file, 'r') as f:
                    loaded = json.load(f)
                    defaults.update(loaded)
        except:
            pass
        
        return defaults
    
    def save_templates(self):
        """Save templates"""
        try:
            with open(self.templates_file, 'w') as f:
                json.dump(self.templates, f, indent=2)
        except Exception as e:
            print(f"Error saving templates: {e}")
    
    def get_template(self, name: str) -> Dict:
        """Get template by name"""
        return self.templates['templates'].get(name)
    
    def add_template(self, name: str, commands: list, description: str = ''):
        """Add new template"""
        self.templates['templates'][name] = {
            'name': name,
            'commands': commands,
            'description': description
        }
        self.save_templates()
    
    def delete_template(self, name: str):
        """Delete template"""
        if name in self.templates['templates']:
            del self.templates['templates'][name]
            self.save_templates()
    
    def add_favorite(self, command: str):
        """Add command to favorites"""
        if command not in self.templates['favorites']:
            self.templates['favorites'].append(command)
            self.save_templates()
    
    def remove_favorite(self, command: str):
        """Remove from favorites"""
        if command in self.templates['favorites']:
            self.templates['favorites'].remove(command)
            self.save_templates()
    
    def get_favorites(self) -> list:
        """Get favorite commands"""
        return self.templates['favorites']
    
    def get_all_templates(self) -> Dict:
        """Get all templates"""
        return self.templates['templates']


# Global instances
_theme_manager = None
_font_manager = None
_command_templates = None

def get_theme_manager() -> ThemeManager:
    """Get theme manager singleton"""
    global _theme_manager
    if _theme_manager is None:
        _theme_manager = ThemeManager()
    return _theme_manager

def get_font_manager() -> FontManager:
    """Get font manager singleton"""
    global _font_manager
    if _font_manager is None:
        _font_manager = FontManager()
    return _font_manager

def get_command_templates() -> CommandTemplates:
    """Get command templates singleton"""
    global _command_templates
    if _command_templates is None:
        _command_templates = CommandTemplates()
    return _command_templates
