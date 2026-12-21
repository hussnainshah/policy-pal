# PolicyPal

**Because nobody reads page 247.**

Your partner in understanding rules and regulations in Hungary.

**[Try the live app](https://policy-pal-hu.streamlit.app/)**

![PolicyPal](images/app.png)

## What it does
Pick your university, say whether you are self-financed or on a scholarship, and ask a question in plain English. PolicyPal reads the official regulations and answers with the document and page it came from.

- **Answers only from the documents.** If a rule is not there, it says so and links to the relevant official pages instead of guessing.
- **Remembers the conversation,** so follow-ups like "and for a master's?" work.
- **Knows who is asking.** Self-financed students are not shown scholarship rules, and scholarship students get them.
- **Every answer shows its sources,** so you can check the original text.

**Try it:** ask how many times you can retake a failed exam, what the attendance rules are, or how tuition is paid. Then switch university and ask again to see how the rules differ.


## Coverage
Eleven Hungarian universities: Miskolc, BME, ELTE, Debrecen, Szeged, Corvinus, Pécs, Semmelweis, Óbuda, Széchenyi and MATE, plus the Stipendium Hungaricum scholarship rules. More universities can be added by dropping their regulations into a folder and rebuilding the index.

## Why it matters
International students often need an answer to a simple question buried in a 250-page PDF, written in legal language, and different at every university. PolicyPal makes those rules searchable and checkable.

## How it works
1. Official regulations are split into passages of about 200 words, each tagged with its university, document and page.
2. Each passage is turned into an embedding (all-MiniLM-L6-v2) and stored in ChromaDB.
3. A short front-desk step decides whether a message is a rules question or small talk, and rewrites follow-ups into complete questions.
4. The best passages for the chosen university are retrieved, and Gemini writes the answer using only those passages, with citations.

## Limits
- Documents are the English versions published by each university. Some are older (see `data/SOURCES.md` for versions), and at some universities only the Hungarian text is legally binding.
- Not every university is covered yet, and admission rules are covered only where the regulations include them.
- This is not legal or visa advice. Always confirm important decisions with your university's international office.
- Questions are sent to Google's Gemini API to write the answers.

## Sources
All text comes from public documents published by the universities and the Stipendium Hungaricum programme. The full list with links is in [`data/SOURCES.md`](data/SOURCES.md). The documents belong to their institutions. If you represent one and would like a passage removed, please open an issue.

## Run it yourself

### 1. Get the code
```bash
git clone https://github.com/hussnainshah/policy-pal.git
cd policy-pal
```

### 2. Set up Python
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
On Windows, activate with `.venv\Scripts\activate` instead. The first install downloads PyTorch, so it takes a few minutes.

### 3. Add your API key
Create a free Gemini API key in Google AI Studio, then save it in a file named `.env`:
```bash
echo "GEMINI_API_KEY=your-key-here" > .env
```
The `.env` file is listed in `.gitignore`, so it never gets committed.

### 4. Start the app
```bash
streamlit run app/app.py
```
The first start downloads the embedding model (about 90 MB), so the first question is slow. After that it is fast.

### Optional: rebuild the search index
The index is included in the repository. To rebuild it with your own documents, save the PDFs listed in `data/SOURCES.md` into `data/<university>/` and run:
```bash
python src/ingest.py
python src/build_index.py
```

## Under the hood
Python, ChromaDB, sentence-transformers, Gemini API, Streamlit

## Built by
**Husnain Shah** | [GitHub](https://github.com/hussnainshah)
