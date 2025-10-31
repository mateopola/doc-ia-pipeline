import re


def clean_text(s: str) -> str:
    s = s or ""
    s = s.replace("\x0c", " ")
    s = re.sub(r"[\t ]+", " ", s)
    s = re.sub(r"\n{2,}", "\n", s)
    return s.strip()
