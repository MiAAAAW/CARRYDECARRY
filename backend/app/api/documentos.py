import math
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.documento import DocumentoOut, DocumentoListOut
from app.schemas.pagination import PaginatedResponse
from app.services import documento_service

router = APIRouter(prefix="/api/documentos", tags=["documentos"])


@router.get("", response_model=PaginatedResponse[DocumentoListOut])
async def list_documentos(
    page: int = 1,
    page_size: int = 20,
    estado: str | None = None,
    lote: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    items, total = await documento_service.list_documentos(
        db, page=page, page_size=page_size, estado=estado, lote=lote,
    )
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        pages=math.ceil(total / page_size) if page_size > 0 else 0,
    )


@router.get("/{documento_id}", response_model=DocumentoOut)
async def get_documento(
    documento_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    doc = await documento_service.get_documento(db, documento_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Documento not found")
    return doc
