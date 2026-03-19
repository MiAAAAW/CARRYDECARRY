# PLAN DE BASE DE DATOS — OCR PROYECT — V1
## Ministerio Publico / Fiscalia de la Nacion / Distrito Fiscal Puno

---

## CHANGELOG

```
V0 (2026-03-15): Diseno inicial. 15 tablas, 19 enums, edge cases.
V1 (2026-03-19): Mejoras de atomicidad y completitud:
  - ENUM estado_fila formalizado (faltaba, estaba inline)
  - ENUM tipo_campo_footer nuevo (para tabla atomica footer)
  - ENUM cobertura_sello nuevo (para relacion sello-dias)
  - sec_periodo: campos dia_corte, dias_mes_inicio, regla derivacion
    completa para cualquier periodo (no solo 24->23), img_recorte
    por sub-zona, updated_at
  - sec_empleado: campos raw por cada campo (cargo_raw, dependencia_raw,
    regimen_raw), img_recorte individual por zona, updated_at
  - sec_identificacion: updated_at
  - sec_dias: ENUM formal estado_fila con dia_inexistente y no_laborable,
    updated_at. SIEMPRE 16 filas Cara A + 15 filas Cara B
  - sec_dia_celdas: SIEMPRE 6 celdas por dia (incluso vacios/inexistentes)
  - sec_footer ELIMINADA -> reemplazada por sec_footer_campos (atomica, 0:N)
  - sec_sellos: bbox agregado, updated_at
  - sec_anotaciones: bbox agregado, updated_at
  - NUEVA TABLA: sec_meses_laterales (mes impreso en margen derecho, 0-2
    por cara, con rango de dias que cubre)
  - NUEVA TABLA: sello_dias (relacion M:N sello<->dia con cobertura
    parcial/total y celdas afectadas)
  - revisiones: ahora polimorficas (puede apuntar a celda O a cualquier
    seccion, no solo celdas)
  - incidencias: FKs agregados para anotacion_id, mes_lateral_id,
    footer_campo_id
  - caras: CHECK cara_pareja_id != id
  - Volumen actualizado: 19 tablas, ~435M registros, ~72 GB
```

---

## 1. CONTEXTO

- 1,000,000+ hojas escaneadas en PDFs
- Tarjetas de asistencia laboral (control de entrada/salida)
- Cada tarjeta = 2 caras (Cara A: dias 16-31, Cara B: dias 1-15)
- Todo es imagen escaneada, datos manuscritos + sellos
- Se requiere OCR multi-motor con validacion cruzada
- Se requiere revision humana de casos ilegibles
- Se requiere digital twin (imagen + datos lado a lado)
- Se requiere trazabilidad completa de cada dato extraido
- El dia de corte del periodo es DINAMICO (puede ser 24, 1, 15, cualquiera)
- Meses con 28/29/30/31 dias generan filas "dia_inexistente" en la tarjeta
- Cada dato atomico necesita su propio estado, confianza y recorte de imagen

---

## 2. TIPOS ENUM (crear antes de las tablas)

```
estado_documento:
  pendiente | procesando | completado | error | reprocesando

estado_cara:
  pendiente | preprocesada | segmentada | ocr_en_curso |
  ocr_completado | validado | revision_humana | aprobado | rechazado

tipo_cara:
  A | B
  (A = dias 16-31, B = dias 1-15)

estado_seccion:
  pendiente | ok | parcial | ilegible | incoherente | corregido

estado_fila:                                               ← NUEVO (V1)
  con_datos | vacia | dia_inexistente | vacaciones |
  sello_tapado | ilegible_total | tachada | feriado | no_laborable

estado_celda:
  con_dato | vacio | ilegible | tapado_sello | tachado |
  fuera_celda | corregido | doble_escritura

tipo_campo_celda:
  manana_entrada | manana_salida | tarde_entrada | tarde_salida |
  firma_entrada | firma_salida

tipo_campo_categoria:
  horario | firma

tipo_campo_footer:                                         ← NUEVO (V1)
  vacaciones | lcgh | lsgh | firma_responsable

estado_firma:
  presente | ausente | indeterminado

tipo_sello:
  vacaciones | licencia | falta | anulado | permiso | otro

cobertura_sello:                                           ← NUEVO (V1)
  total | parcial

ubicacion_anotacion:
  margen_superior | margen_inferior | margen_derecho | margen_izquierdo |
  sobre_tabla | entre_filas | sobre_header | sobre_footer | reverso

seccion_incidencia:
  identificacion | periodo | empleado | dia | celda | footer |
  sello | anotacion | mes_lateral | imagen | global |         ← mes_lateral NUEVO
  cruce_caras | cruce_periodos | procesamiento

categoria_incidencia:
  ocr | estructura | logica | imagen | datos | cruce

severidad_incidencia:
  critica | alta | media | baja | info

accion_incidencia:
  revision_humana | correccion_auto | re_ocr | ignorar | escalar

estado_incidencia:
  detectada | en_revision | resuelta | falso_positivo | ignorada

tipo_resolucion:
  corregido_auto | corregido_humano | confirmado_ok |
  marcado_ilegible | re_procesado | ignorado |
  falso_positivo | escalado

tipo_revision:
  correccion | confirmacion | marcado_ilegible | auditoria

tipo_regla:
  rango | comparacion | patron | confianza | cruce | formato |
  presencia | ausencia | coherencia

detectada_por:
  regla_auto | ocr_motor | humano | auditoria

TOTAL: 22 ENUMs (V0 tenia 19 + estado_fila sin definir)
```

---

## 3. TABLA 0: documentos

```
Proposito: Registra cada PDF fisico que ingresa al sistema.
           Evita reprocesar duplicados con hash SHA256.
Relacion:  RAIZ del modelo. Todo parte de aqui.
Volumen:   ~20,000 registros

COLUMNAS:
+---------+------------------+--------------+----------+------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                      |
+---------+------------------+--------------+----------+------------------------------+
| 1       | id               | UUID         | NO       | PK, gen automatica           |
| 2       | archivo_nombre   | TEXT         | NO       | nombre original del archivo  |
| 3       | archivo_hash     | TEXT         | NO       | SHA256, UNIQUE               |
| 4       | archivo_size     | BIGINT       | NO       | tamano en bytes              |
| 5       | archivo_ruta     | TEXT         | NO       | ruta completa en disco/S3    |
| 6       | total_paginas    | INT          | SI       | se llena despues de procesar |
| 7       | estado           | ENUM         | NO       | estado_documento             |
| 8       | error_detalle    | TEXT         | SI       | si estado=error, que paso    |
| 9       | lote             | TEXT         | SI       | identificador de lote/batch  |
| 10      | origen           | TEXT         | SI       | "scanner_oficina_puno", etc  |
| 11      | created_at       | TIMESTAMPTZ  | NO       | default NOW()                |
| 12      | updated_at       | TIMESTAMPTZ  | NO       | default NOW()                |
+---------+------------------+--------------+----------+------------------------------+

INDICES:
  - PK: id
  - UNIQUE: archivo_hash
  - INDEX: estado
  - INDEX: lote
  - INDEX: created_at

CONSTRAINTS:
  - archivo_size > 0
  - total_paginas > 0 OR total_paginas IS NULL
```

---

## 4. TABLA 1: caras

