import enum


class TipoRegla(str, enum.Enum):
    rango = "rango"
    comparacion = "comparacion"
    patron = "patron"
    confianza = "confianza"
    cruce = "cruce"
    formato = "formato"
    presencia = "presencia"
    ausencia = "ausencia"
    coherencia = "coherencia"
