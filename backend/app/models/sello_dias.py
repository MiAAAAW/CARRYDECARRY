import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Enum,
    ForeignKey,
    Index,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import CoberturaSello
from app.models.mixins import UUIDMixin, CreatedAtMixin

if TYPE_CHECKING:
    from app.models.sec_sellos import SecSello
    from app.models.sec_dias import SecDia


class SelloDia(UUIDMixin, CreatedAtMixin, Base):
    __tablename__ = "sello_dias"

    sello_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("sec_sellos.id"), nullable=False,
    )
    dia_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("sec_dias.id"), nullable=False,
    )
    cobertura: Mapped[CoberturaSello] = mapped_column(
        Enum(CoberturaSello), nullable=False,
    )
    celdas_afectadas: Mapped[Optional[list[str]]] = mapped_column(
        ARRAY(Text), nullable=True,
    )

    # --- relationships ---
    sello: Mapped["SecSello"] = relationship(back_populates="sello_dias")
    dia: Mapped["SecDia"] = relationship(back_populates="sello_dias")

    __table_args__ = (
        UniqueConstraint("sello_id", "dia_id", name="uq_sello_dias_sello_dia"),
        Index("ix_sello_dias_sello_id", "sello_id"),
        Index("ix_sello_dias_dia_id", "dia_id"),
    )
