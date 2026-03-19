import enum


class EstadoDocumento(str, enum.Enum):
    pendiente = "pendiente"
    procesando = "procesando"
    completado = "completado"
    error = "error"
    reprocesando = "reprocesando"
