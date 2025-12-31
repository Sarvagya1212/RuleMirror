"""
File text extraction utilities for PDF, DOCX, TXT
"""

from pathlib import Path
import PyPDF2
from docx import Document


def extract_text_from_file(file_path: str) -> str:
    """
    Extract text from PDF, DOCX, or TXT file
    
    Args:
        file_path: Path to the file
        
    Returns:
        Extracted text content
    """
    file_path = Path(file_path)
    extension = file_path.suffix.lower()
    
    if extension == '.pdf':
        return extract_text_from_pdf(file_path)
    elif extension == '.docx':
        return extract_text_from_docx(file_path)
    elif extension == '.txt':
        return extract_text_from_txt(file_path)
    else:
        raise ValueError(f"Unsupported file type: {extension}")


def extract_text_from_pdf(file_path: Path) -> str:
    """Extract text from PDF file"""
    text = []
    
    with open(file_path, 'rb') as file:
        pdf_reader = PyPDF2.PdfReader(file)
        
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text.append(page_text)
    
    return '\n\n'.join(text)


def extract_text_from_docx(file_path: Path) -> str:
    """Extract text from DOCX file"""
    doc = Document(file_path)
    text = []
    
    for paragraph in doc.paragraphs:
        if paragraph.text.strip():
            text.append(paragraph.text)
    
    return '\n\n'.join(text)


def extract_text_from_txt(file_path: Path) -> str:
    """Extract text from TXT file"""
    with open(file_path, 'r', encoding='utf-8') as file:
        return file.read()
