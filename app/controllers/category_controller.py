from fastapi import APIRouter, status

from app.schemas.category_schema import CategoryCreate, CategoryResponse, CategoryUpdate
from app.services.category_service import CategoryService

router = APIRouter(prefix="/categories", tags=["Categories"])
service = CategoryService()


@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate):
    return service.create(payload)


@router.get("/", response_model=list[CategoryResponse])
def get_categories():
    return service.get_all()


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(category_id: int):
    return service.get_by_id(category_id)


@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(category_id: int, payload: CategoryUpdate):
    return service.update(category_id, payload)


@router.delete("/{category_id}")
def delete_category(category_id: int):
    return service.delete(category_id)
