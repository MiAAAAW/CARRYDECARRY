import enum


class TipoRevision(str, enum.Enum):
    correccion = "correccion"
    confirmacion = "confirmacion"
    marcado_ilegible = "marcado_ilegible"
    auditoria = "auditoria"