```
Proposito: Cada pagina escaneada del PDF = 1 cara de tarjeta.
           Es el CONTENEDOR central. No tiene datos de negocio,
           solo metadata de imagen y estado general.
Relacion:  FK -> documentos (1 documento tiene N caras)
Volumen:   ~1,000,000 registros

COLUMNAS:
+---------+------------------+--------------+----------+----------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                          |
+---------+------------------+--------------+----------+----------------------------------+
| 1       | id               | UUID         | NO       | PK                               |
| 2       | documento_id     | UUID         | NO       | FK -> documentos                 |
| 3       | pagina_pdf       | INT          | NO       | No de pagina (1-based)           |
| 4       | tipo_cara        | ENUM         | SI       | A/B (null si no se detecto aun)  |
| 5       | es_tarjeta       | BOOLEAN      | SI       | false si es portada/blanco/otro  |
|         |                  |              |          |                                  |
|         | -- IMAGEN --     |              |          |                                  |
| 6       | img_original     | TEXT         | NO       | ruta PNG original extraida       |
| 7       | img_preprocesada | TEXT         | SI       | ruta despues de deskew/binar     |
| 8       | img_dpi          | INT          | NO       | 200 por defecto                  |
| 9       | img_ancho_px     | INT          | NO       | pixeles                          |
| 10      | img_alto_px      | INT          | NO       | pixeles                          |
| 11      | img_angulo_corr  | FLOAT        | SI       | grados corregidos en deskew      |
| 12      | img_calidad      | FLOAT        | SI       | score 0.0-1.0 calidad de imagen  |
|         |                  |              |          |                                  |
|         | -- ESTADO --     |              |          |                                  |
| 13      | estado           | ENUM         | NO       | estado_cara                      |
| 14      | confianza_gral   | FLOAT        | SI       | promedio de todas las secciones  |
| 15      | requiere_revision| BOOLEAN      | NO       | default false                    |
| 16      | prioridad_rev    | INT          | SI       | 1-5 (1=mas urgente)              |
|         |                  |              |          |                                  |
|         | -- PAREJA --     |              |          |                                  |
| 17      | cara_pareja_id   | UUID         | SI       | FK -> caras (la otra cara)       |
| 18      | pareja_validada  | BOOLEAN      | NO       | default false                    |
|         |                  |              |          |                                  |
| 19      | created_at       | TIMESTAMPTZ  | NO       |                                  |
| 20      | updated_at       | TIMESTAMPTZ  | NO       |                                  |
+---------+------------------+--------------+----------+----------------------------------+

INDICES:
  - PK: id
  - FK INDEX: documento_id
  - UNIQUE: (documento_id, pagina_pdf)
  - INDEX: estado
  - INDEX: requiere_revision WHERE requiere_revision = true
  - INDEX: cara_pareja_id
  - INDEX: tipo_cara
  - INDEX: confianza_gral

CONSTRAINTS:
  - pagina_pdf >= 1
  - img_dpi > 0
  - img_ancho_px > 0
  - img_alto_px > 0
  - img_calidad BETWEEN 0.0 AND 1.0 OR img_calidad IS NULL
  - confianza_gral BETWEEN 0.0 AND 1.0 OR confianza_gral IS NULL
  - prioridad_rev BETWEEN 1 AND 5 OR prioridad_rev IS NULL
  - cara_pareja_id != id                                    ← NUEVO (V1)

NOTA:
  cara_pareja_id permite vincular Cara A <-> Cara B directamente.
  Se llena en FASE 4 cuando se cruzan las caras.
```

---

## 5. TABLA 2: sec_identificacion (Bloque A)

```
Proposito: Numero de tarjeta y codigo RAMS.
           Dato clave para vincular Cara A con Cara B.
Relacion:  1:1 con caras
Volumen:   ~1,000,000 registros

COLUMNAS:
+---------+------------------+--------------+----------+------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                      |
+---------+------------------+--------------+----------+------------------------------+
| 1       | id               | UUID         | NO       | PK                           |
| 2       | cara_id          | UUID         | NO       | FK -> caras, UNIQUE (1:1)    |
|         |                  |              |          |                              |
| 3       | tarjeta_numero   | INT          | SI       | null si ilegible             |
| 4       | tarjeta_num_raw  | TEXT         | SI       | texto crudo del OCR          |
| 5       | codigo_rams      | TEXT         | SI       | "RAMS" u otro                |
|         |                  |              |          |                              |
| 6       | conf_tarjeta_num | FLOAT        | SI       | 0.0-1.0                      |
| 7       | conf_codigo_rams | FLOAT        | SI       | 0.0-1.0                      |
| 8       | estado           | ENUM         | NO       | estado_seccion               |
| 9       | img_recorte      | TEXT         | SI       | recorte de la zona           |
| 10      | notas            | TEXT         | SI       | observaciones                |
| 11      | created_at       | TIMESTAMPTZ  | NO       |                              |
| 12      | updated_at       | TIMESTAMPTZ  | NO       |                 ← NUEVO (V1) |
+---------+------------------+--------------+----------+------------------------------+

EDGE CASES:
  001 A_NUM_ILEGIBLE         -> tarjeta_numero = NULL, estado = ilegible
  002 A_NUM_MANUSCRITO       -> tarjeta_num_raw tiene lo que leyo
  003 A_NUM_DOBLE            -> notas = "dos numeros superpuestos"
  004 A_NUM_AUSENTE          -> tarjeta_numero = NULL, estado = ilegible
  005 A_NUM_FUERA_RANGO      -> tarjeta_numero tiene valor pero sospechoso
  006 A_RAMS_DIFERENTE       -> codigo_rams != "RAMS"
```

---

## 6. TABLA 3: sec_periodo (Bloque B)

```
Proposito: Ano y rango de fechas del periodo de la tarjeta.
           Determina a que mes pertenece cada dia.
           El dia de corte es DINAMICO (puede ser cualquier dia).
Relacion:  1:1 con caras
Volumen:   ~1,000,000 registros

COLUMNAS:
+---------+--------------------+--------------+----------+----------------------------------+
| #       | Columna            | Tipo         | Nullable | Detalle                          |
+---------+--------------------+--------------+----------+----------------------------------+
| 1       | id                 | UUID         | NO       | PK                               |
| 2       | cara_id            | UUID         | NO       | FK -> caras, UNIQUE (1:1)        |
|         |                    |              |          |                                  |
|         | -- VALORES OCR --  |              |          |                                  |
| 3       | periodo_anio       | INT          | SI       | 2018                             |
| 4       | periodo_anio_raw   | TEXT         | SI       | texto crudo OCR                  |
| 5       | rango_dia_inicio   | INT          | SI       | 24                               |
| 6       | rango_mes_inicio   | TEXT         | SI       | "DICIEMBRE"                      |
| 7       | rango_dia_fin      | INT          | SI       | 23                               |
| 8       | rango_mes_fin      | TEXT         | SI       | "ENERO"                          |
| 9       | rango_raw          | TEXT         | SI       | "24 DICIEMBRE AL 23 ENERO" crudo |
|         |                    |              |          |                                  |
|         | -- DERIVADOS --    |              |          |                                  |
| 10      | fecha_inicio       | DATE         | SI       | 2018-12-24 (calculado)           |
| 11      | fecha_fin          | DATE         | SI       | 2019-01-23 (calculado)           |
| 12      | cruza_anio         | BOOLEAN      | SI       | true si dic->ene                 |
| 13      | anio_inicio        | INT          | SI       | 2018 (ano de fecha_inicio)       |
| 14      | anio_fin           | INT          | SI       | 2019 (ano de fecha_fin)          |
| 15      | dia_corte          | INT          | SI       | 24 (= rango_dia_inicio)    (V1) |
| 16      | dias_mes_inicio    | INT          | SI       | 31 (dic tiene 31 dias)     (V1) |
|         |                    |              |          | Para detectar filas inexistentes |
|         |                    |              |          |                                  |
|         | -- CONFIANZA --    |              |          |                                  |
| 17      | conf_anio          | FLOAT        | SI       | 0.0-1.0                          |
| 18      | conf_rango         | FLOAT        | SI       | 0.0-1.0                          |
| 19      | estado             | ENUM         | NO       | estado_seccion                   |
| 20      | img_recorte        | TEXT         | SI       | recorte seccion completa         |
| 21      | img_recorte_anio   | TEXT         | SI       | recorte zona ano           (V1) |
| 22      | img_recorte_rango  | TEXT         | SI       | recorte zona rango fechas  (V1) |
| 23      | notas              | TEXT         | SI       |                                  |
| 24      | created_at         | TIMESTAMPTZ  | NO       |                                  |
| 25      | updated_at         | TIMESTAMPTZ  | NO       |                            (V1) |
+---------+--------------------+--------------+----------+----------------------------------+

EDGE CASES:
  010 B_ANIO_ILEGIBLE        -> periodo_anio = NULL
  011 B_ANIO_FUTURO          -> periodo_anio > ano actual
  012 B_ANIO_MUY_ANTIGUO     -> periodo_anio < 1990 (sospechoso)
  013 B_MES_ILEGIBLE         -> rango_mes_inicio/fin = NULL
  014 B_MES_INVALIDO         -> mes no reconocido ("ENER0", "DIZIEMBRE")
  015 B_RANGO_INCOHERENTE    -> dia inicio > 31 o dia fin > 31
  016 B_RANGO_NO_MATCH_CARA  -> cara A pero rango dice dias 1-15
  017 B_PERIODO_DUPLICADO    -> mismo empleado+periodo ya existe
  018 B_DIA_CORTE_ATIPICO    -> dia_corte != 24 (si 24 es la norma)  (V1)

REGLA DERIVACION MES POR DIA (V1 - completa):

  Dado un periodo con:
    dia_corte     = rango_dia_inicio (ej: 24)
    mes_inicio    = rango_mes_inicio (ej: DICIEMBRE)
    mes_fin       = rango_mes_fin (ej: ENERO)
    anio_inicio   = ano del mes_inicio
    anio_fin      = ano del mes_fin
    dias_mes_ini  = dias que tiene el mes_inicio (28/29/30/31)

  CARA A (filas 16-31):
    SI dia_numero >= dia_corte:
      -> mes = mes_inicio, ano = anio_inicio
      -> dia_fecha = anio_inicio-mes_inicio-dia_numero
      -> SI dia_numero > dias_mes_ini:
           fila_estado = dia_inexistente
           dia_mes = NULL, dia_fecha = NULL
    SI dia_numero < dia_corte:
      -> mes = mes_fin, ano = anio_fin
      -> dia_fecha = anio_fin-mes_fin-dia_numero

  CARA B (filas 1-15):
    SI dia_numero < dia_corte:
      -> mes = mes_fin, ano = anio_fin
    SI dia_numero >= dia_corte:
      -> mes = mes_inicio, ano = anio_inicio

  EJEMPLO — Periodo "24 FEB -> 23 MAR" (2019, no bisiesto):
    Cara A:
      Dias 16-23 -> MARZO 2019 (mes_fin)
      Dia 24-28  -> FEBRERO 2019 (mes_inicio)
      Dia 29     -> dia_inexistente (feb no tiene 29 en 2019)
      Dia 30     -> dia_inexistente (feb nunca tiene 30)
      Dia 31     -> dia_inexistente (feb nunca tiene 31)
```

