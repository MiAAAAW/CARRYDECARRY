# PLAN DE BASE DE DATOS — OCR PROYECT
## Ministerio Público / Fiscalía de la Nación / Distrito Fiscal Puno

---

## 1. CONTEXTO

- 1,000,000+ hojas escaneadas en PDFs
- Tarjetas de asistencia laboral (control de entrada/salida)
- Cada tarjeta = 2 caras (Cara A: días 16-31, Cara B: días 1-15)
- Todo es imagen escaneada, datos manuscritos + sellos
- Se requiere OCR multi-motor con validación cruzada
- Se requiere revisión humana de casos ilegibles
- Se requiere digital twin (imagen + datos lado a lado)
- Se requiere trazabilidad completa de cada dato extraído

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
  (A = días 16-31, B = días 1-15)

estado_seccion:
  pendiente | ok | parcial | ilegible | incoherente | corregido

estado_celda:
  con_dato | vacio | ilegible | tapado_sello | tachado |
  fuera_celda | corregido | doble_escritura

tipo_campo_celda:
  manana_entrada | manana_salida | tarde_entrada | tarde_salida |
  firma_entrada | firma_salida

tipo_campo_categoria:
  horario | firma

estado_firma:
  presente | ausente | indeterminado

tipo_sello:
  vacaciones | licencia | falta | anulado | permiso | otro

ubicacion_anotacion:
  margen_superior | margen_inferior | margen_derecho | margen_izquierdo |
  sobre_tabla | entre_filas | sobre_header | sobre_footer | reverso

seccion_incidencia:
  identificacion | periodo | empleado | dia | celda | footer |
  sello | anotacion | imagen | global | cruce_caras | cruce_periodos |
  procesamiento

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
```

---

## 3. TABLA 0: documentos

```
Propósito: Registra cada PDF físico que ingresa al sistema.
           Evita reprocesar duplicados con hash SHA256.
Relación:  RAÍZ del modelo. Todo parte de aquí.
Volumen:   ~20,000 registros

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                      │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────┤
│ 1 │ id               │ UUID         │ NO       │ PK, gen automática           │
│ 2 │ archivo_nombre   │ TEXT         │ NO       │ nombre original del archivo   │
│ 3 │ archivo_hash     │ TEXT         │ NO       │ SHA256, UNIQUE               │
│ 4 │ archivo_size     │ BIGINT       │ NO       │ tamaño en bytes              │
│ 5 │ archivo_ruta     │ TEXT         │ NO       │ ruta completa en disco/S3    │
│ 6 │ total_paginas    │ INT          │ SÍ       │ se llena después de procesar │
│ 7 │ estado           │ ENUM         │ NO       │ estado_documento             │
│ 8 │ error_detalle    │ TEXT         │ SÍ       │ si estado=error, qué pasó   │
│ 9 │ lote             │ TEXT         │ SÍ       │ identificador de lote/batch  │
│10 │ origen           │ TEXT         │ SÍ       │ "scanner_oficina_puno", etc  │
│11 │ created_at       │ TIMESTAMPTZ  │ NO       │ default NOW()                │
│12 │ updated_at       │ TIMESTAMPTZ  │ NO       │ default NOW()                │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────┘

ÍNDICES:
  - PK: id
  - UNIQUE: archivo_hash
  - INDEX: estado (para filtrar pendientes)
  - INDEX: lote (para buscar por batch)
  - INDEX: created_at (para ordenar cronológicamente)

CONSTRAINTS:
  - archivo_size > 0
  - total_paginas > 0 OR total_paginas IS NULL
```

---

## 4. TABLA 1: caras

```
Propósito: Cada página escaneada del PDF = 1 cara de tarjeta.
           Es el CONTENEDOR central. No tiene datos de negocio,
           solo metadata de imagen y estado general.
Relación:  FK → documentos (1 documento tiene N caras)
Volumen:   ~1,000,000 registros

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                          │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────────┤
│ 1 │ id               │ UUID         │ NO       │ PK                               │
│ 2 │ documento_id     │ UUID         │ NO       │ FK → documentos                  │
│ 3 │ pagina_pdf       │ INT          │ NO       │ Nº de página (1-based)           │
│ 4 │ tipo_cara        │ ENUM         │ SÍ       │ A/B (null si no se detectó aún) │
│ 5 │ es_tarjeta       │ BOOLEAN      │ SÍ       │ false si es portada/blanco/otro  │
│   │                  │              │          │                                  │
│   │ ── IMAGEN ────── │              │          │                                  │
│ 6 │ img_original     │ TEXT         │ NO       │ ruta PNG original extraída       │
│ 7 │ img_preprocesada │ TEXT         │ SÍ       │ ruta después de deskew/binar     │
│ 8 │ img_dpi          │ INT          │ NO       │ 200 por defecto                  │
│ 9 │ img_ancho_px     │ INT          │ NO       │ píxeles                          │
│10 │ img_alto_px      │ INT          │ NO       │ píxeles                          │
│11 │ img_angulo_corr  │ FLOAT        │ SÍ       │ grados corregidos en deskew      │
│12 │ img_calidad      │ FLOAT        │ SÍ       │ score 0.0-1.0 calidad de imagen  │
│   │                  │              │          │                                  │
│   │ ── ESTADO ────── │              │          │                                  │
│13 │ estado           │ ENUM         │ NO       │ estado_cara                      │
│14 │ confianza_gral   │ FLOAT        │ SÍ       │ promedio de todas las secciones  │
│15 │ requiere_revision│ BOOLEAN      │ NO       │ default false                    │
│16 │ prioridad_rev    │ INT          │ SÍ       │ 1-5 (1=más urgente)             │
│   │                  │              │          │                                  │
│   │ ── PAREJA ────── │              │          │                                  │
│17 │ cara_pareja_id   │ UUID         │ SÍ       │ FK → caras (la otra cara)        │
│18 │ pareja_validada  │ BOOLEAN      │ NO       │ default false                    │
│   │                  │              │          │                                  │
│19 │ created_at       │ TIMESTAMPTZ  │ NO       │                                  │
│20 │ updated_at       │ TIMESTAMPTZ  │ NO       │                                  │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────────┘

