import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    CheckConstraint,
    Enum,
    ForeignKey,
    Index,
    Integer,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import TipoRevision
from app.models.mixins import UUIDMixin, CreatedAtMixin

if TYPE_CHECKING:
    from app.models.sec_dia_celdas import SecDiaCelda
    from app.models.cara import Cara


class Revision(UUIDMixin, CreatedAtMixin, Base):
    __tablename__ = "revisiones"

    celda_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("sec_dia_celdas.id"), nullable=True,
    )
    cara_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("caras.id"), nullable=True,
    )
    seccion_tipo: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    seccion_id: Mapped[Optional[uuid.UUID]] = mapped_column(nullable=True)
    campo_modificado: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    valor_antes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    valor_despues: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tipo: Mapped[TipoRevision] = mapped_column(
        Enum(TipoRevision), nullable=False,
    )
    motivo: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    revisor: Mapped[str] = mapped_column(Text, nullable=False)
    tiempo_seg: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # --- relationships ---
    celda: Mapped[Optional["SecDiaCelda"]] = relationship(
        back_populates="revisiones",
    )
    cara: Mapped[Optional["Cara"]] = relationship(
        back_populates="revisiones",
    )

    __table_args__ = (
        CheckConstraint(
            "celda_id IS NOT NULL OR seccion_id IS NOT NULL",
            name="ck_revisiones_target_not_null",
        ),
        Index("ix_revisiones_celda_id", "celda_id"),
        Index("ix_revisiones_cara_id", "cara_id"),
        Index("ix_revisiones_revisor", "revisor"),
        Index("ix_revisiones_tipo", "tipo"),
        Index("ix_revisiones_created_at", "created_at"),
    )
