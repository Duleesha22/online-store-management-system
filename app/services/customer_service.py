from fastapi import HTTPException, status
from psycopg import errors

from app.database.connection import get_connection
from app.repositories import customer_repository
from app.schemas.customer_schema import CustomerCreate, CustomerUpdate


class CustomerService:
    def create(self, payload: CustomerCreate):
        try:
            with get_connection() as connection:
                return customer_repository.create_customer(connection, payload.model_dump())
        except errors.UniqueViolation:
            raise HTTPException(status_code=409, detail="A customer with this email already exists")

    def get_all(self):
        with get_connection() as connection:
            return customer_repository.get_all_customers(connection)

    def get_by_id(self, customer_id: int):
        with get_connection() as connection:
            customer = customer_repository.get_customer_by_id(connection, customer_id)
            if not customer:
                raise HTTPException(status_code=404, detail="Customer not found")
            return customer

    def update(self, customer_id: int, payload: CustomerUpdate):
        try:
            with get_connection() as connection:
                customer = customer_repository.update_customer(
                    connection, customer_id, payload.model_dump()
                )
                if not customer:
                    raise HTTPException(status_code=404, detail="Customer not found")
                return customer
        except errors.UniqueViolation:
            raise HTTPException(status_code=409, detail="A customer with this email already exists")

    def delete(self, customer_id: int):
        try:
            with get_connection() as connection:
                deleted = customer_repository.delete_customer(connection, customer_id)
                if not deleted:
                    raise HTTPException(status_code=404, detail="Customer not found")
        except errors.ForeignKeyViolation:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Customer cannot be deleted because orders belong to this customer",
            )
        return {"message": "Customer deleted successfully"}