ÍNDICES:
  - PK: id
  - FK INDEX: documento_id
  - UNIQUE: (documento_id, pagina_pdf)  → no repetir página
  - INDEX: estado
  - INDEX: requiere_revision WHERE requiere_revision = true
  - INDEX: cara_pareja_id
  - INDEX: tipo_cara
  - INDEX: confianza_gral (para encontrar las peores)

CONSTRAINTS:
  - pagina_pdf >= 1
  - img_dpi > 0
  - img_ancho_px > 0
  - img_alto_px > 0
  - img_calidad BETWEEN 0.0 AND 1.0 OR img_calidad IS NULL
  - confianza_gral BETWEEN 0.0 AND 1.0 OR confianza_gral IS NULL
  - prioridad_rev BETWEEN 1 AND 5 OR prioridad_rev IS NULL

NOTA:
  cara_pareja_id permite vincular Cara A ↔ Cara B directamente.
  Se llena en FASE 4 cuando se cruzan las caras.
```

---

## 5. TABLA 2: sec_identificacion (Bloque A)

```
Propósito: Número de tarjeta y código RAMS.
           Dato clave para vincular Cara A con Cara B.
Relación:  1:1 con caras
Volumen:   ~1,000,000 registros

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                      │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────┤
│ 1 │ id               │ UUID         │ NO       │ PK                           │
│ 2 │ cara_id          │ UUID         │ NO       │ FK → caras, UNIQUE (1:1)     │
│   │                  │              │          │                              │
│ 3 │ tarjeta_numero   │ INT          │ SÍ       │ null si ilegible             │
│ 4 │ tarjeta_num_raw  │ TEXT         │ SÍ       │ texto crudo del OCR          │
│ 5 │ codigo_rams      │ TEXT         │ SÍ       │ "RAMS" u otro               │
│   │                  │              │          │                              │
│ 6 │ conf_tarjeta_num │ FLOAT        │ SÍ       │ 0.0-1.0                     │
│ 7 │ conf_codigo_rams │ FLOAT        │ SÍ       │ 0.0-1.0                     │
│ 8 │ estado           │ ENUM         │ NO       │ estado_seccion               │
│ 9 │ img_recorte      │ TEXT         │ SÍ       │ recorte de la zona           │
│10 │ notas            │ TEXT         │ SÍ       │ observaciones                │
│11 │ created_at       │ TIMESTAMPTZ  │ NO       │                              │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────┘

EDGE CASES QUE AFECTAN ESTA TABLA:
  001 A_NUM_ILEGIBLE         → tarjeta_numero = NULL, estado = ilegible
  002 A_NUM_MANUSCRITO       → tarjeta_num_raw tiene lo que leyó
  003 A_NUM_DOBLE            → notas = "dos números superpuestos"
  004 A_NUM_AUSENTE          → tarjeta_numero = NULL, estado = ilegible
  005 A_NUM_FUERA_RANGO      → tarjeta_numero tiene valor pero sospechoso
  006 A_RAMS_DIFERENTE       → codigo_rams != "RAMS"
```

---

## 6. TABLA 3: sec_periodo (Bloque B)

```
Propósito: Año y rango de fechas del período de la tarjeta.
           Determina a qué mes pertenece cada día (D.2).
Relación:  1:1 con caras
Volumen:   ~1,000,000 registros

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                          │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────────┤
│ 1 │ id               │ UUID         │ NO       │ PK                               │
│ 2 │ cara_id          │ UUID         │ NO       │ FK → caras, UNIQUE (1:1)         │
│   │                  │              │          │                                  │
│   │ ── VALORES OCR ──│              │          │                                  │
│ 3 │ periodo_anio     │ INT          │ SÍ       │ 2018                             │
│ 4 │ periodo_anio_raw │ TEXT         │ SÍ       │ texto crudo OCR                  │
│ 5 │ rango_dia_inicio │ INT          │ SÍ       │ 24                               │
│ 6 │ rango_mes_inicio │ TEXT         │ SÍ       │ "DICIEMBRE"                      │
│ 7 │ rango_dia_fin    │ INT          │ SÍ       │ 23                               │
│ 8 │ rango_mes_fin    │ TEXT         │ SÍ       │ "ENERO"                          │
│ 9 │ rango_raw        │ TEXT         │ SÍ       │ "24 DICIEMBRE AL 23 ENERO" crudo │
│   │                  │              │          │                                  │
│   │ ── DERIVADOS ─── │              │          │                                  │
│10 │ fecha_inicio     │ DATE         │ SÍ       │ 2018-12-24 (calculado)           │
│11 │ fecha_fin        │ DATE         │ SÍ       │ 2019-01-23 (calculado)           │
│12 │ cruza_anio       │ BOOLEAN      │ SÍ       │ true si dic→ene                  │
│13 │ anio_inicio      │ INT          │ SÍ       │ 2018 (año de fecha_inicio)       │
│14 │ anio_fin         │ INT          │ SÍ       │ 2019 (año de fecha_fin)          │
│   │                  │              │          │                                  │
│   │ ── CONFIANZA ─── │              │          │                                  │
│15 │ conf_anio        │ FLOAT        │ SÍ       │ 0.0-1.0                          │
│16 │ conf_rango       │ FLOAT        │ SÍ       │ 0.0-1.0                          │
│17 │ estado           │ ENUM         │ NO       │ estado_seccion                    │
│18 │ img_recorte      │ TEXT         │ SÍ       │                                  │
│19 │ notas            │ TEXT         │ SÍ       │                                  │
│20 │ created_at       │ TIMESTAMPTZ  │ NO       │                                  │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────────┘

