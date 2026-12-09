# E-commerce RAG Chatbot with Python + Ollama

A local customer-support chatbot that answers questions from your e-commerce policy PDFs using Retrieval-Augmented Generation (RAG).

## Stack
- Python + Streamlit: chat UI
- Ollama `llama3.2`: local answer generation
- Ollama `nomic-embed-text`: text embeddings
- ChromaDB: local persistent vector database
- pypdf: PDF text extraction

## 1. Install Ollama and download models

Install Ollama from https://ollama.com/download.

Open PowerShell and run:

```powershell
ollama pull llama3.2
ollama pull nomic-embed-text
ollama list
```

Ollama's local API normally runs at `http://localhost:11434`. This project calls:
- `POST http://localhost:11434/api/embed`
- `POST http://localhost:11434/api/chat`

Local Ollama usage does not require an API key. Ensure Ollama is running before ingestion or chat.

## 2. Put the PDFs in the correct folder

Copy your actual files into:

```text
data/policies/
  exchange-policy.pdf
  orders-account-help.pdf
  payment-refund-policy.pdf
  return-policy.pdf
  shipping-delivery.pdf
```

The filenames can differ, as long as the files end in `.pdf`. The five PDF files are not included in this code archive; you need to copy them from your own folder.

## 3. Create a Python environment (Windows PowerShell)

From the project root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks activation, run this in the current terminal only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

If Python 3.12 is not installed, use `py -0p` to see installed versions and create the environment with an installed supported Python version.

## 4. Check Ollama

```powershell
ollama list
Invoke-RestMethod http://localhost:11434/api/tags
```

If Ollama is not running, open the Ollama application or start its service. Do not use `localhost` from inside a separate container; this project is intended to run directly on your Windows host.

## 5. Index your PDF policies

```powershell
python ingest.py
```

This script:
1. Extracts text page by page from each PDF.
2. Splits the text into overlapping chunks.
3. Uses `nomic-embed-text` through Ollama to create embeddings.
4. Stores chunks, embeddings, filenames, and page numbers in local ChromaDB (`chroma_db/`).

Run ingestion again whenever you change the policy PDFs. Re-ingestion rebuilds the project's policy collection.

If the PDF is a scan/image with no selectable text, text extraction may return nothing. OCR is needed before ingestion.

## 6. Start the chatbot

```powershell
streamlit run app.py
```

Open the local URL Streamlit prints, usually `http://localhost:8501`.

Try questions such as:
- What is the return policy?
- How do I request a refund?
- What does the exchange policy say?
- How long does delivery take?
- What should I do about an order/account issue?

Answers are grounded in retrieved PDF excerpts. The UI shows the source filename and page number. Check answers against the original policy before using the chatbot with real customers.

## Folder structure

```text
ecommerce_rag_ollama_chatbot/
├── app.py                    # Streamlit chat interface
├── ingest.py                 # PDF indexing entry point
├── requirements.txt
├── .env.example               # Ollama/model configuration
├── .gitignore
├── README.md
├── data/
│   └── policies/              # Put your five PDFs here
├── chroma_db/                 # Local persisted vector database
└── src/
    ├── __init__.py
    ├── config.py              # Environment settings
    ├── ollama_client.py       # Ollama chat + embedding API
    ├── pdf_loader.py          # PDF extraction + chunking
    ├── vector_store.py        # ChromaDB persistence
    └── rag.py                 # Retrieve + generate answer
```

## How the RAG pipeline works

```text
Policy PDFs
    ↓ pypdf extracts text
Text chunks + page metadata
    ↓ Ollama nomic-embed-text
Vectors / embeddings
    ↓ stored locally
ChromaDB vector search
    ↓ top relevant chunks for the question
Ollama llama3.2 receives question + excerpts
    ↓
Answer + policy source references
```

## Configuration

Edit `.env` after copying `.env.example`:
- `OLLAMA_BASE_URL`: local Ollama URL
- `CHAT_MODEL`: answer model name shown by `ollama list`
- `EMBEDDING_MODEL`: embedding model name shown by `ollama list`
- `TOP_K`: maximum retrieved chunks
- `CHUNK_SIZE` / `CHUNK_OVERLAP`: chunking settings
- `MIN_RELEVANCE_DISTANCE`: retrieval distance threshold; lower cosine distance means more similar

If you change the embedding model after indexing, re-run `python ingest.py` so all stored vectors use the same embedding model.

## Troubleshooting

**Cannot connect to Ollama**
- Start Ollama.
- Test `Invoke-RestMethod http://localhost:11434/api/tags`.
- Confirm `.env` has `OLLAMA_BASE_URL=http://localhost:11434`.

**Model not found**
- Run `ollama pull llama3.2` and `ollama pull nomic-embed-text`.
- Ensure `.env` model names match `ollama list`.

**No PDF files found**
- Copy PDFs into `data/policies/`, not the project root.

**No text extracted**
- PDF may be scanned. OCR it first or use a text-based PDF.

**Answer not found / poor retrieval**
- Verify the PDF actually contains the answer.
- Try adjusting `TOP_K`, chunk size, or relevance threshold in `.env`.
- Re-run ingestion after configuration or document changes.

## Important limitations

- This starter project reads static policy PDFs; it does not connect to order/payment databases.
- It cannot check a customer's live order status, issue refunds, or update accounts.
- Do not upload sensitive customer data into prompts without proper privacy/security controls.
- For production, add authentication, monitoring, access controls, robust evaluations, and a human escalation route.
