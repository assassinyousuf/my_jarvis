"""
Plugin System for JARVIS
Allows users to create custom commands and extensions
"""

import os
import json
import importlib.util
import logging
from typing import Dict, List, Callable, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class Plugin:
    """Base plugin class"""
    
    def __init__(self):
        self.name = "Base Plugin"
        self.version = "1.0.0"
        self.description = ""
        self.author = ""
        self.commands = {}  # command_name -> handler_function
    
    def initialize(self):
        """Called when plugin is loaded"""
        pass
    
    def shutdown(self):
        """Called when plugin is unloaded"""
        pass
    
    def register_command(self, name: str, handler: Callable, description: str = ""):
        """Register a command handler"""
        self.commands[name] = {
            'handler': handler,
            'description': description
        }
    
    def execute_command(self, command: str, *args, **kwargs) -> Any:
        """Execute a plugin command"""
        if command in self.commands:
            return self.commands[command]['handler'](*args, **kwargs)
        return None


class PluginManager:
    """Manage plugins and extensions"""
    
    def __init__(self):
        self.plugins_dir = Path('plugins')
        self.plugins_dir.mkdir(exist_ok=True)
        
        self.loaded_plugins: Dict[str, Plugin] = {}
        self.plugin_config_file = 'plugins_config.json'
        self.config = self._load_config()
        
        logger.info("Plugin manager initialized")
    
    def _load_config(self) -> Dict:
        """Load plugin configuration"""
        default_config = {
            'enabled_plugins': [],
            'disabled_plugins': [],
            'plugin_settings': {}
        }
        
        try:
            if os.path.exists(self.plugin_config_file):
                with open(self.plugin_config_file, 'r') as f:
                    loaded = json.load(f)
                    default_config.update(loaded)
        except:
            pass
        
        return default_config
    
    def _save_config(self):
        """Save plugin configuration"""
        try:
            with open(self.plugin_config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving plugin config: {e}")
    
    def discover_plugins(self) -> List[str]:
        """Discover available plugins"""
        plugins = []
        
        for item in self.plugins_dir.iterdir():
            if item.is_file() and item.suffix == '.py':
                plugins.append(item.stem)
            elif item.is_dir() and (item / '__init__.py').exists():
                plugins.append(item.name)
        
        return plugins
    
    def load_plugin(self, plugin_name: str) -> bool:
        """Load a plugin"""
        try:
            # Check if already loaded
            if plugin_name in self.loaded_plugins:
                logger.warning(f"Plugin {plugin_name} already loaded")
                return True
            
            # Find plugin file
            plugin_path = self.plugins_dir / f"{plugin_name}.py"
            if not plugin_path.exists():
                plugin_path = self.plugins_dir / plugin_name / '__init__.py'
            
            if not plugin_path.exists():
                logger.error(f"Plugin {plugin_name} not found")
                return False
            
            # Load module
            spec = importlib.util.spec_from_file_location(plugin_name, plugin_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Get plugin class
            if not hasattr(module, 'Plugin'):
                logger.error(f"Plugin {plugin_name} has no Plugin class")
                return False
            
            # Instantiate plugin
            plugin = module.Plugin()
            plugin.initialize()
            
            # Store plugin
            self.loaded_plugins[plugin_name] = plugin
            
            if plugin_name not in self.config['enabled_plugins']:
                self.config['enabled_plugins'].append(plugin_name)
                self._save_config()
            
            logger.info(f"✓ Loaded plugin: {plugin_name} v{plugin.version}")
            return True
        
        except Exception as e:
            logger.error(f"Error loading plugin {plugin_name}: {e}")
            return False
    
    def unload_plugin(self, plugin_name: str) -> bool:
        """Unload a plugin"""
        try:
            if plugin_name not in self.loaded_plugins:
                logger.warning(f"Plugin {plugin_name} not loaded")
                return False
            
            # Shutdown plugin
            plugin = self.loaded_plugins[plugin_name]
            plugin.shutdown()
            
            # Remove from loaded
            del self.loaded_plugins[plugin_name]
            
            # Update config
            if plugin_name in self.config['enabled_plugins']:
                self.config['enabled_plugins'].remove(plugin_name)
            if plugin_name not in self.config['disabled_plugins']:
                self.config['disabled_plugins'].append(plugin_name)
            self._save_config()
            
            logger.info(f"✓ Unloaded plugin: {plugin_name}")
            return True
        
        except Exception as e:
            logger.error(f"Error unloading plugin {plugin_name}: {e}")
            return False
    
    def reload_plugin(self, plugin_name: str) -> bool:
        """Reload a plugin"""
        self.unload_plugin(plugin_name)
        return self.load_plugin(plugin_name)
    
    def load_enabled_plugins(self):
        """Load all enabled plugins"""
        for plugin_name in self.config['enabled_plugins']:
            self.load_plugin(plugin_name)
    
    def get_loaded_plugins(self) -> List[str]:
        """Get list of loaded plugins"""
        return list(self.loaded_plugins.keys())
    
    def get_plugin(self, plugin_name: str) -> Plugin:
        """Get a loaded plugin"""
        return self.loaded_plugins.get(plugin_name)
    
    def execute_plugin_command(self, plugin_name: str, command: str, *args, **kwargs) -> Any:
        """Execute a plugin command"""
        plugin = self.get_plugin(plugin_name)
        if plugin:
            return plugin.execute_command(command, *args, **kwargs)
        return None
    
    def get_all_commands(self) -> Dict[str, Dict]:
        """Get all commands from all plugins"""
        all_commands = {}
        
        for plugin_name, plugin in self.loaded_plugins.items():
            for cmd_name, cmd_info in plugin.commands.items():
                full_cmd_name = f"{plugin_name}.{cmd_name}"
                all_commands[full_cmd_name] = {
                    'plugin': plugin_name,
                    'command': cmd_name,
                    'description': cmd_info['description'],
                    'handler': cmd_info['handler']
                }
        
        return all_commands
    
    def create_plugin_template(self, plugin_name: str) -> bool:
        """Create a plugin template file"""
        template = f'''"""
{plugin_name} Plugin for JARVIS
Description: Custom plugin
Author: Your Name
Version: 1.0.0
"""

import logging
from plugin_system import Plugin as BasePlugin

logger = logging.getLogger(__name__)


class Plugin(BasePlugin):
    """Custom plugin"""
    
    def __init__(self):
        super().__init__()
        self.name = "{plugin_name}"
        self.version = "1.0.0"
        self.description = "Custom plugin for {plugin_name}"
        self.author = "Your Name"
    
    def initialize(self):
        """Initialize plugin"""
        logger.info(f"{{self.name}} plugin initialized")
        
        # Register commands
        self.register_command(
            'example',
            self.example_command,
            'Example command'
        )
    
    def shutdown(self):
        """Shutdown plugin"""
        logger.info(f"{{self.name}} plugin shutting down")
    
    def example_command(self, *args, **kwargs):
        """Example command handler"""
        return {{
            'success': True,
            'message': 'Example command executed',
            'data': args
        }}
    
    # Add your custom commands here
    
'''
        
        try:
            plugin_path = self.plugins_dir / f"{plugin_name}.py"
            with open(plugin_path, 'w') as f:
                f.write(template)
            
            logger.info(f"✓ Created plugin template: {plugin_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error creating plugin template: {e}")
            return False


class PluginAPI:
    """API for plugins to interact with JARVIS"""
    
    def __init__(self, gui=None, executor=None, llm_client=None):
        self.gui = gui
        self.executor = executor
        self.llm_client = llm_client
    
    def show_message(self, message: str, msg_type: str = "info"):
        """Show message in GUI"""
        if self.gui:
            self.gui.add_message("PLUGIN", message, msg_type)
    
    def execute_command(self, command: str) -> Dict:
        """Execute a system command"""
        if self.executor:
            return self.executor.execute(command)
        return {'success': False, 'message': 'Executor not available'}
    
    def get_llm_response(self, prompt: str) -> str:
        """Get response from LLM"""
        if self.llm_client:
            return self.llm_client.send_message(prompt)
        return "LLM not available"
    
    def register_hotkey(self, key_combo: str, callback: Callable):
        """Register a keyboard shortcut"""
        # TODO: Implement hotkey registration
        pass


# Global instance
_plugin_manager = None
_plugin_api = None

def get_plugin_manager() -> PluginManager:
    """Get plugin manager singleton"""
    global _plugin_manager
    if _plugin_manager is None:
        _plugin_manager = PluginManager()
    return _plugin_manager

def get_plugin_api() -> PluginAPI:
    """Get plugin API singleton"""
    global _plugin_api
    if _plugin_api is None:
        _plugin_api = PluginAPI()
    return _plugin_api

def set_plugin_api_components(gui=None, executor=None, llm_client=None):
    """Set components for plugin API"""
    global _plugin_api
    if _plugin_api is None:
        _plugin_api = PluginAPI(gui, executor, llm_client)
    else:
        if gui:
            _plugin_api.gui = gui
        if executor:
            _plugin_api.executor = executor
        if llm_client:
            _plugin_api.llm_client = llm_client
