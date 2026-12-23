
import json
from pathlib import Path
import pymupdf


def extract_pdf(pdf_path: str) -> dict:
    """Extract PDF metadata and non-empty page text."""

    pdf_file = Path(pdf_path)

    # 1. Check whether the file exists
    if not pdf_file.is_file():
        raise FileNotFoundError(f"PDF not found: {pdf_file}")

    if pdf_file.stat().st_size == 0:
        raise ValueError(f"PDF is empty: {pdf_file}")

    try:
        with pymupdf.open(pdf_file) as doc:

            # 2. Extract document metadata
            doc_meta = doc.metadata or {}

            pages = []

            # 3. Extract text page by page
            for page_index, page in enumerate(doc):
                text = page.get_text("text").strip()

                # 4. Skip empty pages, preserve original page numbers
                if not text:
                    continue

                pages.append({
                    "page_number": page_index + 1,
                    "text": text,
                })

            if not pages:
                raise ValueError("No extractable text found in PDF.")

            return {
                "file_name": pdf_file.name,
                "page_count": doc.page_count,
                "extracted_page_count": len(pages),
                "metadata": {
                    "title": doc_meta.get("title") or pdf_file.stem,
                    "author": doc_meta.get("author") or "Unknown",
                    "subject": doc_meta.get("subject") or "",
                    "keywords": doc_meta.get("keywords") or "",
                    "creation_date": doc_meta.get("creationDate") or "",
                    "mod_date": doc_meta.get("modDate") or "",
                },
                "pages": pages,
            }

    except (FileNotFoundError, ValueError):
        raise

    except Exception as exc:
        raise RuntimeError(
            f"Could not read or extract PDF '{pdf_file}': {exc}"
        ) from exc


if __name__ == "__main__":

    pdf_path = "data/source_documents/data1.pdf"

    data = extract_pdf(pdf_path)

    output_file = "data/processed/extracted_pdf.json"
    output_path = Path(output_file)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Total PDF pages: {data['page_count']}")
    print(f"Pages extracted: {data['extracted_page_count']}")
    print(f"Saved output to: {output_file}")
