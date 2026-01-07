import re
import spacy

nlp = spacy.load("en_core_web_sm")

def extract_name(text):
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text
    return ""

def extract_email(text):
    m = re.search(r"[\\w.+-]+@[\\w-]+\\.[\\w.-]+", text)
    return m.group() if m else ""

def extract_phone(text):
    m = re.search(r"\\+?\\d[\\d\\s-]{8,}", text)
    return m.group() if m else ""
