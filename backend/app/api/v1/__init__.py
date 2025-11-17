"""
API v1 Router
"""
from fastapi import APIRouter
from app.api.v1 import contracts, analytics

api_router = APIRouter()

api_router.include_router(contracts.router, prefix="/contracts", tags=["contracts"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