---

## 7. TABLA 4: sec_empleado (Bloque C)

```
Proposito: Datos del empleado impresos en la tarjeta.
           Clave para vincular Cara A <-> Cara B y cruzar periodos.
           Cada campo tiene su propio raw, confianza e img_recorte.
Relacion:  1:1 con caras
Volumen:   ~1,000,000 registros

COLUMNAS:
+---------+----------------------+--------------+----------+----------------------------------+
| #       | Columna              | Tipo         | Nullable | Detalle                          |
+---------+----------------------+--------------+----------+----------------------------------+
| 1       | id                   | UUID         | NO       | PK                               |
| 2       | cara_id              | UUID         | NO       | FK -> caras, UNIQUE (1:1)        |
|         |                      |              |          |                                  |
|         | -- VALORES OCR --    |              |          |                                  |
| 3       | apellidos_nombres    | TEXT         | SI       | "SALAS QUINTO, Ronald Jose"      |
| 4       | cargo                | TEXT         | SI       | "ASISTENTE EN FUNCION FISCAL"    |
| 5       | cargo_raw            | TEXT         | SI       | texto crudo OCR cargo      (V1) |
| 6       | dependencia          | TEXT         | SI       | "FPEFEMA"                        |
| 7       | dependencia_raw      | TEXT         | SI       | texto crudo OCR depend.    (V1) |
| 8       | regimen_laboral      | TEXT         | SI       | "D. Leg. 728"                    |
| 9       | regimen_raw          | TEXT         | SI       | texto crudo OCR regimen    (V1) |
|         |                      |              |          |                                  |
|         | -- PARSEADOS --      |              |          |                                  |
| 10      | apellido_paterno     | TEXT         | SI       | "SALAS"                          |
| 11      | apellido_materno     | TEXT         | SI       | "QUINTO"                         |
| 12      | nombres              | TEXT         | SI       | "Ronald Jose"                    |
|         |                      |              |          |                                  |
|         | -- NORMALIZADO --    |              |          |                                  |
| 13      | nombre_normaliz      | TEXT         | SI       | "SALAS QUINTO RONALD JOSE"       |
|         |                      |              |          | (mayusculas, sin tildes, sin coma|
|         |                      |              |          | para matching entre caras)       |
|         |                      |              |          |                                  |
|         | -- CONFIANZA --      |              |          |                                  |
| 14      | conf_nombre          | FLOAT        | SI       | 0.0-1.0                          |
| 15      | conf_cargo           | FLOAT        | SI       | 0.0-1.0                          |
| 16      | conf_dependencia     | FLOAT        | SI       | 0.0-1.0                          |
| 17      | conf_regimen         | FLOAT        | SI       | 0.0-1.0                          |
| 18      | estado               | ENUM         | NO       | estado_seccion                   |
|         |                      |              |          |                                  |
|         | -- RECORTES --       |              |          |                                  |
| 19      | img_recorte          | TEXT         | SI       | recorte seccion completa         |
| 20      | img_recorte_nombre   | TEXT         | SI       | recorte zona nombre        (V1) |
| 21      | img_recorte_cargo    | TEXT         | SI       | recorte zona cargo         (V1) |
| 22      | img_recorte_depend   | TEXT         | SI       | recorte zona dependencia   (V1) |
| 23      | img_recorte_regimen  | TEXT         | SI       | recorte zona regimen       (V1) |
|         |                      |              |          |                                  |
| 24      | notas                | TEXT         | SI       |                                  |
| 25      | created_at           | TIMESTAMPTZ  | NO       |                                  |
| 26      | updated_at           | TIMESTAMPTZ  | NO       |                            (V1) |
+---------+----------------------+--------------+----------+----------------------------------+

INDICES:
  - PK: id
  - FK INDEX: cara_id (UNIQUE)
  - INDEX: nombre_normaliz
  - INDEX: dependencia

EDGE CASES:
  020 C_NOMBRE_ILEGIBLE      -> apellidos_nombres parcial o NULL
  021 C_NOMBRE_CORTADO       -> texto truncado por espacio en tarjeta
  022 C_NOMBRE_CARACTERES    -> tildes/n mal leidos
  023 C_CARGO_ILEGIBLE       -> cargo = NULL
  024 C_CARGO_ABREVIADO      -> "ASIST. FUNC. FISC." vs nombre completo
  025 C_DEPENDENCIA_ILEGIBLE -> dependencia = NULL
  026 C_DEPENDENCIA_DESCONOC -> codigo no esta en catalogo conocido
  027 C_REGIMEN_ILEGIBLE     -> regimen_laboral = NULL
  028 C_CAMPO_VACIO          -> algun campo no tiene texto impreso
```

---

## 8. TABLA 5: sec_meses_laterales (NUEVA V1)

