import os
import httpx
from dotenv import load_dotenv

load_dotenv()
271246161392    
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
JINA_API_KEY = os.getenv("JINA_API_KEY", "")
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "ecommerce_products")

def get_jina_embeddings(texts: list[str]) -> list[list[float]]:
    """Fetch 1024-dim embeddings from Jina API (no local ML libs needed)."""
    resp = httpx.post(
        "https://api.jina.ai/v1/embeddings",
        headers={"Authorization": f"Bearer {JINA_API_KEY}"},
        json={"model": "jina-embeddings-v3", "input": texts},
        timeout=30.0,
    )
    resp.raise_for_status()
    return [item["embedding"] for item in resp.json()["data"]]