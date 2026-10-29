# 009 - Especificación de Arquitectura de Sistemas, Bounded Contexts y Blueprint de Animación 🏛️📐

---

## 1. Visión y Objetivos

Este roadmap establece la formalización del **Blueprint de Solución y Arquitectura de Sistemas** para el **Proyecto 01 (`projects/proj-01-reconciliation`)**, integrando:
1. **Definición Formal de Dominio (DDD):** Delimitación del Bounded Context `Financial Reconciliation & Settlement Audit` y especificación del *Ubiquitous Language* (Minor Currency Units, Settlement Lag, Fee Drift, FX Slippage, Orphan Records y Ground Truth).
2. **Context Map & Diagrama C4 / Hexagonal (Mermaid.js):** Representación visual de los 4 anillos concéntricos (`domain`, `application`, `infrastructure`, `interfaces`), puertos primarios/secundarios y adaptadores de integración (Core Ledger OLTP, PayPal, Wise, Stripe, Mercado Pago, DuckDB OLAP, OpenPyXL, Marimo, Multi-channel Webhooks).
3. **Data Flow & Pipeline Sequence (Mermaid.js):** Trazabilidad del viaje del dato paso a paso a través de 4 fases de procesamiento.
4. **Especificación del Blueprint Animado (Frame-by-Frame):** Especificación interactiva para ingenieros frontend (SVG/Canvas/React/Figma) con estados, partículas luminosas, transiciones milimétricas y paleta de colores de alto contraste (`#1F4E79`, `#10B981`, `#F59E0B`, `#EF4444`, `#06B6D4`).
5. **Consolidación Documental:** Redacción en `projects/proj-01-reconciliation/docs/006-architecture-and-solution-design.md`, reemplazo de la guía previa parcial y sincronización de índices en `README.md`, `docs/README.md` y `TREE.txt`.

---

## 2. Matriz de Decisiones Técnicas

| Dimensión | Decisión Acordada | Justificación |
| :--- | :--- | :--- |
| **Ubicación del Documento** | `projects/proj-01-reconciliation/docs/006-architecture-and-solution-design.md` | Mantiene el orden de lectura canónico numérico (001 a 006) y consolida la arquitectura hexagonal previa con el nuevo Blueprint de Solución. |
| **Estandarización Gráfica** | Mermaid.js (`flowchart TB` y `sequenceDiagram`) | Renderizado nativo en GitHub, GitLab, editores Markdown y herramientas web sin dependencias binarias externas. |
| **Especificación de Animación** | Tabla de fotogramas (Frame-by-Frame Spec) con tiempos, triggers y coordenadas lógicas | Permite a cualquier desarrollador frontend implementar la animación en SVG/Canvas/React sin ambigüedades. |
| **Paleta de Colores** | Navy Blue (`#1F4E79`), Emerald (`#10B981`), Amber (`#F59E0B`), Crimson (`#EF4444`), Cyan (`#06B6D4`) | Alineada con los estándares de diseño del portafolio y los códigos de severidad FinOps. |

---

## 3. Checklist de Implementación Paso a Paso

### 3.1 Fase 1 — Formalización de Bounded Context y Ubiquitous Language
- [x] **Definir el Bounded Context:** `Financial Reconciliation & Settlement Audit` con límites de contexto, upstream/downstream, y sistemas adyacentes (Core Ledger PostgreSQL/OLTP, pasarelas de pago actuales y placeholders para Stripe y Mercado Pago).
- [x] **Especificar el Ubiquitous Language:**
  - [x] *Minor Currency Units* (aritmética entera en céntimos, erradicación de IEEE 754).
  - [x] *Settlement Lag* (diferencial temporal entre autorización contable y acreditación bancaria).
  - [x] *Fee Drift* (desvío porcentual de comisiones respecto al tope contractual).
  - [x] *FX Slippage* (deslizamiento cambiario implícito en conversiones multimoneda).
  - [x] *Orphan Records* (`ORPHAN_LEDGER` y `ORPHAN_PROVIDER` por fallos de webhooks o red).
  - [x] *Ground Truth* (oráculo sintético de validación con precisión al 100%).

### 3.2 Fase 2 — Diagramación en Mermaid.js
- [x] **Diagrama 1: C4 Component / Hexagonal Architecture:**
  - [x] Modelar Capa Interfaces (CLI Typer, Container DI, Marimo).
  - [x] Modelar Capa Application (Commands, Queries, Ports).
  - [x] Modelar Capa Domain (Entities, Value Objects, Services, Events).
  - [x] Modelar Capa Infrastructure (DuckDB, Parquet, OpenPyXL, Webhooks, Rich).
- [x] **Diagrama 2: Data Flow & Pipeline Sequence:**
  - [x] Step 1: Ingesta heterogénea desde fuentes externas (Wise CSV, PayPal Parquet, Stripe/MercadoPago placeholders).
  - [x] Step 2: Normalización de contrato en Ingestion Adapter.
  - [x] Step 3: Cruce bi-direccional (`FULL OUTER JOIN`) y clasificación en DuckDB.
  - [x] Step 4: Evaluación de SLA Guardrails y despacho multi-interfaz (Excel, Marimo, Slack, Teams, WhatsApp).

### 3.3 Fase 3 — Especificación de Animación Interactiva (Blueprint Frontend)
- [x] **Tabla de Estados y Transiciones (Frame-by-Frame Animation Spec):**
  - [x] Estado 0: Reposo / Topología de Red inactiva.
  - [x] Estado 1: Emisión y flujo de paquetes de transacciones heterogéneas.
  - [x] Estado 2: Convergencia en el Ingestion Adapter y normalización de esquema.
  - [x] Estado 3: Procesamiento vectorizado en DuckDB In-Memory y bifurcación de auditoría.
  - [x] Estado 4: Evaluación de Guardrails y ramificación de alertas/entregables.
- [x] **Especificación de Estilos y Partículas:** Definición de paleta cromática, glow effects, stroke widths y directivas CSS/Keyframes sugeridas.

### 3.4 Fase 4 — Consolidación Documental y Calidad
- [x] Redactar `projects/proj-01-reconciliation/docs/006-architecture-and-solution-design.md`.
- [x] Eliminar el archivo redundante `projects/proj-01-reconciliation/docs/006-hexagonal-architecture-cli-and-dx-guide.md`.
- [x] Actualizar enlaces en `projects/proj-01-reconciliation/README.md` y `projects/proj-01-reconciliation/docs/README.md`.
- [x] Regenerar `TREE.txt`.
- [x] Ejecutar `make stack/check` para asegurar que el quality gate continúe al 100% en verde.
