import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    CheckConstraint,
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
from app.enums import EstadoSeccion
from app.models.mixins import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.cara import Cara
    from app.models.incidencia import Incidencia


class SecMesLateral(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "sec_meses_laterales"

    cara_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("caras.id"), nullable=False,
    )
    posicion: Mapped[int] = mapped_column(Integer, nullable=False)
    mes_texto: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    mes_numero: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    anio: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    dia_desde: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    dia_hasta: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    confianza: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    estado: Mapped[EstadoSeccion] = mapped_column(
        Enum(EstadoSeccion), nullable=False,
    )
    img_recorte: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notas: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # --- relationships ---
    cara: Mapped["Cara"] = relationship(back_populates="meses_laterales")
    incidencias: Mapped[list["Incidencia"]] = relationship(
        back_populates="mes_lateral",
    )

    __table_args__ = (
        UniqueConstraint("cara_id", "posicion", name="uq_meses_lat_cara_posicion"),
        CheckConstraint("posicion IN (1, 2)", name="ck_meses_lat_posicion"),
        CheckConstraint(
            "mes_numero BETWEEN 1 AND 12 OR mes_numero IS NULL",
            name="ck_meses_lat_mes_numero",
        ),
        CheckConstraint(
            "dia_desde BETWEEN 1 AND 31 OR dia_desde IS NULL",
            name="ck_meses_lat_dia_desde",
        ),
        CheckConstraint(
            "dia_hasta BETWEEN 1 AND 31 OR dia_hasta IS NULL",
            name="ck_meses_lat_dia_hasta",
        ),
        CheckConstraint(
            "confianza BETWEEN 0 AND 1 OR confianza IS NULL",
            name="ck_meses_lat_confianza",
        ),
        Index("ix_meses_lat_mes_numero", "mes_numero"),
        Index("ix_meses_lat_estado", "estado"),
    )
