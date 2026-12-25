import json
import re
from bisect import bisect_right
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

INPUT_FILE = Path("data/processed/cleaned_pages.json")
OUTPUT_FILE = Path("data/processed/chunks.json")
ACT = "Bharatiya Nagarik Suraksha Sanhita, 2023"

SECTION = re.compile(
    r"(?m)^(?:\d+\[)?(\d{1,3}[A-Z]?)\.\s+(?:(?!\n\d+[A-Z]?\.\s)[^—]){3,250}?\.\s*—"
)
SCHEDULE = re.compile(r"(?m)^THE FIRST SCHEDULE\b")


def main() -> None:
    pages = json.loads(INPUT_FILE.read_text(encoding="utf-8"))["pages"]

    text, starts, numbers = "", [], []
    for page in pages:
        starts.append(len(text))
        numbers.append(page["page_number"])
        text += page["text"] + "\n"

    begin = re.search(r"BE\s+it\s+enacted", text, re.IGNORECASE)
    if not begin:
        raise ValueError("Could not find where the Act begins.")
    matches = list(SECTION.finditer(text, begin.end()))
    if not matches:
        raise ValueError("No sections found. Check the pattern against your text.")

    schedule = SCHEDULE.search(text, matches[0].start())
    law_end = schedule.start() if schedule else len(text)
    matches = [m for m in matches if m.start() < law_end]

    splitter = RecursiveCharacterTextSplitter(chunk_size=1400, chunk_overlap=200)
    chunks = []
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else law_end
        section = match.group(1)
        page = numbers[bisect_right(starts, match.start()) - 1]

        for part in splitter.split_text(text[match.start():end]):
            chunks.append({
                "act": ACT,
                "section": section,
                "page": page,
                "text": f"{ACT}, Section {section}\n{part}",
            })

    OUTPUT_FILE.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Sections: {len(matches)}, chunks: {len(chunks)}")


if __name__ == "__main__":
    main()