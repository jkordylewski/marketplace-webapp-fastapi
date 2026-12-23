from fastapi import APIRouter, Query, status
from sqlalchemy import func, select

from app.api.deps import CurrentUser, DbSession
from app.models.favorite import Favorite
from app.models.listing import Listing
from app.schemas.listing import ListingRead
from app.schemas.pagination import Page
from app.services.listing_presenter import LISTING_EAGER_LOAD, listing_to_read

router = APIRouter(prefix="/favorites", tags=["favorites"])


@router.post("/{listing_id}", status_code=status.HTTP_204_NO_CONTENT)
def add_favorite(listing_id: int, current_user: CurrentUser, db: DbSession) -> None:
    existing = db.scalar(
        select(Favorite).where(
            Favorite.user_id == current_user.id, Favorite.listing_id == listing_id
        )
    )
    if existing is None:
        db.add(Favorite(user_id=current_user.id, listing_id=listing_id))
        db.commit()


@router.delete("/{listing_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_favorite(listing_id: int, current_user: CurrentUser, db: DbSession) -> None:
    existing = db.scalar(
        select(Favorite).where(
            Favorite.user_id == current_user.id, Favorite.listing_id == listing_id
        )
    )
    if existing is not None:
        db.delete(existing)
        db.commit()


@router.get("", response_model=Page[ListingRead])
def list_favorites(
    current_user: CurrentUser,
    db: DbSession,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
) -> Page[ListingRead]:
    filters = [Favorite.user_id == current_user.id]
    total = db.scalar(select(func.count()).select_from(Favorite).where(*filters)) or 0

    stmt = (
        select(Listing)
        .join(Favorite, Favorite.listing_id == Listing.id)
        .options(*LISTING_EAGER_LOAD)
        .where(*filters)
        .order_by(Favorite.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
    )
    listings = db.scalars(stmt).all()
    items = [listing_to_read(listing) for listing in listings]
    return Page(items=items, page=page, size=size, total=total)
