from geoalchemy2.shape import to_shape
from sqlalchemy.orm import joinedload, selectinload

from app.models.listing import Listing
from app.schemas.category import CategoryRead
from app.schemas.listing import ListingImageRead, ListingRead, SellerSummary

# selectinload (not joinedload) for the one-to-many images collection: joining
# it alongside a LIMIT/OFFSET on the parent query would make the page size
# apply to the joined row count instead of listing count.
LISTING_EAGER_LOAD = (
    joinedload(Listing.category),
    joinedload(Listing.seller),
    selectinload(Listing.images),
)


def listing_to_read(listing: Listing, distance_m: float | None = None) -> ListingRead:
    point = to_shape(listing.location)
    return ListingRead(
        id=listing.id,
        title=listing.title,
        description=listing.description,
        price=listing.price,
        status=listing.status,
        category=CategoryRead.model_validate(listing.category),
        seller=SellerSummary.model_validate(listing.seller),
        location_label=listing.location_label,
        latitude=point.y,
        longitude=point.x,
        distance_km=(distance_m / 1000) if distance_m is not None else None,
        images=[ListingImageRead.model_validate(img) for img in listing.images],
        created_at=listing.created_at,
        updated_at=listing.updated_at,
    )
