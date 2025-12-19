"""
File Reader
Reads various file formats and extracts text content
"""

import logging
from pathlib import Path
from typing import Optional, Dict
import mimetypes

logger = logging.getLogger(__name__)

class FileReader:
    """Read content from various file formats"""
    
    def __init__(self):
        self.supported_formats = {
            'text': ['.txt', '.md', '.py', '.js', '.json', '.csv', '.xml', '.html', '.css', '.log'],
            'pdf': ['.pdf'],
            'word': ['.docx', '.doc'],
            'excel': ['.xlsx', '.xls'],
            'image': ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']
        }
    
    def read_file(self, file_path: str) -> Dict:
        """
        Read file and extract content
        
        Args:
            file_path: Path to file
            
        Returns:
            Dict with file info and content
        """
        try:
            path = Path(file_path)
            
            if not path.exists():
                return {
                    'success': False,
                    'error': 'File not found',
                    'path': file_path
                }
            
            # Get file info
            file_info = {
                'success': True,
                'path': str(path),
                'name': path.name,
                'extension': path.suffix.lower(),
                'size': path.stat().st_size,
                'content': '',
                'content_type': 'unknown'
            }
            
            ext = path.suffix.lower()
            
            # Read based on file type
            if ext in self.supported_formats['text']:
                file_info['content'] = self._read_text(path)
                file_info['content_type'] = 'text'
            
            elif ext in self.supported_formats['pdf']:
                file_info['content'] = self._read_pdf(path)
                file_info['content_type'] = 'pdf'
            
            elif ext in self.supported_formats['word']:
                file_info['content'] = self._read_word(path)
                file_info['content_type'] = 'word'
            
            elif ext in self.supported_formats['excel']:
                file_info['content'] = self._read_excel(path)
                file_info['content_type'] = 'excel'
            
            elif ext in self.supported_formats['image']:
                file_info['content'] = self._read_image(path)
                file_info['content_type'] = 'image'
            
            else:
                file_info['content'] = f"[Unsupported file type: {ext}]"
                file_info['content_type'] = 'unsupported'
            
            logger.info(f"Successfully read file: {path.name} ({file_info['content_type']})")
            return file_info
            
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            return {
                'success': False,
                'error': str(e),
                'path': file_path
            }
    
    def _read_text(self, path: Path) -> str:
        """Read text file"""
        try:
            # Try UTF-8 first
            try:
                return path.read_text(encoding='utf-8')
            except UnicodeDecodeError:
                # Fallback to latin-1
                return path.read_text(encoding='latin-1')
        except Exception as e:
            logger.error(f"Error reading text file: {e}")
            return f"[Error reading file: {e}]"
    
    def _read_pdf(self, path: Path) -> str:
        """Read PDF file"""
        try:
            import PyPDF2
            
            with open(path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = []
                for page_num in range(len(reader.pages)):
                    page = reader.pages[page_num]
                    text.append(f"--- Page {page_num + 1} ---\n")
                    text.append(page.extract_text())
                return '\n'.join(text)
        
        except ImportError:
            logger.warning("PyPDF2 not installed - cannot read PDF")
            return "[PDF support requires: pip install PyPDF2]"
        except Exception as e:
            logger.error(f"Error reading PDF: {e}")
            return f"[Error reading PDF: {e}]"
    
    def _read_word(self, path: Path) -> str:
        """Read Word document"""
        try:
            import docx
            
            doc = docx.Document(path)
            text = []
            for para in doc.paragraphs:
                if para.text.strip():
                    text.append(para.text)
            return '\n\n'.join(text)
        
        except ImportError:
            logger.warning("python-docx not installed - cannot read Word docs")
            return "[Word support requires: pip install python-docx]"
        except Exception as e:
            logger.error(f"Error reading Word document: {e}")
            return f"[Error reading Word document: {e}]"
    
    def _read_excel(self, path: Path) -> str:
        """Read Excel file"""
        try:
            import openpyxl
            
            wb = openpyxl.load_workbook(path, data_only=True)
            text = []
            
            for sheet_name in wb.sheetnames:
                sheet = wb[sheet_name]
                text.append(f"=== Sheet: {sheet_name} ===\n")
                
                for row in sheet.iter_rows(values_only=True):
                    row_text = '\t'.join([str(cell) if cell is not None else '' for cell in row])
                    if row_text.strip():
                        text.append(row_text)
                text.append("")
            
            return '\n'.join(text)
        
        except ImportError:
            logger.warning("openpyxl not installed - cannot read Excel")
            return "[Excel support requires: pip install openpyxl]"
        except Exception as e:
            logger.error(f"Error reading Excel: {e}")
            return f"[Error reading Excel: {e}]"
    
    def _read_image(self, path: Path) -> str:
        """Read text from image using OCR"""
        try:
            from screen_vision import ScreenVision
            import cv2
            
            # Read image
            img = cv2.imread(str(path))
            if img is None:
                return f"[Could not read image: {path.name}]"
            
            # Use OCR to extract text
            vision = ScreenVision(debug_mode=False)
            text = vision.find_text_on_screen(img)
            
            if text:
                return f"[Image: {path.name}]\nExtracted text:\n{text}"
            else:
                return f"[Image: {path.name}]\n(No text found in image)"
        
        except ImportError:
            logger.warning("OCR dependencies not available")
            return f"[Image: {path.name}]\n(OCR not available - install pytesseract)"
        except Exception as e:
            logger.error(f"Error reading image: {e}")
            return f"[Image: {path.name}]\n(Error reading image: {e})"
    
    def get_supported_extensions(self) -> list:
        """Get list of all supported file extensions"""
        extensions = []
        for format_type, exts in self.supported_formats.items():
            extensions.extend(exts)
        return extensions
    
    def is_supported(self, file_path: str) -> bool:
        """Check if file type is supported"""
        ext = Path(file_path).suffix.lower()
        return ext in self.get_supported_extensions()
    
    def format_file_info(self, file_info: Dict) -> str:
        """Format file info for display"""
        if not file_info.get('success'):
            return f"❌ Error: {file_info.get('error', 'Unknown error')}"
        
        size_kb = file_info['size'] / 1024
        size_str = f"{size_kb:.1f} KB" if size_kb < 1024 else f"{size_kb/1024:.1f} MB"
        
        return (
            f"📎 File: {file_info['name']}\n"
            f"Type: {file_info['content_type']} ({file_info['extension']})\n"
            f"Size: {size_str}\n"
        )
