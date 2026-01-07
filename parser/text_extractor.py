import pdfplumber
from docx import Document
import os

def extract_text(path):
    text = ""
    ext = os.path.splitext(path)[1].lower()

    if ext == ".pdf":
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                if page.extract_text():
                    text += page.extract_text()

    elif ext == ".docx":
        doc = Document(path)
        for p in doc.paragraphs:
            text += p.text + "\n"

    return text
