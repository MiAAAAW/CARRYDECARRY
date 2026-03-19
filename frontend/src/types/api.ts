export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface DocumentoListOut {
  id: string;
  archivo_nombre: string;
  total_paginas: number | null;
  estado: string;
  lote: string | null;
  created_at: string;
}

export interface CaraListOut {
  id: string;
  documento_id: string;
  pagina_pdf: number;
  tipo_cara: "A" | "B" | null;
  es_tarjeta: boolean | null;
  estado: string;
  confianza_gral: number | null;
  requiere_revision: boolean;
  prioridad_rev: number | null;
  created_at: string;
}

export interface IdentificacionOut {
  id: string;
  tarjeta_numero: number | null;
  tarjeta_num_raw: string | null;
  codigo_rams: string | null;
  conf_tarjeta_num: number | null;
  conf_codigo_rams: number | null;
  estado: string;
  img_recorte: string | null;
}

export interface PeriodoOut {
  id: string;
  periodo_anio: number | null;
  periodo_anio_raw: string | null;
  rango_dia_inicio: number | null;
  rango_mes_inicio: string | null;
  rango_dia_fin: number | null;
  rango_mes_fin: string | null;
  rango_raw: string | null;
  fecha_inicio: string | null;
  fecha_fin: string | null;
  cruza_anio: boolean | null;
  dia_corte: number | null;
  conf_anio: number | null;
  conf_rango: number | null;
  estado: string;
  img_recorte: string | null;
}

export interface EmpleadoOut {
  id: string;
  apellidos_nombres: string | null;
  cargo: string | null;
  dependencia: string | null;
  regimen_laboral: string | null;
  apellido_paterno: string | null;
  apellido_materno: string | null;
  nombres: string | null;
  nombre_normaliz: string | null;
  conf_nombre: number | null;
  conf_cargo: number | null;
  conf_dependencia: number | null;
  conf_regimen: number | null;
  estado: string;
  img_recorte: string | null;
}

export interface MesLateralOut {
  id: string;
  posicion: number;
  mes_texto: string | null;
  mes_numero: number | null;
  anio: number | null;
  dia_desde: number | null;
  dia_hasta: number | null;
  confianza: number | null;
  estado: string;
}

export interface OcrPasadaOut {
  id: string;
  motor: string;
  motor_version: string | null;
  pasada_num: number;
  valor_crudo: string | null;
  valor_interpret: string | null;
  confianza: number | null;
  bbox_x1: number | null;
  bbox_y1: number | null;
  bbox_x2: number | null;
  bbox_y2: number | null;
}

export interface CeldaOut {
  id: string;
  campo: string;
  tipo_campo: "horario" | "firma";
  valor_crudo: string | null;
  valor_limpio: string | null;
  firma_presente: boolean | null;
  confianza: number | null;
  estado: string;
  img_recorte: string | null;
  fuera_rango: boolean;
  motor_final: string | null;
  metodo_decision: string | null;
  fue_corregido: boolean;
  ocr_pasadas: OcrPasadaOut[];
}

export interface DiaOut {
  id: string;
  dia_numero: number;
  dia_mes: string | null;
  dia_fecha: string | null;
  dia_orden: number;
  fila_estado: string;
  fila_confianza: number | null;
  fila_completa: boolean | null;
  img_fila: string | null;
  celdas: CeldaOut[];
}

export interface FooterCampoOut {
  id: string;
  campo: string;
  valor_raw: string | null;
  fecha_desde: string | null;
  fecha_hasta: string | null;
  dias: number | null;
  firma_presente: boolean | null;
  confianza: number | null;
  estado: string;
  img_recorte: string | null;
}

export interface SelloOut {
  id: string;
  sello_texto: string | null;
  sello_tipo: string | null;
  sello_color: string | null;
  dia_desde: number | null;
  dia_hasta: number | null;
  cubre_total: boolean | null;
  confianza: number | null;
  img_recorte: string | null;
}

export interface AnotacionOut {
  id: string;
  ubicacion: string;
  texto: string | null;
  legible: boolean;
  dia_referencia: number | null;
  confianza: number | null;
  img_recorte: string | null;
}

export interface CaraDetalleOut {
  id: string;
  documento_id: string;
  pagina_pdf: number;
  tipo_cara: "A" | "B" | null;
  es_tarjeta: boolean | null;
  img_original: string;
  img_preprocesada: string | null;
  img_dpi: number;
  img_ancho_px: number;
  img_alto_px: number;
  img_calidad: number | null;
  estado: string;
  confianza_gral: number | null;
  requiere_revision: boolean;
  cara_pareja_id: string | null;
  pareja_validada: boolean;
  created_at: string;
  updated_at: string;
  identificacion: IdentificacionOut | null;
  periodo: PeriodoOut | null;
  empleado: EmpleadoOut | null;
  meses_laterales: MesLateralOut[];
  dias: DiaOut[];
  footer_campos: FooterCampoOut[];
  sellos: SelloOut[];
  anotaciones: AnotacionOut[];
}
