# 006 — Arquitectura de Sistemas, Bounded Contexts y Blueprint de Solución 🏛️📐

> **Proyecto:** `projects/proj-01-reconciliation` (Fintech Reconciliation Engine)  
> **Bounded Context:** `Financial Reconciliation & Settlement Audit`  
> **Patrón Arquitectónico:** Clean / Hexagonal Architecture (Ports & Adapters)  
> **Motor Analítico:** DuckDB In-Memory Columnar OLAP Engine  
> **Roadmap de Referencia:** [`docs/roadmap/009-architecture-and-solution-design-blueprint.md`](../../../docs/roadmap/009-architecture-and-solution-design-blueprint.md)

---

## 1. Visión General del Sistema y Definición de Bounded Context

En la operativa fintech de escala transaccional, el libro contable interno (*Internal Core Ledger*) y los extractos emitidos por pasarelas de pago y entidades bancarias (*External Settlement Statements*) evolucionan en bases de datos desacopladas, con distintos husos horarios, esquemas heterogéneos y latencias de liquidación asíncronas.

El **Bounded Context `Financial Reconciliation & Settlement Audit`** aísla la responsabilidad de ingerir, normalizar, cruzar bi-direccionalmente y auditar la totalidad de los flujos de dinero de la organización sin contaminar la lógica transaccional de captura de cobros ni los libros mayores corporativos (ERP/GL).

```mermaid
flowchart LR
    subgraph UPSTREAM["🌐 Upstream Systems (Heterogeneous Sources)"]
        CL["Core Ledger OLTP<br/>(PostgreSQL DB / JSON Events)"]
        PP["PayPal Statement<br/>(CSV / Parquet API)"]
        WI["Wise Statement<br/>(CSV / Parquet API)"]
        ST["Stripe Statement<br/>(Placeholder / Extensible Port)"]
        MP["Mercado Pago Statement<br/>(Placeholder / Extensible Port)"]
    end

    subgraph BC["🎯 Bounded Context: Financial Reconciliation & Settlement Audit"]
        INGEST["Ingestion & Contract Normalization Port"]
        ENGINE["DuckDB In-Memory OLAP<br/>Full Outer Join + Vectorized Window Functions"]
        SERVICES["Application Services & Domain Classification<br/>(classify_audit_movement, evaluate_sla_rules)"]
        
        INGEST --> ENGINE
        ENGINE --> SERVICES
    end

    subgraph DOWNSTREAM["📊 Downstream Deliverables & Outbound Interfaces"]
        EXCEL["Interactive Audit Model<br/>(OpenPyXL Dynamic Formulas)"]
        MARIMO["Reactive Root Cause Dashboard<br/>(Marimo :2718 / HTML Snapshot)"]
        ALERTS["FinOps Alerting Dispatcher<br/>(Slack Block Kit / Teams / WhatsApp)"]
    end

    CL -->|Extractos Internos| INGEST
    PP -->|Liquidaciones Brutas/Netas| INGEST
    WI -->|Liquidaciones Multidivisa| INGEST
    ST -.->|Futura Integración| INGEST
    MP -.->|Futura Integración| INGEST

    SERVICES --> EXCEL
    SERVICES --> MARIMO
    SERVICES --> ALERTS
```

### 1.1 Límites de Contexto e Integración

1. **Upstream (Sistemas Emisores):**
   - **Internal Core Ledger:** Fuente de verdad interna (PostgreSQL/OLTP) que registra autorizaciones comerciales, IDs de transacción y montos brutos adeudados.
   - **Statement Providers (Pasarelas de Pago):** Fuentes externas de liquidación bancaria. Implementado nativamente para **PayPal** y **Wise**, con puertos extensibles preparados para **Stripe** y **Mercado Pago**.
2. **Motor Núcleo (In-Memory Processing Boundary):**
   - El procesamiento no realiza bloqueos ni mutaciones sobre las bases de datos transaccionales. Opera en memoria volátil o mediante almacenamiento columnar Parquet de acceso aleatorio sub-milisegundo.
3. **Downstream (Consumidores de Auditoría):**
   - **Auditoría Financiera / CFO:** Consumo del libro interactivo Excel.
   - **FinOps & Tesorería:** Navegación exploratoria reactiva en Marimo y recepción de alertas asíncronas de violación de SLA vía webhooks.

