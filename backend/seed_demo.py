"""
Seed script: inserts demo data for 1 PDF (10 pages / 5 tarjetas x 2 caras)
into the OCR project PostgreSQL database.

Usage:
    cd backend
    .venv/Scripts/python seed_demo.py
"""

import asyncio
import hashlib
import shutil
from datetime import date, time
from pathlib import Path
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import async_session_factory
from app.models import (
    Documento,
    Cara,
    SecIdentificacion,
    SecPeriodo,
    SecEmpleado,
    SecMesLateral,
    SecDia,
    SecDiaCelda,
    SecFooterCampo,
    SecSello,
)
from app.enums import (
    EstadoDocumento,
    EstadoCara,
    TipoCara,
    EstadoSeccion,
    EstadoFila,
    EstadoCelda,
    TipoCampoCelda,
    TipoCampoCategoria,
    TipoCampoFooter,
    TipoSello,
)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path("C:/Users/USUARIO/Desktop/ONEAI/OCR PROYECT")
BACKEND_ROOT = PROJECT_ROOT / "backend"
STORAGE = PROJECT_ROOT / "storage"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

try:
    from PIL import Image as _PILImage  # noqa: F401

    def get_image_size(path: Path) -> tuple[int, int]:
        with _PILImage.open(path) as img:
            return img.size  # (width, height)

except ImportError:
    print("[WARN] Pillow not installed -- using default image dimensions 1654x2339")

    def get_image_size(_path: Path) -> tuple[int, int]:  # type: ignore[misc]
        return (1654, 2339)


def compute_hash(filepath: Path) -> str:
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def t(h: int, m: int) -> time:
    """Shorthand to build a time object."""
    return time(h, m)


# ---------------------------------------------------------------------------
# Time data per tarjeta  (None = no data for that campo)
# Each dict maps dia_numero -> {me, ms, te, ts}  (any key absent = None)
# ---------------------------------------------------------------------------
TimeRow = dict[str, Optional[time]]
DayMap = dict[int, TimeRow]

TARJETA_24_A: DayMap = {
    26: {"me": t(7, 49), "ms": t(13, 5), "te": t(13, 5), "ts": t(18, 0)},
    27: {"me": t(7, 0), "ms": t(13, 0), "te": t(14, 0), "ts": t(18, 0)},
    31: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 5), "ts": t(17, 5)},
}
TARJETA_24_B: DayMap = {
    3:  {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(18, 0)},
    4:  {"me": t(7, 28), "ms": t(13, 7), "te": t(13, 12), "ts": t(18, 4)},
}

TARJETA_21_A: DayMap = {
    16: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 4), "ts": t(17, 7)},
    17: {"me": t(8, 0), "ms": t(13, 0)},
    18: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(18, 2)},
    19: {"me": t(8, 0), "ms": t(13, 4), "te": t(13, 14)},
    20: {"me": t(8, 0), "ms": t(13, 7)},
    26: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0)},
    27: {"me": t(8, 9), "ms": t(13, 27), "te": t(13, 42), "ts": t(17, 29)},
    28: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 4), "ts": t(17, 0)},
    31: {"me": t(8, 0), "ms": t(13, 5), "te": t(13, 5), "ts": t(18, 0)},
}
TARJETA_21_B: DayMap = {
    4:  {"me": t(8, 7), "ms": t(13, 1), "te": t(13, 4), "ts": t(22, 7)},
    7:  {"me": t(8, 4), "ms": t(13, 0)},
    8:  {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(17, 0)},
    9:  {"me": t(8, 2), "ms": t(13, 1), "te": t(13, 4), "ts": t(17, 0)},
    10: {"me": t(8, 1), "ms": t(13, 0), "te": t(13, 0), "ts": t(18, 0)},
    11: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(17, 0)},
    15: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(17, 0)},
}

