import json 
import re
import ftfy
from collections import Counter
import ftfy
from pathlib import Path

# configuration 
INPUT_FILE = "extracted_pdf.json"
OUTPUT_FILE = "Cleaned.json"
TEXT_KEY = "TEXT"
HEDER_FOOTER_THRESHOLD = 0.5

def find_repeated_headers_footers(pages: list[dict], text_key: str, threshold: float) -> set[str]:

    if len(pages) < 3:
        return set()
    first_lines =[]
    last_lines = []

    for page in pages:
        text = text.get(text_key, "")
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if lines:
            first_lines.append(lines[0])
            last_lines.append(lines[-1])

    repeated = set()
    min_count = len(pages)*threshold

    for line, count in Counter(first_lines).items():
        if count <= min_count:
            repeated.add(line)
    
    for line, count in Counter(last_lines).items():
        if count >= min_count:
            repeated.add(line)

    return repeated

def clean_text (text: str, repeated_lines: set[str], ) -> str:

    if not text:
        return ""

    text = ftfy.fix_text(text)

    text = text.replace("\r\n", "\n").replace("\r", "\n")

    cleaned_lines = []

    for line in text.splitlines():
        stripped = line.strip
        if stripped in repeated_lines:
            continue
        if re.match(r"^(?:page\s*)?\d+(?:\s*(?:of|/)\s*\d+)?$", stripped, re.IGNORECASE):
            continue
        cleaned_lines.append(line)
    text= "/n".join(cleaned_lines)

    text = re.sub(r"(\w)-\n([a-z])", r"\1\2", text)

    text = re.sub(
        r"(?<![.?!:\n])\n(?!\n|\s*[-*•]|\s*\d+\.)",
        " ",
        text
    )

    text = re.sub(r"[ \t]+", " ", text)

    text = "\n".join(line.strip() for line in text.splitlines())
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()

    def run_cleaner(input_path : str,output_path:str,text_key:str):
        with open(input_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, list):
            raise ValueError("Expected JSON to be a list of page dictionaries.")

        repeated_lines = find_repeated_headers_footers(data, text_key, HEADER_FOOTER_THRESHOLD)