---

## 2. Ubiquitous Language (Lenguaje Ubicuo de Dominio)

La siguiente tabla establece la terminología formal de negocio y su representación canónica en el código de dominio:

| Concepto de Dominio | Representación en Código | Definición Formal y Regla de Negocio |
| :--- | :--- | :--- |
| **Minor Currency Units** | `amount_cents: int` en `Money` | Representación monetaria atómica mediante enteros (céntimos/satoshis). Prohíbe el uso de tipos de coma flotante (`float`) para prevenir errores de redondeo acumulado bajo la especificación IEEE 754. |
| **Settlement Lag** | `lag_hours: float` / `SETTLEMENT_LAG` | Diferencial temporal $(\Delta t = t_{\text{provider}} - t_{\text{ledger}})$ medido en horas entre el registro de la transacción y su liquidación bancaria efectiva. Clasificado como anomalía operativa si $\Delta t > 24\text{ h}$ o excede el SLA de 72 horas. |
| **Fee Drift** | `provider_fee` / `FEE_DRIFT` | Fuga de capital por comisión indebida. Ocurre cuando la tarifa relativa porcentual $\left(\frac{|\text{Fee}|}{|\text{Gross}|} \times 100\right)$ supera el techo contractual permitido (ej. $5.0\%$). |
| **FX Slippage** | `FX_SLIPPAGE` / `implicit_fx_rate` | Deslizamiento del tipo de cambio aplicado por el proveedor en liquidaciones multidivisa frente al tipo pactado, generando descalce de varianza mayor a $\pm 0.01$ unidades de divisa. |
| **Orphan Records** | `ORPHAN_LEDGER` / `ORPHAN_PROVIDER` | Transacciones asimétricas resultantes de fallas de webhook, timeouts o errores de red: <br/>• **`ORPHAN_LEDGER`:** Registro interno sin confirmación bancaria.<br/>• **`ORPHAN_PROVIDER`:** Cobro en pasarela bancaria sin asiento en el libro contable. |
| **Exact Match** | `EXACT_MATCH` | Cuadratura perfecta $(\text{Varianza} = \$0.00)$ donde identificador, divisa, fecha y montos coinciden íntegramente dentro de los umbrales de tolerancia de la pasarela. |
| **Ground Truth** | `ReconciliationGroundTruth` | Oráculo sintético generado con semillas deterministas para contrastar matemáticamente la precisión (100% de recall y specificity) del pipeline SQL. |

---

## 3. Diagrama 1: C4 Component / Arquitectura Hexagonal

La arquitectura se articula en 4 anillos concéntricos desacoplados siguiendo el principio de inversión de dependencias: las capas internas nunca conocen los detalles de las capas externas.

