import enum


class EstadoCara(str, enum.Enum):
    pendiente = "pendiente"
    preprocesada = "preprocesada"
    segmentada = "segmentada"
    ocr_en_curso = "ocr_en_curso"
    ocr_completado = "ocr_completado"
    validado = "validado"
    revision_humana = "revision_humana"
    aprobado = "aprobado"
    rechazado = "rechazado"


class TipoCara(str, enum.Enum):
    A = "A"
    B = "B"