TARJETA_20_A: DayMap = {
    16: {"me": t(8, 4), "ms": t(13, 0), "te": t(13, 4), "ts": t(18, 0)},
    17: {"me": t(8, 0), "ms": t(13, 0)},
    18: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 4), "ts": t(18, 14)},
    19: {"me": t(8, 0), "ms": t(13, 0)},
    20: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(18, 0)},
    21: {"me": t(8, 0), "ms": t(13, 0)},
    22: {"me": t(8, 0), "ms": t(13, 0)},
    26: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0)},
    27: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(18, 7)},
    28: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(18, 0)},
    31: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(18, 0)},
}
TARJETA_20_B: DayMap = {
    3:  {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 4), "ts": t(18, 0)},
    4:  {"me": t(8, 0), "ms": t(13, 2), "te": t(13, 0), "ts": t(18, 0)},
    7:  {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(18, 0)},
    8:  {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(17, 0)},
    9:  {"me": t(8, 2), "ms": t(13, 1), "te": t(13, 4), "ts": t(17, 6)},
    10: {"me": t(8, 1), "ms": t(13, 0), "te": t(13, 4), "ts": t(18, 0)},
    11: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(18, 0)},
    14: {"me": t(8, 0), "ms": t(13, 0)},
}

TARJETA_19_A: DayMap = {
    17: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 2), "ts": t(17, 2)},
    18: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 2), "ts": t(17, 3)},
    26: {"me": t(8, 0), "ms": t(13, 0), "te": t(14, 0), "ts": t(18, 5)},
    27: {"me": t(8, 7), "ms": t(13, 1), "te": t(14, 0), "ts": t(18, 7)},
    31: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 5), "ts": t(17, 5)},
}
TARJETA_19_B: DayMap = {
    2:  {"me": t(8, 0)},
    3:  {"me": t(8, 2), "ms": t(13, 0), "te": t(13, 4), "ts": t(22, 7)},
    4:  {"me": t(8, 5), "ms": t(13, 1), "te": t(13, 1), "ts": t(18, 2)},
    7:  {"me": t(8, 4)},
    8:  {"me": t(8, 2), "ms": t(13, 0), "te": t(13, 1), "ts": t(17, 6)},
    9:  {"me": t(8, 2), "ms": t(13, 1), "te": t(13, 4), "ts": t(17, 6)},
    10: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 4), "ts": t(18, 2)},
    11: {"me": t(8, 8), "ms": t(13, 0), "te": t(13, 0), "ts": t(18, 2)},
    15: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(17, 4)},
}

TARJETA_15_A: DayMap = {
    16: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(17, 0)},
    17: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(17, 0)},
    18: {"me": t(8, 0), "ms": t(13, 0), "te": t(14, 1), "ts": t(17, 4)},
    19: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0)},
    23: {"ts": t(17, 4)},
    26: {"me": t(8, 0), "ms": t(14, 0), "te": t(14, 3), "ts": t(17, 7)},
    27: {"me": t(8, 0), "ms": t(13, 0), "te": t(13, 0), "ts": t(17, 0)},
    28: {"ms": t(13, 0)},
    31: {"me": t(8, 7), "ms": t(13, 1), "te": t(14, 0), "ts": t(17, 0)},
}
TARJETA_15_B: DayMap = {
    2:  {"me": t(8, 4), "ms": t(13, 2), "te": t(14, 1)},
    3:  {"me": t(8, 4), "ms": t(13, 0), "te": t(14, 0), "ts": t(18, 0)},
    7:  {"me": t(8, 2), "ms": t(13, 0), "te": t(14, 0), "ts": t(18, 0)},
    8:  {"me": t(8, 7), "ms": t(13, 0), "te": t(13, 0)},
    9:  {"me": t(8, 2), "ms": t(13, 1), "te": t(13, 4), "ts": t(18, 2)},
    10: {"me": t(8, 3), "ms": t(13, 1), "te": t(13, 4), "ts": t(18, 5)},
    11: {"me": t(8, 0), "ms": t(13, 0)},
    14: {"te": t(13, 0), "ts": t(18, 0)},
    15: {"me": t(8, 0), "ms": t(13, 0)},
}


