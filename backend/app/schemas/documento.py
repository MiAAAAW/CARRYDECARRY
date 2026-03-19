import uuid
from datetime import datetime

from app.enums import EstadoDocumento
from app.schemas.common import BaseSchema


class DocumentoOut(BaseSchema):
    id: uuid.UUID
    archivo_nombre: str
    archivo_hash: str
    archivo_size: int
    archivo_ruta: str
    total_paginas: int | None
    estado: EstadoDocumento
    error_detalle: str | None
    lote: str | None
    origen: str | None
    created_at: datetime
    updated_at: datetime


class DocumentoListOut(BaseSchema):
    id: uuid.UUID
    archivo_nombre: str
    total_paginas: int | None
    estado: EstadoDocumento
    lote: str | None
    created_at: datetime


class DocumentoUploadOut(BaseSchema):
    id: uuid.UUID
    archivo_nombre: str
    estado: EstadoDocumento
    message: str
