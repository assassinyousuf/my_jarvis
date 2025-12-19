"""
Production-Grade Code Cleanup and Validation Script
Ensures all JARVIS components are working correctly
"""

import os
import sys
import logging
import importlib
from pathlib import Path
from typing import List, Tuple, Dict

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


class ProductionValidator:
    """Validates all components for production readiness"""
    
    def __init__(self):
        self.results = {
            'passed': [],
            'failed': [],
            'warnings': []
        }
        
    def validate_module(self, module_name: str) -> bool:
        """Test if a module can be imported"""
        try:
            importlib.import_module(module_name.replace('.py', ''))
            logger.info(f"✓ {module_name}")
            self.results['passed'].append(module_name)
            return True
        except Exception as e:
            logger.error(f"✗ {module_name}: {str(e)[:50]}")
            self.results['failed'].append((module_name, str(e)))
            return False
    
    def validate_core_modules(self) -> Dict[str, bool]:
        """Validate all core JARVIS modules"""
        logger.info("\n" + "="*70)
        logger.info("TESTING CORE MODULES")
        logger.info("="*70)
        
        core_modules = [
            'config',
            'llm_client',
            'memory_system',
            'command_parser',
            'executor_enhanced',
        ]
        
        results = {}
        for module in core_modules:
            results[module] = self.validate_module(module)
        
        return results
    
    def validate_voice_system(self) -> Dict[str, bool]:
        """Validate voice and multimodal systems"""
        logger.info("\n" + "="*70)
        logger.info("TESTING VOICE & MULTIMODAL SYSTEMS")
        logger.info("="*70)
        
        voice_modules = [
            'voice_system_advanced',
            'wake_word_detector',
            'intent_classifier',
            'gesture_detector',
            'multimodal_live',
        ]
        
        results = {}
        for module in voice_modules:
            results[module] = self.validate_module(module)
        
        return results
    
    def validate_automation(self) -> Dict[str, bool]:
        """Validate automation and control systems"""
        logger.info("\n" + "="*70)
        logger.info("TESTING AUTOMATION SYSTEMS")
        logger.info("="*70)
        
        automation_modules = [
            'system_controller',
            'window_control',
            'verified_mouse',
            'playwright_persistent',
            'playwright_controller',
        ]
        
        results = {}
        for module in automation_modules:
            results[module] = self.validate_module(module)
        
        return results
    
    def validate_messaging(self) -> Dict[str, bool]:
        """Validate messaging and communication systems"""
        logger.info("\n" + "="*70)
        logger.info("TESTING MESSAGING SYSTEMS")
        logger.info("="*70)
        
        messaging_modules = [
            'message_learner',
            'message_monitor',
            'auto_responder',
        ]
        
        results = {}
        for module in messaging_modules:
            results[module] = self.validate_module(module)
        
        return results
    
    def validate_gui(self) -> Dict[str, bool]:
        """Validate GUI systems"""
        logger.info("\n" + "="*70)
        logger.info("TESTING GUI SYSTEMS")
        logger.info("="*70)
        
        results = {}
        results['gui_futuristic'] = self.validate_module('gui_futuristic')
        
        return results
    
    def check_dependencies(self) -> List[Tuple[str, bool]]:
        """Check if all required packages are installed"""
        logger.info("\n" + "="*70)
        logger.info("CHECKING DEPENDENCIES")
        logger.info("="*70)
        
        required_packages = [
            'requests',
            'speech_recognition',
            'pyttsx3',
            'sounddevice',
            'numpy',
            'pyautogui',
            'pyperclip',
            'psutil',
            'vosk',
            'opencv-python',
            'playwright',
            'mss',
            'pillow',
        ]
        
        results = []
        for package in required_packages:
            try:
                if package == 'opencv-python':
                    __import__('cv2')
                else:
                    __import__(package.replace('-', '_'))
                logger.info(f"✓ {package}")
                results.append((package, True))
            except ImportError:
                logger.warning(f"⚠ {package} - Not installed")
                results.append((package, False))
                self.results['warnings'].append(f"{package} not installed")
        
        return results
    
    def check_files(self) -> Dict[str, bool]:
        """Check if critical files exist"""
        logger.info("\n" + "="*70)
        logger.info("CHECKING CRITICAL FILES")
        logger.info("="*70)
        
        critical_files = [
            'app.py',
            'config.py',
            'requirements.txt',
            'start.bat',
            '.gitignore',
        ]
        
        results = {}
        for file in critical_files:
            exists = Path(file).exists()
            if exists:
                logger.info(f"✓ {file}")
            else:
                logger.error(f"✗ {file} - MISSING")
                self.results['failed'].append((file, "File not found"))
            results[file] = exists
        
        return results
    
    def check_optional_files(self) -> Dict[str, bool]:
        """Check optional but recommended files"""
        logger.info("\n" + "="*70)
        logger.info("CHECKING OPTIONAL FILES")
        logger.info("="*70)
        
        optional_files = [
            'vosk-model-small-en-us-0.15',
            'settings.json',
            'jarvis_memory.json',
        ]
        
        results = {}
        for file in optional_files:
            path = Path(file)
            exists = path.exists() or path.is_dir()
            if exists:
                logger.info(f"✓ {file}")
            else:
                logger.warning(f"⚠ {file} - Not found (optional)")
                self.results['warnings'].append(f"{file} not found (optional)")
            results[file] = exists
        
        return results
    
    def test_lm_studio_connection(self) -> bool:
        """Test connection to LM Studio"""
        logger.info("\n" + "="*70)
        logger.info("TESTING LM STUDIO CONNECTION")
        logger.info("="*70)
        
        try:
            import requests
            response = requests.get('http://127.0.0.1:1234/v1/models', timeout=2)
            if response.status_code == 200:
                logger.info("✓ LM Studio is running and accessible")
                return True
            else:
                logger.warning("⚠ LM Studio returned non-200 status")
                self.results['warnings'].append("LM Studio connection issue")
                return False
        except Exception as e:
            logger.warning(f"⚠ LM Studio not running: {e}")
            self.results['warnings'].append("LM Studio not running")
            return False
    
    def generate_report(self):
        """Generate final validation report"""
        logger.info("\n" + "="*70)
        logger.info("VALIDATION REPORT")
        logger.info("="*70)
        
        total_passed = len(self.results['passed'])
        total_failed = len(self.results['failed'])
        total_warnings = len(self.results['warnings'])
        
        logger.info(f"\n✅ PASSED: {total_passed}")
        logger.info(f"❌ FAILED: {total_failed}")
        logger.info(f"⚠️  WARNINGS: {total_warnings}")
        
        if total_failed > 0:
            logger.info("\n" + "="*70)
            logger.info("FAILURES:")
            logger.info("="*70)
            for item, error in self.results['failed']:
                logger.error(f"  ✗ {item}")
                logger.error(f"    {error[:100]}")
        
        if total_warnings > 0:
            logger.info("\n" + "="*70)
            logger.info("WARNINGS:")
            logger.info("="*70)
            for warning in self.results['warnings']:
                logger.warning(f"  ⚠ {warning}")
        
        # Calculate score
        total_tests = total_passed + total_failed
        score = (total_passed / total_tests * 100) if total_tests > 0 else 0
        
        logger.info("\n" + "="*70)
        logger.info(f"PRODUCTION READINESS SCORE: {score:.1f}%")
        logger.info("="*70)
        
        if score >= 90:
            logger.info("🎉 EXCELLENT - Production ready!")
        elif score >= 75:
            logger.info("✅ GOOD - Minor issues to address")
        elif score >= 50:
            logger.info("⚠️  FAIR - Several issues need attention")
        else:
            logger.info("❌ POOR - Critical issues must be fixed")
        
        return score


def main():
    """Run full production validation"""
    print("\n" + "="*70)
    print("  JARVIS PRODUCTION VALIDATION SUITE")
    print("="*70 + "\n")
    
    validator = ProductionValidator()
    
    # Run all validation tests
    validator.check_files()
    validator.check_optional_files()
    validator.check_dependencies()
    validator.validate_core_modules()
    validator.validate_voice_system()
    validator.validate_automation()
    validator.validate_messaging()
    validator.validate_gui()
    validator.test_lm_studio_connection()
    
    # Generate final report
    score = validator.generate_report()
    
    print("\n" + "="*70)
    print("  VALIDATION COMPLETE")
    print("="*70 + "\n")
    
    return 0 if score >= 75 else 1


if __name__ == "__main__":
    sys.exit(main())
