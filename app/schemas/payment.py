from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class CheckoutCreate(BaseModel):
    course_id: int


class CheckoutResponse(BaseModel):
    checkout_url: str
    session_id: str


class PaymentOut(BaseModel):
    id: int
    course_id: int
    amount: float
    currency: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
