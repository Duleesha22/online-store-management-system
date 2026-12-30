from dataclasses import dataclass
from datetime import datetime


@dataclass
class Customer:
    id: int
    full_name: str
    email: str
    contact_number: str
    delivery_address: str
    created_at: datetime
