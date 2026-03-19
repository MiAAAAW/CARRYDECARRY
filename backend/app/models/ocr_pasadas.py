import uuid
from datetime import datetime, time
from typing import TYPE_CHECKING, Any, Optional

from sqlalchemy import (
    CheckConstraint,
    Float,
    ForeignKey,
    Index,
    Integer,
    Text,
    Time,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import UUIDMixin, CreatedAtMixin

if TYPE_CHECKING:
    from app.models.sec_dia_celdas import SecDiaCelda


class OcrPasada(UUIDMixin, CreatedAtMixin, Base):
    __tablename__ = "ocr_pasadas"

    celda_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("sec_dia_celdas.id"), nullable=False,
    )
    motor: Mapped[str] = mapped_column(Text, nullable=False)
    motor_version: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    pasada_num: Mapped[int] = mapped_column(Integer, nullable=False)
    valor_crudo: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    valor_interpret: Mapped[Optional[time]] = mapped_column(Time, nullable=True)
    confianza: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    bbox_x1: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    bbox_y1: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    bbox_x2: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    bbox_y2: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    tiempo_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    parametros: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSONB, nullable=True,
    )
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # --- relationships ---
    celda: Mapped["SecDiaCelda"] = relationship(back_populates="ocr_pasadas")

    __table_args__ = (
        UniqueConstraint(
            "celda_id", "motor", "pasada_num",
            name="uq_ocr_pasadas_celda_motor_num",
        ),
        CheckConstraint("pasada_num >= 1", name="ck_ocr_pasadas_pasada_num"),
        CheckConstraint(
            "confianza BETWEEN 0 AND 1 OR confianza IS NULL",
            name="ck_ocr_pasadas_confianza",
        ),
        Index("ix_ocr_pasadas_motor", "motor"),
        Index("ix_ocr_pasadas_confianza", "confianza"),
    )
