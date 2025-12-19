"""
Dependency Checker and Auto-Installer
Ensures all required packages are installed correctly
"""

import subprocess
import sys
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

# All required packages with proper names
REQUIRED_PACKAGES = {
    'requests': 'requests',
    'speech_recognition': 'SpeechRecognition',
    'pyttsx3': 'pyttsx3',
    'sounddevice': 'sounddevice',
    'numpy': 'numpy',
    'pyautogui': 'PyAutoGUI',
    'pyperclip': 'pyperclip',
    'psutil': 'psutil',
    'vosk': 'vosk',
    'cv2': 'opencv-python',
    'playwright': 'playwright',
    'mss': 'mss',
    'PIL': 'Pillow',
    'pygetwindow': 'PyGetWindow',
    'comtypes': 'comtypes',
}

def check_package(import_name):
    """Check if package is importable"""
    try:
        __import__(import_name)
        return True
    except ImportError:
        return False

def install_package(pip_name):
    """Install package using pip"""
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", pip_name, "--quiet"
        ])
        return True
    except subprocess.CalledProcessError:
        return False

def main():
    """Check and install all dependencies"""
    print("\n" + "="*70)
    print("  JARVIS DEPENDENCY CHECKER & INSTALLER")
    print("="*70 + "\n")
    
    missing = []
    installed = []
    failed = []
    
    # Check all packages
    logger.info("Checking installed packages...\n")
    for import_name, pip_name in REQUIRED_PACKAGES.items():
        if check_package(import_name):
            logger.info(f"✓ {pip_name:<25} - Already installed")
            installed.append(pip_name)
        else:
            logger.warning(f"✗ {pip_name:<25} - Not found")
            missing.append((import_name, pip_name))
    
    # Install missing packages
    if missing:
        print("\n" + "="*70)
        print(f"Found {len(missing)} missing packages. Installing...")
        print("="*70 + "\n")
        
        for import_name, pip_name in missing:
            logger.info(f"Installing {pip_name}...")
            if install_package(pip_name):
                logger.info(f"  ✓ {pip_name} installed successfully")
                installed.append(pip_name)
            else:
                logger.error(f"  ✗ {pip_name} installation failed")
                failed.append(pip_name)
    
    # Install playwright browsers if needed
    if 'playwright' in [p for _, p in missing]:
        logger.info("\nInstalling Playwright browsers...")
        try:
            subprocess.check_call([
                sys.executable, "-m", "playwright", "install", "chromium"
            ])
            logger.info("  ✓ Playwright browsers installed")
        except:
            logger.warning("  ⚠ Playwright browser installation failed")
    
    # Final summary
    print("\n" + "="*70)
    print("INSTALLATION SUMMARY")
    print("="*70)
    logger.info(f"\n✅ Installed: {len(installed)}")
    logger.info(f"❌ Failed: {len(failed)}")
    
    if failed:
        print("\nFailed packages:")
        for pkg in failed:
            print(f"  - {pkg}")
        print("\nPlease install these manually:")
        print(f"  pip install {' '.join(failed)}")
    else:
        print("\n🎉 All dependencies installed successfully!")
        print("\nYou can now run JARVIS:")
        print("  start.bat")
    
    print("\n" + "="*70 + "\n")
    
    return 0 if not failed else 1

if __name__ == "__main__":
    sys.exit(main())
