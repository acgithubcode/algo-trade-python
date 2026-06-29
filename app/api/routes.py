from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.brokers import router as brokers_router
from app.api.v1.market import router as market_router

api_router = APIRouter()
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(brokers_router, prefix="/brokers", tags=["brokers"])
api_router.include_router(market_router, tags=["market"])
