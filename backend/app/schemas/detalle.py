import uuid
from datetime import date, datetime, time

from app.enums import (
    EstadoCara,
    EstadoCelda,
    EstadoFila,
    EstadoSeccion,
    TipoCampoCelda,
    TipoCampoCategoria,
    TipoCampoFooter,
    TipoCara,
    TipoSello,
    UbicacionAnotacion,
)
from app.schemas.common import BaseSchema


class IdentificacionOut(BaseSchema):
    id: uuid.UUID
    tarjeta_numero: int | None
    tarjeta_num_raw: str | None
    codigo_rams: str | None
    conf_tarjeta_num: float | None
    conf_codigo_rams: float | None
    estado: EstadoSeccion
    img_recorte: str | None


class PeriodoOut(BaseSchema):
    id: uuid.UUID
    periodo_anio: int | None
    periodo_anio_raw: str | None
    rango_dia_inicio: int | None
    rango_mes_inicio: str | None
    rango_dia_fin: int | None
    rango_mes_fin: str | None
    rango_raw: str | None
    fecha_inicio: date | None
    fecha_fin: date | None
    cruza_anio: bool | None
    dia_corte: int | None
    conf_anio: float | None
    conf_rango: float | None
    estado: EstadoSeccion
    img_recorte: str | None


class EmpleadoOut(BaseSchema):
    id: uuid.UUID
    apellidos_nombres: str | None
    cargo: str | None
    dependencia: str | None
    regimen_laboral: str | None
    apellido_paterno: str | None
    apellido_materno: str | None
    nombres: str | None
    nombre_normaliz: str | None
    conf_nombre: float | None
    conf_cargo: float | None
    conf_dependencia: float | None
    conf_regimen: float | None
    estado: EstadoSeccion
    img_recorte: str | None


class MesLateralOut(BaseSchema):
    id: uuid.UUID
    posicion: int
    mes_texto: str | None
    mes_numero: int | None
    anio: int | None
    dia_desde: int | None
    dia_hasta: int | None
    confianza: float | None
    estado: EstadoSeccion


class OcrPasadaOut(BaseSchema):
    id: uuid.UUID
    motor: str
    motor_version: str | None
    pasada_num: int
    valor_crudo: str | None
    valor_interpret: time | None
    confianza: float | None
    bbox_x1: int | None
    bbox_y1: int | None
    bbox_x2: int | None
    bbox_y2: int | None


class CeldaOut(BaseSchema):
    id: uuid.UUID
    campo: TipoCampoCelda
    tipo_campo: TipoCampoCategoria
    valor_crudo: str | None
    valor_limpio: time | None
    firma_presente: bool | None
    confianza: float | None
    estado: EstadoCelda
    img_recorte: str | None
    fuera_rango: bool
    motor_final: str | None
    metodo_decision: str | None
    fue_corregido: bool
    ocr_pasadas: list[OcrPasadaOut]


class DiaOut(BaseSchema):
    id: uuid.UUID
    dia_numero: int
    dia_mes: str | None
    dia_fecha: date | None
    dia_orden: int
    fila_estado: EstadoFila
    fila_confianza: float | None
    fila_completa: bool | None
    img_fila: str | None
    celdas: list[CeldaOut]


class FooterCampoOut(BaseSchema):
    id: uuid.UUID
    campo: TipoCampoFooter
    valor_raw: str | None
    fecha_desde: date | None
    fecha_hasta: date | None
    dias: int | None
    firma_presente: bool | None
    confianza: float | None
    estado: EstadoSeccion
    img_recorte: str | None


class SelloOut(BaseSchema):
    id: uuid.UUID
    sello_texto: str | None
    sello_tipo: TipoSello | None
    sello_color: str | None
    dia_desde: int | None
    dia_hasta: int | None
    cubre_total: bool | None
    confianza: float | None
    img_recorte: str | None


class AnotacionOut(BaseSchema):
    id: uuid.UUID
    ubicacion: UbicacionAnotacion
    texto: str | None
    legible: bool
    dia_referencia: int | None
    confianza: float | None
    img_recorte: str | None


class CaraDetalleOut(BaseSchema):
    """Full cara detail for digital twin view."""

    id: uuid.UUID
    documento_id: uuid.UUID
    pagina_pdf: int
    tipo_cara: TipoCara | None
    es_tarjeta: bool | None
    img_original: str
    img_preprocesada: str | None
    img_dpi: int
    img_ancho_px: int
    img_alto_px: int
    img_calidad: float | None
    estado: EstadoCara
    confianza_gral: float | None
    requiere_revision: bool
    cara_pareja_id: uuid.UUID | None
    pareja_validada: bool
    created_at: datetime
    updated_at: datetime
    identificacion: IdentificacionOut | None
    periodo: PeriodoOut | None
    empleado: EmpleadoOut | None
    meses_laterales: list[MesLateralOut]
    dias: list[DiaOut]
    footer_campos: list[FooterCampoOut]
    sellos: list[SelloOut]
    anotaciones: list[AnotacionOut]
