SKILLS = ["python","java","sql","aws","azure","docker","kubernetes","git","linux"]

def extract_skills(text):
    text = text.lower()
    return [s.title() for s in SKILLS if s in text]