EDGE CASES:
  010 B_ANIO_ILEGIBLE        → periodo_anio = NULL
  011 B_ANIO_FUTURO          → periodo_anio > año actual
  012 B_ANIO_MUY_ANTIGUO     → periodo_anio < 1990 (sospechoso)
  013 B_MES_ILEGIBLE         → rango_mes_inicio/fin = NULL
  014 B_MES_INVALIDO         → mes no reconocido ("ENER0", "DIZIEMBRE")
  015 B_RANGO_INCOHERENTE    → día inicio > 31 o día fin > 31
  016 B_RANGO_NO_MATCH_CARA  → cara A pero rango dice días 1-15
  017 B_PERIODO_DUPLICADO    → mismo empleado+periodo ya existe

REGLA DERIVACIÓN MES POR DÍA:
  Período "24 DICIEMBRE AL 23 ENERO", Cara A (días 16-31):
    - Días 24-31 → DICIEMBRE (pertenecen al mes_inicio)
    - Días 16-23 → ENERO (pertenecen al mes_fin)
  Período "24 DICIEMBRE AL 23 ENERO", Cara B (días 1-15):
    - Días 1-15 → ENERO (todos del mes_fin)
```

---

## 7. TABLA 4: sec_empleado (Bloque C)

```
Propósito: Datos del empleado impresos en la tarjeta.
           Clave para vincular Cara A ↔ Cara B y cruzar períodos.
Relación:  1:1 con caras
Volumen:   ~1,000,000 registros

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                          │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────────┤
│ 1 │ id               │ UUID         │ NO       │ PK                               │
│ 2 │ cara_id          │ UUID         │ NO       │ FK → caras, UNIQUE (1:1)         │
│   │                  │              │          │                                  │
│   │ ── VALORES OCR ──│              │          │                                  │
│ 3 │ apellidos_nombres│ TEXT         │ SÍ       │ "SALAS QUINTO, Ronald Jose"      │
│ 4 │ cargo            │ TEXT         │ SÍ       │ "ASISTENTE EN FUNCION FISCAL"    │
│ 5 │ dependencia      │ TEXT         │ SÍ       │ "FPEFEMA"                        │
│ 6 │ regimen_laboral  │ TEXT         │ SÍ       │ "D. Leg. 728"                    │
│   │                  │              │          │                                  │
│   │ ── PARSEADOS ─── │              │          │                                  │
│ 7 │ apellido_paterno │ TEXT         │ SÍ       │ "SALAS"                          │
│ 8 │ apellido_materno │ TEXT         │ SÍ       │ "QUINTO"                         │
│ 9 │ nombres          │ TEXT         │ SÍ       │ "Ronald Jose"                    │
│   │                  │              │          │                                  │
│   │ ── NORMALIZADO ─ │              │          │                                  │
│10 │ nombre_normaliz  │ TEXT         │ SÍ       │ "SALAS QUINTO RONALD JOSE"       │
│   │                  │              │          │ (mayúsculas, sin tildes, sin coma)│
│   │                  │              │          │ para matching entre caras         │
│   │                  │              │          │                                  │
│   │ ── CONFIANZA ─── │              │          │                                  │
│11 │ conf_nombre      │ FLOAT        │ SÍ       │ 0.0-1.0                          │
│12 │ conf_cargo       │ FLOAT        │ SÍ       │ 0.0-1.0                          │
│13 │ conf_dependencia │ FLOAT        │ SÍ       │ 0.0-1.0                          │
│14 │ conf_regimen     │ FLOAT        │ SÍ       │ 0.0-1.0                          │
│15 │ estado           │ ENUM         │ NO       │ estado_seccion                    │
│16 │ img_recorte      │ TEXT         │ SÍ       │                                  │
│17 │ notas            │ TEXT         │ SÍ       │                                  │
│18 │ created_at       │ TIMESTAMPTZ  │ NO       │                                  │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────────┘

ÍNDICES EXTRA:
  - INDEX: nombre_normaliz (para buscar empleados)
  - INDEX: dependencia (para filtrar por oficina)

EDGE CASES:
  020 C_NOMBRE_ILEGIBLE      → apellidos_nombres parcial o NULL
  021 C_NOMBRE_CORTADO       → texto truncado por espacio en tarjeta
  022 C_NOMBRE_CARACTERES    → tildes/ñ mal leídos ("RODRÍGUEZ"→"RODRIGUEZ")
  023 C_CARGO_ILEGIBLE       → cargo = NULL
  024 C_CARGO_ABREVIADO      → "ASIST. FUNC. FISC." vs nombre completo
  025 C_DEPENDENCIA_ILEGIBLE → dependencia = NULL
  026 C_DEPENDENCIA_DESCONOC → código no está en catálogo conocido
  027 C_REGIMEN_ILEGIBLE     → regimen_laboral = NULL
  028 C_CAMPO_VACIO          → algún campo no tiene texto impreso
```

---

## 8. TABLA 5: sec_dias (Bloque D - nivel fila)

```
Propósito: Una fila por cada día de asistencia.
           Contenedor de las celdas individuales.
           El día + mes se calcula con la regla del período.
