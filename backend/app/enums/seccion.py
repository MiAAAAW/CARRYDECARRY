import enum


class EstadoSeccion(str, enum.Enum):
    pendiente = "pendiente"
    ok = "ok"
    parcial = "parcial"
    ilegible = "ilegible"
    incoherente = "incoherente"
    corregido = "corregido"


class EstadoFila(str, enum.Enum):
    con_datos = "con_datos"
    vacia = "vacia"
    dia_inexistente = "dia_inexistente"
    vacaciones = "vacaciones"
    sello_tapado = "sello_tapado"
    ilegible_total = "ilegible_total"
    tachada = "tachada"
    feriado = "feriado"
    no_laborable = "no_laborable"