# ---------------------------------------------------------------------------
# Tarjeta definitions
# ---------------------------------------------------------------------------
TARJETAS = [
    {
        "numero": 24,
        "nombre": "SALAS QUINTO, Ronald Jose",
        "cargo": "ASISTENTE EN FUNCION FISCAL",
        "dependencia": "FPEFEMA",
        "regimen": "D. Leg. 728",
        "ap_paterno": "SALAS",
        "ap_materno": "QUINTO",
        "nombres": "Ronald Jose",
        "page_a": 1,
        "page_b": 2,
        "data_a": TARJETA_24_A,
        "data_b": TARJETA_24_B,
        "vac_a": (16, 25),   # days covered by VACACIONES stamp on cara A
        "vac_b": (8, 15),    # days covered by VACACIONES stamp on cara B
    },
    {
        "numero": 21,
        "nombre": "RODRIGUEZ FLORES, Emelina",
        "cargo": "ASISTENTE ADMINISTRATIVO",
        "dependencia": "UDAVIT.PUNO",
        "regimen": "D. Leg. 728",
        "ap_paterno": "RODRIGUEZ",
        "ap_materno": "FLORES",
        "nombres": "Emelina",
        "page_a": 3,
        "page_b": 4,
        "data_a": TARJETA_21_A,
        "data_b": TARJETA_21_B,
        "empty_a": (21, 25),
        "empty_b": None,
    },
    {
        "numero": 20,
        "nombre": "ROBLES CUTIPA, Edith Pamela",
        "cargo": "ABOGADO",
        "dependencia": "UDAVIT.PUNO",
        "regimen": "D. Leg. 728",
        "ap_paterno": "ROBLES",
        "ap_materno": "CUTIPA",
        "nombres": "Edith Pamela",
        "page_a": 5,
        "page_b": 6,
        "data_a": TARJETA_20_A,
        "data_b": TARJETA_20_B,
        "empty_a": (23, 25),
        "empty_b": None,
    },
    {
        "numero": 19,
        "nombre": "RAMOS MOLLOCONDO, Norca Juana",
        "cargo": "OPERADOR ADMINISTRATIVO",
        "dependencia": "UDAVIT.PUNO",
        "regimen": "D. Leg. 728",
        "ap_paterno": "RAMOS",
        "ap_materno": "MOLLOCONDO",
        "nombres": "Norca Juana",
        "page_a": 7,
        "page_b": 8,
        "data_a": TARJETA_19_A,
        "data_b": TARJETA_19_B,
        "empty_a": (19, 25),
        "empty_b": None,
    },
    {
        "numero": 15,
        "nombre": "PARILLO GUZMAN, Maria Melania",
        "cargo": "ASISTENTE ADMINISTRATIVO",
        "dependencia": "1FP.PD.PUNO",
        "regimen": "D. Leg. 728",
        "ap_paterno": "PARILLO",
        "ap_materno": "GUZMAN",
        "nombres": "Maria Melania",
        "page_a": 9,
        "page_b": 10,
        "data_a": TARJETA_15_A,
        "data_b": TARJETA_15_B,
        "empty_a": (20, 25),
        "empty_b": None,
    },
]


# ---------------------------------------------------------------------------
# Cara-level row-state logic
# ---------------------------------------------------------------------------

