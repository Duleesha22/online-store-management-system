from fastapi import APIRouter, status

from app.schemas.customer_schema import CustomerCreate, CustomerResponse, CustomerUpdate
from app.services.customer_service import CustomerService

router = APIRouter(prefix="/customers", tags=["Customers"])
service = CustomerService()


@router.post("/", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def create_customer(payload: CustomerCreate):
    return service.create(payload)


@router.get("/", response_model=list[CustomerResponse])
def get_customers():
    return service.get_all()


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: int):
    return service.get_by_id(customer_id)


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(customer_id: int, payload: CustomerUpdate):
    return service.update(customer_id, payload)


@router.delete("/{customer_id}")
def delete_customer(customer_id: int):
    return service.delete(customer_id)
