# OCR PROYECT - Plan de Implementación V1

## Stack Elegido

### Frontend: React + Vite + TypeScript
- **Vite** — build instantáneo, HMR ultra rápido
- **React 19** — lo más moderno
- **TypeScript** — tipado fuerte para 15 tablas
- **Tailwind CSS** — estilos rápidos sin CSS custom
- **shadcn/ui** — componentes profesionales (tablas, modals, badges)
- **React Image Crop/Zoom** — para ver recortes de celdas
- **TanStack Table** — tablas interactivas con sort, filter, pagination

### Backend: Python FastAPI
- **FastAPI** — async, rápido, auto-docs con Swagger
- **SQLAlchemy 2.0** — ORM moderno para PostgreSQL
- **Alembic** — migraciones de BD
- **Pydantic** — validación de datos
- El OCR corre en Python (PaddleOCR, Tesseract, etc.)

### Base de Datos: PostgreSQL 18
- 15 tablas según diseño aprobado
- Índices optimizados para 400M+ registros

### OCR Engines (a probar):
- PaddleOCR (free, bueno para manuscrito)
- Tesseract (free, baseline)
- EasyOCR (free, bueno para manuscrito)
- Azure Document Intelligence / Claude Vision (API, para escalado)

---

## Fases de Implementación

### FASE 1: Fundación (AHORA)
1. Crear estructura de carpetas del proyecto
2. Crear esquema SQL completo (15 tablas)
3. Inicializar BD PostgreSQL
4. Setup FastAPI backend básico
5. Setup React frontend con Vite

### FASE 2: OCR Pipeline básico
1. Instalar motores OCR (PaddleOCR + Tesseract)
2. Script de ingesta: PDF → imágenes
3. Pre-procesamiento: deskew, binarización
4. Segmentación: detectar zonas de la tarjeta
5. OCR por zona → guardar en BD

### FASE 3: Frontend interactivo
1. Vista de lista de documentos/caras
2. Vista de Digital Twin (imagen + datos lado a lado)
3. Vista de revisión de celdas con zoom
4. Cola de revisión humana
5. Dashboard de métricas

### FASE 4: Validación y Edge Cases
1. Implementar reglas de validación
2. Sistema de incidencias automático
3. Validación cruzada entre motores
4. Cruce Cara A + Cara B

### FASE 5: Escala
1. Procesamiento batch (miles de PDFs)
2. Optimización de queries
3. Caché de imágenes
4. Workers paralelos para OCR
