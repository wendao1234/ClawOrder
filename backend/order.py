from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime

class OrderItem(BaseModel):
    item_id: int
    name: str
    quantity: int
    special_instructions: Optional[str] = ""

class Order(BaseModel):
    id: int
    items: List[OrderItem]
    total_price: float
    status: str = "pending"   # pending, confirmed, completed
    created_at: datetime = datetime.now()
    user_message: str = ""

# 简单内存存储
orders_db = {}
order_counter = 1

def create_order(order_data: dict) -> int:
    global order_counter
    order = Order(id=order_counter, **order_data)
    orders_db[order_counter] = order
    order_counter += 1
    return order.id

def get_order(order_id: int):
    return orders_db.get(order_id)

def confirm_order(order_id: int):
    if order_id in orders_db:
        orders_db[order_id].status = "confirmed"
        return True
    return False