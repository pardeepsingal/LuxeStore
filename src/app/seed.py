from qdrant_client import QdrantClient, models
from app.config import QDRANT_URL, COLLECTION_NAME, get_jina_embeddings

DUMMY_PRODUCTS = [
    {
        "id": 1,
        "name": "Noise-Cancelling Wireless Headphones",
        "category": "Electronics",
        "price_inr": 4999.0,
        "description": "Over-ear Bluetooth 5.3 headphones with 40-hour battery life and active noise cancellation for travel and work.",
        "in_stock": True,
    },
    {
        "id": 2,
        "name": "Ergonomic Mesh Office Chair",
        "category": "Furniture",
        "price_inr": 8499.0,
        "description": "Breathable lumbar support chair with adjustable armrests, ideal for long coding sessions and WFH setups.",
        "in_stock": True,
    },
    {
        "id": 3,
        "name": "Mechanical Wireless Keyboard (Brown Switches)",
        "category": "Electronics",
        "price_inr": 3299.0,
        "description": "Compact 75% tactile mechanical keyboard with dual Bluetooth/USB-C connectivity and subtle backlight.",
        "in_stock": True,
    },
    {
        "id": 4,
        "name": "Stainless Steel Insulated Water Bottle (1L)",
        "category": "Lifestyle",
        "price_inr": 899.0,
        "description": "Double-wall vacuum flask keeps water cold for 24 hours or tea hot for 12 hours. Leak-proof lid.",
        "in_stock": True,
    },
    {
        "id": 5,
        "name": "Men's Breathable Running Shoes",
        "category": "Footwear",
        "price_inr": 2499.0,
        "description": "Lightweight cushioned jogging shoes with knit upper and anti-slip sole for daily 5K runs.",
        "in_stock": True,
    },
    {
        "id": 6,
        "name": "USB-C 7-in-1 Multiport Hub",
        "category": "Electronics",
        "price_inr": 1599.0,
        "description": "4K HDMI output, 100W PD charging, SD card reader, and 3x USB 3.0 ports for laptops.",
        "in_stock": False,
    },
]

def seed_qdrant():
    client = QdrantClient(url=QDRANT_URL)

    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(size=1024, distance=models.Distance.COSINE),
        )

    texts = [f"{p['name']} - {p['category']}. {p['description']}" for p in DUMMY_PRODUCTS]
    vectors = get_jina_embeddings(texts)

    points = [
        models.PointStruct(id=p["id"], vector=vec, payload=p)
        for p, vec in zip(DUMMY_PRODUCTS, vectors)
    ]
    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"Seeded {len(points)} products into Qdrant at {QDRANT_URL}")

if __name__ == "__main__":
    seed_qdrant()