```
Proposito: Cada indicador de mes impreso en el margen lateral derecho
           de la tarjeta. Indica que dias pertenecen a que mes.
           1 o 2 registros por cara (2 si el periodo cruza meses).
           Cara A normalmente tiene 2 (ej: ENERO arriba, DICIEMBRE abajo).
           Cara B normalmente tiene 1 (ej: solo ENERO).
Relacion:  0:N con caras
Volumen:   ~1,500,000 registros

COLUMNAS:
+---------+------------------+--------------+----------+----------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                          |
+---------+------------------+--------------+----------+----------------------------------+
| 1       | id               | UUID         | NO       | PK                               |
| 2       | cara_id          | UUID         | NO       | FK -> caras                      |
|         |                  |              |          |                                  |
| 3       | posicion         | INT          | NO       | 1=superior, 2=inferior           |
| 4       | mes_texto        | TEXT         | SI       | "ENERO" (lo que leyo el OCR)     |
| 5       | mes_numero       | INT          | SI       | 1 (derivado, null si ilegible)   |
| 6       | anio             | INT          | SI       | 2019 (derivado del periodo)      |
|         |                  |              |          |                                  |
|         | -- RANGO DIAS -- |              |          |                                  |
| 7       | dia_desde        | INT          | SI       | 16 (primer dia que cubre)        |
| 8       | dia_hasta        | INT          | SI       | 23 (ultimo dia que cubre)        |
|         |                  |              |          | NOTA: depende del mes real       |
|         |                  |              |          | feb=28, abr=30, etc.             |
|         |                  |              |          |                                  |
|         | -- CALIDAD --    |              |          |                                  |
| 9       | confianza        | FLOAT        | SI       | 0.0-1.0                          |
| 10      | estado           | ENUM         | NO       | estado_seccion                   |
| 11      | img_recorte      | TEXT         | SI       | recorte del texto lateral        |
| 12      | notas            | TEXT         | SI       |                                  |
| 13      | created_at       | TIMESTAMPTZ  | NO       |                                  |
| 14      | updated_at       | TIMESTAMPTZ  | NO       |                                  |
+---------+------------------+--------------+----------+----------------------------------+

INDICES:
  - PK: id
  - FK INDEX: cara_id
  - UNIQUE: (cara_id, posicion)
  - INDEX: mes_numero
  - INDEX: estado

CONSTRAINTS:
  - posicion IN (1, 2)
  - mes_numero BETWEEN 1 AND 12 OR mes_numero IS NULL
  - dia_desde BETWEEN 1 AND 31 OR dia_desde IS NULL
  - dia_hasta BETWEEN 1 AND 31 OR dia_hasta IS NULL
  - confianza BETWEEN 0.0 AND 1.0 OR confianza IS NULL

EDGE CASES:
  090 ML_ILEGIBLE          -> mes_texto = NULL, estado = ilegible
  091 ML_NO_MATCH_PERIODO  -> mes lateral dice "FEBRERO" pero periodo dice "ENERO"
  092 ML_AUSENTE           -> no se detecto texto lateral
  093 ML_UN_SOLO_MES       -> Cara B normal: solo 1 registro, posicion=1
  094 ML_DOS_MESES         -> Cara A normal: 2 registros
  095 ML_MES_CORTADO       -> texto parcial "ENE" en vez de "ENERO"

EJEMPLO:
  Tarjeta 24, Periodo "24 DIC 2018 -> 23 ENE 2019"

  Cara A -> 2 registros:
    {posicion:1, mes_texto:"ENERO",     mes_numero:1,  anio:2019, dia_desde:16, dia_hasta:23}
    {posicion:2, mes_texto:"DICIEMBRE", mes_numero:12, anio:2018, dia_desde:24, dia_hasta:31}

  Cara B -> 1 registro:
    {posicion:1, mes_texto:"ENERO", mes_numero:1, anio:2019, dia_desde:1, dia_hasta:15}
```

---

## 9. TABLA 6: sec_dias (Bloque D - nivel fila)

```
Proposito: Una fila por cada dia de asistencia.
           SIEMPRE se crean todas las filas pre-impresas:
             Cara A: 16 filas (dias 16-31)
             Cara B: 15 filas (dias 1-15)
           Incluso dias inexistentes (feb 30), vacios, o tapados.
Relacion:  1:N con caras (16 filas Cara A, 15 filas Cara B)
Volumen:   ~15,500,000 registros

COLUMNAS:
+---------+------------------+--------------+----------+----------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                          |
+---------+------------------+--------------+----------+----------------------------------+
| 1       | id               | UUID         | NO       | PK                               |
| 2       | cara_id          | UUID         | NO       | FK -> caras                      |
|         |                  |              |          |                                  |
| 3       | dia_numero       | INT          | NO       | 1-31                             |
| 4       | dia_mes          | TEXT         | SI       | "DICIEMBRE" (derivado de periodo)|
|         |                  |              |          | NULL si dia_inexistente          |
| 5       | dia_fecha        | DATE         | SI       | 2018-12-26 (derivado completo)   |
|         |                  |              |          | NULL si dia_inexistente          |
| 6       | dia_orden        | INT          | NO       | posicion visual en la tarjeta    |
|         |                  |              |          | (1=primera fila, 2=segunda...)   |
|         |                  |              |          |                                  |
| 7       | fila_estado      | ENUM         | NO       | estado_fila                (V1) |
|         |                  |              |          | con_datos / vacia /              |
|         |                  |              |          | dia_inexistente / vacaciones /   |
|         |                  |              |          | sello_tapado / ilegible_total /  |
|         |                  |              |          | tachada / feriado / no_laborable |
| 8       | fila_confianza   | FLOAT        | SI       | promedio de sus celdas           |
| 9       | fila_completa    | BOOLEAN      | SI       | todas las celdas tienen dato?    |
| 10      | img_fila         | TEXT         | SI       | recorte de la fila completa      |
|         |                  |              |          |                                  |
| 11      | created_at       | TIMESTAMPTZ  | NO       |                                  |
| 12      | updated_at       | TIMESTAMPTZ  | NO       |                            (V1) |
+---------+------------------+--------------+----------+----------------------------------+

INDICES:
  - PK: id
  - FK INDEX: cara_id
  - UNIQUE: (cara_id, dia_numero)
  - INDEX: dia_fecha
  - INDEX: fila_estado

CONSTRAINTS:
  - dia_numero BETWEEN 1 AND 31
  - dia_orden >= 1
  - fila_confianza BETWEEN 0.0 AND 1.0 OR fila_confianza IS NULL

EDGE CASES:
  030 D_DIA_NO_IMPRESO       -> dia_numero viene de posicion, no de OCR
  031 D_FILA_TACHADA         -> fila_estado = tachada
  032 D_FILA_TAPADA_SELLO    -> fila_estado = sello_tapado
  033 D_DATOS_FILA_EQUIVOCADA-> dato en fila incorrecta (humano escribio mal)
  034 D_FILA_EXTRA           -> alguien agrego una fila manuscrita
  035 D_MES_ASIGNACION_ERROR -> el mes calculado no coincide con lateral
  036 D_DIA_INEXISTENTE      -> feb 30, feb 31, meses 30 sin dia 31    (V1)
  037 D_DATO_EN_INEXISTENTE  -> alguien escribio en dia inexistente     (V1)

NOTA (V1):
  fila_estado es INDEPENDIENTE de las celdas individuales.
  Refleja la situacion visual dominante de la fila.
  Las celdas guardan el detalle atomico (cada una puede tener
  un estado diferente).
```

---

## 10. TABLA 7: sec_dia_celdas (Bloque D - nivel celda)

