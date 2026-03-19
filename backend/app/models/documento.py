import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Enum,
    Index,
    Integer,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import EstadoDocumento
from app.models.mixins import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.cara import Cara
    from app.models.incidencia import Incidencia


class Documento(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "documentos"

    archivo_nombre: Mapped[str] = mapped_column(Text, nullable=False)
    archivo_hash: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    archivo_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    archivo_ruta: Mapped[str] = mapped_column(Text, nullable=False)
    total_paginas: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    estado: Mapped[EstadoDocumento] = mapped_column(
        Enum(EstadoDocumento), nullable=False,
    )
    error_detalle: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    lote: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    origen: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # --- relationships ---
    caras: Mapped[list["Cara"]] = relationship(
        back_populates="documento",
        cascade="all, delete-orphan",
    )
    incidencias: Mapped[list["Incidencia"]] = relationship(
        back_populates="documento",
    )

    __table_args__ = (
        CheckConstraint("archivo_size > 0", name="ck_documentos_archivo_size_pos"),
        CheckConstraint(
            "total_paginas > 0 OR total_paginas IS NULL",
            name="ck_documentos_total_paginas",
        ),
        Index("ix_documentos_estado", "estado"),
        Index("ix_documentos_lote", "lote"),
        Index("ix_documentos_created_at", "created_at"),
    )
