from datetime import datetime
from typing import TYPE_CHECKING, Any, Optional

from sqlalchemy import (
    Boolean,
    Enum,
    Float,
    ForeignKey,
    Integer,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import SeccionIncidencia, TipoRegla
from app.models.mixins import CreatedAtMixin

if TYPE_CHECKING:
    from app.models.catalogo_incidencia import CatalogoIncidencia
    from app.models.incidencia import Incidencia


class ReglaValidacion(CreatedAtMixin, Base):
    __tablename__ = "reglas_validacion"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    catalogo_id: Mapped[int] = mapped_column(
        ForeignKey("catalogo_incidencias.id"), nullable=False,
    )
    nombre: Mapped[str] = mapped_column(Text, nullable=False)
    seccion: Mapped[SeccionIncidencia] = mapped_column(
        Enum(SeccionIncidencia), nullable=False,
    )
    campo: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tipo_regla: Mapped[TipoRegla] = mapped_column(
        Enum(TipoRegla), nullable=False,
    )
    parametros: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    puede_auto_corr: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False,
    )
    auto_correccion: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSONB, nullable=True,
    )
    activa: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    threshold: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    prioridad_gen: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # --- relationships ---
    catalogo: Mapped["CatalogoIncidencia"] = relationship(
        back_populates="reglas",
    )
    incidencias: Mapped[list["Incidencia"]] = relationship(
        back_populates="regla",
    )