```
Proposito: LA TABLA MAS ATOMICA.
           1 fila por cada celda individual de cada dia.
           SIEMPRE 6 celdas por dia (4 horarios + 2 firmas).
           Se crean incluso para dias vacios, inexistentes o tapados.
           Aqui vive el VALOR FINAL aceptado despues de validacion.
Relacion:  1:N con sec_dias (SIEMPRE 6 por dia)
Volumen:   ~93,000,000 registros

COLUMNAS:
+---------+------------------+--------------+----------+----------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                          |
+---------+------------------+--------------+----------+----------------------------------+
| 1       | id               | UUID         | NO       | PK                               |
| 2       | dia_id           | UUID         | NO       | FK -> sec_dias                   |
|         |                  |              |          |                                  |
| 3       | campo            | ENUM         | NO       | tipo_campo_celda                 |
|         |                  |              |          | (manana_entrada, firma_salida..)|
| 4       | tipo_campo       | ENUM         | NO       | tipo_campo_categoria             |
|         |                  |              |          | (horario o firma)                |
|         |                  |              |          |                                  |
|         | -- VALOR FINAL --|              |          |                                  |
| 5       | valor_crudo      | TEXT         | SI       | "0749" (lo que se acepto)        |
| 6       | valor_limpio     | TIME         | SI       | 07:49 (solo si tipo=horario)     |
| 7       | firma_presente   | BOOLEAN      | SI       | true/false (solo si tipo=firma)  |
|         |                  |              |          |                                  |
|         | -- CONFIANZA --  |              |          |                                  |
| 8       | confianza        | FLOAT        | SI       | score final 0.0-1.0              |
| 9       | estado           | ENUM         | NO       | estado_celda                     |
| 10      | img_recorte      | TEXT         | SI       | recorte de esta celda            |
|         |                  |              |          |                                  |
|         | -- VALIDACION -- |              |          |                                  |
| 11      | fuera_rango      | BOOLEAN      | NO       | default false                    |
| 12      | motor_final      | TEXT         | SI       | que motor dio el valor aceptado  |
| 13      | metodo_decision  | TEXT         | SI       | "coincidencia" / "mayoria" /     |
|         |                  |              |          | "mayor_confianza" / "humano"     |
| 14      | fue_corregido    | BOOLEAN      | NO       | default false                    |
|         |                  |              |          |                                  |
| 15      | created_at       | TIMESTAMPTZ  | NO       |                                  |
| 16      | updated_at       | TIMESTAMPTZ  | NO       |                                  |
+---------+------------------+--------------+----------+----------------------------------+

INDICES:
  - PK: id
  - FK INDEX: dia_id
  - UNIQUE: (dia_id, campo)
  - INDEX: estado
  - INDEX: confianza
  - INDEX: fue_corregido WHERE fue_corregido = true
  - INDEX: fuera_rango WHERE fuera_rango = true

CONSTRAINTS:
  - confianza BETWEEN 0.0 AND 1.0 OR confianza IS NULL
  - CHECK: si tipo_campo='horario' -> firma_presente IS NULL
  - CHECK: si tipo_campo='firma' -> valor_limpio IS NULL

EDGE CASES (nivel celda):
  040 D_CELDA_ILEGIBLE         -> estado=ilegible, valor_crudo=NULL
  041 D_HORA_FUERA_RANGO       -> fuera_rango=true
  042 D_HORA_IMPOSIBLE         -> minutos>59 o hora>23
  043 D_FORMATO_INCONSISTENTE  -> "8:00" vs "08:00" vs "0800"
  044 D_CONFUSION_0_8          -> OCR confunde 0 con 8
  045 D_CONFUSION_1_7          -> OCR confunde 1 con 7
  046 D_CONFUSION_01_13        -> "01:xx" leido como "13:xx" o viceversa
  047 D_ENTRADA_MAYOR_SALIDA   -> entrada 14:00, salida 08:00
  048 D_MANANA_SAL_GT_TARDE    -> manana salida > tarde entrada
  049 D_DATO_FUERA_CELDA       -> dato escrito en columna equivocada
  050 D_TACHON_CORRECCION      -> 2 valores superpuestos
  051 D_DOBLE_ESCRITURA        -> estado=doble_escritura
  052 D_FIRMA_INVADE_HORARIO   -> firma grande tapa celda de hora
  053 D_MANCHA_TINTA           -> mancha cubre el dato
  054 D_SELLO_RELOJ_VS_MANUS   -> detectar si es sello o manuscrito
  055 D_FIRMA_AUSENTE_CON_HR   -> hay horario pero no firma
  056 D_FIRMA_PRESENTE_SIN_HR  -> hay firma pero no horario
  057 D_HORARIO_ATIPICO_EMPL   -> 08:00 siempre pero hoy dice 03:00
  058 D_MOTORES_NO_COINCIDEN   -> motor1 != motor2
  059 D_TODOS_MOTORES_BAJA_CF  -> todos con confianza < 0.50

NOTA (V1):
  Las firmas son garabatos/rubricas, NO texto.
  Se detectan por analisis de imagen (hay tinta en la celda?),
  NO por OCR de texto. El motor en ocr_pasadas seria
  "detector_firma" con confianza de deteccion.
```

---

## 11. TABLA 8: ocr_pasadas

```
Proposito: Guarda CADA resultado de CADA motor OCR por CADA celda.
           Permite validacion cruzada y trazabilidad completa.
           Si se reprocesa, se agrega nueva pasada sin borrar las anteriores.
           Tambien se crean para celdas vacias (confirma que se proceso).
Relacion:  1:N con sec_dia_celdas
Volumen:   ~280,000,000 registros (93M celdas x 2-3 motores)

COLUMNAS:
+---------+------------------+--------------+----------+----------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                          |
+---------+------------------+--------------+----------+----------------------------------+
| 1       | id               | UUID         | NO       | PK                               |
| 2       | celda_id         | UUID         | NO       | FK -> sec_dia_celdas             |
|         |                  |              |          |                                  |
| 3       | motor            | TEXT         | NO       | "paddle"/"tesseract"/"azure"/    |
|         |                  |              |          | "detector_firma"                 |
| 4       | motor_version    | TEXT         | SI       | "v2.7.0"                         |
| 5       | pasada_num       | INT          | NO       | 1, 2, 3...                       |
|         |                  |              |          |                                  |
| 6       | valor_crudo      | TEXT         | SI       | lo que leyo este motor           |
| 7       | valor_interpret  | TIME         | SI       | interpretacion normalizada       |
| 8       | confianza        | FLOAT        | SI       | score del motor 0.0-1.0          |
|         |                  |              |          |                                  |
| 9       | bbox_x1          | INT          | SI       | coordenada bounding box          |
| 10      | bbox_y1          | INT          | SI       |                                  |
| 11      | bbox_x2          | INT          | SI       |                                  |
| 12      | bbox_y2          | INT          | SI       |                                  |
|         |                  |              |          |                                  |
| 13      | tiempo_ms        | INT          | SI       | cuanto tardo el OCR en esta celda|
| 14      | parametros       | JSONB        | SI       | config usada (idioma, threshold) |
| 15      | error            | TEXT         | SI       | si el motor fallo, que error     |
|         |                  |              |          |                                  |
| 16      | created_at       | TIMESTAMPTZ  | NO       |                                  |
+---------+------------------+--------------+----------+----------------------------------+

INDICES:
  - PK: id
  - FK INDEX: celda_id
  - UNIQUE: (celda_id, motor, pasada_num)
  - INDEX: motor
  - INDEX: confianza

CONSTRAINTS:
  - pasada_num >= 1
  - confianza BETWEEN 0.0 AND 1.0 OR confianza IS NULL
```

---

## 12. TABLA 9: sec_footer_campos (Bloque F — REFACTORIZADA V1)

