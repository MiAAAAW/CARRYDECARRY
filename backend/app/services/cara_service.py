import uuid

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.cara import Cara
from app.models.sec_dias import SecDia
from app.models.sec_dia_celdas import SecDiaCelda


async def list_caras(
    session: AsyncSession,
    page: int = 1,
    page_size: int = 20,
    documento_id: uuid.UUID | None = None,
    estado: str | None = None,
    requiere_revision: bool | None = None,
) -> tuple[list[Cara], int]:
    query = select(Cara)
    count_query = select(func.count()).select_from(Cara)

    if documento_id:
        query = query.where(Cara.documento_id == documento_id)
        count_query = count_query.where(Cara.documento_id == documento_id)
    if estado:
        query = query.where(Cara.estado == estado)
        count_query = count_query.where(Cara.estado == estado)
    if requiere_revision is not None:
        query = query.where(Cara.requiere_revision == requiere_revision)
        count_query = count_query.where(Cara.requiere_revision == requiere_revision)

    total = (await session.execute(count_query)).scalar_one()
    query = query.order_by(Cara.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await session.execute(query)
    return list(result.scalars().all()), total


async def get_cara_detalle(
    session: AsyncSession, cara_id: uuid.UUID
) -> Cara | None:
    query = (
        select(Cara)
        .where(Cara.id == cara_id)
        .options(
            selectinload(Cara.identificacion),
            selectinload(Cara.periodo),
            selectinload(Cara.empleado),
            selectinload(Cara.meses_laterales),
            selectinload(Cara.dias)
            .selectinload(SecDia.celdas)
            .selectinload(SecDiaCelda.ocr_pasadas),
            selectinload(Cara.footer_campos),
            selectinload(Cara.sellos),
            selectinload(Cara.anotaciones),
        )
    )
    result = await session.execute(query)
    return result.scalar_one_or_none()
