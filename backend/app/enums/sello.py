import enum


class TipoSello(str, enum.Enum):
    vacaciones = "vacaciones"
    licencia = "licencia"
    falta = "falta"
    anulado = "anulado"
    permiso = "permiso"
    otro = "otro"


class CoberturaSello(str, enum.Enum):
    total = "total"
    parcial = "parcial"