```mermaid
flowchart TB
    subgraph INTERFACES["🔌 Layer 4: Primary / Driving Adapters (Interfaces)"]
        CLI["CLI Application<br/><code>interfaces/cli/app.py</code><br/>(Typer Multi-Command Engine)"]
        FASTAPI["FastAPI Web Control Plane<br/><code>interfaces/api/app.py</code><br/>(OpenAPI / Swagger / Real-Time Webhooks)"]
        DTOS["Pydantic v2 Edge DTOs<br/><code>interfaces/api/dtos/</code><br/>(Runtime Validation in Rust)"]
        CONTAINER["Dependency Container<br/><code>interfaces/cli/container.py</code><br/>(IoC & Dependency Assembly)"]
        ENTRYPOINTS["POSIX Binaries<br/><code>bin/{api, reconcile-cli, ingest, transform, export, serve, monitor}</code>"]
        MARIMO_APP["Interactive Dashboard UI<br/><code>src/reconciliation/interfaces/web/marimo/reconciliation_rca.py</code><br/>(Marimo Reactive DAG)"]
        
        ENTRYPOINTS --> CLI
        ENTRYPOINTS --> FASTAPI
        FASTAPI --> DTOS
        FASTAPI --> CONTAINER
        CLI --> CONTAINER
        MARIMO_APP -.->|Queries| PORTS_IN
    end

    subgraph APPLICATION["⚙️ Layer 2: Application Layer (Use Cases & Contracts)"]
        subgraph COMMANDS["Use Case Command Handlers"]
            CMD_GEN["GenerateSyntheticDataHandler"]
            CMD_REC["RunReconciliationHandler"]
            CMD_EXP["ExportExcelAuditHandler"]
            CMD_MON["EvaluateFinOpsGuardrailsHandler"]
        end

        subgraph QUERIES["Query Handlers (Read Models)"]
            QRY_SUM["GetReconciliationSummaryHandler"]
            QRY_RCA["GetRCAAnalyticsHandler"]
            QRY_TOP["GetTopVariancesByCurrencyHandler"]
        end

        subgraph PORTS_IN["Driving & Driven Ports (Protocols)"]
            PORT_ENG["ReconciliationEnginePort"]
            PORT_STORAGE["ReconciliationStoragePort"]
            PORT_EXCEL["AuditWorkbookExporterPort"]
            PORT_ALERT["AlertNotifierPort"]
            PORT_GEN["SyntheticGeneratorPort"]
            PORT_STMT["StatementProviderPort<br/>(PayPal / Wise / Stripe / MP)"]
        end

        CONTAINER --> COMMANDS
        CONTAINER --> QUERIES
        COMMANDS --> PORTS_IN
        QUERIES --> PORTS_IN
    end

    subgraph DOMAIN["💎 Layer 1: Pure Domain Layer (Business Logic)"]
        VO["Value Objects<br/><code>Money(MinorCurrencyUnits), Currency, AuditStatus, SeverityLevel</code>"]
        ENTITIES["Entities & Aggregates<br/><code>LedgerEntry, StatementRow, ReconciliationMatch, FinOpsThresholds</code>"]
        SERVICES["Pure Domain Services<br/><code>classify_audit_movement(), evaluate_sla_rules()</code>"]
        EVENTS["Domain Events<br/><code>ReconciliationCompletedEvent, SLABreachDetectedEvent</code>"]
        
        COMMANDS --> DOMAIN
        SERVICES --> ENTITIES
        ENTITIES --> VO
        SERVICES --> EVENTS
    end

    subgraph INFRASTRUCTURE["🏗️ Layer 3: Secondary / Driven Adapters (Infrastructure)"]
        AD_DUCK["DuckDB OLAP Adapter<br/><code>infrastructure/persistence/duckdb_adapter.py</code><br/>(In-Memory CTEs, Vectorized Joins & Window Ranking)"]
        AD_PARQ["Parquet Storage Adapter<br/><code>infrastructure/persistence/parquet_storage_adapter.py</code><br/>(Atomic Dataset Read/Write)"]
        AD_PG["Postgres Audit Adapter<br/><code>infrastructure/persistence/postgres_audit_adapter.py</code><br/>(Transactional Audit Runs + SHA256 Signature + Parquet Fallback)"]
        AD_GEN["Synthetic Generator Adapter<br/><code>infrastructure/generators/synthetic_generator_adapter.py</code><br/>(Deterministic Seed Multi-Provider Generator)"]
        AD_XLSX["OpenPyXL Exporter Adapter<br/><code>infrastructure/exporters/openpyxl_excel_adapter.py</code><br/>(Dynamic Accounting Formulas & Formatting)"]
        AD_NOTIF["Multi-Channel Webhook Adapter<br/><code>infrastructure/notifications/webhook_notifier_adapter.py</code><br/>(Slack Block Kit / Teams Cards / WhatsApp Cloud API)"]
        AD_RICH["Rich Terminal Console Adapter<br/><code>infrastructure/notifications/rich_console_adapter.py</code><br/>(Executive Status Banners & KPI Grids)"]

        AD_DUCK -.->|Implements| PORT_ENG
        AD_PARQ -.->|Implements| PORT_STORAGE
        AD_PG -.->|Implements| PORT_STORAGE
        AD_GEN -.->|Implements| PORT_GEN
        AD_GEN -.->|Implements| PORT_STMT
        AD_XLSX -.->|Implements| PORT_EXCEL
        AD_NOTIF -.->|Implements| PORT_ALERT
        AD_RICH -.->|Implements| PORT_ALERT
    end
```

### 3.1 Responsabilidad de Cada Capa Hexagonal

