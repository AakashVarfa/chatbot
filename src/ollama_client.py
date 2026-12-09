import requests
from src.config import OLLAMA_BASE_URL, CHAT_MODEL, EMBEDDING_MODEL

def _post(path: str, payload: dict, timeout: int = 180) -> dict:
    try:
        response = requests.post(f"{OLLAMA_BASE_URL}{path}", json=payload, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError(
            f"Cannot connect to Ollama at {OLLAMA_BASE_URL}. Start Ollama and try again."
        ) from exc
    except requests.exceptions.HTTPError as exc:
        detail = ""
        try:
            detail = response.text
        except Exception:
            pass
        raise RuntimeError(f"Ollama API error: {detail or exc}") from exc

def embed_texts(texts: list[str]) -> list[list[float]]:
    """Create embeddings using Ollama's /api/embed endpoint."""
    if not texts:
        return []
    data = _post("/api/embed", {"model": EMBEDDING_MODEL, "input": texts})
    embeddings = data.get("embeddings")
    if not embeddings or len(embeddings) != len(texts):
        raise RuntimeError("Ollama returned an unexpected embedding response.")
    return embeddings

def chat(prompt: str, system_prompt: str) -> str:
    data = _post("/api/chat", {
        "model": CHAT_MODEL,
        "stream": False,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "options": {"temperature": 0.1}
    })
    return data.get("message", {}).get("content", "").strip()
