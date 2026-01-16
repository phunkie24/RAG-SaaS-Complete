import os
from pypdf import PdfReader
from docx import Document as DocxDocument

def parse_document(file_path: str, file_type: str) -> str:
    """Parse document and extract text"""
    if file_type == ".pdf":
        return parse_pdf(file_path)
    elif file_type == ".docx":
        return parse_docx(file_path)
    elif file_type in [".txt", ".md"]:
        return parse_text(file_path)
    else:
        raise ValueError(f"Unsupported file type: {file_type}")

def parse_pdf(file_path: str) -> str:
    """Extract text from PDF"""
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def parse_docx(file_path: str) -> str:
    """Extract text from DOCX"""
    doc = DocxDocument(file_path)
    text = ""
    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"
    return text

def parse_text(file_path: str) -> str:
    """Read plain text file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()