1. **Capa Domain (`src/reconciliation/domain/`):**
   - **Independencia absoluta:** Cero dependencias externas (`duckdb`, `polars`, `openpyxl`, `typer` o `rich` están terminantemente prohibidos).
   - Inmutabilidad a través de dataclasses congeladas (`frozen=True`) y modelos con semántica matemática de libro contable.
2. **Capa Application (`src/reconciliation/application/`):**
   - Orquesta los flujos de negocio mediante `Commands` y `Queries`. Define los `Ports` (contratos abstractos `typing.Protocol`) a través de los cuales la lógica de negocio se conecta con sistemas externos.
3. **Capa Infrastructure (`src/reconciliation/infrastructure/`):**
   - Implementaciones concretas de alto rendimiento (DuckDB, Parquet, OpenPyXL, Webhooks HTTP con payloads JSON estandarizados).
4. **Capa Interfaces (`src/reconciliation/interfaces/`):**
   - Puntos de entrada para el usuario y sistemas (CLI Typer, contenedor IoC, ejecutables POSIX y UI reactiva Marimo).

---

## 4. Diagrama 2: Data Flow & Pipeline Sequence Diagram

Este diagrama especifica la traza completa y el ciclo de vida del dato a través de los 4 estadios fundamentales del motor:

```mermaid
sequenceDiagram
    autonumber
    participant SRC as 🌐 Fuentes Heterogéneas<br/>(Ledger + PayPal + Wise)
    participant AD_ING as 📥 Ingestion Adapter<br/>(Synthetic / File Provider)
    participant ENG as ⚡ DuckDB OLAP Engine<br/>(In-Memory SQL)
    participant DOM as 💎 Domain Services<br/>(Evaluation Rules)
    participant DISP as 🚀 Multi-Channel Dispatcher<br/>(Excel, Marimo, Webhooks)

    Note over SRC,AD_ING: Step 1: Ingesta Heterogénea
    SRC->>AD_ING: Suministro de extractos crudos (CSV / Parquet / JSON)
    Note over AD_ING: Step 2: Normalización de Contrato
    AD_ING->>AD_ING: Normalización a esquema canónico (timestamp UTC, Minor Currency Units en céntimos)
    AD_ING->>ENG: Carga columnar en memoria (read_parquet / Arrow tables)

    Note over ENG: Step 3: Cruce Bi-Direccional & Clasificación SQL
    ENG->>ENG: FULL OUTER JOIN sobre transaction_reference
    ENG->>ENG: Cálculo de métricas vectorizadas (gross_variance, lag_hours, fee_pct)
    ENG->>DOM: Proyección de movimientos conciliados
    DOM->>DOM: classify_audit_movement() [Exact Match, Slippage, Fee Drift, Lag, Orphans]
    DOM->>ENG: Validación de precisión 100% vs Ground Truth
    ENG->>ENG: Persistencia de dataset canónico: reconciled_movements.parquet

    Note over DOM,DISP: Step 4: Evaluación de SLA Guardrails y Despacho
    ENG->>DOM: Métricas agregadas (STP Rate, Gross Variance, Orphan Count)
    DOM->>DOM: evaluate_sla_rules(finops_thresholds.json)
    alt SLA Guardrails Cumplidos (INFO / WARNING)
        DOM->>DISP: GuardrailReport [PASS/WARN]
        DISP->>DISP: Generar Fintech_Reconciliation_Audit_Model.xlsx (OpenPyXL)
        DISP->>DISP: Actualizar vista reactiva en Marimo (:2718 / rca_dashboard.html)
    else Brecha Crítica Detectada (CRITICAL SLA BREACH)
        DOM->>DISP: Disparo de SLABreachDetectedEvent
        DISP->>DISP: Despacho síncrono a Slack Block Kit, Teams & WhatsApp
    end
```

### 4.1 Detalle Técnico de los 4 Pasos del Pipeline

1. **Step 1: Ingesta Heterogénea:**
   - Ingesta de extractos internos (libro contable mayor) y extractos externos (bancos y pasarelas de pago) con diferentes formatos de fecha, convenciones de signo y columnas.
2. **Step 2: Normalización de Contrato:**
   - Homogeneización de monedas a códigos ISO-4217 (`USD`, `EUR`, `GBP`, `ARS`).
   - Conversión de valores monetarios a **céntimos enteros** (`amount_cents`).
   - Normalización de marcas temporales a `UTC ISO-8601`.
