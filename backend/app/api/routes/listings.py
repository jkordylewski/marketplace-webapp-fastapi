from fastapi import APIRouter, HTTPException, Query, status
from geoalchemy2.elements import WKTElement
from geoalchemy2.shape import to_shape
from sqlalchemy import func, or_, select
from sqlalchemy.orm import joinedload, selectinload

from app.api.deps import CurrentUser, DbSession
from app.models.listing import Listing, ListingStatus
from app.schemas.category import CategoryRead
from app.schemas.listing import (
    ListingCreate,
    ListingImageRead,
    ListingRead,
    ListingUpdate,
    SellerSummary,
)
from app.schemas.pagination import Page
from app.services.geocoding import GeocodingError, geocode_location

router = APIRouter(prefix="/listings", tags=["listings"])

_EAGER_LOAD = (
    joinedload(Listing.category),
    joinedload(Listing.seller),
    # selectinload (not joinedload) for the one-to-many images collection:
    # joining it alongside a LIMIT/OFFSET on the parent query would make the
    # page size apply to the joined row count instead of listing count.
    selectinload(Listing.images),
)


def _listing_to_read(listing: Listing, distance_m: float | None = None) -> ListingRead:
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


@router.post("", response_model=ListingRead, status_code=status.HTTP_201_CREATED)
def create_listing(payload: ListingCreate, current_user: CurrentUser, db: DbSession) -> ListingRead:
    try:
        lat, lng = geocode_location(payload.location_label)
    except GeocodingError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc)) from exc

    listing = Listing(
        seller_id=current_user.id,
        category_id=payload.category_id,
        title=payload.title,
        description=payload.description,
        price=payload.price,
        location_label=payload.location_label,
        location=WKTElement(f"POINT({lng} {lat})", srid=4326),
    )
    db.add(listing)
    db.commit()
    db.refresh(listing, attribute_names=["category", "seller", "images"])
    return _listing_to_read(listing)


@router.get("", response_model=Page[ListingRead])
def browse_listings(
    db: DbSession,
    category_id: int | None = None,
    q: str | None = Query(default=None, max_length=200),
    lat: float | None = None,
    lng: float | None = None,
    radius_km: float = Query(default=50.0, gt=0, le=500),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
) -> Page[ListingRead]:
    filters = [Listing.status == ListingStatus.active]
    if category_id is not None:
        filters.append(Listing.category_id == category_id)
    if q:
        pattern = f"%{q}%"
        filters.append(or_(Listing.title.ilike(pattern), Listing.description.ilike(pattern)))

    total = db.scalar(select(func.count()).select_from(Listing).where(*filters)) or 0

    near_search = lat is not None and lng is not None
    stmt = select(Listing).options(*_EAGER_LOAD).where(*filters)

    if near_search:
        point = WKTElement(f"POINT({lng} {lat})", srid=4326)
        distance = func.ST_Distance(Listing.location, point).label("distance_m")
        stmt = (
            stmt.add_columns(distance)
            .where(func.ST_DWithin(Listing.location, point, radius_km * 1000))
            .order_by(distance)
        )
    else:
        stmt = stmt.order_by(Listing.created_at.desc())

    stmt = stmt.offset((page - 1) * size).limit(size)

    if near_search:
        rows = db.execute(stmt).all()
        items = [_listing_to_read(row.Listing, row.distance_m) for row in rows]
    else:
        listings = db.scalars(stmt).all()
        items = [_listing_to_read(listing) for listing in listings]

    return Page(items=items, page=page, size=size, total=total)


@router.get("/mine", response_model=Page[ListingRead])
def my_listings(
    current_user: CurrentUser,
    db: DbSession,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
) -> Page[ListingRead]:
    filters = [Listing.seller_id == current_user.id]
    total = db.scalar(select(func.count()).select_from(Listing).where(*filters)) or 0

    stmt = (
        select(Listing)
        .options(*_EAGER_LOAD)
        .where(*filters)
        .order_by(Listing.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
    )
    listings = db.scalars(stmt).all()
    items = [_listing_to_read(listing) for listing in listings]
    return Page(items=items, page=page, size=size, total=total)


def _get_listing_or_404(listing_id: int, db: DbSession) -> Listing:
    stmt = select(Listing).options(*_EAGER_LOAD).where(Listing.id == listing_id)
    listing = db.scalars(stmt).first()
    if listing is None or listing.status == ListingStatus.removed:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Listing not found")
    return listing


@router.get("/{listing_id}", response_model=ListingRead)
def get_listing(listing_id: int, db: DbSession) -> ListingRead:
    listing = _get_listing_or_404(listing_id, db)
    return _listing_to_read(listing)


@router.patch("/{listing_id}", response_model=ListingRead)
def update_listing(
    listing_id: int, payload: ListingUpdate, current_user: CurrentUser, db: DbSession
) -> ListingRead:
    listing = _get_listing_or_404(listing_id, db)
    if listing.seller_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your listing")

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(listing, field, value)

    db.commit()
    db.refresh(listing, attribute_names=["category", "seller", "images"])
    return _listing_to_read(listing)


@router.delete("/{listing_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_listing(listing_id: int, current_user: CurrentUser, db: DbSession) -> None:
    listing = _get_listing_or_404(listing_id, db)
    if listing.seller_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your listing")

    listing.status = ListingStatus.removed
    db.commit()