Relación:  1:N con caras (13-16 filas Cara A, 15 filas Cara B)
Volumen:   ~15,500,000 registros

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                          │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────────┤
│ 1 │ id               │ UUID         │ NO       │ PK                               │
│ 2 │ cara_id          │ UUID         │ NO       │ FK → caras                       │
│   │                  │              │          │                                  │
│ 3 │ dia_numero       │ INT          │ NO       │ 1-31                             │
│ 4 │ dia_mes          │ TEXT         │ SÍ       │ "DICIEMBRE" (derivado de período)│
│ 5 │ dia_fecha        │ DATE         │ SÍ       │ 2018-12-26 (derivado completo)   │
│ 6 │ dia_orden        │ INT          │ NO       │ posición visual en la tarjeta    │
│   │                  │              │          │ (1=primera fila, 2=segunda...)   │
│   │                  │              │          │                                  │
│ 7 │ fila_estado      │ ENUM         │ NO       │ con_datos / vacia / vacaciones / │
│   │                  │              │          │ sello_tapado / ilegible_total /  │
│   │                  │              │          │ tachada / feriado                │
│ 8 │ fila_confianza   │ FLOAT        │ SÍ       │ promedio de sus celdas           │
│ 9 │ fila_completa    │ BOOLEAN      │ SÍ       │ ¿todas las celdas tienen dato?   │
│10 │ img_fila         │ TEXT         │ SÍ       │ recorte de la fila completa      │
│   │                  │              │          │                                  │
│11 │ created_at       │ TIMESTAMPTZ  │ NO       │                                  │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────────┘

ÍNDICES:
  - PK: id
  - FK INDEX: cara_id
  - UNIQUE: (cara_id, dia_numero)  → no repetir día por cara
  - INDEX: dia_fecha (para buscar por fecha)
  - INDEX: fila_estado (para filtrar vacías, vacaciones, etc.)

CONSTRAINTS:
  - dia_numero BETWEEN 1 AND 31
  - dia_orden >= 1

EDGE CASES:
  030 D_DIA_NO_IMPRESO       → dia_numero viene de posición, no de OCR
  031 D_FILA_TACHADA         → fila_estado = tachada
  032 D_FILA_TAPADA_SELLO    → fila_estado = sello_tapado
  033 D_DATOS_FILA_EQUIVOCADA→ dato en fila incorrecta (humano escribió mal)
  034 D_FILA_EXTRA           → alguien agregó una fila manuscrita
  035 D_MES_ASIGNACION_ERROR → el mes calculado no coincide con lateral
```

---

## 9. TABLA 6: sec_dia_celdas (Bloque D - nivel celda)

```
Propósito: LA TABLA MÁS ATÓMICA.
           1 fila por cada celda individual de cada día.
           6 celdas por día (4 horarios + 2 firmas).
           Aquí vive el VALOR FINAL aceptado después de validación.
Relación:  1:N con sec_dias (6 por día)
Volumen:   ~93,000,000 registros

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                          │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────────┤
│ 1 │ id               │ UUID         │ NO       │ PK                               │
│ 2 │ dia_id           │ UUID         │ NO       │ FK → sec_dias                    │
│   │                  │              │          │                                  │
│ 3 │ campo            │ ENUM         │ NO       │ tipo_campo_celda                 │
│   │                  │              │          │ (manana_entrada, firma_salida..) │
│ 4 │ tipo_campo       │ ENUM         │ NO       │ tipo_campo_categoria             │
│   │                  │              │          │ (horario o firma)                │
│   │                  │              │          │                                  │
│   │ ── VALOR FINAL ──│              │          │                                  │
│ 5 │ valor_crudo      │ TEXT         │ SÍ       │ "0749" (lo que se aceptó)       │
│ 6 │ valor_limpio     │ TIME         │ SÍ       │ 07:49 (solo si tipo=horario)    │
│ 7 │ firma_presente   │ BOOLEAN      │ SÍ       │ true/false (solo si tipo=firma) │
│   │                  │              │          │                                  │
│   │ ── CONFIANZA ─── │              │          │                                  │
│ 8 │ confianza        │ FLOAT        │ SÍ       │ score final 0.0-1.0             │
│ 9 │ estado           │ ENUM         │ NO       │ estado_celda                     │
│10 │ img_recorte      │ TEXT         │ SÍ       │ recorte de esta celda            │
│   │                  │              │          │                                  │
│   │ ── VALIDACIÓN ── │              │          │                                  │
│11 │ fuera_rango      │ BOOLEAN      │ NO       │ default false                    │
│12 │ motor_final      │ TEXT         │ SÍ       │ qué motor dio el valor aceptado  │
│13 │ metodo_decision  │ TEXT         │ SÍ       │ "coincidencia" / "mayoria" /     │
│   │                  │              │          │ "mayor_confianza" / "humano"     │
│14 │ fue_corregido    │ BOOLEAN      │ NO       │ default false                    │
│   │                  │              │          │                                  │
│15 │ created_at       │ TIMESTAMPTZ  │ NO       │                                  │
│16 │ updated_at       │ TIMESTAMPTZ  │ NO       │                                  │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────────┘

ÍNDICES:
  - PK: id
  - FK INDEX: dia_id
  - UNIQUE: (dia_id, campo)  → 1 celda por campo por día
  - INDEX: estado (para filtrar ilegibles, etc.)
  - INDEX: confianza (para encontrar las peores)
  - INDEX: fue_corregido WHERE fue_corregido = true
  - INDEX: fuera_rango WHERE fuera_rango = true

CONSTRAINTS:
  - confianza BETWEEN 0.0 AND 1.0 OR confianza IS NULL
  - CHECK: si tipo_campo='horario' → firma_presente IS NULL
  - CHECK: si tipo_campo='firma' → valor_limpio IS NULL

