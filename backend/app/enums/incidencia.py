import enum


class SeccionIncidencia(str, enum.Enum):
    identificacion = "identificacion"
    periodo = "periodo"
    empleado = "empleado"
    dia = "dia"
    celda = "celda"
    footer = "footer"
    sello = "sello"
    anotacion = "anotacion"
    mes_lateral = "mes_lateral"
    imagen = "imagen"
    global_ = "global"
    cruce_caras = "cruce_caras"
    cruce_periodos = "cruce_periodos"
    procesamiento = "procesamiento"


class CategoriaIncidencia(str, enum.Enum):
    ocr = "ocr"
    estructura = "estructura"
    logica = "logica"
    imagen = "imagen"
    datos = "datos"
    cruce = "cruce"


class SeveridadIncidencia(str, enum.Enum):
    critica = "critica"
    alta = "alta"
    media = "media"
    baja = "baja"
    info = "info"


class AccionIncidencia(str, enum.Enum):
    revision_humana = "revision_humana"
    correccion_auto = "correccion_auto"
    re_ocr = "re_ocr"
    ignorar = "ignorar"
    escalar = "escalar"


class EstadoIncidencia(str, enum.Enum):
    detectada = "detectada"
    en_revision = "en_revision"
    resuelta = "resuelta"
    falso_positivo = "falso_positivo"
    ignorada = "ignorada"


class DetectadaPor(str, enum.Enum):
    regla_auto = "regla_auto"
    ocr_motor = "ocr_motor"
    humano = "humano"
    auditoria = "auditoria"
