# OCR PROYECT — Plan de Implementacion V1
## Ministerio Publico / Fiscalia de la Nacion / Distrito Fiscal Puno

---

## CHANGELOG

```
V0 (2026-03-15): Stack y fases genericas (67 lineas).
V1 (2026-03-19): Plan completo coordinado con PLAN_BD_V1.
  - Objetivo de negocio y criterio de exito definidos
  - Pipeline de procesamiento detallado (11 pasos)
  - Estrategia OCR multi-motor definida
  - Estrategia emparejamiento Cara A <-> Cara B
  - Plan de almacenamiento de imagenes
  - Estructura de carpetas del proyecto
  - Frontend: digital twin + reportes dinamicos
  - Mapa completo pipeline <-> tablas BD
  - Alcance MVP definido
```

---

## 1. OBJETIVO DEL PROYECTO

```
QUE: Digitalizar y extraer datos de ~1,000,000 tarjetas de asistencia
     laboral escaneadas del Ministerio Publico — Distrito Fiscal Puno.

POR QUE: Las tarjetas fisicas son el unico registro de asistencia.
         No hay forma actual de consultar, auditar ni cruzar datos
         de asistencia sin revisar fisicamente cada tarjeta.

PARA QUE:
  - Consulta rapida: buscar asistencia de cualquier empleado en cualquier
    periodo sin tocar papel
  - Auditoria: detectar irregularidades (horarios imposibles, firmas
    ausentes, datos alterados)
  - Cruce de datos: validar Cara A vs Cara B, periodos consecutivos,
    patrones de asistencia
  - Trazabilidad: cada dato tiene registro de como se extrajo, con que
    confianza, y quien lo valido

USUARIOS:
  - Administrador: sube PDFs, gestiona lotes, ve dashboard general
  - Revisor: corrige celdas ilegibles, valida datos, resuelve incidencias
  - Auditor: consulta reportes, cruza datos, exporta resultados
  - (Fase futura: vista publica de consulta para RRHH)

CRITERIO DE EXITO:
  - Precision OCR > 90% en horarios legibles (sin intervencion humana)
  - 100% de celdas procesadas (aunque sea marcadas como ilegibles)
  - Tiempo de revision humana < 30 seg por celda con digital twin
  - Capacidad de procesar 1,000+ paginas/hora en batch
```

---

## 2. ALCANCE MVP (Minimo Viable)

```
EL MVP DEBE DEMOSTRAR EL FLUJO COMPLETO DE PUNTA A PUNTA:

  1. Subir 1 PDF
  2. Extraer las paginas como imagenes
  3. Procesar OCR en al menos 1 motor
  4. Guardar todo en BD (18 tablas)
  5. Ver el resultado en frontend con digital twin
  6. Poder corregir una celda manualmente

LO QUE INCLUYE EL MVP:
  [x] Ingesta de 1 PDF -> imagenes
  [x] Preprocesamiento basico (deskew)
  [x] Segmentacion de zonas (header, tabla, footer)
  [x] OCR con 1 motor (PaddleOCR)
  [x] Registro completo en BD
  [x] Frontend: lista de documentos
  [x] Frontend: digital twin (imagen + datos lado a lado)
  [x] Frontend: correccion manual de celdas
  [x] 1 reporte basico (% completado por documento)

LO QUE NO INCLUYE EL MVP (fases posteriores):
  [ ] Multi-motor OCR (Fase 2+)
  [ ] Validacion cruzada entre motores (Fase 4)
  [ ] Sistema de incidencias automatico (Fase 4)
  [ ] Emparejamiento Cara A <-> Cara B (Fase 4)
  [ ] Cola de revision con asignacion (Fase 3+)
  [ ] Autenticacion/roles (Fase 3+)
  [ ] Procesamiento batch masivo (Fase 5)
  [ ] Dashboard avanzado con metricas (Fase 3+)
```

---

## 3. ARQUITECTURA GENERAL

```
+------------------+     +------------------+     +------------------+
|                  |     |                  |     |                  |
|  FRONTEND        |<--->|  BACKEND         |<--->|  BASE DE DATOS   |
|  React + Vite    |     |  FastAPI         |     |  PostgreSQL 18   |
|  TypeScript      | API |  Python 3.12     |     |  18 tablas       |
|  Tailwind + shadcn| REST|  SQLAlchemy 2.0  |     |  22 ENUMs        |
|  TanStack Table  |     |  Pydantic        |     |  ~435M registros |
|                  |     |  Alembic         |     |                  |
+------------------+     +--------+---------+     +------------------+
                                  |
                                  |
                    +-------------+-------------+
                    |                           |
              +-----+------+          +--------+--------+
              |            |          |                 |
              | OCR ENGINE |          | ALMACENAMIENTO  |
              | PaddleOCR  |          | IMAGENES        |
              | Tesseract  |          | /storage/       |
              | EasyOCR    |          | ~3.5 TB         |
              | (Azure/    |          |                 |
              |  Claude)   |          |                 |
              +------------+          +-----------------+
```

### Stack justificado

```
FRONTEND: React 19 + Vite + TypeScript + Tailwind + shadcn/ui
  - React: ecosistema mas grande, componentes para zoom/crop de imagenes
  - Vite: build instantaneo, HMR rapido para desarrollo
  - TypeScript: tipado fuerte, 18 tablas = muchos tipos que manejar
  - Tailwind: estilos rapidos, consistentes, sin CSS custom
  - shadcn/ui: componentes profesionales (tablas, modals, badges, forms)
  - TanStack Table: tablas con sort, filter, pagination para 93M celdas
  - React Image Crop/Zoom: para ver recortes de celdas en digital twin

BACKEND: Python 3.12 + FastAPI
  - Python: todos los motores OCR son Python (PaddleOCR, Tesseract, EasyOCR)
  - FastAPI: async, auto-docs Swagger, validacion con Pydantic
  - SQLAlchemy 2.0: ORM moderno, async, para PostgreSQL
  - Alembic: migraciones de BD versionadas
  - Pydantic: validacion de datos entrada/salida

BD: PostgreSQL 18
  - 18 tablas segun PLAN_BD_V1
  - Indices optimizados para 435M+ registros
  - ENUMs para datos controlados
  - UUIDs para IDs (permite merge de BDs en futuro)

OCR: PaddleOCR (principal) + Tesseract (validacion) + EasyOCR (respaldo)
  - PaddleOCR: mejor para manuscrito, free, GPU acelerado
  - Tesseract: baseline solido, mas rapido
  - EasyOCR: bueno para manuscrito, segunda opinion
  - Azure/Claude Vision: API de pago, para casos dificiles (Fase 5)
```

