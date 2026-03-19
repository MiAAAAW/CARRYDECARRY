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
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import EstadoSeccion, TipoCampoFooter
from app.models.mixins import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.cara import Cara
    from app.models.incidencia import Incidencia


class SecFooterCampo(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "sec_footer_campos"

    cara_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("caras.id"), nullable=False,
    )
    campo: Mapped[TipoCampoFooter] = mapped_column(
        Enum(TipoCampoFooter), nullable=False,
    )
    valor_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    fecha_desde: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    fecha_hasta: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    dias: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    firma_presente: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    confianza: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    estado: Mapped[EstadoSeccion] = mapped_column(
        Enum(EstadoSeccion), nullable=False,
    )
    img_recorte: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notas: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # --- relationships ---
    cara: Mapped["Cara"] = relationship(back_populates="footer_campos")
    incidencias: Mapped[list["Incidencia"]] = relationship(
        back_populates="footer_campo",
    )

    __table_args__ = (
        UniqueConstraint("cara_id", "campo", name="uq_footer_campos_cara_campo"),
        CheckConstraint(
            "confianza BETWEEN 0 AND 1 OR confianza IS NULL",
            name="ck_footer_campos_confianza",
        ),
        Index("ix_footer_campos_estado", "estado"),
    )
