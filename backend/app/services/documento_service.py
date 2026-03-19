import uuid

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.documento import Documento


async def list_documentos(
    session: AsyncSession,
    page: int = 1,
    page_size: int = 20,
    estado: str | None = None,
    lote: str | None = None,
) -> tuple[list[Documento], int]:
    query = select(Documento)
    count_query = select(func.count()).select_from(Documento)

    if estado:
        query = query.where(Documento.estado == estado)
        count_query = count_query.where(Documento.estado == estado)
    if lote:
        query = query.where(Documento.lote == lote)
        count_query = count_query.where(Documento.lote == lote)

    total = (await session.execute(count_query)).scalar_one()
    query = query.order_by(Documento.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await session.execute(query)
    return list(result.scalars().all()), total


async def get_documento(
    session: AsyncSession, documento_id: uuid.UUID
) -> Documento | None:
    return await session.get(Documento, documento_id)