---

## 4. PIPELINE DE PROCESAMIENTO

```
Este es el CORAZON del proyecto. Cada paso tiene:
  - Entrada y salida claras
  - Que tabla(s) de la BD se llenan
  - Que estado cambia

FLUJO COMPLETO:

  PDF ──► PASO 1: Ingesta
      ──► PASO 2: Extraccion de paginas
      ──► PASO 3: Clasificacion (tarjeta? cara A/B?)
      ──► PASO 4: Preprocesamiento
      ──► PASO 5: Segmentacion de zonas
      ──► PASO 6: Segmentacion de tabla (filas + celdas)
      ──► PASO 7: Deteccion de sellos
      ──► PASO 8: Deteccion de firmas
      ──► PASO 9: OCR multi-motor
      ──► PASO 10: Post-procesamiento y decision
      ──► PASO 11: Validacion e incidencias
      ──► PASO 12: Emparejamiento Cara A <-> Cara B
```

### PASO 1: Ingesta del PDF

```
ENTRADA: Archivo PDF subido por usuario o encontrado en carpeta de lote
SALIDA:  1 registro en tabla 'documentos'

PROCESO:
  1. Calcular SHA256 del archivo
  2. Verificar si ya existe (deduplicacion)
     - Si existe: rechazar o avisar, NO reprocesar
     - Si no existe: continuar
  3. Guardar PDF en /storage/pdfs/{lote}/{archivo}.pdf
  4. Crear registro en 'documentos':
     - estado = 'pendiente'
     - archivo_hash = SHA256
     - archivo_ruta = ruta en disco
     - total_paginas = NULL (se llena en paso 2)

TABLA BD: documentos
ESTADO:   pendiente -> procesando
LIBRERIA: hashlib (SHA256), shutil (copiar archivo)
```

### PASO 2: Extraccion de paginas

```
ENTRADA: 1 documento con estado='procesando'
SALIDA:  N registros en tabla 'caras' (1 por pagina)
         N imagenes PNG en disco

PROCESO:
  1. Abrir PDF con PyMuPDF (fitz) o pdf2image
  2. Por cada pagina:
     a. Renderizar a PNG a 200 DPI (configurable)
     b. Guardar en /storage/images/{documento_id}/page_{N}.png
     c. Crear registro en 'caras':
        - pagina_pdf = N
        - img_original = ruta del PNG
        - img_dpi = 200
        - img_ancho_px, img_alto_px = dimensiones
        - estado = 'pendiente'
        - tipo_cara = NULL (se detecta en paso 3)
        - es_tarjeta = NULL (se detecta en paso 3)
  3. Actualizar documentos.total_paginas = N

TABLA BD: caras
ESTADO:   cara.estado = 'pendiente'
LIBRERIA: PyMuPDF (fitz) o pdf2image + Pillow
```

### PASO 3: Clasificacion

```
ENTRADA: 1 cara con estado='pendiente'
SALIDA:  cara actualizada con tipo_cara y es_tarjeta

PROCESO:
  1. Verificar si la pagina es una tarjeta:
     - Detectar estructura de tabla (lineas horizontales/verticales)
     - Detectar header "MINISTERIO PUBLICO" (landmark)
     - Si no tiene estructura de tarjeta: es_tarjeta = false, SKIP
  2. Detectar si es Cara A o Cara B:
     - Buscar numeros de dia impresos en la columna izquierda
     - Si empieza en 16: tipo_cara = A
     - Si empieza en 1: tipo_cara = B
     - Alternativa: OCR rapido de la zona de dias
  3. Actualizar cara

TABLA BD: caras (update tipo_cara, es_tarjeta)
ESTADO:   cara.estado = 'pendiente' -> 'preprocesada'
LIBRERIA: OpenCV (deteccion de lineas), PaddleOCR (lectura rapida)
```

### PASO 4: Preprocesamiento de imagen

```
ENTRADA: 1 cara con es_tarjeta=true
SALIDA:  imagen preprocesada guardada en disco

PROCESO:
  1. Deskew (correccion de inclinacion):
     - Detectar angulo con Hough Lines o minAreaRect
     - Rotar imagen para enderezar
     - Guardar angulo en cara.img_angulo_corr
  2. Binarizacion adaptativa:
     - Convertir a escala de grises
     - Aplicar threshold adaptativo (Otsu o Sauvola)
  3. Limpieza de ruido:
     - Eliminar puntos aislados (morphological opening)
  4. Evaluacion de calidad:
     - Calcular score de calidad (contraste, nitidez, ruido)
     - Guardar en cara.img_calidad (0.0-1.0)
  5. Guardar imagen preprocesada:
     - /storage/images/{documento_id}/page_{N}_prep.png
     - cara.img_preprocesada = ruta

TABLA BD: caras (update img_preprocesada, img_angulo_corr, img_calidad)
ESTADO:   cara.estado = 'preprocesada'
LIBRERIA: OpenCV, scikit-image
```

### PASO 5: Segmentacion de zonas

