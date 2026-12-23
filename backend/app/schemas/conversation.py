from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.schemas.listing import SellerSummary


class ListingSummary(BaseModel):
    id: int
    title: str
    price: Decimal
    location_label: str

    model_config = {"from_attributes": True}


class MessageCreate(BaseModel):
    body: str = Field(min_length=1, max_length=5000)


class MessageRead(BaseModel):
    id: int
    conversation_id: int
    sender_id: int
    body: str
    created_at: datetime
    read_at: datetime | None

    model_config = {"from_attributes": True}


class ConversationSummary(BaseModel):
    id: int
    listing: ListingSummary
    other_party: SellerSummary
    last_message: MessageRead | None
    unread_count: int
    created_at: datetime


class ConversationDetail(BaseModel):
    id: int
    listing: ListingSummary
    buyer: SellerSummary
    seller: SellerSummary
    messages: list[MessageRead]
    created_at: datetime