EDGE CASES (nivel celda):
  040 D_CELDA_ILEGIBLE         → estado=ilegible, valor_crudo=NULL
  041 D_HORA_FUERA_RANGO       → fuera_rango=true
  042 D_HORA_IMPOSIBLE         → minutos>59 o hora>23
  043 D_FORMATO_INCONSISTENTE  → "8:00" vs "08:00" vs "0800"
  044 D_CONFUSION_0_8          → OCR confunde 0 con 8
  045 D_CONFUSION_1_7          → OCR confunde 1 con 7
  046 D_CONFUSION_01_13        → "01:xx" leído como "13:xx" o viceversa
  047 D_ENTRADA_MAYOR_SALIDA   → entrada 14:00, salida 08:00
  048 D_MANANA_SAL_GT_TARDE    → mañana salida > tarde entrada
  049 D_DATO_FUERA_CELDA       → dato escrito en columna equivocada
  050 D_TACHON_CORRECCION      → 2 valores superpuestos
  051 D_DOBLE_ESCRITURA        → estado=doble_escritura
  052 D_FIRMA_INVADE_HORARIO   → firma grande tapa celda de hora
  053 D_MANCHA_TINTA           → mancha cubre el dato
  054 D_SELLO_RELOJ_VS_MANUS   → detectar si es sello o manuscrito
  055 D_FIRMA_AUSENTE_CON_HR   → hay horario pero no firma
  056 D_FIRMA_PRESENTE_SIN_HR  → hay firma pero no horario
  057 D_HORARIO_ATIPICO_EMPL   → 08:00 siempre pero hoy dice 03:00
  058 D_MOTORES_NO_COINCIDEN   → motor1 ≠ motor2
  059 D_TODOS_MOTORES_BAJA_CF  → todos con confianza < 0.50
```

---

## 10. TABLA 7: ocr_pasadas

```
Propósito: Guarda CADA resultado de CADA motor OCR por CADA celda.
           Permite validación cruzada y trazabilidad completa.
           Si se reprocesa, se agrega nueva pasada sin borrar las anteriores.
Relación:  1:N con sec_dia_celdas
Volumen:   ~280,000,000 registros (93M celdas x 2-3 motores)

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                          │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────────┤
│ 1 │ id               │ UUID         │ NO       │ PK                               │
│ 2 │ celda_id         │ UUID         │ NO       │ FK → sec_dia_celdas              │
│   │                  │              │          │                                  │
│ 3 │ motor            │ TEXT         │ NO       │ "paddle" / "tesseract" / "azure" │
│ 4 │ motor_version    │ TEXT         │ SÍ       │ "v2.7.0"                         │
│ 5 │ pasada_num       │ INT          │ NO       │ 1, 2, 3...                       │
│   │                  │              │          │                                  │
│ 6 │ valor_crudo      │ TEXT         │ SÍ       │ lo que leyó este motor           │
│ 7 │ valor_interpret  │ TIME         │ SÍ       │ interpretación normalizada       │
│ 8 │ confianza        │ FLOAT        │ SÍ       │ score del motor 0.0-1.0         │
│   │                  │              │          │                                  │
│ 9 │ bbox_x1          │ INT          │ SÍ       │ coordenada bounding box          │
│10 │ bbox_y1          │ INT          │ SÍ       │                                  │
│11 │ bbox_x2          │ INT          │ SÍ       │                                  │
│12 │ bbox_y2          │ INT          │ SÍ       │                                  │
│   │                  │              │          │                                  │
│13 │ tiempo_ms        │ INT          │ SÍ       │ cuánto tardó el OCR en esta celda│
│14 │ parametros       │ JSONB        │ SÍ       │ config usada (idioma, threshold) │
│15 │ error            │ TEXT         │ SÍ       │ si el motor falló, qué error    │
│   │                  │              │          │                                  │
│16 │ created_at       │ TIMESTAMPTZ  │ NO       │                                  │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────────┘

ÍNDICES:
  - PK: id
  - FK INDEX: celda_id
  - UNIQUE: (celda_id, motor, pasada_num) → no repetir misma pasada
  - INDEX: motor (para stats por motor)
  - INDEX: confianza (para encontrar las peores)

CONSTRAINTS:
  - pasada_num >= 1
  - confianza BETWEEN 0.0 AND 1.0 OR confianza IS NULL
```

---

## 11. TABLA 8: sec_footer (Bloque F)

```
Propósito: Vacaciones, LCGH, LSGH al pie de la tarjeta.
Relación:  1:1 con caras
Volumen:   ~1,000,000 registros

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                          │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────────┤
│ 1 │ id               │ UUID         │ NO       │ PK                               │
│ 2 │ cara_id          │ UUID         │ NO       │ FK → caras, UNIQUE (1:1)         │
│   │                  │              │          │                                  │
│ 3 │ vacaciones_raw   │ TEXT         │ SÍ       │ texto crudo manuscrito           │
│ 4 │ vacaciones_desde │ DATE         │ SÍ       │ interpretado                     │
│ 5 │ vacaciones_hasta │ DATE         │ SÍ       │ interpretado                     │
│ 6 │ vacaciones_dias  │ INT          │ SÍ       │ cantidad de días                │
│   │                  │              │          │                                  │
│ 7 │ lcgh_raw         │ TEXT         │ SÍ       │ texto crudo manuscrito           │
│ 8 │ lcgh_desde       │ DATE         │ SÍ       │ interpretado                     │
│ 9 │ lcgh_hasta       │ DATE         │ SÍ       │ interpretado                     │
│10 │ lcgh_dias        │ INT          │ SÍ       │ cantidad de días                │
│   │                  │              │          │                                  │
│11 │ lsgh_raw         │ TEXT         │ SÍ       │ texto crudo manuscrito           │
│12 │ lsgh_desde       │ DATE         │ SÍ       │ interpretado                     │
│13 │ lsgh_hasta       │ DATE         │ SÍ       │ interpretado                     │
│14 │ lsgh_dias        │ INT          │ SÍ       │ cantidad de días                │
│   │                  │              │          │                                  │
│15 │ conf_vacaciones  │ FLOAT        │ SÍ       │ 0.0-1.0                         │
│16 │ conf_lcgh        │ FLOAT        │ SÍ       │ 0.0-1.0                         │
│17 │ conf_lsgh        │ FLOAT        │ SÍ       │ 0.0-1.0                         │
│18 │ estado           │ ENUM         │ NO       │ estado_seccion                    │
│19 │ img_recorte      │ TEXT         │ SÍ       │                                  │
│20 │ notas            │ TEXT         │ SÍ       │                                  │
│21 │ created_at       │ TIMESTAMPTZ  │ NO       │                                  │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────────┘

