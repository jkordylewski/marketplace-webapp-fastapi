import enum
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from geoalchemy2 import Geography
from sqlalchemy import DateTime, ForeignKey, Numeric, String, Text, func
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.category import Category
    from app.models.user import User


class ListingStatus(enum.StrEnum):
    active = "active"
    sold = "sold"
    removed = "removed"


class Listing(Base):
    __tablename__ = "listings"

    id: Mapped[int] = mapped_column(primary_key=True)
    seller_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), index=True)

    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    # Numeric maps to Decimal at runtime, not float -- float can't represent
    # money exactly (e.g. 19.99), so the Python-side type must match.
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    # Human-readable label for display (e.g. "Austin, TX"); kept separate
    # from the geography point, which is only used for distance queries.
    location_label: Mapped[str] = mapped_column(String(200))
    # WKTElement on write, WKBElement on read -- no single concrete Python type.
    location: Mapped[Any] = mapped_column(Geography(geometry_type="POINT", srid=4326))

    status: Mapped[ListingStatus] = mapped_column(
        SAEnum(ListingStatus, name="listing_status"), default=ListingStatus.active
    )

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    images: Mapped[list["ListingImage"]] = relationship(
        back_populates="listing", cascade="all, delete-orphan", order_by="ListingImage.position"
    )
    category: Mapped["Category"] = relationship()
    seller: Mapped["User"] = relationship()


class ListingImage(Base):
    __tablename__ = "listing_images"

    id: Mapped[int] = mapped_column(primary_key=True)
    listing_id: Mapped[int] = mapped_column(ForeignKey("listings.id"), index=True)
    url: Mapped[str] = mapped_column(String(500))
    position: Mapped[int] = mapped_column(default=0)

    listing: Mapped["Listing"] = relationship(back_populates="images")