```
ENTRADA: 1 cara preprocesada
SALIDA:  recortes de cada zona + registros en tablas de seccion

PROCESO:
  Detectar y recortar cada bloque de la tarjeta:

  +------------------------------------------+
  | ZONA 1: Header institucional (ignorar)   |
  +------------------------------------------+
  | ZONA 2: N tarjeta + RAMS ──────────────► sec_identificacion
  +------------------------------------------+
  | ZONA 3: Periodo (ano + rango) ─────────► sec_periodo
  +------------------------------------------+
  | ZONA 4: Empleado (nombre,cargo,dep) ───► sec_empleado
  +------------------------------------------+
  | ZONA 5: Tabla de dias ─────────────────► sec_dias (paso 6)
  +------------------------------------------+
  | ZONA 6: Mes lateral derecho ───────────► sec_meses_laterales
  +------------------------------------------+
  | ZONA 7: Footer (vac/lcgh/lsgh) ───────► sec_footer_campos
  +------------------------------------------+
  | ZONA 8: Firma responsable ─────────────► sec_footer_campos
  +------------------------------------------+

  METODO DE SEGMENTACION:
  - Deteccion de lineas horizontales gruesas (separadores de zona)
    con cv2.HoughLinesP o morphological operations
  - Las zonas son relativamente fijas en posicion (template)
  - Usar la tabla (ZONA 5) como ancla principal:
    buscar la cuadricula mas grande de la imagen
  - Todo lo de arriba de la tabla = header (zonas 1-4)
  - Todo lo de abajo = footer (zonas 7-8)
  - Lateral derecho = zona 6 (meses)

  POR CADA ZONA:
  1. Recortar la imagen de la zona
  2. Guardar recorte en /storage/images/{doc_id}/{cara_id}/{zona}.png
  3. Crear registro en la tabla correspondiente con img_recorte = ruta
  4. Estado = 'pendiente' (el OCR aun no corrio)

TABLAS BD: sec_identificacion, sec_periodo, sec_empleado,
           sec_meses_laterales, sec_footer_campos (registros creados)
ESTADO:    cara.estado = 'segmentada'
LIBRERIA:  OpenCV
```

### PASO 6: Segmentacion de tabla (filas + celdas)

```
ENTRADA: recorte de ZONA 5 (la tabla de dias)
SALIDA:  N registros en sec_dias + N*6 registros en sec_dia_celdas
         recortes individuales de cada celda

PROCESO:
  1. Detectar la cuadricula de la tabla:
     a. Lineas horizontales: cv2.morphologyEx con kernel horizontal
     b. Lineas verticales: cv2.morphologyEx con kernel vertical
     c. Intersecciones: AND de horizontales + verticales
     d. Esto da la grilla exacta de la tabla

  2. Identificar filas (SIEMPRE crear todas):
     - Cara A: 16 filas (dias 16-31)
     - Cara B: 15 filas (dias 1-15)
     - Calcular dia_fecha usando regla de derivacion (PLAN_BD_V1 sec 6)
     - Verificar dias inexistentes (feb 30, etc.)

  3. Identificar columnas (6 celdas por fila):
     +------+------+------+------+------+------+
     | M.ENT| M.SAL| T.ENT| T.SAL| F.ENT| F.SAL|
     +------+------+------+------+------+------+
     Las columnas son fijas: 4 horarios + 2 firmas

  4. Por cada fila:
     a. Crear registro en sec_dias
     b. Recortar imagen de la fila completa -> img_fila
     c. Determinar fila_estado inicial:
        - Si toda la fila esta vacia visualmente -> 'vacia'
        - Si dia_fecha = NULL -> 'dia_inexistente'
        - Si hay sello encima -> 'sello_tapado' (detectado en paso 7)
        - Si hay datos -> 'con_datos'

  5. Por cada celda (6 por fila):
     a. Recortar imagen de la celda individual -> img_recorte
     b. Crear registro en sec_dia_celdas:
        - campo = manana_entrada/manana_salida/etc.
        - tipo_campo = horario o firma
        - estado = 'vacio' (inicial, se actualiza tras OCR)
     c. Guardar recorte en:
        /storage/images/{doc_id}/{cara_id}/dia_{N}/{campo}.png

  TOTAL SIEMPRE CREADO:
    Cara A: 16 filas x 6 celdas = 96 celdas
    Cara B: 15 filas x 6 celdas = 90 celdas
    = 186 celdas por tarjeta

TABLAS BD: sec_dias (31 registros), sec_dia_celdas (186 registros)
ESTADO:    cara.estado = 'segmentada' (se mantiene)
LIBRERIA:  OpenCV (morphology, contours)
```

### PASO 7: Deteccion de sellos

```
ENTRADA: imagen de la cara completa + recortes de filas
SALIDA:  0-N registros en sec_sellos + registros en sello_dias

PROCESO:
  1. Detectar regiones con color (rojo, azul) si escaner es a color:
     - Convertir a HSV
     - Filtrar por rango de color
     - Encontrar contornos grandes
  2. Si escaner es B/N:
     - Detectar texto grande diagonal (diferente de la cuadricula)
     - OCR rapido para leer texto del sello ("VACACIONES", etc.)
  3. Por cada sello detectado:
     a. Crear registro en sec_sellos:
        - sello_texto, sello_tipo, sello_color, sello_angulo
        - bbox (coordenadas en imagen)
        - dia_desde/dia_hasta (que filas cubre aprox.)
     b. Por cada fila afectada, crear registro en sello_dias:
        - cobertura = total o parcial
        - celdas_afectadas (si parcial, cuales columnas tapa)
     c. Actualizar sec_dias.fila_estado de filas afectadas:
        - 'sello_tapado' o 'vacaciones' segun sello_tipo
     d. Actualizar sec_dia_celdas.estado de celdas tapadas:
        - estado = 'tapado_sello'

TABLAS BD: sec_sellos, sello_dias, sec_dias (update), sec_dia_celdas (update)
LIBRERIA:  OpenCV (color detection, contours, OCR para texto del sello)
```

### PASO 8: Deteccion de firmas

