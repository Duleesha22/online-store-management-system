from datetime import datetime

from pydantic import EmailStr, Field, field_validator

from app.schemas.common import ORMResponse


class CustomerCreate(ORMResponse):
    full_name: str = Field(min_length=1, max_length=150)
    email: EmailStr
    contact_number: str = Field(min_length=3, max_length=30)
    delivery_address: str = Field(min_length=1, max_length=500)

    @field_validator("full_name", "contact_number", "delivery_address")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank")
        return value


class CustomerUpdate(CustomerCreate):
    pass


class CustomerResponse(ORMResponse):
    id: int
    full_name: str
    email: EmailStr
    contact_number: str
    delivery_address: str
    created_at: datetime
