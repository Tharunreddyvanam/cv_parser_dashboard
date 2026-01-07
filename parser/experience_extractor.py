import re

def extract_experience(text):
    text = text.lower()

    patterns = [
        r'(\d+)\+?\s*years?',
        r'(\d+)\s*yrs?',
        r'experience\s*[:\-]?\s*(\d+)'
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return int(match.group(1))

    return 0
