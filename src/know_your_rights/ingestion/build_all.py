import json
import re
from bisect import bisect_right
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

from .chunker import SECTION
from .pdf_extractor import extract_pdf
from .text_cleaner import clean_text, find_repeated_headers_footers

ACTS = {
    "bnss.pdf": "Bharatiya Nagarik Suraksha Sanhita, 2023",
    "bns.pdf": "Bharatiya Nyaya Sanhita, 2023",
    "consumer.pdf": "Consumer Protection Act, 2019",
    "rti.pdf": "Right to Information Act, 2005",
}





splitter = RecursiveCharacterTextSplitter(chunk_size=1400, chunk_overlap=200)
chunks = []

for filename, act in ACTS.items():
    pages = extract_pdf(f"data/source_documents/{filename}")["pages"]
    repeated = find_repeated_headers_footers(pages, "text", 0.5)

    text, starts, numbers = "", [], []
    for page in pages:
        starts.append(len(text))
        numbers.append(page["page_number"])
        text += clean_text(page["text"], repeated) + "\n"

    # made for bns 

    if filename == "bns.pdf":
        first = re.search(r"(?m)^1\.\s*\(1\)\s*This\s+Act\s+may\s+be\s+called", text)
        found, expected = [], 1
        for m in re.compile(r"(?m)^[ \t]*(\d{1,3})[ \t]*\.(?!\d)").finditer(text, first.start()):
            number = int(m.group(1))
            if expected <= number <= expected + 5:  # allow small gaps 
                title_start = text.rfind("\n", 0, m.start() - 1) + 1
                found.append((m.group(1), title_start, m.start()))
                expected = number + 1

        for i, (section, begin_at, number_at) in enumerate(found):
            end = found[i + 1][1] if i + 1 < len(found) else len(text)
            for part in splitter.split_text(text[begin_at:end]):
                chunks.append({
                    "act": act,
                    "section": section,
                    "page": numbers[bisect_right(starts, number_at) - 1],
                    "text": f"{act}, Section {section}\n{part}",
                })
        print(act, "-", len(found), "sections")
        continue




    # where the law begins (skips the contents pages)
    begin = re.search(r"enacted\s+by\s+Parliament", text, re.IGNORECASE)
    if begin:
        start = begin.end()
    else:
        first = next((m for m in SECTION.finditer(text) if m.group(1) == "1"), None)
        if not first:
            print(f"SKIPPED {filename}: no Section 1 found")
            continue
        start = first.start()

    schedule = re.compile(r"(?m)^THE (?:FIRST )?SCHEDULE\b").search(text, start)
    law_end = schedule.start() if schedule else len(text)
    matches = [m for m in SECTION.finditer(text, start) if m.start() < law_end]

    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else law_end
        for part in splitter.split_text(text[m.start():end]):
            chunks.append({
                "act": act,
                "section": m.group(1),
                "page": numbers[bisect_right(starts, m.start()) - 1],
                "text": f"{act}, Section {m.group(1)}\n{part}",
            })
    print(act, "-", len(matches), "sections")

Path("data/processed/chunks.json").write_text(
    json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
print("Total chunks:", len(chunks))