3. **Step 3: Cruce Bi-Direccional (FULL OUTER JOIN) y Clasificación:**
   - Ejecución del script analítico [`reconcile_movements.sql`](../src/reconciliation/infrastructure/persistence/sql/reconcile_movements.sql) en DuckDB.
   - Preservación de registros sin match en ambos extremos para auditoría forense de huérfanos.
   - Cálculo de desvíos y clasificación determinista en 6 estados de auditoría.
4. **Step 4: Evaluación de Guardrails y Despacho:**
   - Comparación de KPIs contra umbrales de [`finops_thresholds.json`](../config/finops_thresholds.json).
   - Generación de reportes ejecutivos en terminal (Rich), libros contables (Excel), dashboards analíticos (Marimo) y notificaciones de alerta (Slack/Teams/WhatsApp).

---

## 5. Especificación del Blueprint Animado (Frame-by-Frame Spec para Frontend CMS)

Esta especificación está diseñada para que ingenieros frontend puedan construir una animación interactiva vectorizada (usando **SVG**, **HTML5 Canvas**, **React / Framer Motion**, **GSAP** o prototipado en **Figma**) para el portfolio del sitio web.

### 5.1 Paleta Cromática y Tokens de Diseño

| Token | Código HEX | Rol Visual en el Blueprint | Significado de Negocio |
| :--- | :--- | :--- | :--- |
| **Navy Primary** | `#1F4E79` | Color base estructural, cajas de subsistemas y bordes. | Solidez corporativa y estabilidad de plataforma. |
| **Emerald Neon** | `#10B981` | Partículas de transacciones cuadradas (`EXACT_MATCH`), estados OK. | Operaciones cuadradas limpiamente (Tasa STP 70.5%). |
| **Amber Warning** | `#F59E0B` | Partículas de advertencia (`SETTLEMENT_LAG`, demoras de fin de semana). | Transacciones en tránsito o retrasadas sin pérdida neta. |
| **Crimson Critical** | `#EF4444` | Partículas de fuga de capital (`ORPHAN`, `FX_SLIPPAGE`, `FEE_DRIFT`). | Brechas de SLA y pérdida financiera inmediata. |
| **Cyan Data Flow** | `#06B6D4` | Líneas de conexión activas, haces de luz de micro-partículas. | Flujo de datos vectorizado sub-milisegundo. |
| **Canvas Background**| `#0F172A` | Fondo oscuro profundo (Slate 900) con efecto glow. | Contraste óptico para partículas luminosas. |

### 5.2 Tabla de Estados Fotograma por Fotograma (State Machine Timeline)

```text
[Frame 0: Idle State] ───────► [Frame 1: Raw Ingest] ───────► [Frame 2: Normalization]
      (Topology Glow)              (Emitter Beams)                  (Contract Pulse)
             │
             ▼
[Frame 4: Dispatch & Alerts] ◄────── [Frame 3: In-Memory SQL Matrix]
 (Multi-Interface Branching)                 (Full Outer Join Clash)
```

