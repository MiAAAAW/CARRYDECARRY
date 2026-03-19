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
from app.enums import UbicacionAnotacion
from app.models.mixins import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.cara import Cara
    from app.models.incidencia import Incidencia


class SecAnotacion(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "sec_anotaciones"

    cara_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("caras.id"), nullable=False,
    )
    ubicacion: Mapped[UbicacionAnotacion] = mapped_column(
        Enum(UbicacionAnotacion), nullable=False,
    )
    texto: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    legible: Mapped[bool] = mapped_column(Boolean, nullable=False)
    dia_referencia: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    confianza: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    bbox_x1: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    bbox_y1: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    bbox_x2: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    bbox_y2: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    img_recorte: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # --- relationships ---
    cara: Mapped["Cara"] = relationship(back_populates="anotaciones")
    incidencias: Mapped[list["Incidencia"]] = relationship(
        back_populates="anotacion",
    )
