import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Enum,
    ForeignKey,
    Index,
    Integer,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import TipoResolucion
from app.models.mixins import UUIDMixin, CreatedAtMixin

if TYPE_CHECKING:
    from app.models.incidencia import Incidencia


class Resolucion(UUIDMixin, CreatedAtMixin, Base):
    __tablename__ = "resoluciones"

    incidencia_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("incidencias.id"), nullable=False,
    )
    tipo_resolucion: Mapped[TipoResolucion] = mapped_column(
        Enum(TipoResolucion), nullable=False,
    )
    valor_anterior: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    valor_nuevo: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    resuelto_por: Mapped[str] = mapped_column(Text, nullable=False)
    metodo: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tiempo_seg: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    comentario: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # --- relationships ---
    incidencia: Mapped["Incidencia"] = relationship(
        back_populates="resoluciones",
    )

    __table_args__ = (
        Index("ix_resoluciones_incidencia_id", "incidencia_id"),
        Index("ix_resoluciones_resuelto_por", "resuelto_por"),
        Index("ix_resoluciones_created_at", "created_at"),
    )
