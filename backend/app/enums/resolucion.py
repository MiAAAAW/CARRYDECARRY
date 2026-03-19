import enum


class TipoResolucion(str, enum.Enum):
    corregido_auto = "corregido_auto"
    corregido_humano = "corregido_humano"
    confirmado_ok = "confirmado_ok"
    marcado_ilegible = "marcado_ilegible"
    re_procesado = "re_procesado"
    ignorado = "ignorado"
    falso_positivo = "falso_positivo"
    escalado = "escalado"
