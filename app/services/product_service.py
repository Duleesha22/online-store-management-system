from fastapi import HTTPException, status
from psycopg import errors

from app.database.connection import get_connection
from app.repositories import category_repository, product_repository
from app.schemas.product_schema import ProductCreate, ProductUpdate


class ProductService:
    def create(self, payload: ProductCreate):
        data = payload.model_dump()
        with get_connection() as connection:
            if not category_repository.get_category_by_id(connection, data["category_id"]):
                raise HTTPException(status_code=404, detail="Category not found")
            return product_repository.create_product(connection, data)

    def get_all(self):
        with get_connection() as connection:
            return product_repository.get_all_products(connection)

    def get_by_id(self, product_id: int):
        with get_connection() as connection:
            product = product_repository.get_product_by_id(connection, product_id)
            if not product:
                raise HTTPException(status_code=404, detail="Product not found")
            return product

    def get_by_category(self, category_id: int):
        with get_connection() as connection:
            if not category_repository.get_category_by_id(connection, category_id):
                raise HTTPException(status_code=404, detail="Category not found")
            return product_repository.get_products_by_category(connection, category_id)

    def update(self, product_id: int, payload: ProductUpdate):
        data = payload.model_dump()
        with get_connection() as connection:
            if not category_repository.get_category_by_id(connection, data["category_id"]):
                raise HTTPException(status_code=404, detail="Category not found")
            product = product_repository.update_product(connection, product_id, data)
            if not product:
                raise HTTPException(status_code=404, detail="Product not found")
            return product

    def delete(self, product_id: int):
        try:
            with get_connection() as connection:
                deleted = product_repository.delete_product(connection, product_id)
                if not deleted:
                    raise HTTPException(status_code=404, detail="Product not found")
        except errors.ForeignKeyViolation:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Product cannot be deleted because it is referenced by an order",
            )
        return {"message": "Product deleted successfully"}