```
Proposito: Cada campo individual del footer de la tarjeta.
           Reemplaza la tabla sec_footer de V0 que tenia 14 columnas
           hardcodeadas para 3 campos identicos.
           Ahora cada campo (vacaciones, LCGH, LSGH, firma responsable)
           es un registro independiente con su propio estado y recorte.
Relacion:  0:N con caras (0-4 registros por cara)
Volumen:   ~2,500,000 registros

COLUMNAS:
+---------+------------------+--------------+----------+----------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                          |
+---------+------------------+--------------+----------+----------------------------------+
| 1       | id               | UUID         | NO       | PK                               |
| 2       | cara_id          | UUID         | NO       | FK -> caras                      |
| 3       | campo            | ENUM         | NO       | tipo_campo_footer                |
|         |                  |              |          | (vacaciones/lcgh/lsgh/           |
|         |                  |              |          |  firma_responsable)              |
|         |                  |              |          |                                  |
| 4       | valor_raw        | TEXT         | SI       | "24/01-01-19" crudo              |
| 5       | fecha_desde      | DATE         | SI       | interpretado                     |
| 6       | fecha_hasta      | DATE         | SI       | interpretado                     |
| 7       | dias             | INT          | SI       | cantidad de dias                 |
| 8       | firma_presente   | BOOLEAN      | SI       | solo para firma_responsable      |
|         |                  |              |          |                                  |
| 9       | confianza        | FLOAT        | SI       | 0.0-1.0                          |
| 10      | estado           | ENUM         | NO       | estado_seccion                   |
| 11      | img_recorte      | TEXT         | SI       | recorte de esta celda del footer |
| 12      | notas            | TEXT         | SI       |                                  |
| 13      | created_at       | TIMESTAMPTZ  | NO       |                                  |
| 14      | updated_at       | TIMESTAMPTZ  | NO       |                                  |
+---------+------------------+--------------+----------+----------------------------------+

INDICES:
  - PK: id
  - FK INDEX: cara_id
  - UNIQUE: (cara_id, campo)
  - INDEX: estado

CONSTRAINTS:
  - confianza BETWEEN 0.0 AND 1.0 OR confianza IS NULL

EDGE CASES:
  060 F_VAC_ILEGIBLE         -> valor_raw tiene algo pero no se lee
  061 F_VAC_FORMATO_RARO     -> "24/01-01-19" vs "01-01-2019" vs "1 ene"
  062 F_VAC_NO_MATCH_SELLO   -> footer dice vacaciones pero no hay sello
  063 F_VAC_CAMPO_EQUIVOCADO -> escribieron vacaciones en campo LCGH
  064 F_LCGH_ILEGIBLE
  065 F_LSGH_ILEGIBLE
  066 F_FIRMA_RESP_AUSENTE   -> no hay firma del responsable           (V1)
  067 F_FIRMA_RESP_ILEGIBLE  -> hay mancha pero no se distingue firma  (V1)
```

---

## 13. TABLA 10: sec_sellos (Bloque G)

```
Proposito: Sellos superpuestos sobre la tabla (VACACIONES, etc.)
           Pueden cubrir multiples filas. Detalle fino en sello_dias.
Relacion:  0:N con caras (puede haber 0, 1 o mas sellos)
Volumen:   ~400,000 registros

COLUMNAS:
+---------+------------------+--------------+----------+----------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                          |
+---------+------------------+--------------+----------+----------------------------------+
| 1       | id               | UUID         | NO       | PK                               |
| 2       | cara_id          | UUID         | NO       | FK -> caras                      |
|         |                  |              |          |                                  |
| 3       | sello_texto      | TEXT         | SI       | "VACACIONES"                     |
| 4       | sello_tipo       | ENUM         | SI       | tipo_sello                       |
| 5       | sello_color      | TEXT         | SI       | "rojo" / "azul" / "negro"        |
| 6       | sello_angulo     | FLOAT        | SI       | grados de rotacion               |
|         |                  |              |          |                                  |
| 7       | dia_desde        | INT          | SI       | primera fila que cubre (aprox)   |
| 8       | dia_hasta        | INT          | SI       | ultima fila que cubre (aprox)    |
| 9       | cubre_total      | BOOLEAN      | SI       | cubre toda la tabla?             |
|         |                  |              |          |                                  |
|         | -- BBOX --       |              |          |                            (V1) |
| 10      | bbox_x1          | INT          | SI       | coordenada en imagen             |
| 11      | bbox_y1          | INT          | SI       |                                  |
| 12      | bbox_x2          | INT          | SI       |                                  |
| 13      | bbox_y2          | INT          | SI       |                                  |
|         |                  |              |          |                                  |
| 14      | confianza        | FLOAT        | SI       | 0.0-1.0                          |
| 15      | img_recorte      | TEXT         | SI       |                                  |
| 16      | notas            | TEXT         | SI       |                                  |
| 17      | created_at       | TIMESTAMPTZ  | NO       |                                  |
| 18      | updated_at       | TIMESTAMPTZ  | NO       |                            (V1) |
+---------+------------------+--------------+----------+----------------------------------+

EDGE CASES:
  070 G_SELLO_BORROSO          -> sello_texto = NULL, confianza baja
  071 G_SELLO_PARCIAL          -> dia_desde/hasta no cubre bien
  072 G_SELLO_SOBRE_DATOS      -> hay horarios debajo del sello
  073 G_SELLOS_SUPERPUESTOS    -> 2 sellos encimados
  074 G_SELLO_COLOR_PERDIDO    -> escaner B/N no capto el color
  075 G_SELLO_MAL_POSICIONADO  -> cubre filas que no deberia
  076 G_SELLO_DESCONOCIDO      -> texto no reconocido
```

---

## 14. TABLA 11: sello_dias (NUEVA V1)

```
Proposito: Relacion M:N entre sellos y dias que cubren.
           Un sello puede cubrir N dias. Un dia puede tener N sellos.
           Detalla si la cobertura es total o parcial y que celdas afecta.
Relacion:  M:N entre sec_sellos y sec_dias
Volumen:   ~2,000,000 registros

COLUMNAS:
+---------+------------------+--------------+----------+----------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                          |
+---------+------------------+--------------+----------+----------------------------------+
| 1       | id               | UUID         | NO       | PK                               |
| 2       | sello_id         | UUID         | NO       | FK -> sec_sellos                 |
| 3       | dia_id           | UUID         | NO       | FK -> sec_dias                   |
| 4       | cobertura        | ENUM         | NO       | cobertura_sello (total/parcial)  |
| 5       | celdas_afectadas | TEXT[]       | SI       | {"manana_entrada","manana_salida"}|
|         |                  |              |          | NULL si cobertura=total          |
| 6       | created_at       | TIMESTAMPTZ  | NO       |                                  |
+---------+------------------+--------------+----------+----------------------------------+

INDICES:
  - PK: id
  - UNIQUE: (sello_id, dia_id)
  - FK INDEX: sello_id
  - FK INDEX: dia_id
```

---

## 15. TABLA 12: sec_anotaciones (Bloque H)

```
Proposito: Notas manuscritas fuera de los campos normales.
Relacion:  0:N con caras
Volumen:   ~100,000 registros

COLUMNAS:
+---------+------------------+--------------+----------+----------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                          |
+---------+------------------+--------------+----------+----------------------------------+
| 1       | id               | UUID         | NO       | PK                               |
| 2       | cara_id          | UUID         | NO       | FK -> caras                      |
|         |                  |              |          |                                  |
| 3       | ubicacion        | ENUM         | NO       | ubicacion_anotacion              |
| 4       | texto            | TEXT         | SI       | "permiso 2hrs"                   |
| 5       | legible          | BOOLEAN      | NO       |                                  |
| 6       | dia_referencia   | INT          | SI       | a que dia se refiere (nullable)  |
| 7       | confianza        | FLOAT        | SI       | 0.0-1.0                          |
|         |                  |              |          |                                  |
|         | -- BBOX --       |              |          |                            (V1) |
| 8       | bbox_x1          | INT          | SI       | coordenada en imagen             |
| 9       | bbox_y1          | INT          | SI       |                                  |
| 10      | bbox_x2          | INT          | SI       |                                  |
| 11      | bbox_y2          | INT          | SI       |                                  |
|         |                  |              |          |                                  |
| 12      | img_recorte      | TEXT         | SI       |                                  |
| 13      | created_at       | TIMESTAMPTZ  | NO       |                                  |
| 14      | updated_at       | TIMESTAMPTZ  | NO       |                            (V1) |
+---------+------------------+--------------+----------+----------------------------------+

EDGE CASES:
  080 H_ANOT_ILEGIBLE          -> legible=false, texto=NULL
  081 H_ANOT_CONTRADICE_DATOS  -> nota dice algo contrario a la tabla
  082 H_ANOT_ABREVIATURA_DESC  -> abreviatura no reconocida
```

---

## 16. TABLA 13: revisiones (MEJORADA V1)