```
ENTRADA: recortes de celdas de firma (firma_entrada, firma_salida)
SALIDA:  sec_dia_celdas.firma_presente actualizado

PROCESO:
  Las firmas son garabatos/rubricas circulares, NO texto.
  No se usa OCR de texto sino deteccion de presencia de tinta.

  1. Por cada celda de tipo firma:
     a. Contar pixeles oscuros en el recorte
     b. Si % de pixeles oscuros > umbral: firma_presente = true
     c. Calcular confianza basada en claridad de la deteccion
     d. Guardar en ocr_pasadas con motor = 'detector_firma'

  NOTA: El umbral debe calibrarse con las imagenes reales.
        Una celda vacia tiene ~0-2% pixeles oscuros (ruido).
        Una firma tiene ~5-20% pixeles oscuros.
        Zona gris (2-5%): confianza baja, requiere revision.

TABLAS BD: sec_dia_celdas (firma_presente, confianza),
           ocr_pasadas (motor='detector_firma')
LIBRERIA:  OpenCV, numpy (conteo de pixeles)
```

### PASO 9: OCR multi-motor

```
ENTRADA: recortes de celdas de horario (manana_entrada, etc.)
         + recortes de zonas header (nombre, cargo, periodo, etc.)
SALIDA:  registros en ocr_pasadas (1 por motor por celda)

ESTRATEGIA OCR:

  MODO CASCADA (para produccion, optimiza velocidad):
  ┌─────────────────────────────────────────────────────┐
  │ Motor 1: PaddleOCR                                  │
  │   -> Si confianza >= 0.85: ACEPTAR, no mas motores  │
  │   -> Si confianza < 0.85: pasar a Motor 2           │
  ├─────────────────────────────────────────────────────┤
  │ Motor 2: Tesseract                                   │
  │   -> Si coincide con Motor 1: ACEPTAR por consenso   │
  │   -> Si NO coincide: pasar a Motor 3                 │
  ├─────────────────────────────────────────────────────┤
  │ Motor 3: EasyOCR                                     │
  │   -> Mayoria gana (2 de 3 coinciden): ACEPTAR        │
  │   -> Si los 3 difieren: marcar para revision humana  │
  └─────────────────────────────────────────────────────┘

  MODO PARALELO (para batch nocturno, maximiza precision):
  - Ejecutar los 3 motores siempre
  - Comparar resultados
  - Decidir por consenso

  POR CADA CELDA DE HORARIO:
  1. Ejecutar motor OCR sobre el recorte
  2. Crear registro en ocr_pasadas:
     - motor, motor_version, pasada_num
     - valor_crudo (lo que leyo: "0749")
     - valor_interpret (normalizado: 07:49)
     - confianza (score del motor)
     - bbox (donde detecto el texto)
     - tiempo_ms (cuanto tardo)

  POR CADA ZONA DE HEADER:
  - Mismo proceso pero para campos de texto:
    periodo_anio, rango, apellidos_nombres, cargo, dependencia,
    regimen, tarjeta_numero, codigo_rams, mes lateral
  - Los resultados se guardan directamente en las tablas de seccion
    (sec_identificacion, sec_periodo, sec_empleado, sec_meses_laterales)

TABLAS BD: ocr_pasadas (~558 por tarjeta), tablas de seccion (update valores)
ESTADO:    cara.estado = 'ocr_en_curso' -> 'ocr_completado'
LIBRERIA:  PaddleOCR, pytesseract, easyocr
```

### PASO 10: Post-procesamiento y decision

```
ENTRADA: resultados OCR de todos los motores por celda
SALIDA:  sec_dia_celdas actualizado con valor final aceptado

PROCESO POR CADA CELDA DE HORARIO:
  1. Recopilar resultados de todos los motores (de ocr_pasadas)
  2. Limpiar y normalizar cada valor:
     - "0749" -> "07:49"
     - "01300" -> "13:00"
     - "8:00" -> "08:00"
     - Quitar espacios, caracteres no numericos
  3. Decidir valor final:
     a. Si todos coinciden: metodo_decision = 'coincidencia'
     b. Si 2 de 3 coinciden: metodo_decision = 'mayoria'
     c. Si ninguno coincide pero 1 tiene confianza > 0.90:
        metodo_decision = 'mayor_confianza'
     d. Si todo es ambiguo: estado = 'ilegible',
        requiere_revision = true
  4. Actualizar sec_dia_celdas:
     - valor_crudo, valor_limpio
     - confianza (del motor ganador)
     - motor_final, metodo_decision
     - estado = 'con_dato' o 'ilegible'

  REGLAS DE LIMPIEZA:
  - Si valor tiene 3 digitos (ej: "800"): interpretar como "08:00"
  - Si valor tiene 4 digitos (ej: "0800"): interpretar como "08:00"
  - Si valor tiene 5 digitos (ej: "01300"): interpretar como "13:00"
  - Si minutos > 59 o hora > 23: fuera_rango = true
  - Si hora de entrada > hora de salida: generar incidencia

TABLAS BD: sec_dia_celdas (update valor final)
```

### PASO 11: Validacion e incidencias

```
ENTRADA: cara con OCR completado y valores finales
SALIDA:  registros en incidencias

PROCESO:
  Ejecutar todas las reglas de reglas_validacion activas:

  VALIDACIONES DE CELDA:
  - Hora fuera de rango (ej: manana_entrada fuera de 06:00-10:00)
  - Hora imposible (minutos > 59)
  - Entrada > salida (ej: llego 14:00, salio 08:00)
  - Manana salida > tarde entrada (se fue a las 14:00 y volvio a las 13:00)
  - Firma ausente con horario presente
  - Horario presente con firma ausente
  - Motores no coinciden (conf < threshold)
  - Dato en dia inexistente

  VALIDACIONES DE SECCION:
  - Periodo ilegible o incoherente
  - Nombre ilegible
  - Mes lateral no coincide con periodo
  - Footer contradice sellos (dice vacaciones pero no hay sello)

  POR CADA INCIDENCIA DETECTADA:
  1. Buscar codigo en catalogo_incidencias
  2. Crear registro en incidencias:
     - catalogo_id, cara_id, celda_id (segun donde esta el problema)
     - descripcion, valor_detectado, valor_esperado
     - estado = 'detectada'
     - detectada_por = 'regla_auto'
     - regla_id = FK a la regla que disparo
     - prioridad = segun severidad del catalogo

  ACTUALIZAR CARA:
  - confianza_gral = promedio de todas las celdas
  - requiere_revision = true si hay incidencias criticas/altas
  - prioridad_rev = segun la peor incidencia

TABLAS BD: incidencias, caras (update confianza, revision)
ESTADO:    cara.estado = 'ocr_completado' -> 'validado' o 'revision_humana'
```

