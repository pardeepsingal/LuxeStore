from dataclasses import dataclass
from typing import List
import httpx
from pydantic_ai import Agent, RunContext
from qdrant_client import QdrantClient, models

from app.config import COLLECTION_NAME, JINA_API_KEY, get_jina_embeddings
from app.schemas import Product, SearchRecommendation

@dataclass
class ShopDeps:
    qdrant: QdrantClient

# Uses Google Gemini via GOOGLE_API_KEY
shopping_agent = Agent(
    "google:gemini-3.5-flash-lite",
    deps_type=ShopDeps,
    output_type=SearchRecommendation,
    system_prompt=(
        "You are a helpful Indian e-commerce shopping assistant. "
        "Always use the `search_and_rerank_products` tool to find relevant items "
        "from the catalog. Only recommend products returned by the tool."
    ),
)

@shopping_agent.tool
async def search_and_rerank_products(
    ctx: RunContext[ShopDeps],
    search_query: str,
    only_in_stock: bool = True,
) -> List[dict]:
    """Search Qdrant semantically and rerank candidates with Jina Reranker."""
    # 1. Embed query
    ## query_vec = list(ctx.deps.embedder.embed([search_query]))[0].tolist()
    query_vec = get_jina_embeddings([search_query])[0]

    # 2. Vector search in Qdrant
    q_filter = None
    if only_in_stock:
        q_filter = models.Filter(
            must=[models.FieldCondition(key="in_stock", match=models.MatchValue(value=True))]
        )

    hits = ctx.deps.qdrant.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vec,
        query_filter=q_filter,
        limit=5,
    ).points

    candidates = [h.payload for h in hits if h.payload]
    if not candidates:
        return []

    # 3. Rerank with Jina AI (if API key is configured)
    if JINA_API_KEY:
        documents = [f"{c['name']}: {c['description']}" for c in candidates]
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                "https://api.jina.ai/v1/rerank",
                headers={"Authorization": f"Bearer {JINA_API_KEY}"},
                json={
                    "model": "jina-reranker-v2-base-multilingual",
                    "query": search_query,
                    "documents": documents,
                    "top_n": 3,
                },
            )
            if resp.status_code == 200:
                results = resp.json().get("results", [])
                return [candidates[r["index"]] for r in results]

    # Fallback: return top 3 directly from Qdrant
    return candidates[:3]