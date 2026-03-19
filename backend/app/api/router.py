from fastapi import APIRouter

from app.api.health import router as health_router
from app.api.documentos import router as documentos_router
from app.api.caras import router as caras_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["health"])
api_router.include_router(documentos_router)
api_router.include_router(caras_router)
