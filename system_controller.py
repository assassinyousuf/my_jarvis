"""
Advanced System Controller
Complete system control capabilities for the AI assistant
"""

import os
import psutil
import subprocess
import logging
import winreg
import shutil
from pathlib import Path
from typing import Dict, List, Optional
import pyperclip
import json

logger = logging.getLogger(__name__)


class SystemController:
    """Advanced system control operations"""
    
    def __init__(self, confirm_callback=None):
        self.confirm_callback = confirm_callback
        logger.info("System Controller initialized")
    
    def set_confirmation_callback(self, callback):
        """Set callback for dangerous action confirmations"""
        self.confirm_callback = callback
        logger.info("Confirmation callback set")
    
    def _needs_confirmation(self, action: str, details: str) -> bool:
        """Check if action needs user confirmation"""
        if not self.confirm_callback:
            return True  # Proceed if no callback
        
        try:
            return self.confirm_callback(f"⚠️ {action}\n\n{details}\n\nProceed?")
        except:
            return False  # Deny on error
    
    # ==================== FILE OPERATIONS ====================
    
    def create_file(self, path: str, content: str = "") -> Dict:
        """Create a new file"""
        try:
            file_path = Path(path)
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(content, encoding='utf-8')
            logger.info(f"Created file: {path}")
            return {"success": True, "message": f"Created {path}"}
        except Exception as e:
            return {"success": False, "message": f"Failed to create file: {e}"}
    
    def delete_file(self, path: str) -> Dict:
        """Delete a file"""
        try:
            # Safety check
            if not self._needs_confirmation("Delete File", f"File: {path}"):
                return {"success": False, "message": "Cancelled by user"}
            
            Path(path).unlink()
            logger.info(f"Deleted file: {path}")
            return {"success": True, "message": f"Deleted {path}"}
        except Exception as e:
            return {"success": False, "message": f"Failed to delete: {e}"}
    
    def move_file(self, source: str, destination: str) -> Dict:
        """Move or rename a file"""
        try:
            shutil.move(source, destination)
            logger.info(f"Moved {source} to {destination}")
            return {"success": True, "message": f"Moved to {destination}"}
        except Exception as e:
            return {"success": False, "message": f"Failed to move: {e}"}
    
    def copy_file(self, source: str, destination: str) -> Dict:
        """Copy a file"""
        try:
            shutil.copy2(source, destination)
            logger.info(f"Copied {source} to {destination}")
            return {"success": True, "message": f"Copied to {destination}"}
        except Exception as e:
            return {"success": False, "message": f"Failed to copy: {e}"}
    
    def read_file(self, path: str) -> Dict:
        """Read file contents"""
        try:
            content = Path(path).read_text(encoding='utf-8')
            return {"success": True, "content": content, "message": f"Read {len(content)} characters"}
        except Exception as e:
            return {"success": False, "message": f"Failed to read: {e}"}
    
    def list_directory(self, path: str = ".") -> Dict:
        """List directory contents"""
        try:
            items = []
            for item in Path(path).iterdir():
                items.append({
                    "name": item.name,
                    "type": "dir" if item.is_dir() else "file",
                    "size": item.stat().st_size if item.is_file() else 0
                })
            return {"success": True, "items": items, "count": len(items)}
        except Exception as e:
            return {"success": False, "message": f"Failed to list: {e}"}
    
    # ==================== PROCESS MANAGEMENT ====================
    
    def list_processes(self) -> Dict:
        """List all running processes"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    processes.append(proc.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            return {"success": True, "processes": processes[:50], "total": len(processes)}
        except Exception as e:
            return {"success": False, "message": f"Failed to list processes: {e}"}
    
    def kill_process(self, name_or_pid: str) -> Dict:
        """Kill a process by name or PID"""
        try:
            # Safety check
            if not self._needs_confirmation("Kill Process", f"Process: {name_or_pid}"):
                return {"success": False, "message": "Cancelled by user"}
            
            killed = []
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if name_or_pid.lower() in proc.info['name'].lower() or str(proc.info['pid']) == name_or_pid:
                        proc.terminate()
                        killed.append(proc.info['name'])
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            if killed:
                return {"success": True, "message": f"Killed: {', '.join(killed)}"}
            else:
                return {"success": False, "message": f"Process not found: {name_or_pid}"}
        except Exception as e:
            return {"success": False, "message": f"Failed to kill: {e}"}
    
    def run_command(self, command: str, shell: bool = True) -> Dict:
        """Execute a system command"""
        try:
            # Safety check for potentially dangerous commands
            dangerous_keywords = ['rm', 'del', 'format', 'shutdown', 'reboot', 'kill']
            if any(keyword in command.lower() for keyword in dangerous_keywords):
                if not self._needs_confirmation("Run System Command", f"Command: {command}"):
                    return {"success": False, "message": "❌ Cancelled by user"}
            
            result = subprocess.run(
                command,
                shell=shell,
                capture_output=True,
                text=True,
                timeout=30
            )
            return {
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "returncode": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {"success": False, "message": "Command timed out"}
        except Exception as e:
            return {"success": False, "message": f"Failed to run: {e}"}
    
    # ==================== SYSTEM INFO ====================
    
    def get_system_info(self) -> Dict:
        """Get comprehensive system information"""
        try:
            return {
                "success": True,
                "cpu_percent": psutil.cpu_percent(interval=1),
                "memory": {
                    "total": psutil.virtual_memory().total,
                    "available": psutil.virtual_memory().available,
                    "percent": psutil.virtual_memory().percent
                },
                "disk": {
                    "total": psutil.disk_usage('/').total,
                    "used": psutil.disk_usage('/').used,
                    "free": psutil.disk_usage('/').free,
                    "percent": psutil.disk_usage('/').percent
                },
                "battery": psutil.sensors_battery()._asdict() if psutil.sensors_battery() else None
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to get system info: {e}"}
    
    # ==================== CLIPBOARD ====================
    
    def get_clipboard(self) -> Dict:
        """Get clipboard content"""
        try:
            content = pyperclip.paste()
            return {"success": True, "content": content}
        except Exception as e:
            return {"success": False, "message": f"Failed to get clipboard: {e}"}
    
    def set_clipboard(self, text: str) -> Dict:
        """Set clipboard content"""
        try:
            pyperclip.copy(text)
            return {"success": True, "message": "Clipboard updated"}
        except Exception as e:
            return {"success": False, "message": f"Failed to set clipboard: {e}"}
    
    # ==================== NETWORK ====================
    
    def get_network_info(self) -> Dict:
        """Get network information"""
        try:
            connections = psutil.net_connections()
            interfaces = psutil.net_if_addrs()
            stats = psutil.net_io_counters()
            
            return {
                "success": True,
                "active_connections": len([c for c in connections if c.status == 'ESTABLISHED']),
                "interfaces": list(interfaces.keys()),
                "bytes_sent": stats.bytes_sent,
                "bytes_recv": stats.bytes_recv
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to get network info: {e}"}
    
    # ==================== REGISTRY (Windows) ====================
    
    def read_registry(self, key_path: str, value_name: str) -> Dict:
        """Read Windows registry value"""
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path)
            value, _ = winreg.QueryValueEx(key, value_name)
            winreg.CloseKey(key)
            return {"success": True, "value": value}
        except Exception as e:
            return {"success": False, "message": f"Failed to read registry: {e}"}
    
    def write_registry(self, key_path: str, value_name: str, value: str, value_type=winreg.REG_SZ) -> Dict:
        """Write Windows registry value"""
        try:
            key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_path)
            winreg.SetValueEx(key, value_name, 0, value_type, value)
            winreg.CloseKey(key)
            return {"success": True, "message": "Registry updated"}
        except Exception as e:
            return {"success": False, "message": f"Failed to write registry: {e}"}


# Global instance
system_controller = SystemController()


if __name__ == "__main__":
    # Test
    logging.basicConfig(level=logging.INFO)
    
    print("Testing System Controller...")
    
    # Test system info
    info = system_controller.get_system_info()
    print(f"\nSystem Info: {json.dumps(info, indent=2)}")
    
    # Test clipboard
    result = system_controller.set_clipboard("Test content from AI")
    print(f"\nClipboard: {result}")
    
    # Test process list
    processes = system_controller.list_processes()
    print(f"\nProcesses: Found {processes.get('total', 0)} processes")
