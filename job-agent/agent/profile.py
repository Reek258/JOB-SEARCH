import pdfplumber
import re
from pathlib import Path

def read_resume(path):
    p=Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found:{p}")

    with pdfplumber.open(path)as pdf:
        text="\n".join(page.extract_text()or "" for page in pdf.pages)
    if not text.strip():
        raise ValueError(f"No Text found i n{path} (scanned PDF?)")
    return text


def remove_contacts(text):
    email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"

    phone_pattern = r"(?<!\w)\+?\d[\d ()-]{8,}\d(?!\w)"

    text = re.sub(email_pattern, " ", text)
    text = re.sub(phone_pattern, " ", text)

    text = re.sub(r"[ \t]+", " ", text).strip()

    return text