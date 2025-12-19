"""
Test File Reader
Test reading various file formats
"""

import logging
from file_reader import FileReader
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def main():
    print("\n" + "="*60)
    print("FILE READER TEST")
    print("="*60)
    
    # Initialize file reader
    reader = FileReader()
    
    # Show supported formats
    print("\nSupported file extensions:")
    for format_type, exts in reader.supported_formats.items():
        print(f"  {format_type}: {', '.join(exts)}")
    
    print("\n" + "="*60)
    
    # Test with some example files
    test_files = [
        "config.py",  # Python file
        "SYSTEM_STATUS.md",  # Markdown file
        "assistant.log"  # Log file (if exists)
    ]
    
    print("\nTesting file reading:\n")
    
    for file_path in test_files:
        if Path(file_path).exists():
            print("-" * 60)
            print(f"Reading: {file_path}")
            print("-" * 60)
            
            file_info = reader.read_file(file_path)
            
            if file_info['success']:
                print(reader.format_file_info(file_info))
                
                # Show first 500 characters of content
                content = file_info['content']
                if len(content) > 500:
                    print(f"Content (first 500 chars):\n{content[:500]}...")
                else:
                    print(f"Content:\n{content}")
                print()
            else:
                print(f"❌ Error: {file_info['error']}\n")
        else:
            print(f"⚠ File not found: {file_path}\n")
    
    print("="*60)
    print("Test complete!")
    print("="*60)
    
    print("\n💡 Tips:")
    print("  - Text files (.txt, .py, .md, .json, etc.) work out of the box")
    print("  - PDF support: pip install PyPDF2")
    print("  - Word support: pip install python-docx")
    print("  - Excel support: pip install openpyxl")
    print("  - Image OCR: Already available (uses pytesseract)")

if __name__ == "__main__":
    main()
