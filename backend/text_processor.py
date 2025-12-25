import re
from typing import List, Optional
from models import InputMethod, ErrorType, ErrorDetail, PageAnalysis
from docx import Document
from pypdf import PdfReader
import markdown


class TextProcessor:
    @staticmethod
    def clean_text(text: str) -> str:
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
        text = re.sub(r'\r\n', '\n', text)
        text = re.sub(r'\r', '\n', text)
        text = re.sub(r'[ \t]+', ' ', text)
        return text.strip()
    
    @staticmethod
    def count_words(text: str) -> int:
        return len(text)
    
    @staticmethod
    def split_paragraphs(text: str) -> List[str]:
        paragraphs = re.split(r'\n\s*\n', text)
        return [p.strip() for p in paragraphs if p.strip()]
    
    @staticmethod
    def paginate_text(text: str, page_size: int = 5000) -> List[dict]:
        pages = []
        current_page = 1
        current_text = ""
        
        for i, char in enumerate(text):
            current_text += char
            if (i + 1) % page_size == 0:
                pages.append({
                    "page_number": current_page,
                    "content": current_text,
                    "is_last_page": False
                })
                current_text = ""
                current_page += 1
        
        if current_text:
            pages.append({
                "page_number": current_page,
                "content": current_text,
                "is_last_page": True
            })
        
        return pages


class FileProcessor:
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    
    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    
    @staticmethod
    def extract_text_from_markdown(file_path: str) -> str:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    @classmethod
    def process_file(cls, file_path: str, file_type: str) -> str:
        if file_type == "pdf":
            return cls.extract_text_from_pdf(file_path)
        elif file_type == "docx":
            return cls.extract_text_from_docx(file_path)
        elif file_type == "md":
            return cls.extract_text_from_markdown(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")


class HighlightRenderer:
    @staticmethod
    def render_with_highlights(text: str, errors: List[ErrorDetail]) -> str:
        if not errors:
            return text
        
        sorted_errors = sorted(errors, key=lambda x: x.position, reverse=True)
        result = text
        
        for error in sorted_errors:
            start = error.position
            end = start + error.length
            original = result[start:end]
            
            color_map = {
                ErrorType.GRAMMAR: "#4A90E2",
                ErrorType.PUNCTUATION: "#7ED321",
                ErrorType.TYPO: "#E24D42",
                ErrorType.PARAGRAPH: "#9B5DE5"
            }
            
            color = color_map.get(error.error_type, "#FF0000")
            highlighted = f'<span style="background-color: {color}; padding: 2px 4px; border-radius: 3px;" title="{error.reason}">{original}</span>'
            result = result[:start] + highlighted + result[end:]
        
        return result
    
    @staticmethod
    def render_plain_text(text: str, errors: List[ErrorDetail]) -> str:
        if not errors:
            return text
        
        sorted_errors = sorted(errors, key=lambda x: x.position, reverse=True)
        result = text
        
        for error in sorted_errors:
            start = error.position
            end = start + error.length
            marker = f"[{error.error_type.value}:{error.reason}]"
            result = result[:start] + marker + result[start:end] + marker + result[end:]
        
        return result