```
Proposito: Cada correccion o confirmacion humana.
           Ahora es POLIMORFICA: puede apuntar a una celda
           O a cualquier seccion (empleado, periodo, identificacion, etc.)
           Trazabilidad completa de quien cambio que.
Relacion:  1:N con cualquier seccion
Volumen:   ~5,000,000 registros

COLUMNAS:
+---------+------------------+--------------+----------+----------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                          |
+---------+------------------+--------------+----------+----------------------------------+
| 1       | id               | UUID         | NO       | PK                               |
|         |                  |              |          |                                  |
|         | -- DESTINO --    |              |          | Al menos 1 debe ser NOT NULL     |
| 2       | celda_id         | UUID         | SI       | FK -> sec_dia_celdas       (V1) |
| 3       | cara_id          | UUID         | SI       | FK -> caras                (V1) |
| 4       | seccion_tipo     | TEXT         | SI       | "identificacion"/"periodo"/      |
|         |                  |              |          | "empleado"/"footer"/"mes_lateral"|
| 5       | seccion_id       | UUID         | SI       | ID del registro de la seccion    |
|         |                  |              |          |                                  |
|         | -- CAMBIO --     |              |          |                                  |
| 6       | campo_modificado | TEXT         | SI       | "tarjeta_numero"/"cargo"/etc     |
| 7       | valor_antes      | TEXT         | SI       | lo que habia                     |
| 8       | valor_despues    | TEXT         | SI       | lo que puso el humano            |
| 9       | tipo             | ENUM         | NO       | tipo_revision                    |
| 10      | motivo           | TEXT         | SI       | "confusion 01/13"                |
| 11      | revisor          | TEXT         | NO       | quien reviso                     |
| 12      | tiempo_seg       | INT          | SI       | cuanto tardo                     |
| 13      | created_at       | TIMESTAMPTZ  | NO       |                                  |
+---------+------------------+--------------+----------+----------------------------------+

INDICES:
  - PK: id
  - FK INDEX: celda_id
  - FK INDEX: cara_id
  - INDEX: revisor
  - INDEX: tipo
  - INDEX: created_at

CONSTRAINTS:
  - CHECK: celda_id IS NOT NULL OR seccion_id IS NOT NULL
```

---

## 17. TABLA 14: catalogo_incidencias

```
Proposito: CATALOGO FIJO de todos los tipos de problemas posibles.
           Se llena 1 vez. No crece con los datos.
Relacion:  Referencia para incidencias
Volumen:   ~130 registros (fijo)

COLUMNAS:
+---------+------------------+--------------+----------+----------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                          |
+---------+------------------+--------------+----------+----------------------------------+
| 1       | id               | SERIAL       | NO       | PK                               |
| 2       | codigo           | TEXT         | NO       | UNIQUE, "A_NUM_ILEGIBLE"         |
| 3       | seccion          | ENUM         | NO       | seccion_incidencia               |
| 4       | categoria        | ENUM         | NO       | categoria_incidencia             |
| 5       | severidad        | ENUM         | NO       | severidad_incidencia             |
| 6       | titulo           | TEXT         | NO       | "Numero de tarjeta ilegible"     |
| 7       | descripcion      | TEXT         | SI       | explicacion detallada            |
| 8       | accion_sugerida  | ENUM         | NO       | accion_incidencia                |
| 9       | auto_detectable  | BOOLEAN      | NO       | se puede detectar por regla?     |
| 10      | activo           | BOOLEAN      | NO       | default true                     |
+---------+------------------+--------------+----------+----------------------------------+
```

---

## 18. TABLA 15: reglas_validacion

```
Proposito: Reglas que detectan incidencias automaticamente.
           Se pueden activar/desactivar, ajustar thresholds.
Relacion:  FK -> catalogo_incidencias
Volumen:   ~50 registros (fijo)

COLUMNAS:
+---------+------------------+--------------+----------+----------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                          |
+---------+------------------+--------------+----------+----------------------------------+
| 1       | id               | SERIAL       | NO       | PK                               |
| 2       | catalogo_id      | INT          | NO       | FK -> catalogo_incidencias       |
| 3       | nombre           | TEXT         | NO       | "Manana entrada en rango"        |
| 4       | seccion          | ENUM         | NO       | seccion_incidencia               |
| 5       | campo            | TEXT         | SI       | "manana_entrada" (null=toda secc)|
|         |                  |              |          |                                  |
| 6       | tipo_regla       | ENUM         | NO       | tipo_regla                       |
| 7       | parametros       | JSONB        | NO       | {"min":"06:00","max":"10:00"}     |
| 8       | puede_auto_corr  | BOOLEAN      | NO       | default false                    |
| 9       | auto_correccion  | JSONB        | SI       | {"patron":"^01:","reemplazo":"13:"}|
|         |                  |              |          |                                  |
| 10      | activa           | BOOLEAN      | NO       | default true                     |
| 11      | threshold        | FLOAT        | SI       | umbral de confianza para disparar|
| 12      | prioridad_gen    | INT          | SI       | prioridad que genera             |
| 13      | created_at       | TIMESTAMPTZ  | NO       |                                  |
+---------+------------------+--------------+----------+----------------------------------+
```

---

## 19. TABLA 16: incidencias (MEJORADA V1)

```
Proposito: CADA problema detectado en CADA cara/celda/sello/anotacion.
           Sistema unificado tipo "tickets".
           Puede referenciar CUALQUIER seccion (FKs nullables).
Relacion:  FK multi
Volumen:   ~15,000,000 registros

COLUMNAS:
+---------+------------------+--------------+----------+----------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                          |
+---------+------------------+--------------+----------+----------------------------------+
| 1       | id               | UUID         | NO       | PK                               |
| 2       | catalogo_id      | INT          | NO       | FK -> catalogo_incidencias       |
|         |                  |              |          |                                  |
|         | -- DONDE --      |              |          | (pueden coexistir varios)        |
| 3       | documento_id     | UUID         | SI       | FK -> documentos                 |
| 4       | cara_id          | UUID         | SI       | FK -> caras                      |
| 5       | dia_id           | UUID         | SI       | FK -> sec_dias                   |
| 6       | celda_id         | UUID         | SI       | FK -> sec_dia_celdas             |
| 7       | sello_id         | UUID         | SI       | FK -> sec_sellos                 |
| 8       | anotacion_id     | UUID         | SI       | FK -> sec_anotaciones      (V1) |
| 9       | mes_lateral_id   | UUID         | SI       | FK -> sec_meses_laterales  (V1) |
| 10      | footer_campo_id  | UUID         | SI       | FK -> sec_footer_campos    (V1) |
|         |                  |              |          |                                  |
|         | -- DETALLE --    |              |          |                                  |
| 11      | descripcion      | TEXT         | SI       | "OCR leyo 01:04, esperado 13:04"|
| 12      | valor_detectado  | TEXT         | SI       | "01:04"                          |
| 13      | valor_esperado   | TEXT         | SI       | "13:04"                          |
| 14      | confianza_detec  | FLOAT        | SI       | que tan segura es la deteccion   |
| 15      | contexto         | JSONB        | SI       | datos extra relevantes           |
|         |                  |              |          |                                  |
|         | -- ESTADO --     |              |          |                                  |
| 16      | estado           | ENUM         | NO       | estado_incidencia                |
| 17      | prioridad        | INT          | NO       | 1=urgente, 5=baja                |
| 18      | asignado_a       | TEXT         | SI       | revisor asignado                 |
|         |                  |              |          |                                  |
|         | -- ORIGEN --     |              |          |                                  |
| 19      | detectada_por    | ENUM         | NO       | detectada_por                    |
| 20      | regla_id         | INT          | SI       | FK -> reglas_validacion          |
|         |                  |              |          |                                  |
| 21      | created_at       | TIMESTAMPTZ  | NO       |                                  |
| 22      | updated_at       | TIMESTAMPTZ  | NO       |                                  |
+---------+------------------+--------------+----------+----------------------------------+

INDICES:
  - PK: id
  - FK INDEX: catalogo_id, cara_id, celda_id, dia_id, sello_id,
              documento_id, anotacion_id, mes_lateral_id, footer_campo_id
  - INDEX: estado
  - INDEX: prioridad
  - INDEX: asignado_a
  - INDEX: created_at
  - INDEX: (estado, prioridad)
```

