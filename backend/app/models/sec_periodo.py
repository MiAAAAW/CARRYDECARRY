import uuid
from datetime import date, datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Boolean,
    Date,
    Enum,
    Float,
    ForeignKey,
    Integer,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import EstadoSeccion
from app.models.mixins import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.cara import Cara


class SecPeriodo(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "sec_periodo"

    cara_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("caras.id"), nullable=False, unique=True,
    )
    periodo_anio: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    periodo_anio_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    rango_dia_inicio: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    rango_mes_inicio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    rango_dia_fin: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    rango_mes_fin: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    rango_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    fecha_inicio: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    fecha_fin: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    cruza_anio: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    anio_inicio: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    anio_fin: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    dia_corte: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    dias_mes_inicio: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    conf_anio: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    conf_rango: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    estado: Mapped[EstadoSeccion] = mapped_column(
        Enum(EstadoSeccion), nullable=False,
    )
    img_recorte: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    img_recorte_anio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    img_recorte_rango: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notas: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # --- relationships ---
    cara: Mapped["Cara"] = relationship(back_populates="periodo")
