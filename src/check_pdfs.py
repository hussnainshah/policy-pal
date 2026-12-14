from pathlib import Path
from pypdf import PdfReader

for pdf in sorted(Path("data").glob("*/*.pdf")):
    try:
        reader = PdfReader(pdf)
        pages = len(reader.pages)
        text = "".join((reader.pages[i].extract_text() or "") for i in range(min(3, pages)))
        print(f"{pdf}: {pages} pages, {len(text)} characters in the first 3 pages")
        print("    ", text[:120].replace("\n", " "))
    except Exception as e:
        print(f"{pdf}: ERROR {e}")