def get_fila_estado(
    tarj: dict,
    is_cara_a: bool,
    dia_num: int,
    day_data: DayMap,
) -> EstadoFila:
    """Determine the row state for a given day number."""
    # Vacaciones stamp ranges
    if is_cara_a and "vac_a" in tarj:
        lo, hi = tarj["vac_a"]
        if lo <= dia_num <= hi:
            return EstadoFila.vacaciones
    if not is_cara_a and "vac_b" in tarj:
        lo, hi = tarj["vac_b"]
        if lo <= dia_num <= hi:
            return EstadoFila.vacaciones

    # Explicit empty ranges
    empty_key = "empty_a" if is_cara_a else "empty_b"
    rng = tarj.get(empty_key)
    if rng is not None:
        lo, hi = rng
        if lo <= dia_num <= hi and dia_num not in day_data:
            return EstadoFila.vacia

    # Days 29-30 of cara A (december) that have no data
    if is_cara_a and dia_num in (29, 30) and dia_num not in day_data:
        return EstadoFila.vacia

    # If the day has explicit time data, it has datos
    if dia_num in day_data:
        return EstadoFila.con_datos

    # Otherwise empty
    return EstadoFila.vacia


# ---------------------------------------------------------------------------
# Core insert helpers
# ---------------------------------------------------------------------------

CAMPO_KEY_MAP = {
    TipoCampoCelda.manana_entrada: "me",
    TipoCampoCelda.manana_salida: "ms",
    TipoCampoCelda.tarde_entrada: "te",
    TipoCampoCelda.tarde_salida: "ts",
}


async def create_celdas(
    session: AsyncSession,
    dia: SecDia,
    fila_estado: EstadoFila,
    time_row: Optional[TimeRow],
) -> None:
    """Create 6 celdas (4 horarios + 2 firmas) for one day row."""
    campos = [
        (TipoCampoCelda.manana_entrada, TipoCampoCategoria.horario),
        (TipoCampoCelda.manana_salida, TipoCampoCategoria.horario),
        (TipoCampoCelda.tarde_entrada, TipoCampoCategoria.horario),
        (TipoCampoCelda.tarde_salida, TipoCampoCategoria.horario),
        (TipoCampoCelda.firma_entrada, TipoCampoCategoria.firma),
        (TipoCampoCelda.firma_salida, TipoCampoCategoria.firma),
    ]

    for campo, tipo_campo in campos:
        is_firma = tipo_campo == TipoCampoCategoria.firma

        if fila_estado in (EstadoFila.vacia, EstadoFila.vacaciones):
            estado_celda = (
                EstadoCelda.tapado_sello
                if fila_estado == EstadoFila.vacaciones
                else EstadoCelda.vacio
            )
            session.add(SecDiaCelda(
                dia_id=dia.id,
                campo=campo,
                tipo_campo=tipo_campo,
                valor_crudo=None,
                valor_limpio=None,
                firma_presente=None,
                confianza=None,
                estado=estado_celda,
                fuera_rango=False,
                motor_final=None,
                metodo_decision=None,
                fue_corregido=False,
            ))
            continue

        # fila_estado == con_datos
        if is_firma:
            # firma columns: has a signature when the row has data
            has_any_time = time_row is not None and any(
                time_row.get(k) is not None
                for k in ("me", "ms", "te", "ts")
            )
            session.add(SecDiaCelda(
                dia_id=dia.id,
                campo=campo,
                tipo_campo=tipo_campo,
                valor_crudo=None,
                valor_limpio=None,
                firma_presente=has_any_time,
                confianza=0.88 if has_any_time else None,
                estado=EstadoCelda.con_dato if has_any_time else EstadoCelda.vacio,
                fuera_rango=False,
                motor_final="manual_seed" if has_any_time else None,
                metodo_decision="seed" if has_any_time else None,
                fue_corregido=False,
            ))
        else:
            # horario columns
            key = CAMPO_KEY_MAP[campo]
            val: Optional[time] = time_row.get(key) if time_row else None

            if val is not None:
                session.add(SecDiaCelda(
                    dia_id=dia.id,
                    campo=campo,
                    tipo_campo=tipo_campo,
                    valor_crudo=val.strftime("%H%M"),
                    valor_limpio=val,
                    firma_presente=None,
                    confianza=0.87,
                    estado=EstadoCelda.con_dato,
                    fuera_rango=False,
                    motor_final="manual_seed",
                    metodo_decision="seed",
                    fue_corregido=False,
                ))
            else:
                session.add(SecDiaCelda(
                    dia_id=dia.id,
                    campo=campo,
                    tipo_campo=tipo_campo,
                    valor_crudo=None,
                    valor_limpio=None,
                    firma_presente=None,
                    confianza=None,
                    estado=EstadoCelda.vacio,
                    fuera_rango=False,
                    motor_final=None,
                    metodo_decision=None,
                    fue_corregido=False,
                ))


