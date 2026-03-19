from .common import BaseSchema
from .pagination import PaginatedResponse

from .documento import DocumentoOut, DocumentoListOut, DocumentoUploadOut
from .cara import CaraOut, CaraListOut
from .detalle import (
    CaraDetalleOut,
    IdentificacionOut,
    PeriodoOut,
    EmpleadoOut,
    MesLateralOut,
    DiaOut,
    CeldaOut,
    OcrPasadaOut,
    FooterCampoOut,
    SelloOut,
    AnotacionOut,
)

__all__ = [
    "BaseSchema",
    "PaginatedResponse",
    "DocumentoOut",
    "DocumentoListOut",
    "DocumentoUploadOut",
    "CaraOut",
    "CaraListOut",
    "CaraDetalleOut",
    "IdentificacionOut",
    "PeriodoOut",
    "EmpleadoOut",
    "MesLateralOut",
    "DiaOut",
    "CeldaOut",
    "OcrPasadaOut",
    "FooterCampoOut",
    "SelloOut",
    "AnotacionOut",
]
