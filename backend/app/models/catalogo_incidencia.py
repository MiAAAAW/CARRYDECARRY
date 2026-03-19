from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Boolean,
    Enum,
    Integer,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import (
    AccionIncidencia,
    CategoriaIncidencia,
    SeccionIncidencia,
    SeveridadIncidencia,
)

if TYPE_CHECKING:
    from app.models.incidencia import Incidencia
    from app.models.regla_validacion import ReglaValidacion


class CatalogoIncidencia(Base):
    __tablename__ = "catalogo_incidencias"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    codigo: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    seccion: Mapped[SeccionIncidencia] = mapped_column(
        Enum(SeccionIncidencia), nullable=False,
    )
    categoria: Mapped[CategoriaIncidencia] = mapped_column(
        Enum(CategoriaIncidencia), nullable=False,
    )
    severidad: Mapped[SeveridadIncidencia] = mapped_column(
        Enum(SeveridadIncidencia), nullable=False,
    )
    titulo: Mapped[str] = mapped_column(Text, nullable=False)
    descripcion: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    accion_sugerida: Mapped[AccionIncidencia] = mapped_column(
        Enum(AccionIncidencia), nullable=False,
    )
    auto_detectable: Mapped[bool] = mapped_column(Boolean, nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # --- relationships ---
    incidencias: Mapped[list["Incidencia"]] = relationship(
        back_populates="catalogo",
    )
    reglas: Mapped[list["ReglaValidacion"]] = relationship(
        back_populates="catalogo",
    )
