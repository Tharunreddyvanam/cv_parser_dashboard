def extract_education(text):
    text = text.lower()

    degrees = [
        "phd", "doctorate",
        "master", "m.tech", "mtech", "mba", "m.sc", "msc",
        "b.tech", "btech", "be", "b.e", "b.sc", "bsc",
        "diploma"
    ]

    for degree in degrees:
        if degree in text:
            return degree.upper()

    return "Not Mentioned"
