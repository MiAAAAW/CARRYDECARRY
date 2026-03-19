import uuid
from datetime import datetime, time
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Enum,
    Float,
    ForeignKey,
    Index,
    Text,
    Time,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import EstadoCelda, TipoCampoCelda, TipoCampoCategoria
from app.models.mixins import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.sec_dias import SecDia
    from app.models.ocr_pasadas import OcrPasada
    from app.models.revision import Revision
    from app.models.incidencia import Incidencia


class SecDiaCelda(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "sec_dia_celdas"

    dia_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("sec_dias.id"), nullable=False,
    )
    campo: Mapped[TipoCampoCelda] = mapped_column(
        Enum(TipoCampoCelda), nullable=False,
    )
    tipo_campo: Mapped[TipoCampoCategoria] = mapped_column(
        Enum(TipoCampoCategoria), nullable=False,
    )
    valor_crudo: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    valor_limpio: Mapped[Optional[time]] = mapped_column(Time, nullable=True)
    firma_presente: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    confianza: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    estado: Mapped[EstadoCelda] = mapped_column(
        Enum(EstadoCelda), nullable=False,
    )
    img_recorte: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    fuera_rango: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False,
    )
    motor_final: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    metodo_decision: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    fue_corregido: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False,
    )

    # --- relationships ---
    dia: Mapped["SecDia"] = relationship(back_populates="celdas")
    ocr_pasadas: Mapped[list["OcrPasada"]] = relationship(
        back_populates="celda", cascade="all, delete-orphan",
    )
    revisiones: Mapped[list["Revision"]] = relationship(
        back_populates="celda",
    )
    incidencias: Mapped[list["Incidencia"]] = relationship(
        back_populates="celda",
    )

    __table_args__ = (
        UniqueConstraint("dia_id", "campo", name="uq_dia_celdas_dia_campo"),
        CheckConstraint(
            "confianza BETWEEN 0 AND 1 OR confianza IS NULL",
            name="ck_dia_celdas_confianza",
        ),
        CheckConstraint(
            "tipo_campo != 'horario' OR firma_presente IS NULL",
            name="ck_dia_celdas_horario_no_firma",
        ),
        CheckConstraint(
            "tipo_campo != 'firma' OR valor_limpio IS NULL",
            name="ck_dia_celdas_firma_no_valor",
        ),
        Index("ix_dia_celdas_estado", "estado"),
        Index("ix_dia_celdas_confianza", "confianza"),
        Index(
            "ix_dia_celdas_fue_corregido",
            "fue_corregido",
            postgresql_where="fue_corregido = true",
        ),
        Index(
            "ix_dia_celdas_fuera_rango",
            "fuera_rango",
            postgresql_where="fuera_rango = true",
        ),
    )
