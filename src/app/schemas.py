from pydantic import BaseModel, Field
from typing import List

class Product(BaseModel):
    id: int
    name: str
    category: str
    price_inr: float
    description: str
    in_stock: bool = True

class SearchRecommendation(BaseModel):
    query: str
    summary: str = Field(description="Brief, helpful explanation of why these products match")
    recommended_products: List[Product]

class CheckoutItem(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)

class CheckoutRequest(BaseModel):
    customer_name: str
    items: List[CheckoutItem]

class CheckoutResponse(BaseModel):
    order_id: str
    customer_name: str
    total_inr: float
    status: str
    items_count: int