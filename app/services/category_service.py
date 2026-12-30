from fastapi import HTTPException, status
from psycopg import errors

from app.database.connection import get_connection
from app.repositories import category_repository
from app.schemas.category_schema import CategoryCreate, CategoryUpdate


class CategoryService:
    def create(self, payload: CategoryCreate):
        try:
            with get_connection() as connection:
                return category_repository.create_category(connection, payload.model_dump())
        except errors.UniqueViolation:
            raise HTTPException(status_code=409, detail="Category name already exists")

    def get_all(self):
        with get_connection() as connection:
            return category_repository.get_all_categories(connection)

    def get_by_id(self, category_id: int):
        with get_connection() as connection:
            category = category_repository.get_category_by_id(connection, category_id)
            if not category:
                raise HTTPException(status_code=404, detail="Category not found")
            return category

    def update(self, category_id: int, payload: CategoryUpdate):
        try:
            with get_connection() as connection:
                category = category_repository.update_category(
                    connection, category_id, payload.model_dump()
                )
                if not category:
                    raise HTTPException(status_code=404, detail="Category not found")
                return category
        except errors.UniqueViolation:
            raise HTTPException(status_code=409, detail="Category name already exists")

    def delete(self, category_id: int):
        try:
            with get_connection() as connection:
                deleted = category_repository.delete_category(connection, category_id)
                if not deleted:
                    raise HTTPException(status_code=404, detail="Category not found")
        except errors.ForeignKeyViolation:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Category cannot be deleted while products belong to it",
            )
        return {"message": "Category deleted successfully"}
