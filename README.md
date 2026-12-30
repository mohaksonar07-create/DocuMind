# DocuMind
*Your Documents. Understood.*

## Overview
DocuMind is a document assistant for PDFs. Upload your files, ask questions, check each answer against its source page, and generate summaries. It uses retrieval-augmented generation (RAG) and runs on free services.

## Features
- Email and password accounts, with each user's documents kept separate
- Multiple PDF upload with size checks, duplicate detection and clear processing status
- PDF preview and page-by-page extracted text
- Answers with page sources, suggested questions and saved chat history
- Short, detailed, bullet-point and key-takeaway summaries with a copy button
- Dashboard with live counts and recent activity
- Public demo mode with usage limits

## Screenshots
<!-- Add images to the screenshots folder, then remove these comment marks.
![Overview](screenshots/overview.png)
![AI Assistant](screenshots/assistant.png)
![Summaries](screenshots/summaries.png)
-->
Screenshots will be added.

## Technology
| Part | Choice |
| --- | --- |
| Interface | Streamlit with custom CSS |
| PDF text | pypdf |
| Embeddings | BAAI/bge-small-en-v1.5 via FastEmbed, run inside the app |
| Vector search | FAISS, one index per document |
| Answers and summaries | Google Gemini free tier |
| Data | SQLite |
| Tests | pytest and Streamlit AppTest |

## Architecture
```mermaid
flowchart LR
  A[PDF upload] --> B[Text per page] --> C[Passages] --> D[Local embeddings] --> E[(FAISS)]
  Q[Question] --> E --> F[Closest passages] --> G[Gemini] --> H[Answer with page sources]
```
Questions about a whole document send its pages (up to a size cap) instead of the closest passages.

    views/       screens
    components/  reusable interface parts
    services/    upload, search, chat and summary logic
    core/        PDF reading, chunking, embeddings, vector store, AI provider
    database/    SQLite schema
    tests/       automated tests

## Installation
Needs Python 3.12 to 3.14 (3.13 recommended). On Windows:

    git clone https://github.com/YOUR-USERNAME/DocuMind.git
    cd DocuMind
    py -3.13 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    copy .env.example .env

On macOS or Linux, use `python3.13 -m venv .venv`, `.venv/bin/python` and `cp`.

## Configuration
Edit `.env`. Never commit it.

| Variable | Meaning |
| --- | --- |
| `GEMINI_API_KEY` | Free key from Google AI Studio. Keep billing disabled. |
| `APP_MODE` | `local` (default) or `demo` |
| `GEMINI_MODEL` | Optional. Defaults to `gemini-3.5-flash-lite` |

## Run and test
    .\.venv\Scripts\python.exe -m streamlit run app.py
    .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
    .\.venv\Scripts\python.exe -m pytest

The first search or upload downloads the embedding model.

## Deploy on Streamlit Community Cloud
1. Push the project to GitHub.
2. At share.streamlit.io, click **Create app** and choose your existing app.
3. Select the repository, branch `main` and file `app.py`.
4. Open **Advanced settings**, choose Python 3.13 and add these secrets:

       APP_MODE = "demo"
       GEMINI_API_KEY = "your-key"

5. Click **Save**, then **Deploy**.

Demo mode allows 5 documents per account (5 MB and 100 pages each), 10 AI requests per account per day and 200 per day in total.

## Limitations
- Scanned or handwritten pages are not read.
- The free host does not keep files, so demo accounts and documents can reset.
- No password reset, email verification or sign-in attempt limit. Use a unique password.
- Refreshing the page signs you out.
- Very long documents are only partly covered by summaries.
- Document text is sent to Gemini, and Google may use free-tier content to improve its products. Do not upload private files.

## Future improvements
OCR for scanned pages, Google sign-in, persistent cloud storage, jumping from a citation to its PDF page and better long-document summaries.

## Author
Mohak Sonar, third-year B.Tech Computer Engineering student.