### PASO 12: Emparejamiento Cara A <-> Cara B

```
ENTRADA: caras procesadas del mismo documento
SALIDA:  caras.cara_pareja_id vinculado

PROCESO:
  1. Agrupar caras por documento_id
  2. Dentro de cada documento, buscar parejas:

  ESTRATEGIA (por orden de prioridad):
  a. POSICION: paginas consecutivas (pag 1=Cara A, pag 2=Cara B)
  b. VALIDACION: verificar que coincidan:
     - tarjeta_numero (sec_identificacion) iguales
     - nombre_normaliz (sec_empleado) iguales o similares
     - periodo (sec_periodo) iguales
  c. Si posicion + validacion coinciden: pareja confirmada
  d. Si posicion ok pero datos no coinciden: incidencia
  e. Si una cara no tiene pareja: incidencia "cara huerfana"

  ACTUALIZAR:
  - cara_A.cara_pareja_id = cara_B.id
  - cara_B.cara_pareja_id = cara_A.id
  - pareja_validada = true (si datos coinciden)

TABLAS BD: caras (update cara_pareja_id, pareja_validada)
FASE: 4 (no es MVP)
```

---

## 5. MAPA PIPELINE <-> TABLAS BD

```
Referencia rapida de que paso llena que tabla:

PASO  │ ACCION                    │ TABLAS QUE SE LLENAN/ACTUALIZAN
══════╪═══════════════════════════╪═══════════════════════════════════════
  1   │ Ingesta PDF               │ documentos (INSERT)
  2   │ Extraer paginas           │ caras (INSERT), documentos (UPDATE)
  3   │ Clasificar cara           │ caras (UPDATE tipo_cara, es_tarjeta)
  4   │ Preprocesar imagen        │ caras (UPDATE img_preprocesada, calidad)
  5   │ Segmentar zonas           │ sec_identificacion, sec_periodo,
      │                           │ sec_empleado, sec_meses_laterales,
      │                           │ sec_footer_campos (INSERT)
  6   │ Segmentar tabla           │ sec_dias (INSERT 31), sec_dia_celdas
      │                           │ (INSERT 186)
  7   │ Detectar sellos           │ sec_sellos, sello_dias (INSERT),
      │                           │ sec_dias, sec_dia_celdas (UPDATE estado)
  8   │ Detectar firmas           │ sec_dia_celdas (UPDATE firma_presente),
      │                           │ ocr_pasadas (INSERT motor=detector_firma)
  9   │ OCR multi-motor           │ ocr_pasadas (INSERT ~558),
      │                           │ secciones header (UPDATE valores OCR)
 10   │ Post-proceso y decision   │ sec_dia_celdas (UPDATE valor final)
 11   │ Validacion                │ incidencias (INSERT), caras (UPDATE)
 12   │ Emparejamiento A<->B      │ caras (UPDATE cara_pareja_id)
══════╧═══════════════════════════╧═══════════════════════════════════════

REGISTROS CREADOS POR TARJETA (2 caras):
  documentos:          (compartido)
  caras:               2
  sec_identificacion:  2
  sec_periodo:         2
  sec_empleado:        2
  sec_meses_laterales: 3
  sec_dias:            31
  sec_dia_celdas:      186
  ocr_pasadas:         ~558
  sec_footer_campos:   ~7
  sec_sellos:          ~1
  sello_dias:          ~4
  incidencias:         ~10
  TOTAL:               ~808 registros por tarjeta
```

---

## 6. FRONTEND — VISTAS PRINCIPALES

### 6.1 Dashboard general

```
PROPOSITO: Vista inicial del administrador/auditor.
           Resumen de estado de procesamiento.

CONTENIDO:
  +----------------------------------------------------------+
  |  OCR PROYECT — Dashboard                                  |
  +----------------------------------------------------------+
  |                                                            |
  |  Documentos: 1,234    Caras: 24,680    Tarjetas: 12,340   |
  |                                                            |
  |  +-----------+  +-----------+  +-----------+               |
  |  | Pendiente |  | Procesado |  | Validado  |               |
  |  |   3,456   |  |  18,224   |  |   3,000   |               |
  |  +-----------+  +-----------+  +-----------+               |
  |                                                            |
  |  Precision OCR promedio: 91.3%                             |
  |  Celdas con revision pendiente: 45,230                     |
  |  Incidencias abiertas: 12,456                              |
  |                                                            |
  |  [Ultimos documentos procesados]                           |
  |  [Grafico de progreso por lote]                            |
  |  [Top 10 empleados con mas incidencias]                    |
  +----------------------------------------------------------+

DATOS: queries sobre caras, sec_dia_celdas, incidencias (aggregados)
```

### 6.2 Lista de documentos/caras