| Frame | Nombre del Estado | Duración (ms) | Elementos Visuales Iluminados | Comportamiento de Partículas / Nodos |
| :--- | :--- | :--- | :--- | :--- |
| **F0** | **Topología en Reposo (Idle State)** | Permanente (Loop) | Nodos estructurales apagados en opacidad `0.3` con contornos en `#1F4E79`. | Pulso suave y sutil de respiración (*breathing effect*) en los conectores de fibra. |
| **F1** | **Ingesta Heterogénea (Data Emission)** | `0 – 800 ms` | Nodos emisores: `Core Ledger`, `PayPal`, `Wise`, `Stripe Placeholder`. | 3 haces de partículas heterogéneas brotan a diferentes velocidades hacia el centro. Partículas con forma de glifo monetario (`$`, `€`, `£`). |
| **F2** | **Normalización de Contrato (Contract Hub)** | `800 – 1400 ms` | Nodo central: `Ingestion Adapter (Protocol Hub)` destella en `#06B6D4`. | Las partículas heterogéneas convergen en un único punto focal, cambiando instantáneamente su forma a esferas uniformes de datos normalizados (`amount_cents`). |
| **F3** | **Cruce Bi-Direccional en DuckDB (OLAP Matrix)** | `1400 – 2200 ms` | Nodo motor: `DuckDB In-Memory OLAP Engine` resplandece con un núcleo brillante. | Efecto de colisión e indexación: las esferas se separan en 3 trayectorias cromáticas según su clasificación:<br/>• **70% Verde Esmeralda (`#10B981`):** Flujo recto y continuo (`EXACT_MATCH`).<br/>• **20% Ámbar (`#F59E0B`):** Flujo desacelerado hacia el área de demoras (`SETTLEMENT_LAG`).<br/>• **10% Carmesí Neón (`#EF4444`):** Desviación hacia el módulo de auditoría de fugas (`FX/FEE/ORPHAN`). |
| **F4** | **Despacho Multi-Canal y Alertas (Dispatch Fan-Out)** | `2200 – 3000 ms` | Nodos de entrega: `Excel Model`, `Marimo RCA`, `Slack Alert Pill`. | Las partículas verdes y ámbar impactan simultáneamente en los nodos de **Excel** y **Marimo**, actualizando contadores dinámicos. Las partículas carmesí disparan un rayo de alerta hacia el webhook de **Slack/Teams** que despliega una pastilla de advertencia con badge animado (`CRITICAL`). |

### 5.3 Implementación Sugerida en CSS / Keyframes

```css
/* Token de animación para partículas luminosas en SVG/HTML5 */
@keyframes dataPacketPulse {
  0% {
    stroke-dashoffset: 1000;
    filter: drop-shadow(0 0 2px #06b6d4);
  }
  50% {
    filter: drop-shadow(0 0 8px #10b981);
  }
  100% {
    stroke-dashoffset: 0;
    filter: drop-shadow(0 0 12px #ef4444);
  }
}

.engine-core-glow {
  box-shadow: 0 0 35px -5px rgba(6, 182, 212, 0.4);
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}
```

---

## 6. Contrato DX, Automatización CLI/Makefile y Extracción Transversal

### 6.1 Mapeo de Entrypoints Ejecutables (`bin/`)

Cada caso de uso de la arquitectura hexagonal está encapsulado en un ejecutable POSIX desacoplado en el directorio [`projects/proj-01-reconciliation/bin/`](../bin/):

| Binario | Subcomando `Typer` Equivalente | Caso de Uso de Aplicación / Puerto Invocado |
| :--- | :--- | :--- |
| `bin/api` | `uvicorn app:app` | Control Plane HTTP/REST FastAPI y recepción de Webhooks en tiempo real (`:8000`). |
| `bin/reconcile-cli` | `reconcile-cli [COMMAND]` | Entrypoint raíz multivariable de la CLI unificada. |
| `bin/ingest` | `reconcile-cli ingest` | Ingesta y generación determinista de extractos sintéticos. |
| `bin/transform` | `reconcile-cli reconcile` | Motor de conciliación OLAP y validación vs Ground Truth. |
| `bin/export` | `reconcile-cli export-excel / export-html`| Generación del modelo `.xlsx` y exportación estática HTML. |
| `bin/serve` | `reconcile-cli serve-rca` | Servidor reactivo de desarrollo Marimo (`:2718`). |
| `bin/monitor` | `reconcile-cli guardrails` | Evaluación de SLA Guardrails y despacho de alertas. |

### 6.2 Componentes Candidatos a Extracción a `shared/` (`# INFO: [SHARED-CANDIDATE]`)

Para maximizar la reusabilidad en los futuros proyectos del laboratorio (`proj-02-trading-anomaly`, `proj-03-credit-scoring`, `proj-04-messaging-bi`), se han identificado los siguientes adaptadores estructurales:

1. **`domain/value_objects.py` (`Money`, `Currency`, `SeverityLevel`):** Tipos inmutables de dinero entero y severidades de alerta transferibles a `shared/domain/`.
2. **`infrastructure/persistence/duckdb_adapter.py` (`DuckDBAdapter`):** Conexión en memoria y abstracciones de queries vectorizadas sobre Parquet transferibles a `shared/infrastructure/persistence/`.
3. **`infrastructure/notifications/webhook_notifier_adapter.py` (`MultiChannelWebhookAdapter`):** Serializador agnóstico para Slack Block Kit, Teams y WhatsApp transferible a `shared/infrastructure/notifications/`.
4. **`infrastructure/notifications/rich_console_adapter.py` (`RichConsoleAdapter`):** Motor de tablas semafóricas en terminal transferible a `shared/infrastructure/notifications/`.

