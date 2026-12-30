from datetime import datetime

from pydantic import Field, field_validator

from app.schemas.common import ORMResponse


class CategoryCreate(ORMResponse):
    category_name: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)

    @field_validator("category_name")
    @classmethod
    def clean_category_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Category name cannot be blank")
        return value


class CategoryUpdate(CategoryCreate):
    pass


class CategoryResponse(ORMResponse):
    id: int
    category_name: str
    description: str | None
    created_at: datetime