```
PROPOSITO: Navegar los PDFs y caras procesadas.
           Filtrar, buscar, ordenar.

  +----------------------------------------------------------+
  |  Documentos  >  doc0637...pdf  >  10 paginas              |
  +----------------------------------------------------------+
  |  Buscar: [___________]  Filtros: [Estado v] [Lote v]      |
  +----------------------------------------------------------+
  |  # | Pagina | Tipo | Empleado          | Conf. | Estado   |
  |  1 |   1    | A    | SALAS QUINTO      | 87%   | validado |
  |  2 |   2    | B    | SALAS QUINTO      | 92%   | validado |
  |  3 |   3    | A    | RODRIGUEZ FLORES  | 45%   | revision |  <- click
  |  4 |   4    | B    | RODRIGUEZ FLORES  | 88%   | validado |
  | ...                                                        |
  +----------------------------------------------------------+

COMPONENTE: TanStack Table con sort, filter, pagination
DATOS: JOIN caras + sec_empleado + confianza
CLICK EN FILA: abre Digital Twin (6.3)
```

### 6.3 Digital Twin (LA VISTA PRINCIPAL)

```
PROPOSITO: Ver la imagen escaneada y los datos extraidos LADO A LADO.
           El revisor puede comparar visualmente, hacer zoom,
           y corregir cualquier celda directamente.

  +----------------------------------------------------------+
  |  Digital Twin — Tarjeta #21, RODRIGUEZ FLORES, Cara A     |
  |  Periodo: 24 DIC 2018 - 23 ENE 2019  |  Conf: 45%        |
  +---------------------------+------------------------------+
  |                           |                              |
  |   IMAGEN ESCANEADA        |   DATOS EXTRAIDOS            |
  |                           |                              |
  |   +-------------------+   |   Empleado: RODRIGUEZ FLORES |
  |   | [imagen completa  |   |   Cargo: ASIST. ADMINIST.    |
  |   |  de la cara con   |   |   Dep: UDAVIT.PUNO           |
  |   |  zoom/pan]        |   |                              |
  |   |                   |   |   DIA | M.E  | M.S  | T.E  ..|
  |   |  *click en celda  |   |   16  | 0800 | 1300 | 1304 ..|
  |   |   = zoom a esa    |   |   17  | 0800 |[1300]| ---  ..|
  |   |   celda*          |   |   18  | ---  | ---  | ---  ..|
  |   |                   |   |   ...                        |
  |   +-------------------+   |                              |
  |                           |   [1300] = celda seleccionada|
  |   ZOOM CELDA:             |   -> valor: "1300"           |
  |   +--------+              |   -> limpio: 13:00           |
  |   | [zoom  |              |   -> conf: 0.45  ⚠          |
  |   |  de la |              |   -> motor: paddle           |
  |   |  celda |              |   -> [CORREGIR]  [OK]        |
  |   |  sel.] |              |                              |
  |   +--------+              |   Motores:                   |
  |                           |     paddle: "1300" (0.45)    |
  |   Incidencias (3):        |     tesseract: "1308" (0.38) |
  |   ! Conf. baja dia 17     |     easyocr: "B00" (0.22)   |
  |   ! Firma sin horario d22 |                              |
  |   ! Motores no coinciden  |                              |
  +---------------------------+------------------------------+

INTERACCIONES:
  - Click en celda de la tabla: zoom en la imagen a esa celda
  - Click en celda de la imagen: selecciona la celda en la tabla
  - Boton CORREGIR: abre modal para editar valor
    -> Crea registro en 'revisiones'
    -> Actualiza sec_dia_celdas.fue_corregido = true
  - Boton OK: confirma valor actual
    -> Crea revision tipo='confirmacion'
  - Flechas: navegar a la siguiente cara con revision pendiente

COMPONENTES:
  - Panel izquierdo: imagen con react-zoom-pan-pinch
  - Panel derecho: tabla de datos con celdas coloreadas por confianza
    - Verde (>0.85): OK
    - Amarillo (0.50-0.85): revisar
    - Rojo (<0.50): ilegible
    - Gris: vacio
    - Morado: tapado por sello
  - Panel inferior: detalle de celda seleccionada + motores OCR

DATOS: cara + todas sus secciones + sec_dias + sec_dia_celdas +
       ocr_pasadas + incidencias
```

### 6.4 Cola de revision humana

```
PROPOSITO: Lista priorizada de caras que necesitan revision.
           Asignable a revisores.

  +----------------------------------------------------------+
  |  Cola de Revision  |  Pendientes: 45,230  |  Hoy: 234    |
  +----------------------------------------------------------+
  |  Filtros: [Prioridad v] [Tipo v] [Asignado v]            |
  +----------------------------------------------------------+
  |  Prioridad | Tarjeta | Empleado        | Problema     | > |
  |  1 URGENTE | #21     | RODRIGUEZ FLORES| 12 ilegibles | > |
  |  2 ALTA    | #45     | MAMANI QUISPE   | 5 no coincid | > |
  |  3 MEDIA   | #102    | PEREZ LUNA      | 2 fuera rango| > |
  +----------------------------------------------------------+

CLICK EN >: abre Digital Twin con esa cara
FILTRO "Mis asignadas": solo las del revisor logueado
ORDENADO POR: prioridad ASC, confianza ASC (peores primero)

DATOS: caras WHERE requiere_revision = true
       JOIN incidencias WHERE estado = 'detectada'
```

### 6.5 Reportes dinamicos

```
PROPOSITO: Consultas y reportes para auditoria.
           Tablas dinamicas con filtros, agrupacion, exportacion.

REPORTES DISPONIBLES:

  1. ASISTENCIA POR EMPLEADO:
     - Input: nombre o nombre_normaliz
     - Output: todos los periodos, dias, horarios de ese empleado
     - Fuente: sec_empleado -> caras -> sec_dias -> sec_dia_celdas

  2. ASISTENCIA POR DEPENDENCIA:
     - Input: codigo dependencia
     - Output: todos los empleados de esa oficina con su asistencia
     - Agrupado por periodo

  3. INCIDENCIAS POR TIPO:
     - Input: rango de fechas, tipo de incidencia
     - Output: todas las incidencias con detalle
     - Drill-down: click = abre digital twin

  4. PRECISION OCR:
     - Por motor: % de aciertos de paddle vs tesseract vs easyocr
     - Por zona: header es mas facil que celdas manuscritas
     - Evolucion: mejora conforme se calibran parametros?

  5. PROGRESO DE REVISION:
     - Por revisor: cuantas celdas/hora revisa cada uno
     - Por lote: % completado de cada lote de PDFs
     - Estimacion: a este ritmo, cuanto falta?

  6. CRUCES CARA A vs CARA B:
     - Tarjetas con datos inconsistentes entre caras
     - Caras huerfanas (sin pareja)

COMPONENTE: TanStack Table + graficos con Recharts o Chart.js
EXPORTACION: CSV, Excel (xlsx), PDF
```

