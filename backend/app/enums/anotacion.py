import enum


class UbicacionAnotacion(str, enum.Enum):
    margen_superior = "margen_superior"
    margen_inferior = "margen_inferior"
    margen_derecho = "margen_derecho"
    margen_izquierdo = "margen_izquierdo"
    sobre_tabla = "sobre_tabla"
    entre_filas = "entre_filas"
    sobre_header = "sobre_header"
    sobre_footer = "sobre_footer"
    reverso = "reverso"
