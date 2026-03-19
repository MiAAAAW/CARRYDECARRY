import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Boolean,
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
from app.enums import EstadoCara, TipoCara
from app.models.mixins import UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.documento import Documento
    from app.models.sec_identificacion import SecIdentificacion
    from app.models.sec_periodo import SecPeriodo
    from app.models.sec_empleado import SecEmpleado
    from app.models.sec_meses_laterales import SecMesLateral
    from app.models.sec_dias import SecDia
    from app.models.sec_footer_campos import SecFooterCampo
    from app.models.sec_sellos import SecSello
    from app.models.sec_anotaciones import SecAnotacion
    from app.models.revision import Revision
    from app.models.incidencia import Incidencia


class Cara(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "caras"

    documento_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("documentos.id"), nullable=False,
    )
    pagina_pdf: Mapped[int] = mapped_column(Integer, nullable=False)
    tipo_cara: Mapped[Optional[TipoCara]] = mapped_column(
        Enum(TipoCara), nullable=True,
    )
    es_tarjeta: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    img_original: Mapped[str] = mapped_column(Text, nullable=False)
    img_preprocesada: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    img_dpi: Mapped[int] = mapped_column(Integer, nullable=False)
    img_ancho_px: Mapped[int] = mapped_column(Integer, nullable=False)
    img_alto_px: Mapped[int] = mapped_column(Integer, nullable=False)
    img_angulo_corr: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    img_calidad: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    estado: Mapped[EstadoCara] = mapped_column(
        Enum(EstadoCara), nullable=False,
    )
    confianza_gral: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    requiere_revision: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False,
    )
    prioridad_rev: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    cara_pareja_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("caras.id"), nullable=True,
    )
    pareja_validada: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False,
    )

    # --- relationships ---
    documento: Mapped["Documento"] = relationship(back_populates="caras")
    cara_pareja: Mapped[Optional["Cara"]] = relationship(
        remote_side="Cara.id",
        foreign_keys=[cara_pareja_id],
    )
    identificacion: Mapped[Optional["SecIdentificacion"]] = relationship(
        back_populates="cara", cascade="all, delete-orphan",
    )
    periodo: Mapped[Optional["SecPeriodo"]] = relationship(
        back_populates="cara", cascade="all, delete-orphan",
    )
    empleado: Mapped[Optional["SecEmpleado"]] = relationship(
        back_populates="cara", cascade="all, delete-orphan",
    )
    meses_laterales: Mapped[list["SecMesLateral"]] = relationship(
        back_populates="cara", cascade="all, delete-orphan",
    )
    dias: Mapped[list["SecDia"]] = relationship(
        back_populates="cara", cascade="all, delete-orphan",
    )
    footer_campos: Mapped[list["SecFooterCampo"]] = relationship(
        back_populates="cara", cascade="all, delete-orphan",
    )
    sellos: Mapped[list["SecSello"]] = relationship(
        back_populates="cara", cascade="all, delete-orphan",
    )
    anotaciones: Mapped[list["SecAnotacion"]] = relationship(
        back_populates="cara", cascade="all, delete-orphan",
    )
    revisiones: Mapped[list["Revision"]] = relationship(
        back_populates="cara",
    )
    incidencias: Mapped[list["Incidencia"]] = relationship(
        back_populates="cara",
    )

    __table_args__ = (
        UniqueConstraint("documento_id", "pagina_pdf", name="uq_caras_doc_pagina"),
        CheckConstraint("pagina_pdf >= 1", name="ck_caras_pagina_pdf"),
        CheckConstraint("img_dpi > 0", name="ck_caras_img_dpi"),
        CheckConstraint("img_ancho_px > 0", name="ck_caras_img_ancho"),
        CheckConstraint("img_alto_px > 0", name="ck_caras_img_alto"),
        CheckConstraint(
            "img_calidad BETWEEN 0 AND 1 OR img_calidad IS NULL",
            name="ck_caras_img_calidad",
        ),
        CheckConstraint(
            "confianza_gral BETWEEN 0 AND 1 OR confianza_gral IS NULL",
            name="ck_caras_confianza_gral",
        ),
        CheckConstraint(
            "prioridad_rev BETWEEN 1 AND 5 OR prioridad_rev IS NULL",
            name="ck_caras_prioridad_rev",
        ),
        CheckConstraint("cara_pareja_id != id", name="ck_caras_no_self_pair"),
        Index("ix_caras_estado", "estado"),
        Index(
            "ix_caras_requiere_revision",
            "requiere_revision",
            postgresql_where="requiere_revision = true",
        ),
        Index("ix_caras_tipo_cara", "tipo_cara"),
        Index("ix_caras_confianza_gral", "confianza_gral"),
        Index("ix_caras_cara_pareja_id", "cara_pareja_id"),
    )
