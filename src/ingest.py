import json
from collections import Counter
from pathlib import Path
from pypdf import PdfReader
from resources import FOLDERS

CHUNK_WORDS = 200   # size of each index card
OVERLAP = 40        # words shared between neighbouring cards

chunks = []
for folder, name in FOLDERS.items():
    pdfs = sorted(Path("data", folder).glob("*.pdf"))
    for pdf in pdfs:
        try:
            reader = PdfReader(pdf)
            pages = list(enumerate(reader.pages, start=1))
        except Exception as e:
            print(f"SKIPPED {pdf}: {e}")
            continue
        for page_num, page in pages:
            try:
                text = page.extract_text() or ""
            except Exception:
                continue
            words = text.split()
            if len(words) < 30:          # skip covers and near-empty pages
                continue
            step = CHUNK_WORDS - OVERLAP
            for start in range(0, len(words), step):
                piece = words[start:start + CHUNK_WORDS]
                if start > 0 and len(piece) <= OVERLAP:   # tail is already covered
                    break
                chunks.append({
                    "id": f"{folder}-{pdf.stem}-p{page_num}-{start}",
                    "text": " ".join(piece),
                    "university": name,
                    "document": pdf.name,
                    "page": page_num,
                })

Path("build").mkdir(exist_ok=True)
Path("build/chunks.json").write_text(json.dumps(chunks, ensure_ascii=False, indent=1))

counts = Counter(c["university"] for c in chunks)
available = [n for n in FOLDERS.values() if counts.get(n) and n != "Stipendium Hungaricum"]
Path("build/universities.json").write_text(json.dumps(available, ensure_ascii=False))

print("Total chunks:", len(chunks))
for name in FOLDERS.values():
    print(f"  {name}: {counts.get(name, 0)}")
print("Shown in the app:", len(available), "universities")
