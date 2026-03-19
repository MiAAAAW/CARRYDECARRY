import enum


class EstadoCelda(str, enum.Enum):
    con_dato = "con_dato"
    vacio = "vacio"
    ilegible = "ilegible"
    tapado_sello = "tapado_sello"
    tachado = "tachado"
    fuera_celda = "fuera_celda"
    corregido = "corregido"
    doble_escritura = "doble_escritura"


class TipoCampoCelda(str, enum.Enum):
    manana_entrada = "manana_entrada"
    manana_salida = "manana_salida"
    tarde_entrada = "tarde_entrada"
    tarde_salida = "tarde_salida"
    firma_entrada = "firma_entrada"
    firma_salida = "firma_salida"


class TipoCampoCategoria(str, enum.Enum):
    horario = "horario"
    firma = "firma"


class EstadoFirma(str, enum.Enum):
    presente = "presente"
    ausente = "ausente"
    indeterminado = "indeterminado"
