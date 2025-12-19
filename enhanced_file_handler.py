"""
Enhanced File Handler
Support for JSON, CSV, TXT, MD and more file types
"""

import logging
import json
import csv
import os
from typing import Dict, List, Optional, Any
import openpyxl
import PyPDF2
import docx

logger = logging.getLogger(__name__)


class EnhancedFileHandler:
    """Handle multiple file types with preview and analysis"""
    
    def __init__(self):
        self.supported_types = {
            'json': self._read_json,
            'csv': self._read_csv,
            'txt': self._read_text,
            'md': self._read_markdown,
            'pdf': self._read_pdf,
            'docx': self._read_docx,
            'xlsx': self._read_excel,
            'py': self._read_code,
            'js': self._read_code,
            'html': self._read_code,
            'css': self._read_code,
            'java': self._read_code,
            'cpp': self._read_code,
            'c': self._read_code,
            'xml': self._read_text,
            'log': self._read_text,
            'ini': self._read_text,
            'yaml': self._read_text,
            'yml': self._read_text,
            'toml': self._read_text,
        }
    
    def read_file(self, filepath: str) -> Dict[str, Any]:
        """
        Read file and return structured content
        
        Returns:
            Dict with:
                - content: File content
                - type: File type
                - size: File size
                - lines: Number of lines (if text)
                - metadata: Additional metadata
        """
        try:
            if not os.path.exists(filepath):
                return {
                    'success': False,
                    'error': 'File not found'
                }
            
            # Get file extension
            ext = os.path.splitext(filepath)[1].lower().lstrip('.')
            
            # Get file size
            size = os.path.getsize(filepath)
            
            # Read based on type
            if ext in self.supported_types:
                content = self.supported_types[ext](filepath)
                
                return {
                    'success': True,
                    'content': content,
                    'type': ext,
                    'size': size,
                    'size_formatted': self._format_size(size),
                    'path': filepath,
                    'filename': os.path.basename(filepath)
                }
            else:
                return {
                    'success': False,
                    'error': f'Unsupported file type: {ext}'
                }
        
        except Exception as e:
            logger.error(f"Error reading file {filepath}: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _read_json(self, filepath: str) -> Dict:
        """Read JSON file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return {
                'raw': data,
                'formatted': json.dumps(data, indent=2),
                'keys': list(data.keys()) if isinstance(data, dict) else None,
                'count': len(data) if isinstance(data, (list, dict)) else None,
            }
        except Exception as e:
            logger.error(f"JSON read error: {e}")
            return {'error': str(e)}
    
    def _read_csv(self, filepath: str) -> Dict:
        """Read CSV file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            
            return {
                'rows': rows,
                'count': len(rows),
                'columns': list(rows[0].keys()) if rows else [],
                'preview': rows[:10] if rows else [],
                'formatted': self._format_csv_table(rows[:10] if rows else [])
            }
        except Exception as e:
            logger.error(f"CSV read error: {e}")
            return {'error': str(e)}
    
    def _read_text(self, filepath: str) -> Dict:
        """Read text file"""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            lines = content.split('\n')
            
            return {
                'raw': content,
                'lines': len(lines),
                'characters': len(content),
                'words': len(content.split()),
                'preview': '\n'.join(lines[:50])  # First 50 lines
            }
        except Exception as e:
            logger.error(f"Text read error: {e}")
            return {'error': str(e)}
    
    def _read_markdown(self, filepath: str) -> Dict:
        """Read markdown file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Extract headings
            import re
            headings = re.findall(r'^#+\s+(.+)$', content, re.MULTILINE)
            
            lines = content.split('\n')
            
            return {
                'raw': content,
                'lines': len(lines),
                'headings': headings,
                'heading_count': len(headings),
                'preview': '\n'.join(lines[:50])
            }
        except Exception as e:
            logger.error(f"Markdown read error: {e}")
            return {'error': str(e)}
    
    def _read_pdf(self, filepath: str) -> Dict:
        """Read PDF file"""
        try:
            with open(filepath, 'rb') as f:
                pdf = PyPDF2.PdfReader(f)
                pages = len(pdf.pages)
                
                # Extract text from first few pages
                text = ""
                for i in range(min(5, pages)):
                    text += pdf.pages[i].extract_text() + "\n"
            
            return {
                'pages': pages,
                'preview': text[:2000],  # First 2000 chars
                'full_text': text
            }
        except Exception as e:
            logger.error(f"PDF read error: {e}")
            return {'error': str(e)}
    
    def _read_docx(self, filepath: str) -> Dict:
        """Read DOCX file"""
        try:
            doc = docx.Document(filepath)
            
            # Extract paragraphs
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            
            return {
                'paragraphs': len(paragraphs),
                'preview': '\n'.join(paragraphs[:20]),  # First 20 paragraphs
                'full_text': '\n'.join(paragraphs)
            }
        except Exception as e:
            logger.error(f"DOCX read error: {e}")
            return {'error': str(e)}
    
    def _read_excel(self, filepath: str) -> Dict:
        """Read Excel file"""
        try:
            wb = openpyxl.load_workbook(filepath, read_only=True)
            
            sheets_data = {}
            for sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
                
                # Get data from first 100 rows
                data = []
                for i, row in enumerate(ws.iter_rows(values_only=True)):
                    if i >= 100:
                        break
                    data.append(row)
                
                sheets_data[sheet_name] = {
                    'rows': ws.max_row,
                    'columns': ws.max_column,
                    'preview': data[:20]
                }
            
            return {
                'sheets': list(wb.sheetnames),
                'sheet_count': len(wb.sheetnames),
                'data': sheets_data
            }
        except Exception as e:
            logger.error(f"Excel read error: {e}")
            return {'error': str(e)}
    
    def _read_code(self, filepath: str) -> Dict:
        """Read code file with syntax analysis"""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            lines = content.split('\n')
            
            # Count different elements
            import re
            functions = len(re.findall(r'def\s+\w+\(', content))  # Python
            classes = len(re.findall(r'class\s+\w+', content))
            comments = len(re.findall(r'#.*$|//.*$|/\*.*?\*/', content, re.MULTILINE))
            
            return {
                'raw': content,
                'lines': len(lines),
                'functions': functions,
                'classes': classes,
                'comments': comments,
                'preview': '\n'.join(lines[:100]),
                'language': os.path.splitext(filepath)[1].lstrip('.')
            }
        except Exception as e:
            logger.error(f"Code read error: {e}")
            return {'error': str(e)}
    
    def _format_size(self, size: int) -> str:
        """Format file size"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} TB"
    
    def _format_csv_table(self, rows: List[Dict]) -> str:
        """Format CSV data as table"""
        if not rows:
            return ""
        
        # Get column names
        columns = list(rows[0].keys())
        
        # Calculate column widths
        widths = {col: len(col) for col in columns}
        for row in rows:
            for col in columns:
                widths[col] = max(widths[col], len(str(row.get(col, ''))))
        
        # Build table
        table = []
        
        # Header
        header = " | ".join(col.ljust(widths[col]) for col in columns)
        separator = "-+-".join("-" * widths[col] for col in columns)
        table.append(header)
        table.append(separator)
        
        # Rows
        for row in rows:
            table.append(" | ".join(str(row.get(col, '')).ljust(widths[col]) for col in columns))
        
        return '\n'.join(table)
    
    def analyze_file(self, filepath: str) -> Dict:
        """
        Analyze file and provide insights
        """
        result = self.read_file(filepath)
        
        if not result.get('success'):
            return result
        
        analysis = {
            'file': result['filename'],
            'type': result['type'],
            'size': result['size_formatted'],
            'insights': []
        }
        
        content = result['content']
        
        # Type-specific insights
        if result['type'] == 'json':
            analysis['insights'].append(f"Contains {content.get('count', 0)} items")
            if content.get('keys'):
                analysis['insights'].append(f"Keys: {', '.join(content['keys'][:5])}")
        
        elif result['type'] == 'csv':
            analysis['insights'].append(f"{content['count']} rows")
            analysis['insights'].append(f"Columns: {', '.join(content['columns'][:5])}")
        
        elif result['type'] in ['txt', 'md']:
            analysis['insights'].append(f"{content['lines']} lines")
            analysis['insights'].append(f"{content['words']} words")
            analysis['insights'].append(f"{content['characters']} characters")
        
        elif result['type'] == 'pdf':
            analysis['insights'].append(f"{content['pages']} pages")
        
        elif result['type'] in ['py', 'js', 'java', 'cpp', 'c']:
            analysis['insights'].append(f"{content['lines']} lines of code")
            analysis['insights'].append(f"{content['functions']} functions")
            analysis['insights'].append(f"{content['classes']} classes")
        
        return analysis


# Global instance
_handler = None

def get_file_handler() -> EnhancedFileHandler:
    """Get file handler singleton"""
    global _handler
    if _handler is None:
        _handler = EnhancedFileHandler()
    return _handler
