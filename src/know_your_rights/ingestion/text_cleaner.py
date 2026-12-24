import json
import re
from collections import Counter
from pathlib import Path
import ftfy

INPUT_FILE = Path("data/processed/extracted_pdf.json")
OUTPUT_FILE = Path("data/processed/cleaned_pages.json")
TEXT_KEY = "text"
HEADER_FOOTER_THRESHOLD = 0.5


def find_repeated_headers_footers(pages: list[dict], text_key: str, threshold: float) -> set[str]:
    if len(pages) < 3:
        return set()

    first_lines, last_lines = [], []
    for page in pages:
        lines = [l.strip() for l in page.get(text_key, "").splitlines() if l.strip()]
        if lines:
            first_lines.append(lines[0])
            last_lines.append(lines[-1])

    min_count = len(pages) * threshold
    return {
        line
        for group in (first_lines, last_lines)
        for line, count in Counter(group).items()
        if count >= min_count
    }


def clean_text(text: str, repeated_lines: set[str]) -> str:
    if not text:
        return ""

    text = ftfy.fix_text(text).replace("\r\n", "\n").replace("\r", "\n")

    cleaned_lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped in repeated_lines:
            continue
        if re.match(r"^(?:page\s*)?\d+(?:\s*(?:of|/)\s*\d+)?$", stripped, re.IGNORECASE):
            continue
        cleaned_lines.append(stripped)
    text = "\n".join(cleaned_lines)

    text = re.sub(r"(\w)-\n([a-z])", r"\1\2", text)  # join split words
    text = re.sub(r"(?<![.?!:\n])\n(?!\n|\s*[-*•]|\s*\d+[A-Z]?\.)", " ", text)  # join wrapped lines
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def run_cleaner(input_path: Path, output_path: Path, text_key: str) -> None:
    data = json.loads(input_path.read_text(encoding="utf-8"))
    pages = data["pages"]
    repeated = find_repeated_headers_footers(pages, text_key, HEADER_FOOTER_THRESHOLD)

    cleaned_pages = []
    for page in pages:
        cleaned = clean_text(page.get(text_key, ""), repeated)
        if cleaned:
            cleaned_pages.append({**page, text_key: cleaned})

    data["pages"] = cleaned_pages
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kept {len(cleaned_pages)}/{len(pages)} pages -> {output_path}")


if __name__ == "__main__":
    run_cleaner(INPUT_FILE, OUTPUT_FILE, TEXT_KEY)