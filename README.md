# Discord Memory RAG Assistant (60K+ Semantic Chat Retrieval System)

A Retrieval-Augmented Generation (RAG) system built over 60,000+ Discord messages, enabling semantic search and context-aware question answering using vector embeddings and Google Gemini.

This project transforms raw Discord export data into a queryable “memory system” that can retrieve relevant conversations and generate grounded responses.



Download your discord data from Discord > Settings > Data and Privacy > Request Your Data

Place the `messages.json` from the channel you want to run embeddings on. You can manually append multiple channels data if you want but ensure they are sorted based on date and time sent.

Overview

- `clean.py` — take a raw `messages.json` (export) and produce `cleaned.json` with minimal fields.
- `chunk.py` — split `cleaned.json` into time-bounded / size-bounded chunks and write `chunks.json`.
- `ingest.py` — compute embeddings for `chunks.json` and add to a ChromaDB persistent store at `./discord_db`.
- `search.py` — simple interactive retrieval using a local SentenceTransformer and ChromaDB to show nearest documents.
- `ask.py` — interactive assistant: retrieves relevant chunks from ChromaDB, builds a strict RAG prompt, and calls the Gemini REST endpoint to generate an answer.
- `memory_strore.py` — tiny utility class for storing simple detected facts (typo in filename preserved).
- `test.py` — small script demonstrating the older `google.generativeai` usage (list models).

Requirements

- Python 3.10+ recommended
- See `requirements.txt` for pinned dependencies. A typical setup (from repository root):

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Environment

Create a `.env` file or set environment variables in your shell. The following are used by the scripts:

- `GEMINI_API_KEY` — required for `ask.py` to call the Gemini REST API (used as `X-goog-api-key` header).
- `GEMINI_MODEL` — optional; defaults to `gemini-flash-latest`. You can set a different model if available.
- `HF_TOKEN` — optional; when downloading SentenceTransformer models from Hugging Face, setting `HF_TOKEN` avoids anonymous rate limits.

Typical workflow

1. Place or export your Discord messages as `messages.json` in the project root (format expected by `clean.py`).
2. Run `clean.py` to produce `cleaned.json` (removes empty messages and normalizes fields):

```bash
python clean.py
```

3. Run `chunk.py` to convert `cleaned.json` into `chunks.json` (time gaps and max messages splitting):

```bash
python chunk.py
```

4. Run `ingest.py` to compute embeddings (SentenceTransformer) and add documents to a ChromaDB at `./discord_db`:

```bash
python ingest.py
```

5. Use `search.py` for quick nearest-neighbor lookups (interactive):

```bash
python search.py
```

6. Use `ask.py` as a RAG assistant. It will retrieve top chunks, build a strict prompt, and call Gemini via REST. Example:

```bash
python ask.py
# Question: Who mentioned the meetup?
```

Notes & troubleshooting

- `ask.py` was adapted to call the Gemini REST `/generateContent` endpoint and expects `GEMINI_API_KEY` to be set. If you hit quota or authentication errors, check your Google Cloud project, API key, and model quota.
- If you see slow model downloads when creating embeddings, set `HF_TOKEN` or pre-download the SentenceTransformer model.
- ChromaDB persistence is located at `./discord_db` by default. Back it up if you need to move or copy the dataset.
- `memory_strore.py` contains a small `MemoryStore` helper (note the filename typo). It saves to `memory.json` by default.

Contributing / Next steps

- Add tests around the ingest and retrieval pipeline.
- Add a small CLI or Web UI to query the assistant programmatically.
- Consider adding rate-limiting and retry/backoff around Gemini calls and model downloads.