EDGE CASES:
  060 F_VAC_ILEGIBLE         → vacaciones_raw tiene algo pero no se lee
  061 F_VAC_FORMATO_RARO     → "24/01-01-19" vs "01-01-2019" vs "1 ene"
  062 F_VAC_NO_MATCH_SELLO   → footer dice vacaciones pero no hay sello
  063 F_VAC_CAMPO_EQUIVOCADO → escribieron vacaciones en campo LCGH
  064 F_LCGH_ILEGIBLE
  065 F_LSGH_ILEGIBLE
```

---

## 12. TABLA 9: sec_sellos (Bloque G)

```
Propósito: Sellos superpuestos sobre la tabla (VACACIONES, etc.)
           Pueden cubrir múltiples filas.
Relación:  0:N con caras (puede haber 0, 1 o más sellos)
Volumen:   ~400,000 registros

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                          │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────────┤
│ 1 │ id               │ UUID         │ NO       │ PK                               │
│ 2 │ cara_id          │ UUID         │ NO       │ FK → caras                       │
│   │                  │              │          │                                  │
│ 3 │ sello_texto      │ TEXT         │ SÍ       │ "VACACIONES"                     │
│ 4 │ sello_tipo       │ ENUM         │ SÍ       │ tipo_sello                       │
│ 5 │ sello_color      │ TEXT         │ SÍ       │ "rojo" / "azul" / "negro"        │
│ 6 │ sello_angulo     │ FLOAT        │ SÍ       │ grados de rotación               │
│   │                  │              │          │                                  │
│ 7 │ dia_desde        │ INT          │ SÍ       │ primera fila que cubre           │
│ 8 │ dia_hasta        │ INT          │ SÍ       │ última fila que cubre            │
│ 9 │ cubre_total      │ BOOLEAN      │ SÍ       │ ¿cubre toda la tabla?            │
│   │                  │              │          │                                  │
│10 │ confianza        │ FLOAT        │ SÍ       │ 0.0-1.0                          │
│11 │ img_recorte      │ TEXT         │ SÍ       │                                  │
│12 │ notas            │ TEXT         │ SÍ       │                                  │
│13 │ created_at       │ TIMESTAMPTZ  │ NO       │                                  │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────────┘

EDGE CASES:
  070 G_SELLO_BORROSO          → sello_texto = NULL, confianza baja
  071 G_SELLO_PARCIAL          → dia_desde/hasta no cubre bien
  072 G_SELLO_SOBRE_DATOS      → hay horarios debajo del sello
  073 G_SELLOS_SUPERPUESTOS    → 2 sellos encimados
  074 G_SELLO_COLOR_PERDIDO    → escáner B/N no captó el color
  075 G_SELLO_MAL_POSICIONADO  → cubre filas que no debería
  076 G_SELLO_DESCONOCIDO      → texto no reconocido
```

---

## 13. TABLA 10: sec_anotaciones (Bloque H)

```
Propósito: Notas manuscritas fuera de los campos normales.
Relación:  0:N con caras
Volumen:   ~100,000 registros

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                          │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────────┤
│ 1 │ id               │ UUID         │ NO       │ PK                               │
│ 2 │ cara_id          │ UUID         │ NO       │ FK → caras                       │
│   │                  │              │          │                                  │
│ 3 │ ubicacion        │ ENUM         │ NO       │ ubicacion_anotacion              │
│ 4 │ texto            │ TEXT         │ SÍ       │ "permiso 2hrs"                   │
│ 5 │ legible          │ BOOLEAN      │ NO       │                                  │
│ 6 │ dia_referencia   │ INT          │ SÍ       │ a qué día se refiere (nullable) │
│ 7 │ confianza        │ FLOAT        │ SÍ       │ 0.0-1.0                         │
│ 8 │ img_recorte      │ TEXT         │ SÍ       │                                  │
│ 9 │ created_at       │ TIMESTAMPTZ  │ NO       │                                  │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────────┘

EDGE CASES:
  080 H_ANOT_ILEGIBLE          → legible=false, texto=NULL
  081 H_ANOT_CONTRADICE_DATOS  → nota dice algo contrario a la tabla
  082 H_ANOT_ABREVIATURA_DESC  → abreviatura no reconocida
```

---

## 14. TABLA 11: revisiones

```
Propósito: Cada corrección o confirmación humana sobre una celda.
           Trazabilidad completa de quién cambió qué.
Relación:  1:N con sec_dia_celdas
Volumen:   ~5,000,000 registros

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                          │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────────┤
│ 1 │ id               │ UUID         │ NO       │ PK                               │
│ 2 │ celda_id         │ UUID         │ NO       │ FK → sec_dia_celdas              │
│   │                  │              │          │                                  │
│ 3 │ valor_antes      │ TEXT         │ SÍ       │ lo que había                    │
│ 4 │ valor_despues    │ TEXT         │ SÍ       │ lo que puso el humano            │
│ 5 │ tipo             │ ENUM         │ NO       │ tipo_revision                    │
│ 6 │ motivo           │ TEXT         │ SÍ       │ "confusión 01/13"               │
│ 7 │ revisor          │ TEXT         │ NO       │ quién revisó                    │
│ 8 │ tiempo_seg       │ INT          │ SÍ       │ cuánto tardó                    │
│ 9 │ created_at       │ TIMESTAMPTZ  │ NO       │                                  │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────────┘