---

## 7. ALMACENAMIENTO DE IMAGENES

```
ESTRUCTURA DE DIRECTORIOS:

/storage/
  /pdfs/
    /{lote}/
      {archivo_original}.pdf

  /images/
    /{documento_id}/
      page_{N}.png                      # imagen original (cara)
      page_{N}_prep.png                 # imagen preprocesada
      /{cara_id}/
        identificacion.png             # recorte zona numero+RAMS
        periodo.png                    # recorte zona periodo
        periodo_anio.png               # recorte sub-zona ano
        periodo_rango.png              # recorte sub-zona rango
        empleado.png                   # recorte zona empleado completa
        empleado_nombre.png            # recorte sub-zona nombre
        empleado_cargo.png             # recorte sub-zona cargo
        empleado_dependencia.png       # recorte sub-zona dependencia
        empleado_regimen.png           # recorte sub-zona regimen
        mes_lateral_1.png              # recorte mes superior
        mes_lateral_2.png              # recorte mes inferior (si existe)
        footer_vacaciones.png          # recorte celda vacaciones
        footer_lcgh.png                # recorte celda LCGH
        footer_lsgh.png                # recorte celda LSGH
        footer_firma.png               # recorte firma responsable
        /dia_{N}/
          fila.png                     # recorte fila completa
          manana_entrada.png           # recorte celda
          manana_salida.png
          tarde_entrada.png
          tarde_salida.png
          firma_entrada.png
          firma_salida.png

VOLUMENES:
  - Imagenes originales:   1M x ~600KB = ~600 GB
  - Imagenes preprocesadas: 1M x ~400KB = ~400 GB
  - Recortes por cara:     ~15 archivos x 1M = 15M archivos x ~20KB = ~300 GB
  - Recortes por celda:    186 x 500K tarjetas x ~5KB = ~465 GB
  - TOTAL ESTIMADO: ~1.8 TB (menos que los 3.5 TB iniciales)

FORMATO:
  - Original/preprocesada: PNG (sin perdida, para OCR)
  - Recortes para frontend: considerar WebP (50% menor)
  - Conversion a WebP puede ser lazy (bajo demanda)

FASE FUTURA: migrar a S3/MinIO si escala mas alla del disco local
```

---

## 8. ESTRUCTURA DE CARPETAS DEL PROYECTO

```
/OCR PROYECT/
  /docs/
    PLAN.md                     # este archivo
    PLAN_V0.md                  # backup version anterior
    PLAN_BD.md                  # plan BD actual (V1)
    PLAN_BD_V0.md               # plan BD version anterior
    PLAN_BD_V1.md               # plan BD V1 (copia versionada)

  /backend/
    /app/
      __init__.py
      main.py                   # FastAPI app, CORS, lifespan
      config.py                 # settings, env vars
      database.py               # SQLAlchemy engine, session
      /models/                  # SQLAlchemy models (1 archivo por tabla)
        documento.py
        cara.py
        sec_identificacion.py
        sec_periodo.py
        sec_empleado.py
        sec_meses_laterales.py
        sec_dias.py
        sec_dia_celdas.py
        ocr_pasadas.py
        sec_footer_campos.py
        sec_sellos.py
        sello_dias.py
        sec_anotaciones.py
        revision.py
        catalogo_incidencia.py
        regla_validacion.py
        incidencia.py
        resolucion.py
        enums.py                # todos los 22 ENUMs
      /schemas/                 # Pydantic schemas (request/response)
        documento.py
        cara.py
        ...
      /api/                     # FastAPI routers
        documentos.py           # CRUD + upload PDF
        caras.py                # listar, filtrar, detalle
        celdas.py               # detalle celda, corregir
        revisiones.py           # crear revision
        incidencias.py          # listar, resolver
        reportes.py             # queries de reportes
        pipeline.py             # trigger procesamiento
      /services/                # logica de negocio
        ingesta.py              # paso 1-2
        clasificacion.py        # paso 3
        preprocesamiento.py     # paso 4
        segmentacion.py         # paso 5-6
        deteccion_sellos.py     # paso 7
        deteccion_firmas.py     # paso 8
        ocr_engine.py           # paso 9
        post_proceso.py         # paso 10
        validacion.py           # paso 11
        emparejamiento.py       # paso 12
      /ocr/                     # wrappers de motores OCR
        paddle_wrapper.py
        tesseract_wrapper.py
        easyocr_wrapper.py
        base_engine.py          # interfaz comun
    /migrations/                # Alembic
      /versions/
      env.py
      alembic.ini
    requirements.txt
    Dockerfile

  /frontend/
    /src/
      /components/              # componentes reutilizables
        DataTable.tsx            # TanStack Table wrapper
        ImageViewer.tsx          # zoom/pan de imagen
        CellDetail.tsx           # detalle de celda + motores
        ConfidenceBadge.tsx      # badge de color por confianza
        StatusBadge.tsx          # badge de estado
      /pages/
        Dashboard.tsx            # vista 6.1
        DocumentList.tsx         # vista 6.2
        DigitalTwin.tsx          # vista 6.3 (LA PRINCIPAL)
        ReviewQueue.tsx          # vista 6.4
        Reports.tsx              # vista 6.5
      /hooks/
        useApi.ts                # fetch wrapper
        useCara.ts               # datos de una cara completa
      /types/
        index.ts                 # tipos TS para las 18 tablas
      App.tsx
      main.tsx
    package.json
    vite.config.ts
    tailwind.config.ts
    tsconfig.json

  /storage/                     # NO en git, solo en servidor
    /pdfs/
    /images/

  docker-compose.yml            # PostgreSQL + backend + frontend
  .env                          # variables de entorno
  .gitignore
```