---

## 7. Elevación a Grado de Producción (Product-Grade Architecture) 🚀

Para operar 24/7 en un entorno empresarial financiero, el proyecto se eleva más allá de una PoC local mediante 4 pilares:

```mermaid
flowchart TD
    subgraph EDGE["🌐 Edge & Ingestion Boundary"]
        WH["Payment Webhooks<br/>(PayPal / Wise / Ledger)"]
        CLI_REQ["Auditor / Ops Client"]
        
        WH -->|JSON Payloads| PYDANTIC["Pydantic v2 DTOs<br/>(Rust-powered strict validation)"]
        CLI_REQ -->|REST API Requests| FASTAPI["FastAPI Web Control Plane<br/>(:8000 / OpenAPI / Swagger)"]
        PYDANTIC --> FASTAPI
    end

    subgraph CORE["⚙️ Application Core & OLAP"]
        FASTAPI --> ENGINE["DuckDB OLAP Engine<br/>Vectorized SQL Analytics"]
    end

    subgraph PERSISTENCE["💾 Production Persistence & Storage"]
        FASTAPI --> PG["PostgreSQL (db:5432)<br/>Table: audit_runs (UUID, SHA-256 Checksum)"]
        PG -.->|Fallback if DB Down| PARQUET["Parquet Storage<br/>(audit_runs_history.parquet)"]
    end

    subgraph CLOUD["☁️ Local Cloud Emulation & Containers (Project: fintech-recon)"]
        FLOCI["Floci Azure Emulator (floci:4577)<br/>Azure Blob Storage & Key Vault"]
        COMPOSE["Docker Compose (compose.yml)<br/>Profiles: dev, test, infra, full<br/>Base Images: python:3.11-alpine & postgres:16-alpine"]
        COMPOSE --> FASTAPI
        COMPOSE --> PG
        COMPOSE --> FLOCI
    end
```

1. **Contratos en Rust con Pydantic v2 (Bordes Externos):**
   - Validación estricta en el borde sin contaminar el dominio puro (`dataclasses` agnósticas).
   - Inyección y conversión controlada con métodos explícitos `.to_domain()`.
2. **Web Control Plane Unificado (FastAPI):**
   - Endpoints `/api/v1/reconciliation/run`, `/summary`, `/rankings`, `/audit-runs`, `/finops/guardrails`, `/reports/*`, `/webhooks/*`.
   - Documentación OpenAPI/Swagger interactiva en `http://localhost:8000/docs`.
3. **Persistencia Transaccional e Inmutable (PostgreSQL + SHA-256):**
   - Registro forense con firma digital SHA-256 en tabla relacional `audit_runs`.
   - Fallback transparente a almacenamiento columnar Parquet ante contingencias.
4. **Emulación Cloud con Floci & Contenerización Alpine con Profiles:**
   - Emulación de Azure Blob Storage y Key Vault con Floci (`floci/floci-az:latest` en `:4577`).
   - Contenedores multi-stage ultra-livianos (`Dockerfile` con `python:3.11-alpine`, `compose.yml`).
   - Soporte de perfiles por arquetipo SDLC (`dev`, `test`, `infra`, `full`) para alternar entre desarrollo local y despliegues completos.

---

## 8. Documentos Relacionados

- [001 — Walkthrough / Golden Path en 16 Pasos](001-walkthrough.md)
- [002 — Guía del Modelo de Auditoría en Excel](002-excel-audit-guide.md)
- [003 — Preguntas de Negocio e Insights para el CFO](003-cfo-business-questions-and-insights.md)
- [004 — Guía de Uso del Dashboard RCA Interactivo (Marimo)](004-rca-dashboard-usage-guide.md)
- [005 — Guía de Monitoreo FinOps y Respuesta a Incidentes](005-finops-incident-response-and-guardrails.md)
- [Pipeline SQL de Conciliación](../src/reconciliation/infrastructure/persistence/sql/reconcile_movements.sql)
- [Configuración Declarativa de Umbrales FinOps](../config/finops_thresholds.json)

