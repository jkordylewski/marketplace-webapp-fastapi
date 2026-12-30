from fastapi import APIRouter, File, HTTPException, Query, UploadFile, status
from geoalchemy2.elements import WKTElement
from sqlalchemy import func, or_, select

from app.api.deps import CurrentUser, DbSession
from app.models.conversation import Conversation, Message
from app.models.listing import Listing, ListingImage, ListingStatus
from app.schemas.conversation import MessageCreate, MessageRead
from app.schemas.listing import ListingCreate, ListingImageRead, ListingRead, ListingUpdate
from app.schemas.pagination import Page
from app.services.geocoding import GeocodingError, geocode_location
from app.services.listing_presenter import LISTING_EAGER_LOAD, listing_to_read
from app.services.storage import UnsupportedImageError, upload_listing_image
from app.services.storage import delete_listing_image as delete_image_from_storage

router = APIRouter(prefix="/listings", tags=["listings"])

MAX_IMAGES_PER_LISTING = 8


@router.post("", response_model=ListingRead, status_code=status.HTTP_201_CREATED)
def create_listing(payload: ListingCreate, current_user: CurrentUser, db: DbSession) -> ListingRead:
    try:
        lat, lng = geocode_location(payload.location_label)
    except GeocodingError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc)) from exc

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
    return listing_to_read(listing)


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
    stmt = select(Listing).options(*LISTING_EAGER_LOAD).where(*filters)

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
        items = [listing_to_read(row.Listing, row.distance_m) for row in rows]
    else:
        listings = db.scalars(stmt).all()
        items = [listing_to_read(listing) for listing in listings]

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
        .options(*LISTING_EAGER_LOAD)
        .where(*filters)
        .order_by(Listing.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
    )
    listings = db.scalars(stmt).all()
    items = [listing_to_read(listing) for listing in listings]
    return Page(items=items, page=page, size=size, total=total)


def _get_listing_or_404(listing_id: int, db: DbSession) -> Listing:
    stmt = select(Listing).options(*LISTING_EAGER_LOAD).where(Listing.id == listing_id)
    listing = db.scalars(stmt).first()
    if listing is None or listing.status == ListingStatus.removed:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Listing not found")
    return listing


@router.get("/{listing_id}", response_model=ListingRead)
def get_listing(listing_id: int, db: DbSession) -> ListingRead:
    listing = _get_listing_or_404(listing_id, db)
    return listing_to_read(listing)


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
    return listing_to_read(listing)


@router.delete("/{listing_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_listing(listing_id: int, current_user: CurrentUser, db: DbSession) -> None:
    listing = _get_listing_or_404(listing_id, db)
    if listing.seller_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your listing")

    listing.status = ListingStatus.removed
    db.commit()


@router.post(
    "/{listing_id}/images", response_model=ListingImageRead, status_code=status.HTTP_201_CREATED
)
def add_listing_image(
    listing_id: int,
    current_user: CurrentUser,
    db: DbSession,
    file: UploadFile = File(...),
) -> ListingImage:
    listing = _get_listing_or_404(listing_id, db)
    if listing.seller_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your listing")
    if len(listing.images) >= MAX_IMAGES_PER_LISTING:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            f"A listing can have at most {MAX_IMAGES_PER_LISTING} images",
        )

    data = file.file.read()
    try:
        url = upload_listing_image(listing.id, file.content_type or "", data)
    except UnsupportedImageError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc)) from exc

    image = ListingImage(listing_id=listing.id, url=url, position=len(listing.images))
    db.add(image)
    db.commit()
    db.refresh(image)
    return image


@router.delete("/{listing_id}/images/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_listing_image(
    listing_id: int, image_id: int, current_user: CurrentUser, db: DbSession
) -> None:
    listing = _get_listing_or_404(listing_id, db)
    if listing.seller_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your listing")

    image = next((img for img in listing.images if img.id == image_id), None)
    if image is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Image not found")

    delete_image_from_storage(image.url)
    db.delete(image)
    db.commit()


@router.post(
    "/{listing_id}/messages", response_model=MessageRead, status_code=status.HTTP_201_CREATED
)
def message_seller(
    listing_id: int, payload: MessageCreate, current_user: CurrentUser, db: DbSession
) -> Message:
    """Buyer-facing: sends a message about a listing, creating the
    (listing, buyer) conversation on first contact. Once a conversation
    exists, further replies (from either party) go through
    POST /api/conversations/{id}/messages instead -- a seller can have many
    conversations on one listing, so "listing + current user" doesn't
    uniquely identify one for them the way it does for the buyer.
    """
    listing = _get_listing_or_404(listing_id, db)
    if listing.seller_id == current_user.id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Cannot message your own listing")

    conversation = db.scalar(
        select(Conversation).where(
            Conversation.listing_id == listing.id,
            Conversation.buyer_id == current_user.id,
        )
    )
    if conversation is None:
        conversation = Conversation(
            listing_id=listing.id, buyer_id=current_user.id, seller_id=listing.seller_id
        )
        db.add(conversation)
        db.flush()

    message = Message(conversation_id=conversation.id, sender_id=current_user.id, body=payload.body)
    db.add(message)
    db.commit()
    db.refresh(message)
    return message
