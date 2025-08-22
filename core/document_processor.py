import os
from typing import Optional
from PyPDF2 import PdfReader
from langextract.data import Document

class DocumentProcessor:
    """Handles file reading and text extraction"""
    
    @staticmethod
    def load_file(file_path: str) -> tuple[str, str]:
        """Load file and return (preview_text, full_text)"""
        if file_path.endswith('.pdf'):
            return DocumentProcessor._load_pdf(file_path)
        elif file_path.endswith(('.md', '.txt')):
            return DocumentProcessor._load_text_file(file_path)
        elif file_path.endswith('.jsonl'):
            return DocumentProcessor._load_jsonl_file(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_path}")
    
    @staticmethod
    def _load_pdf(file_path: str) -> tuple[str, str]:
        with open(file_path, 'rb') as file:
            reader = PdfReader(file)
            preview_text = ''
            full_text = ''
            
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if i < 5:
                    preview_text += page_text
                full_text += page_text
            
            return preview_text, full_text
    
    @staticmethod
    def _load_text_file(file_path: str) -> tuple[str, str]:
        with open(file_path, 'r', encoding='utf-8') as file:
            lines = file.readlines()
            preview_text = ''.join(lines[:200])
            full_text = ''.join(lines)
            return preview_text, full_text

    @staticmethod
    def _load_jsonl_file(file_path: str) -> tuple[str, str]:
        with open(file_path, 'r', encoding='utf-8') as file:
            lines = file.readlines()
            full_text = ''.join(lines)
            return full_text, ''