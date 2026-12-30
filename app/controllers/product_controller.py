from fastapi import APIRouter, status

from app.schemas.product_schema import ProductCreate, ProductResponse, ProductUpdate
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Products"])
service = ProductService()


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate):
    return service.create(payload)


@router.get("/", response_model=list[ProductResponse])
def get_products():
    return service.get_all()


@router.get("/category/{category_id}", response_model=list[ProductResponse])
def get_products_by_category(category_id: int):
    return service.get_by_category(category_id)


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int):
    return service.get_by_id(product_id)


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(product_id: int, payload: ProductUpdate):
    return service.update(product_id, payload)


@router.delete("/{product_id}")
def delete_product(product_id: int):
    return service.delete(product_id)
