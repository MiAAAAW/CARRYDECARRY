import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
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


class SecIdentificacion(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "sec_identificacion"

    cara_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("caras.id"), nullable=False, unique=True,
    )
    tarjeta_numero: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    tarjeta_num_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    codigo_rams: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    conf_tarjeta_num: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    conf_codigo_rams: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    estado: Mapped[EstadoSeccion] = mapped_column(
        Enum(EstadoSeccion), nullable=False,
    )
    img_recorte: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notas: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # --- relationships ---
    cara: Mapped["Cara"] = relationship(back_populates="identificacion")