---

## 9. FASES DE IMPLEMENTACION (detalladas)

### FASE 1: Fundacion

```
OBJETIVO: Tener el proyecto corriendo de punta a punta con 1 PDF.
DURACION ESTIMADA: la necesaria

TAREAS:
  1.1 Setup del entorno:
      - PostgreSQL 18 corriendo
      - Python 3.12 con venv
      - Node.js + npm
      - Crear estructura de carpetas

  1.2 Base de datos:
      - Crear los 22 ENUMs
      - Crear las 18 tablas con Alembic
      - Insertar catalogo_incidencias (~130 registros)
      - Insertar reglas_validacion (~50 registros)
      - Verificar constraints e indices

  1.3 Backend basico:
      - FastAPI app con CORS
      - SQLAlchemy models para las 18 tablas
      - Pydantic schemas basicos
      - API: POST /documentos (upload PDF)
      - API: GET /documentos, GET /caras
      - API: GET /caras/{id}/detalle (cara + secciones + dias + celdas)

  1.4 Frontend basico:
      - Vite + React + TypeScript setup
      - Tailwind + shadcn/ui configurado
      - Pagina de upload de PDF
      - Lista de documentos (tabla basica)

  1.5 Pipeline minimo (1 motor):
      - Ingesta PDF -> imagenes (pasos 1-2)
      - Clasificacion basica cara A/B (paso 3)
      - Segmentacion de zonas simplificada (paso 5)
      - Segmentacion de tabla en filas/celdas (paso 6)
      - OCR con PaddleOCR solo (paso 9, 1 motor)
      - Guardar resultados en BD

  RESULTADO: subir 1 PDF y ver las caras procesadas en el frontend
```

### FASE 2: Pipeline completo

```
OBJETIVO: Pipeline robusto con multi-motor y preprocesamiento.

TAREAS:
  2.1 Preprocesamiento completo (paso 4)
  2.2 Segmentacion de zonas mejorada (paso 5 completo)
  2.3 Deteccion de sellos (paso 7)
  2.4 Deteccion de firmas (paso 8)
  2.5 Agregar Tesseract como 2do motor
  2.6 Agregar EasyOCR como 3er motor
  2.7 Estrategia de decision multi-motor (paso 10)
  2.8 Post-procesamiento y limpieza de valores

  RESULTADO: OCR con 3 motores, sellos y firmas detectados
```

### FASE 3: Frontend interactivo

```
OBJETIVO: Digital twin funcional + cola de revision.

TAREAS:
  3.1 Digital Twin completo (vista 6.3)
      - Panel de imagen con zoom/pan
      - Panel de datos con tabla de celdas
      - Click en celda = zoom a esa celda
      - Colores por confianza
      - Detalle de celda con resultados de motores
  3.2 Correccion manual de celdas
      - Modal de edicion
      - Crear registro en revisiones
      - Actualizar celda
  3.3 Cola de revision (vista 6.4)
  3.4 Dashboard basico (vista 6.1)
  3.5 Reportes basicos (vista 6.5)

  RESULTADO: revisor puede corregir celdas con digital twin
```

### FASE 4: Validacion y cruces

```
OBJETIVO: Sistema de incidencias automatico + cruce A<->B.

TAREAS:
  4.1 Implementar reglas de validacion (paso 11)
  4.2 Sistema de incidencias automatico
  4.3 Validacion cruzada entre motores
  4.4 Emparejamiento Cara A <-> Cara B (paso 12)
  4.5 Cruce de datos entre caras pareadas
  4.6 Validacion de meses laterales vs periodo
  4.7 Reportes de cruces

  RESULTADO: incidencias se generan automaticamente
```

### FASE 5: Escala y produccion

```
OBJETIVO: Procesar los 1,000,000 de paginas.

TAREAS:
  5.1 Procesamiento batch (colas con Celery o similar)
  5.2 Workers paralelos para OCR
  5.3 Optimizacion de queries (EXPLAIN ANALYZE, indices)
  5.4 Cache de imagenes para frontend
  5.5 Autenticacion y roles
  5.6 Monitoreo y logs
  5.7 Backup automatico de BD + imagenes
  5.8 Azure/Claude Vision para casos dificiles

  RESULTADO: sistema en produccion procesando a escala
```

---

## 10. DEPENDENCIAS E INSTALACION

```
BACKEND (Python 3.12):
  fastapi
  uvicorn
  sqlalchemy[asyncio]
  asyncpg                    # driver async PostgreSQL
  alembic
  pydantic
  pydantic-settings
  python-multipart           # upload de archivos
  paddleocr
  pytesseract
  easyocr
  opencv-python
  Pillow
  PyMuPDF                    # extraccion PDF -> imagen
  numpy
  scikit-image               # preprocesamiento

FRONTEND (Node.js):
  react, react-dom
  typescript
  vite
  tailwindcss
  @shadcn/ui
  @tanstack/react-table
  @tanstack/react-query       # cache de API calls
  react-zoom-pan-pinch        # zoom en imagenes
  axios                       # HTTP client
  recharts                    # graficos para dashboard

SISTEMA:
  PostgreSQL 18
  Python 3.12 (pyenv)
  Node.js 20+ (nvm)
  Tesseract OCR (instalacion sistema)
  CUDA (opcional, para GPU en PaddleOCR)

DOCKER (futuro):
  docker-compose.yml con:
    - postgres:18
    - backend (Dockerfile Python)
    - frontend (Dockerfile Node)
```
