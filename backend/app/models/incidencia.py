import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Any, Optional

from sqlalchemy import (
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import DetectadaPor, EstadoIncidencia
from app.models.mixins import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.catalogo_incidencia import CatalogoIncidencia
    from app.models.documento import Documento
    from app.models.cara import Cara
    from app.models.sec_dias import SecDia
    from app.models.sec_dia_celdas import SecDiaCelda
    from app.models.sec_sellos import SecSello
    from app.models.sec_anotaciones import SecAnotacion
    from app.models.sec_meses_laterales import SecMesLateral
    from app.models.sec_footer_campos import SecFooterCampo
    from app.models.regla_validacion import ReglaValidacion
    from app.models.resolucion import Resolucion


class Incidencia(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "incidencias"

    catalogo_id: Mapped[int] = mapped_column(
        ForeignKey("catalogo_incidencias.id"), nullable=False,
    )
    documento_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("documentos.id"), nullable=True,
    )
    cara_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("caras.id"), nullable=True,
    )
    dia_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("sec_dias.id"), nullable=True,
    )
    celda_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("sec_dia_celdas.id"), nullable=True,
    )
    sello_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("sec_sellos.id"), nullable=True,
    )
    anotacion_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("sec_anotaciones.id"), nullable=True,
    )
    mes_lateral_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("sec_meses_laterales.id"), nullable=True,
    )
    footer_campo_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("sec_footer_campos.id"), nullable=True,
    )
    descripcion: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    valor_detectado: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    valor_esperado: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    confianza_detec: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    contexto: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSONB, nullable=True,
    )
    estado: Mapped[EstadoIncidencia] = mapped_column(
        Enum(EstadoIncidencia), nullable=False,
    )
    prioridad: Mapped[int] = mapped_column(Integer, nullable=False)
    asignado_a: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    detectada_por: Mapped[DetectadaPor] = mapped_column(
        Enum(DetectadaPor), nullable=False,
    )
    regla_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("reglas_validacion.id"), nullable=True,
    )

    # --- relationships ---
    catalogo: Mapped["CatalogoIncidencia"] = relationship(
        back_populates="incidencias",
    )
    documento: Mapped[Optional["Documento"]] = relationship(
        back_populates="incidencias",
    )
    cara: Mapped[Optional["Cara"]] = relationship(
        back_populates="incidencias",
    )
    dia: Mapped[Optional["SecDia"]] = relationship(
        back_populates="incidencias",
    )
    celda: Mapped[Optional["SecDiaCelda"]] = relationship(
        back_populates="incidencias",
    )
    sello: Mapped[Optional["SecSello"]] = relationship(
        back_populates="incidencias",
    )
    anotacion: Mapped[Optional["SecAnotacion"]] = relationship(
        back_populates="incidencias",
    )
    mes_lateral: Mapped[Optional["SecMesLateral"]] = relationship(
        back_populates="incidencias",
    )
    footer_campo: Mapped[Optional["SecFooterCampo"]] = relationship(
        back_populates="incidencias",
    )
    regla: Mapped[Optional["ReglaValidacion"]] = relationship(
        back_populates="incidencias",
    )
    resoluciones: Mapped[list["Resolucion"]] = relationship(
        back_populates="incidencia", cascade="all, delete-orphan",
    )

    __table_args__ = (
        Index("ix_incidencias_estado", "estado"),
        Index("ix_incidencias_prioridad", "prioridad"),
        Index("ix_incidencias_asignado_a", "asignado_a"),
        Index("ix_incidencias_created_at", "created_at"),
        Index("ix_incidencias_estado_prioridad", "estado", "prioridad"),
        Index("ix_incidencias_catalogo_id", "catalogo_id"),
        Index("ix_incidencias_cara_id", "cara_id"),
        Index("ix_incidencias_celda_id", "celda_id"),
        Index("ix_incidencias_dia_id", "dia_id"),
        Index("ix_incidencias_sello_id", "sello_id"),
        Index("ix_incidencias_documento_id", "documento_id"),
        Index("ix_incidencias_anotacion_id", "anotacion_id"),
        Index("ix_incidencias_mes_lateral_id", "mes_lateral_id"),
        Index("ix_incidencias_footer_campo_id", "footer_campo_id"),
    )
