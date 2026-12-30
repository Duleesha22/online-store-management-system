from fastapi import APIRouter, status

from app.schemas.order_schema import OrderCreate, OrderResponse, OrderStatusUpdate
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["Orders"])
service = OrderService()


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate):
    return service.create(payload)


@router.get("/", response_model=list[OrderResponse])
def get_orders():
    return service.get_all()


@router.get("/customer/{customer_id}", response_model=list[OrderResponse])
def get_customer_orders(customer_id: int):
    return service.get_by_customer(customer_id)


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int):
    return service.get_by_id(order_id)


@router.patch("/{order_id}/status", response_model=OrderResponse)
def update_order_status(order_id: int, payload: OrderStatusUpdate):
    return service.update_status(order_id, payload)


@router.patch("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(order_id: int):
    return service.cancel(order_id)
