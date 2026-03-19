import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Boolean,
    Enum,
    Float,
    ForeignKey,
    Integer,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import TipoSello
from app.models.mixins import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.cara import Cara
    from app.models.incidencia import Incidencia
    from app.models.sello_dias import SelloDia


class SecSello(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "sec_sellos"

    cara_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("caras.id"), nullable=False,
    )
    sello_texto: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    sello_tipo: Mapped[Optional[TipoSello]] = mapped_column(
        Enum(TipoSello), nullable=True,
    )
    sello_color: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    sello_angulo: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    dia_desde: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    dia_hasta: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    cubre_total: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    bbox_x1: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    bbox_y1: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    bbox_x2: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    bbox_y2: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    confianza: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    img_recorte: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notas: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # --- relationships ---
    cara: Mapped["Cara"] = relationship(back_populates="sellos")
    sello_dias: Mapped[list["SelloDia"]] = relationship(
        back_populates="sello", cascade="all, delete-orphan",
    )
    incidencias: Mapped[list["Incidencia"]] = relationship(
        back_populates="sello",
    )
