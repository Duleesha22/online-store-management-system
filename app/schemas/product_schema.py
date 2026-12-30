from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ORMResponse


class ProductCreate(BaseModel):
    product_name: str = Field(min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=1000)
    price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    stock_quantity: int = Field(ge=0)
    category_id: int = Field(gt=0)

    @field_validator("product_name")
    @classmethod
    def clean_product_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Product name cannot be blank")
        return value


class ProductUpdate(ProductCreate):
    pass


class ProductResponse(ORMResponse):
    id: int
    product_name: str
    description: str | None
    price: Decimal
    stock_quantity: int
    category_id: int
    created_at: datetime
