from fastapi import APIRouter

from app.api.routes import auth, categories, listings

api_router = APIRouter(prefix="/api")
api_router.include_router(auth.router)
api_router.include_router(categories.router)
api_router.include_router(listings.router)