async def create_tarjeta(
    session: AsyncSession,
    doc: Documento,
    tarj: dict,
    img_dir: Path,
) -> tuple[Cara, Cara]:
    """Create both faces (A and B) of a tarjeta with all child sections."""
    caras: list[Cara] = []

    for tipo_str, page_num in [("A", tarj["page_a"]), ("B", tarj["page_b"])]:
        is_cara_a = tipo_str == "A"
        day_data: DayMap = tarj["data_a"] if is_cara_a else tarj["data_b"]

        # --- Copy image ---
        src_img = PROJECT_ROOT / f"page_{page_num}.png"
        dest_img = img_dir / f"page_{page_num}.png"
        if src_img.exists() and not dest_img.exists():
            shutil.copy2(src_img, dest_img)
            print(f"  Copied page_{page_num}.png")

        w, h = get_image_size(src_img) if src_img.exists() else (1654, 2339)

        # --- Cara ---
        cara = Cara(
            documento_id=doc.id,
            pagina_pdf=page_num,
            tipo_cara=TipoCara.A if is_cara_a else TipoCara.B,
            es_tarjeta=True,
            img_original=f"storage/images/{doc.id}/page_{page_num}.png",
            img_dpi=200,
            img_ancho_px=w,
            img_alto_px=h,
            estado=EstadoCara.ocr_completado,
            confianza_gral=0.85,
            requiere_revision=False,
        )
        session.add(cara)
        await session.flush()
        print(f"  Cara {tipo_str} (page {page_num}) -> {cara.id}")

        # --- SecIdentificacion ---
        session.add(SecIdentificacion(
            cara_id=cara.id,
            tarjeta_numero=tarj["numero"],
            tarjeta_num_raw=str(tarj["numero"]),
            codigo_rams="RAMS",
            conf_tarjeta_num=0.95,
            conf_codigo_rams=0.90,
            estado=EstadoSeccion.ok,
        ))

        # --- SecPeriodo ---
        session.add(SecPeriodo(
            cara_id=cara.id,
            periodo_anio=2018 if is_cara_a else 2019,
            periodo_anio_raw="2018" if is_cara_a else "2019",
            rango_dia_inicio=24,
            rango_mes_inicio="DICIEMBRE",
            rango_dia_fin=23,
            rango_mes_fin="ENERO",
            rango_raw="24 DICIEMBRE AL 23 ENERO",
            fecha_inicio=date(2018, 12, 24),
            fecha_fin=date(2019, 1, 23),
            cruza_anio=True,
            anio_inicio=2018,
            anio_fin=2019,
            dia_corte=24,
            dias_mes_inicio=31,
            conf_anio=0.92,
            conf_rango=0.88,
            estado=EstadoSeccion.ok,
        ))

        # --- SecEmpleado ---
        normaliz = (
            f"{tarj['ap_paterno']} {tarj['ap_materno']} {tarj['nombres']}"
        ).upper()
        session.add(SecEmpleado(
            cara_id=cara.id,
            apellidos_nombres=tarj["nombre"],
            cargo=tarj["cargo"],
            dependencia=tarj["dependencia"],
            regimen_laboral=tarj["regimen"],
            apellido_paterno=tarj["ap_paterno"],
            apellido_materno=tarj["ap_materno"],
            nombres=tarj["nombres"],
            nombre_normaliz=normaliz,
            conf_nombre=0.90,
            conf_cargo=0.85,
            conf_dependencia=0.88,
            conf_regimen=0.92,
            estado=EstadoSeccion.ok,
        ))

        # --- SecMesLateral ---
        if is_cara_a:
            # Cara A covers days 16-31: first block is the tail of DICIEMBRE,
            # then days 24-31 belong to DICIEMBRE.  The lateral label on the
            # left side maps month names to row ranges.
            session.add(SecMesLateral(
                cara_id=cara.id,
                posicion=1,
                mes_texto="ENERO",
                mes_numero=1,
                anio=2019,
                dia_desde=16,
                dia_hasta=23,
                confianza=0.90,
                estado=EstadoSeccion.ok,
            ))
            session.add(SecMesLateral(
                cara_id=cara.id,
                posicion=2,
                mes_texto="DICIEMBRE",
                mes_numero=12,
                anio=2018,
                dia_desde=24,
                dia_hasta=31,
                confianza=0.90,
                estado=EstadoSeccion.ok,
            ))
        else:
            session.add(SecMesLateral(
                cara_id=cara.id,
                posicion=1,
                mes_texto="ENERO",
                mes_numero=1,
                anio=2019,
                dia_desde=1,
                dia_hasta=15,
                confianza=0.90,
                estado=EstadoSeccion.ok,
            ))

        # --- SecDia + SecDiaCelda ---
        dias_range = range(16, 32) if is_cara_a else range(1, 16)

        for orden, dia_num in enumerate(dias_range, 1):
            # Determine calendar month / date for this day
            if is_cara_a:
                if dia_num >= 24:
                    dia_mes = "DICIEMBRE"
                    dia_fecha = date(2018, 12, dia_num) if dia_num <= 31 else None
                else:
                    dia_mes = "ENERO"
                    dia_fecha = date(2019, 1, dia_num)
            else:
                dia_mes = "ENERO"
                dia_fecha = date(2019, 1, dia_num)

            fila_estado = get_fila_estado(tarj, is_cara_a, dia_num, day_data)

            fila_completa = None
            fila_confianza = None
            if fila_estado == EstadoFila.con_datos:
                time_row = day_data.get(dia_num, {})
                has_all_four = all(
                    time_row.get(k) is not None for k in ("me", "ms", "te", "ts")
                )
                fila_completa = has_all_four
                fila_confianza = 0.90 if has_all_four else 0.75

            dia = SecDia(
                cara_id=cara.id,
                dia_numero=dia_num,
                dia_mes=dia_mes,
                dia_fecha=dia_fecha,
                dia_orden=orden,
                fila_estado=fila_estado,
                fila_confianza=fila_confianza,
                fila_completa=fila_completa,
            )
            session.add(dia)
            await session.flush()

            time_row = day_data.get(dia_num)
            await create_celdas(session, dia, fila_estado, time_row)

        # --- SecFooterCampo ---
        has_vac_footer = tarj["numero"] == 24
        session.add(SecFooterCampo(
            cara_id=cara.id,
            campo=TipoCampoFooter.vacaciones,
            valor_raw="24/01" if has_vac_footer else None,
            confianza=0.70 if has_vac_footer else 0.50,
            estado=EstadoSeccion.ok if has_vac_footer else EstadoSeccion.pendiente,
        ))
        session.add(SecFooterCampo(
            cara_id=cara.id,
            campo=TipoCampoFooter.lcgh,
            confianza=0.50,
            estado=EstadoSeccion.pendiente,
        ))
        session.add(SecFooterCampo(
            cara_id=cara.id,
            campo=TipoCampoFooter.lsgh,
            confianza=0.50,
            estado=EstadoSeccion.pendiente,
        ))

        # --- SecSello (VACACIONES stamp for tarjeta 24) ---
        if tarj["numero"] == 24:
            session.add(SecSello(
                cara_id=cara.id,
                sello_texto="VACACIONES",
                sello_tipo=TipoSello.vacaciones,
                sello_color="rojo",
                sello_angulo=30.0,
                dia_desde=16 if is_cara_a else 8,
                dia_hasta=25 if is_cara_a else 15,
                cubre_total=False,
                confianza=0.80,
            ))

        caras.append(cara)

    # --- Link paired caras ---
    caras[0].cara_pareja_id = caras[1].id
    caras[1].cara_pareja_id = caras[0].id
    caras[0].pareja_validada = True
    caras[1].pareja_validada = True

    return caras[0], caras[1]


