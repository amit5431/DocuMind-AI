# DocuMind AI

DocuMind AI is a Streamlit application for asking questions about PDF
documents. It extracts page-aware text, creates Gemini embeddings, searches
the chunks with FAISS, and asks Gemini to answer only from the retrieved
document context.

## Features

- Upload a single PDF (maximum 20 MB by default).
- Extract text while keeping page numbers for source references.
- Detect PDFs that are encrypted, corrupted, empty, or contain no extractable
  text. Scanned PDFs require OCR; OCR is not currently included.
- Clean and split text into overlapping chunks.
- Generate document and question embeddings with the Google Gemini API.
- Rank document chunks using FAISS cosine similarity.
- Abstain when the best retrieved chunks do not meet the configured relevance
  score; the answer prompt also requires document-grounded answers.
- Show page and passage references alongside answers.
- Keep the active document and conversation in Streamlit session state.

## Technology

- Python 3.11+
- Streamlit
- Google Gen AI SDK (Gemini embeddings and text generation)
- pypdf
- FAISS CPU and NumPy
- python-dotenv
- pytest

## Architecture

```text
app.py
  -> src/rag/pipeline.py
      -> src/ingestion/pipeline.py
          -> PDF validation -> pypdf extraction -> text cleaning -> chunking
      -> src/retrieval/retriever.py
          -> GeminiEmbedder -> FAISSVectorStore
      -> src/rag/answer_generator.py
          -> Gemini response grounded in retrieved passages
```

### Project structure

```text
.
├── app.py
├── requirements.txt
├── .env.example
├── frontend/
│   └── componenrs/          # Existing static UI assets
├── src/
│   ├── config/settings.py
│   ├── embeddings/gemini_embedder.py
│   ├── ingestion/            # PDF loading, cleaning, chunking, ingestion
│   ├── rag/                  # RAG orchestration and answer generation
│   ├── retrieval/retriever.py
│   ├── ui/styles.py
│   ├── utils/validators.py
│   └── vectorstore/faiss_store.py
├── tests/                    # Offline automated tests
├── test_*.py                 # Legacy manual demonstration scripts
└── data/
    ├── uploads/
    └── indexes/
```

## Install

Use Python 3.11 or newer. From the project root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

FAISS CPU provides prebuilt wheels for commonly used platforms. If package
installation fails on your platform, consult the FAISS installation guidance
for a compatible Python version and wheel.

## Configure

Copy the example file and add a Gemini API key from Google AI Studio:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Edit `.env` and replace `your-gemini-api-key`. Never commit `.env` or paste an
API key into source code. The key is read from `.env` by `python-dotenv`; it is
not displayed in the UI or application logs.

Available settings:

| Variable | Default | Description |
|---|---:|---|
| `GEMINI_API_KEY` | Required | Google Gemini API key |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Text-generation model |
| `EMBEDDING_MODEL` | `gemini-embedding-001` | Embedding model |
| `CHUNK_SIZE` | `1000` | Chunk length in characters |
| `CHUNK_OVERLAP` | `200` | Overlap between chunks in characters |
| `TOP_K` | `5` | Maximum retrieved chunks |
| `MAX_UPLOAD_SIZE_MB` | `20` | Maximum upload size |
| `MIN_RELEVANCE_SCORE` | `0.3` | Minimum FAISS cosine similarity for answering |

The relevance score ranges from `0` to `1`. Tune it against representative
documents and questions: raising it favors abstention, while lowering it
allows more retrieved passages to reach the language model.

## Run the application

```powershell
streamlit run app.py
```

1. Select a PDF and choose **Process PDF**.
2. Wait for extraction and embedding to finish.
3. Enter a question in the chat input at the bottom of the document chat.
4. Expand a source section below an answer to inspect the retrieved passages.

Each upload replaces the active document for the current browser session.
Documents and chat history are not persisted between sessions, and the
application does not save uploaded PDFs to disk. Extracted document text is
sent to the Google Gemini API for embeddings and question answering. Gemini
API access is required for embedding and answer generation.

## Tests

Run the automated offline suite:

```powershell
python -m pytest -q
```

The legacy root-level `test_*.py` files are manual demonstrations; several
call the live Gemini API and may consume API quota if run directly. Run
`python -m compileall -q src app.py` to compile the application modules.

## Common issues

- **Missing API key:** Copy `.env.example` to `.env`, set `GEMINI_API_KEY`, and
  restart Streamlit.
- **Invalid model or API error:** Confirm that the selected Gemini models are
  available to your API key and that network access is allowed.
- **No readable PDF text:** The PDF may be scanned images; OCR is not part of
  this project. Try a searchable PDF.
- **Password-protected PDF:** Remove the password before uploading.
- **No relevant information found:** Ask using terms present in the PDF, or
  adjust `MIN_RELEVANCE_SCORE` carefully.
- **FAISS installation failure:** Use a supported Python version/platform and
  install a matching `faiss-cpu` wheel.
