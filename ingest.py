from pathlib import Path
import sys
from src.config import POLICY_DIR, CHUNK_SIZE, CHUNK_OVERLAP
from src.pdf_loader import load_pdf_pages, chunk_text
from src.ollama_client import embed_texts
from src.vector_store import recreate_collection

def main():
    POLICY_DIR.mkdir(parents=True, exist_ok=True)
    pdf_files = sorted(POLICY_DIR.glob("*.pdf"))
    if not pdf_files:
        print(f"No PDF files found in: {POLICY_DIR}")
        print("Copy your five policy PDFs into data/policies/ and run this script again.")
        sys.exit(1)

    all_chunks, all_metadata, all_ids = [], [], []
    for pdf_path in pdf_files:
        try:
            pages = load_pdf_pages(pdf_path)
        except Exception as exc:
            print(f"Skipping {pdf_path.name}: could not read PDF ({exc})")
            continue
        for page_data in pages:
            for index, chunk in enumerate(chunk_text(page_data["text"], CHUNK_SIZE, CHUNK_OVERLAP)):
                all_chunks.append(chunk)
                all_metadata.append({
                    "file": page_data["file"],
                    "page": int(page_data["page"]),
                    "chunk": int(index)
                })
                all_ids.append(f"{pdf_path.stem}-p{page_data['page']}-c{index}")

    if not all_chunks:
        print("No extractable text found. If these PDFs are scanned images, run OCR first.")
        sys.exit(1)

    print(f"Found {len(pdf_files)} PDFs and created {len(all_chunks)} chunks.")
    print("Generating embeddings with Ollama. This may take a while...")
    collection = recreate_collection()

    # Batch embedding requests to keep memory and request sizes reasonable.
    batch_size = 32
    for start in range(0, len(all_chunks), batch_size):
        end = min(start + batch_size, len(all_chunks))
        embeddings = embed_texts(all_chunks[start:end])
        collection.add(
            ids=all_ids[start:end],
            documents=all_chunks[start:end],
            metadatas=all_metadata[start:end],
            embeddings=embeddings
        )
        print(f"Indexed {end}/{len(all_chunks)} chunks")

    print(f"Done. {collection.count()} chunks stored in {Path('chroma_db').resolve()}")
    print("Start the chatbot with: streamlit run app.py")

if __name__ == "__main__":
    main()
