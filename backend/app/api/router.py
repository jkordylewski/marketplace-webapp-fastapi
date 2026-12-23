from fastapi import APIRouter

from app.api.routes import auth, categories, conversations, favorites, listings

api_router = APIRouter(prefix="/api")
api_router.include_router(auth.router)
api_router.include_router(categories.router)
api_router.include_router(listings.router)
api_router.include_router(favorites.router)
api_router.include_router(conversations.router)