---

## 20. TABLA 17: resoluciones

```
Proposito: Como se resolvio cada incidencia.
           1:N con incidencias (una incidencia puede reabrirse y
           tener multiples resoluciones en el historial).
Relacion:  1:N con incidencias                                    (V1: era 1:1)
Volumen:   ~15,000,000 registros

COLUMNAS:
+---------+------------------+--------------+----------+----------------------------------+
| #       | Columna          | Tipo         | Nullable | Detalle                          |
+---------+------------------+--------------+----------+----------------------------------+
| 1       | id               | UUID         | NO       | PK                               |
| 2       | incidencia_id    | UUID         | NO       | FK -> incidencias          (V1) |
|         |                  |              |          | (ya NO es UNIQUE, permite 1:N)   |
|         |                  |              |          |                                  |
| 3       | tipo_resolucion  | ENUM         | NO       | tipo_resolucion                  |
| 4       | valor_anterior   | TEXT         | SI       | lo que habia antes               |
| 5       | valor_nuevo      | TEXT         | SI       | lo que quedo despues             |
| 6       | resuelto_por     | TEXT         | NO       | "sistema" / "juan.perez"         |
| 7       | metodo           | TEXT         | SI       | "regla_01_13" / "manual"         |
| 8       | tiempo_seg       | INT          | SI       | cuanto tardo el humano           |
| 9       | comentario       | TEXT         | SI       | observacion del revisor          |
| 10      | created_at       | TIMESTAMPTZ  | NO       |                                  |
+---------+------------------+--------------+----------+----------------------------------+

INDICES:
  - PK: id
  - FK INDEX: incidencia_id
  - INDEX: resuelto_por
  - INDEX: created_at
```

---

## 21. VISTA: v_tarjetas_completas

```
Proposito: Une Cara A + Cara B en una sola "tarjeta logica"
           para consultas rapidas y dashboard.

SELECT:
  - tarjeta_numero   (de sec_identificacion)
  - empleado         (de sec_empleado)
  - periodo          (de sec_periodo)
  - cara_a_id        (nullable si falta)
  - cara_b_id        (nullable si falta)
  - ambas_presentes  (BOOLEAN)
  - datos_coinciden   (nombre, cargo, periodo iguales en ambas caras?)
  - total_celdas
  - celdas_ok
  - celdas_vacias
  - celdas_ilegibles
  - celdas_corregidas
  - dias_inexistentes
  - incidencias_abiertas
  - confianza_promedio
```

---

## 22. ORDEN DE CREACION SQL

```
Paso 1:  Crear ENUMs (22 tipos)
Paso 2:  Crear extension uuid-ossp
Paso 3:  documentos
Paso 4:  caras (FK -> documentos)
Paso 5:  sec_identificacion (FK -> caras)
Paso 6:  sec_periodo (FK -> caras)
Paso 7:  sec_empleado (FK -> caras)
Paso 8:  sec_meses_laterales (FK -> caras)                    ← NUEVO
Paso 9:  sec_dias (FK -> caras)
Paso 10: sec_dia_celdas (FK -> sec_dias)
Paso 11: ocr_pasadas (FK -> sec_dia_celdas)
Paso 12: sec_footer_campos (FK -> caras)                      ← RENOMBRADA
Paso 13: sec_sellos (FK -> caras)
Paso 14: sello_dias (FK -> sec_sellos, sec_dias)              ← NUEVO
Paso 15: sec_anotaciones (FK -> caras)
Paso 16: revisiones (FK -> sec_dia_celdas, caras)             ← MEJORADA
Paso 17: catalogo_incidencias (sin FK)
Paso 18: reglas_validacion (FK -> catalogo_incidencias)
Paso 19: incidencias (FK multi)
Paso 20: resoluciones (FK -> incidencias)
Paso 21: ALTER caras ADD FK cara_pareja_id (self-reference)
Paso 22: Crear vista v_tarjetas_completas
Paso 23: INSERT catalogo_incidencias (~130 registros)
Paso 24: INSERT reglas_validacion (~50 registros)
```

---

## 23. ESTIMACION DE VOLUMEN

```
+------+-----------------------+------------------+--------------+
|  #   | TABLA                 | REGISTROS        | TAMANO EST.  |
+------+-----------------------+------------------+--------------+
|  0   | documentos            | ~20,000          | ~5 MB        |
|  1   | caras                 | 1,000,000        | ~500 MB      |
|  2   | sec_identificacion    | 1,000,000        | ~200 MB      |
|  3   | sec_periodo           | 1,000,000        | ~350 MB      |
|  4   | sec_empleado          | 1,000,000        | ~500 MB      |
|  5   | sec_meses_laterales   | ~1,500,000       | ~200 MB      | ← NUEVO
|  6   | sec_dias              | ~15,500,000      | ~3 GB        |
|  7   | sec_dia_celdas        | ~93,000,000      | ~20 GB       |
|  8   | ocr_pasadas           | ~280,000,000     | ~35 GB       |
|  9   | sec_footer_campos     | ~2,500,000       | ~400 MB      | ← REFACTORIZADA
| 10   | sec_sellos            | ~400,000         | ~80 MB       |
| 11   | sello_dias            | ~2,000,000       | ~200 MB      | ← NUEVO
| 12   | sec_anotaciones       | ~100,000         | ~20 MB       |
| 13   | revisiones            | ~5,000,000       | ~1.2 GB      |
| 14   | catalogo_incidencias  | ~130             | <1 MB        |
| 15   | reglas_validacion     | ~50              | <1 MB        |
| 16   | incidencias           | ~15,000,000      | ~6 GB        |
| 17   | resoluciones          | ~15,000,000      | ~4 GB        |
+------+-----------------------+------------------+--------------+
|      | TOTAL BD              | ~433,000,000     | ~72 GB       |
|      | IMAGENES              |                  | ~3.5 TB      |
+------+-----------------------+------------------+--------------+

POR TARJETA (1 tarjeta = 2 caras):
  - caras: 2
  - sec_identificacion: 2
  - sec_periodo: 2
  - sec_empleado: 2
  - sec_meses_laterales: 3 (2 cara A + 1 cara B promedio)
  - sec_dias: 31 (16 + 15)
  - sec_dia_celdas: 186 (31 x 6)
  - ocr_pasadas: ~558 (186 x 3 motores)
  - sec_footer_campos: ~7 (3-4 por cara)
  - sec_sellos: ~0.8 promedio
  - sello_dias: ~4 promedio
  - sec_anotaciones: ~0.2 promedio
  - TOTAL POR TARJETA: ~800 registros
```

---

## 24. RESUMEN DE TABLAS V1

```
TABLAS DE DATOS (de la tarjeta):
  0. documentos            — PDF original
  1. caras                 — pagina escaneada
  2. sec_identificacion    — N tarjeta + RAMS
  3. sec_periodo           — ano + rango fechas
  4. sec_empleado          — nombre, cargo, dependencia, regimen
  5. sec_meses_laterales   — mes(es) impresos en margen derecho    ← NUEVO
  6. sec_dias              — 1 fila por dia (SIEMPRE 16+15=31)
  7. sec_dia_celdas        — 1 celda por campo (SIEMPRE 6 por dia)
  8. ocr_pasadas           — resultado de cada motor por celda
  9. sec_footer_campos     — vacaciones/LCGH/LSGH/firma resp.      ← REFACTORIZADA
 10. sec_sellos            — sellos superpuestos
 11. sello_dias            — que dias cubre cada sello (M:N)       ← NUEVO
 12. sec_anotaciones       — notas manuscritas

TABLAS DE GESTION:
 13. revisiones            — correcciones humanas (polimorfica)
 14. catalogo_incidencias  — catalogo fijo de problemas
 15. reglas_validacion     — reglas automaticas
 16. incidencias           — tickets de problemas detectados
 17. resoluciones          — como se resolvio cada incidencia

TOTAL: 18 tablas + 1 vista + 22 ENUMs
```
