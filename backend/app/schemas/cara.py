import uuid
from datetime import datetime

from app.enums import EstadoCara, TipoCara
from app.schemas.common import BaseSchema


class CaraListOut(BaseSchema):
    id: uuid.UUID
    documento_id: uuid.UUID
    pagina_pdf: int
    tipo_cara: TipoCara | None
    es_tarjeta: bool | None
    estado: EstadoCara
    confianza_gral: float | None
    requiere_revision: bool
    prioridad_rev: int | None
    created_at: datetime


class CaraOut(BaseSchema):
    id: uuid.UUID
    documento_id: uuid.UUID
    pagina_pdf: int
    tipo_cara: TipoCara | None
    es_tarjeta: bool | None
    img_original: str
    img_preprocesada: str | None
    img_dpi: int
    img_ancho_px: int
    img_alto_px: int
    img_angulo_corr: float | None
    img_calidad: float | None
    estado: EstadoCara
    confianza_gral: float | None
    requiere_revision: bool
    prioridad_rev: int | None
    cara_pareja_id: uuid.UUID | None
    pareja_validada: bool
    created_at: datetime
    updated_at: datetime
