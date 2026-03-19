import math
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.cara import CaraListOut
from app.schemas.detalle import CaraDetalleOut
from app.schemas.pagination import PaginatedResponse
from app.services import cara_service

router = APIRouter(prefix="/api/caras", tags=["caras"])


@router.get("", response_model=PaginatedResponse[CaraListOut])
async def list_caras(
    page: int = 1,
    page_size: int = 20,
    documento_id: uuid.UUID | None = None,
    estado: str | None = None,
    requiere_revision: bool | None = None,
    db: AsyncSession = Depends(get_db),
):
    items, total = await cara_service.list_caras(
        db,
        page=page,
        page_size=page_size,
        documento_id=documento_id,
        estado=estado,
        requiere_revision=requiere_revision,
    )
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        pages=math.ceil(total / page_size) if page_size > 0 else 0,
    )


@router.get("/{cara_id}/detalle", response_model=CaraDetalleOut)
async def get_cara_detalle(
    cara_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    cara = await cara_service.get_cara_detalle(db, cara_id)
    if not cara:
        raise HTTPException(status_code=404, detail="Cara not found")
    return cara