ÍNDICES:
  - FK INDEX: celda_id
  - INDEX: revisor
  - INDEX: tipo
  - INDEX: created_at
```

---

## 15. TABLA 12: catalogo_incidencias

```
Propósito: CATÁLOGO FIJO de todos los tipos de problemas posibles.
           Se llena 1 vez. No crece con los datos.
Relación:  Referencia para incidencias
Volumen:   ~125 registros (fijo)

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                          │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────────┤
│ 1 │ id               │ SERIAL       │ NO       │ PK                               │
│ 2 │ codigo           │ TEXT         │ NO       │ UNIQUE, "A_NUM_ILEGIBLE"         │
│ 3 │ seccion          │ ENUM         │ NO       │ seccion_incidencia                │
│ 4 │ categoria        │ ENUM         │ NO       │ categoria_incidencia              │
│ 5 │ severidad        │ ENUM         │ NO       │ severidad_incidencia              │
│ 6 │ titulo           │ TEXT         │ NO       │ "Número de tarjeta ilegible"     │
│ 7 │ descripcion      │ TEXT         │ SÍ       │ explicación detallada            │
│ 8 │ accion_sugerida  │ ENUM         │ NO       │ accion_incidencia                │
│ 9 │ auto_detectable  │ BOOLEAN      │ NO       │ ¿se puede detectar por regla?    │
│10 │ activo           │ BOOLEAN      │ NO       │ default true                     │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────────┘
```

---

## 16. TABLA 13: reglas_validacion

```
Propósito: Reglas que detectan incidencias automáticamente.
           Se pueden activar/desactivar, ajustar thresholds.
Relación:  FK → catalogo_incidencias
Volumen:   ~50 registros (fijo)

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                          │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────────┤
│ 1 │ id               │ SERIAL       │ NO       │ PK                               │
│ 2 │ catalogo_id      │ INT          │ NO       │ FK → catalogo_incidencias        │
│ 3 │ nombre           │ TEXT         │ NO       │ "Mañana entrada en rango"        │
│ 4 │ seccion          │ ENUM         │ NO       │ seccion_incidencia                │
│ 5 │ campo            │ TEXT         │ SÍ       │ "manana_entrada" (null=toda secc)│
│   │                  │              │          │                                  │
│ 6 │ tipo_regla       │ ENUM         │ NO       │ tipo_regla                       │
│ 7 │ parametros       │ JSONB        │ NO       │ {"min":"06:00","max":"10:00"}     │
│ 8 │ puede_auto_corr  │ BOOLEAN      │ NO       │ default false                    │
│ 9 │ auto_correccion  │ JSONB        │ SÍ       │ {"patron":"^01:","reemplazo":"13:"}│
│   │                  │              │          │                                  │
│10 │ activa           │ BOOLEAN      │ NO       │ default true                     │
│11 │ threshold        │ FLOAT        │ SÍ       │ umbral de confianza para disparar│
│12 │ prioridad_gen    │ INT          │ SÍ       │ prioridad que genera             │
│13 │ created_at       │ TIMESTAMPTZ  │ NO       │                                  │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────────┘
```

---

## 17. TABLA 14: incidencias

```
Propósito: CADA problema detectado en CADA cara/celda/sello.
           Sistema unificado tipo "tickets".
           Puede referenciar CUALQUIER sección (FKs nullables).
Relación:  FK multi (cara, día, celda, sello, documento)
Volumen:   ~15,000,000 registros

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                          │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────────┤
│ 1 │ id               │ UUID         │ NO       │ PK                               │
│ 2 │ catalogo_id      │ INT          │ NO       │ FK → catalogo_incidencias        │
│   │                  │              │          │                                  │
│   │ ── ¿DÓNDE? ───── │              │ (solo 1 tiene valor, los demás NULL)       │
│ 3 │ documento_id     │ UUID         │ SÍ       │ FK → documentos                  │
│ 4 │ cara_id          │ UUID         │ SÍ       │ FK → caras                       │
│ 5 │ dia_id           │ UUID         │ SÍ       │ FK → sec_dias                    │
│ 6 │ celda_id         │ UUID         │ SÍ       │ FK → sec_dia_celdas              │
│ 7 │ sello_id         │ UUID         │ SÍ       │ FK → sec_sellos                  │
│   │                  │              │          │                                  │
│   │ ── DETALLE ───── │              │          │                                  │
│ 8 │ descripcion      │ TEXT         │ SÍ       │ "OCR leyó 01:04, esperado 13:04" │
│ 9 │ valor_detectado  │ TEXT         │ SÍ       │ "01:04"                          │
│10 │ valor_esperado   │ TEXT         │ SÍ       │ "13:04"                          │
│11 │ confianza_detec  │ FLOAT        │ SÍ       │ qué tan segura es la detección  │
│12 │ contexto         │ JSONB        │ SÍ       │ datos extra relevantes           │
│   │                  │              │          │                                  │
│   │ ── ESTADO ────── │              │          │                                  │
│13 │ estado           │ ENUM         │ NO       │ estado_incidencia                │
│14 │ prioridad        │ INT          │ NO       │ 1=urgente, 5=baja               │
│15 │ asignado_a       │ TEXT         │ SÍ       │ revisor asignado                 │
│   │                  │              │          │                                  │
│   │ ── ORIGEN ────── │              │          │                                  │
│16 │ detectada_por    │ ENUM         │ NO       │ detectada_por                    │
│17 │ regla_id         │ INT          │ SÍ       │ FK → reglas_validacion            │
│   │                  │              │          │                                  │
│18 │ created_at       │ TIMESTAMPTZ  │ NO       │                                  │
│19 │ updated_at       │ TIMESTAMPTZ  │ NO       │                                  │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────────┘

