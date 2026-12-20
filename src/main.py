import uuid
from fastapi import FastAPI, HTTPException
from qdrant_client import QdrantClient

from app.config import QDRANT_URL
from app.agent import shopping_agent, ShopDeps
from app.schemas import CheckoutRequest, CheckoutResponse, SearchRecommendation
from app.seed import DUMMY_PRODUCTS

app = FastAPI(title="Pydantic AI E-Commerce API")

# In-memory product lookup for checkout (replace with Postgres in prod)
CATALOG = {p["id"]: p for p in DUMMY_PRODUCTS}

# Shared clients
qdrant_client = QdrantClient(url=QDRANT_URL)
## embedder = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/products")
def list_products():
    return DUMMY_PRODUCTS

@app.post("/search", response_model=SearchRecommendation)
async def ai_search(query: str):
    deps = ShopDeps(qdrant=qdrant_client)
    result = await shopping_agent.run(query, deps=deps)
    return result.output

@app.post("/checkout", response_model=CheckoutResponse)
def checkout(req: CheckoutRequest):
    total = 0.0
    for item in req.items:
        product = CATALOG.get(item.product_id)
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
        if not product["in_stock"]:
            raise HTTPException(status_code=400, detail=f"{product['name']} is out of stock")
        total += product["price_inr"] * item.quantity

    return CheckoutResponse(
        order_id=f"ORD-{uuid.uuid4().hex[:8].upper()}",
        customer_name=req.customer_name,
        total_inr=total,
        status="CONFIRMED",
        items_count=sum(i.quantity for i in req.items),
    )