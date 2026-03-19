import uuid
from datetime import date, datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import EstadoFila
from app.models.mixins import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.cara import Cara
    from app.models.sec_dia_celdas import SecDiaCelda
    from app.models.sello_dias import SelloDia
    from app.models.incidencia import Incidencia


class SecDia(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "sec_dias"

    cara_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("caras.id"), nullable=False,
    )
    dia_numero: Mapped[int] = mapped_column(Integer, nullable=False)
    dia_mes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    dia_fecha: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    dia_orden: Mapped[int] = mapped_column(Integer, nullable=False)
    fila_estado: Mapped[EstadoFila] = mapped_column(
        Enum(EstadoFila), nullable=False,
    )
    fila_confianza: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    fila_completa: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    img_fila: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # --- relationships ---
    cara: Mapped["Cara"] = relationship(back_populates="dias")
    celdas: Mapped[list["SecDiaCelda"]] = relationship(
        back_populates="dia", cascade="all, delete-orphan",
    )
    sello_dias: Mapped[list["SelloDia"]] = relationship(
        back_populates="dia",
    )
    incidencias: Mapped[list["Incidencia"]] = relationship(
        back_populates="dia",
    )

    __table_args__ = (
        UniqueConstraint("cara_id", "dia_numero", name="uq_sec_dias_cara_dia"),
        CheckConstraint(
            "dia_numero BETWEEN 1 AND 31",
            name="ck_sec_dias_dia_numero",
        ),
        CheckConstraint("dia_orden >= 1", name="ck_sec_dias_dia_orden"),
        CheckConstraint(
            "fila_confianza BETWEEN 0 AND 1 OR fila_confianza IS NULL",
            name="ck_sec_dias_fila_confianza",
        ),
        Index("ix_sec_dias_dia_fecha", "dia_fecha"),
        Index("ix_sec_dias_fila_estado", "fila_estado"),
    )
