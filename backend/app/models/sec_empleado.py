import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Enum,
    Float,
    ForeignKey,
    Index,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import EstadoSeccion
from app.models.mixins import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.cara import Cara


class SecEmpleado(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "sec_empleado"

    cara_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("caras.id"), nullable=False, unique=True,
    )
    apellidos_nombres: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    cargo: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    cargo_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    dependencia: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    dependencia_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    regimen_laboral: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    regimen_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    apellido_paterno: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    apellido_materno: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    nombres: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    nombre_normaliz: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    conf_nombre: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    conf_cargo: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    conf_dependencia: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    conf_regimen: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    estado: Mapped[EstadoSeccion] = mapped_column(
        Enum(EstadoSeccion), nullable=False,
    )
    img_recorte: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    img_recorte_nombre: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    img_recorte_cargo: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    img_recorte_depend: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    img_recorte_regimen: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notas: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # --- relationships ---
    cara: Mapped["Cara"] = relationship(back_populates="empleado")

    __table_args__ = (
        Index("ix_sec_empleado_nombre_normaliz", "nombre_normaliz"),
        Index("ix_sec_empleado_dependencia", "dependencia"),
    )
