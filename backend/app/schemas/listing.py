from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.models.listing import ListingStatus
from app.schemas.category import CategoryRead


class ListingCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=5000)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    category_id: int
    location_label: str = Field(min_length=1, max_length=200)


class ListingUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, min_length=1, max_length=5000)
    price: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    category_id: int | None = None
    status: ListingStatus | None = None


class SellerSummary(BaseModel):
    id: int
    display_name: str

    model_config = {"from_attributes": True}


class ListingImageRead(BaseModel):
    id: int
    url: str
    position: int

    model_config = {"from_attributes": True}


class ListingRead(BaseModel):
    id: int
    title: str
    description: str
    price: Decimal
    status: ListingStatus
    category: CategoryRead
    seller: SellerSummary
    location_label: str
    latitude: float
    longitude: float
    distance_km: float | None = None
    images: list[ListingImageRead]
    created_at: datetime
    updated_at: datetime