ÍNDICES:
  - PK: id
  - FK INDEX: catalogo_id, cara_id, celda_id, dia_id, sello_id, documento_id
  - INDEX: estado (para filtrar pendientes)
  - INDEX: prioridad (para cola de revisión)
  - INDEX: asignado_a (para filtrar por revisor)
  - INDEX: created_at
  - INDEX: (estado, prioridad) → cola de trabajo
```

---

## 18. TABLA 15: resoluciones

```
Propósito: Cómo se resolvió cada incidencia.
Relación:  1:1 con incidencias
Volumen:   ~15,000,000 registros

COLUMNAS:
┌───┬──────────────────┬──────────────┬──────────┬──────────────────────────────────┐
│ # │ Columna          │ Tipo         │ Nullable │ Detalle                          │
├───┼──────────────────┼──────────────┼──────────┼──────────────────────────────────┤
│ 1 │ id               │ UUID         │ NO       │ PK                               │
│ 2 │ incidencia_id    │ UUID         │ NO       │ FK → incidencias, UNIQUE (1:1)   │
│   │                  │              │          │                                  │
│ 3 │ tipo_resolucion  │ ENUM         │ NO       │ tipo_resolucion                  │
│ 4 │ valor_anterior   │ TEXT         │ SÍ       │ lo que había antes              │
│ 5 │ valor_nuevo      │ TEXT         │ SÍ       │ lo que quedó después            │
│ 6 │ resuelto_por     │ TEXT         │ NO       │ "sistema" / "juan.perez"         │
│ 7 │ metodo           │ TEXT         │ SÍ       │ "regla_01_13" / "manual"         │
│ 8 │ tiempo_seg       │ INT          │ SÍ       │ cuánto tardó el humano          │
│ 9 │ comentario       │ TEXT         │ SÍ       │ observación del revisor         │
│10 │ created_at       │ TIMESTAMPTZ  │ NO       │                                  │
└───┴──────────────────┴──────────────┴──────────┴──────────────────────────────────┘
```

---

## 19. VISTA: v_tarjetas_completas

```
Propósito: Une Cara A + Cara B en una sola "tarjeta lógica"
           para consultas rápidas y dashboard.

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
  - celdas_ilegibles
  - celdas_corregidas
  - incidencias_abiertas
  - confianza_promedio
```

---

## 20. ORDEN DE CREACIÓN SQL

```
Paso 1:  Crear ENUMs (19 tipos)
Paso 2:  Crear extensión uuid-ossp
Paso 3:  documentos
Paso 4:  caras (FK → documentos)
Paso 5:  sec_identificacion (FK → caras)
Paso 6:  sec_periodo (FK → caras)
Paso 7:  sec_empleado (FK → caras)
Paso 8:  sec_dias (FK → caras)
Paso 9:  sec_dia_celdas (FK → sec_dias)
Paso 10: ocr_pasadas (FK → sec_dia_celdas)
Paso 11: sec_footer (FK → caras)
Paso 12: sec_sellos (FK → caras)
Paso 13: sec_anotaciones (FK → caras)
Paso 14: revisiones (FK → sec_dia_celdas)
Paso 15: catalogo_incidencias (sin FK)
Paso 16: reglas_validacion (FK → catalogo_incidencias)
Paso 17: incidencias (FK multi)
Paso 18: resoluciones (FK → incidencias)
Paso 19: ALTER caras ADD FK cara_pareja_id (self-reference)
Paso 20: Crear vista v_tarjetas_completas
Paso 21: INSERT catalogo_incidencias (125 registros)
Paso 22: INSERT reglas_validacion (50 registros)
```

---

## 21. ESTIMACIÓN DE VOLUMEN

```
┌────┬─────────────────────┬──────────────────┬──────────────┐
│  # │ TABLA               │ REGISTROS        │ TAMAÑO EST.  │
├────┼─────────────────────┼──────────────────┼──────────────┤
│  0 │ documentos          │ ~20,000          │ ~5 MB        │
│  1 │ caras               │ 1,000,000        │ ~500 MB      │
│  2 │ sec_identificacion  │ 1,000,000        │ ~200 MB      │
│  3 │ sec_periodo         │ 1,000,000        │ ~300 MB      │
│  4 │ sec_empleado        │ 1,000,000        │ ~400 MB      │
│  5 │ sec_dias            │ ~15,500,000      │ ~3 GB        │
│  6 │ sec_dia_celdas      │ ~93,000,000      │ ~20 GB       │
│  7 │ ocr_pasadas         │ ~280,000,000     │ ~35 GB       │
│  8 │ sec_footer          │ 1,000,000        │ ~300 MB      │
│  9 │ sec_sellos          │ ~400,000         │ ~50 MB       │
│ 10 │ sec_anotaciones     │ ~100,000         │ ~15 MB       │
│ 11 │ revisiones          │ ~5,000,000       │ ~1 GB        │
│ 12 │ catalogo_incidencias│ ~125             │ <1 MB        │
│ 13 │ reglas_validacion   │ ~50              │ <1 MB        │
│ 14 │ incidencias         │ ~15,000,000      │ ~5 GB        │
│ 15 │ resoluciones        │ ~15,000,000      │ ~4 GB        │
├────┼─────────────────────┼──────────────────┼──────────────┤
│    │ TOTAL BD            │ ~428,000,000     │ ~70 GB       │
│    │ IMÁGENES            │                  │ ~3.5 TB      │
└────┴─────────────────────┴──────────────────┴──────────────┘
```