# ---------------------------------------------------------------------------
# Main seed function
# ---------------------------------------------------------------------------

async def seed() -> None:
    print("=" * 60)
    print("OCR Project -- Demo Seed")
    print("=" * 60)

    pdf_path = PROJECT_ROOT / "doc06379520260313181732.pdf"
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    # Ensure storage directories
    (STORAGE / "pdfs").mkdir(parents=True, exist_ok=True)
    print(f"Storage root: {STORAGE.resolve()}")

    async with async_session_factory() as session:
        # ----------------------------------------------------------------
        # 1. Documento
        # ----------------------------------------------------------------
        file_hash = compute_hash(pdf_path)
        file_size = pdf_path.stat().st_size
        print(f"\nPDF: {pdf_path.name}  ({file_size:,} bytes)")
        print(f"SHA-256: {file_hash}")

        doc = Documento(
            archivo_nombre="doc06379520260313181732.pdf",
            archivo_hash=file_hash,
            archivo_size=file_size,
            archivo_ruta="storage/pdfs/doc06379520260313181732.pdf",
            total_paginas=10,
            estado=EstadoDocumento.completado,
            lote="demo_2026",
            origen="muestra_inicial",
        )
        session.add(doc)
        await session.flush()
        print(f"Documento ID: {doc.id}")

        # Copy PDF to storage
        pdf_dest = STORAGE / "pdfs" / "doc06379520260313181732.pdf"
        if not pdf_dest.exists():
            shutil.copy2(pdf_path, pdf_dest)
            print(f"Copied PDF -> {pdf_dest}")

        # Create image directory for this document
        img_dir = STORAGE / "images" / str(doc.id)
        img_dir.mkdir(parents=True, exist_ok=True)

        # ----------------------------------------------------------------
        # 2. Tarjetas (5 x 2 caras = 10 caras)
        # ----------------------------------------------------------------
        total_caras = 0
        total_dias = 0
        total_celdas = 0

        for tarj in TARJETAS:
            print(f"\n--- Tarjeta {tarj['numero']}: {tarj['nombre']} ---")
            cara_a, cara_b = await create_tarjeta(session, doc, tarj, img_dir)
            total_caras += 2

        # ----------------------------------------------------------------
        # 3. Commit
        # ----------------------------------------------------------------
        await session.commit()

        # Count inserted rows for summary
        from sqlalchemy import select, func as sqlfunc
        dias_count = (await session.execute(
            select(sqlfunc.count()).select_from(SecDia)
            .join(Cara, SecDia.cara_id == Cara.id)
            .where(Cara.documento_id == doc.id)
        )).scalar_one()
        celdas_count = (await session.execute(
            select(sqlfunc.count()).select_from(SecDiaCelda)
            .join(SecDia, SecDiaCelda.dia_id == SecDia.id)
            .join(Cara, SecDia.cara_id == Cara.id)
            .where(Cara.documento_id == doc.id)
        )).scalar_one()

        print("\n" + "=" * 60)
        print("SEED COMPLETE")
        print(f"  Documento : {doc.id}")
        print(f"  Caras     : {total_caras}")
        print(f"  Dias      : {dias_count}")
        print(f"  Celdas    : {celdas_count}")
        print("=" * 60)


if __name__ == "__main__":
    asyncio.run(seed())
