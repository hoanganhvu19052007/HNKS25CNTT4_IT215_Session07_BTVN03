from fastapi import FastAPI, HTTPException
from fastapi import status
from pydantic import BaseModel

app = FastAPI()

# Giả lập database sản phẩm
products_db = [
    {"id": 101, "name": "Bàn phím cơ", "stock": 5, "price": 1200000.0},
    {"id": 102, "name": "Chuột Gaming", "stock": 2, "price": 600000.0},
]

# Giả lập database đơn hàng
orders_db = []


class OrderRequest(BaseModel):
    product_id: int
    quantity: int


@app.post("/orders", status_code=status.HTTP_201_CREATED)
def create_order(order: OrderRequest):
    # 1. Tìm sản phẩm theo product_id
    product = next((p for p in products_db if p["id"] == order.product_id), None)
    if product is None:
        # Sản phẩm không tồn tại
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Sản phẩm không tồn tại"
        )

    # 2. Kiểm tra số lượng > 0
    if order.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Số lượng mua phải lớn hơn 0",
        )

    # 3. Kiểm tra số lượng không vượt quá tồn kho
    if order.quantity > product["stock"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sản phẩm không đủ số lượng trong kho",
        )

    # 4. Hợp lệ → trừ kho
    product["stock"] -= order.quantity

    # 5. Tạo đơn hàng mới
    new_order = {
        "order_id": len(orders_db) + 1,
        "product_id": order.product_id,
        "quantity": order.quantity,
        "total_price": order.quantity * product["price"],
    }

    orders_db.append(new_order)
    return new_order
