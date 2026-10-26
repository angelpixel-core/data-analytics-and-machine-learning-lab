# Data Analytics & Machine Learning Lab
**Technical Documentation & Repository Architecture Specification**

---

## 1. Visión y Propósito del Repositorio

El **Data Analytics & Machine Learning Lab** es un espacio de ingeniería aplicada diseñado para estructurar y documentar la transición profesional desde un perfil **Senior Software & Backend / Fullstack Engineer** (con experiencia en arquitectura de sistemas, infraestructura y plataformas distribuidas) hacia las disciplinas de **Data Analytics**, **Analytics Engineering** y **Machine Learning Aplicado**.

A diferencia de los enfoques puramente teóricos o basados en datasets de juguete (Kaggle/Iris simplificados), este laboratorio adopta una filosofía **Engineering-First**:

> **Premisa Fundamental:** Resolver problemas complejos de análisis y modelado de datos aplicando el mismo nivel de rigor, mantenibilidad, testing, idempotencia y calidad sintáctica que se exige en sistemas backend distribuidos de producción.

### Principios Fundamentales

1. **Rigor de Software Aplicado a Datos:**
   - Tratamiento del código SQL, Python, dbt y DAX con estándares de producción (testing automatizado, modularidad, control de versiones, linters y documentación explícita).
2. **Pipelines Idempotentes y Reproducibles:**
   - Arquitecturas de procesamiento independientes de entornos locales heterogéneos, garantizando la ejecución determinista de cada componente de principio a fin.
3. **Casos de Uso Basados en Dominios Reales:**
   - Problemas de negocio de alta fricción abstraídos de experiencias operativas previas en industrias de alta complejidad:
     - **Fintech & Payments:** Conciliaciones multi-fuente ledger vs. pasarelas externas, prevención de discrepancias saldables y comisiones implícitas.
     - **Crypto & Trading:** Procesamiento de series temporales de alta frecuencia, cálculo de slippage y detección de anomalías operativas / wash trading.
     - **Crowdfunding & Credit Risk:** Feature engineering reproducible y modelos de scoring crediticio supervisado sobre carteras desbalanceadas de activos alternativos.
     - **EdTech & SaaS Messaging:** Dashboarding relacional a escala, monitoreo de degradación de infraestructura por carriers (Twilio/Bandwidth) y unit economics de entrega.

---

## 2. Estrategia de Contenidos, Demos y Monetización (Content Engine Pipeline)

Cada investigación, caso de estudio y desarrollo técnico dentro de este repositorio sigue un ciclo de vida modular diseñado para maximizar la transferencia de conocimiento técnico, la construcción de marca personal de alto impacto y la monetización de activos digitales.

### Diagrama de Flujo del Content Engine

```mermaid
flowchart LR
    A["1. Core / Lab Code<br/>(Source of Truth)"] --> B["2. Demo Showcase<br/>(Portfolio Visual & CMS)"]
    B --> C["3. Artículo Madre<br/>(Technical Blog Post)"]
    C --> D["4. Multi-channel Distribution<br/>(LinkedIn / X / Micro-content)"]
    D --> E["5. Digital Products<br/>(Monetization & Assets)"]
```

### Unidades del Pipeline

| Etapa | Tipo de Activo | Descripción y Formato de Salida |
| :--- | :--- | :--- |
| **1. Core / Lab Code** | Base Técnica | Implementación pura: scripts SQL optimizados, notebooks reproducibles, modelos dbt, pipelines en Python/Polars y datasets sintéticos estructurados sin sesgos de privacidad. |
| **2. Demo Showcase** | Portfolio Visual | Componentes interactivos e interfaces embebibles preparadas para el CMS personal. Incluye capturas de pantalla de alta fidelidad, diagramas de arquitectura en Mermaid y mockups operacionales. |
| **3. Artículo Madre** | Blog Técnico (Pilar) | Publicación de formato largo sobre la arquitectura interna. Explica trade-offs de diseño, patrones de consulta, optimización algorítmica y el impacto financiero o de negocio. |
| **4. Redes Sociales** | Micro-contenido | **LinkedIn:** Enfoque orientado a lecciones aprendidas, decisiones de arquitectura y snippets comentados.<br>**X / IG:** Carruseles visuales, comparativas técnicas (*Pandas vs Polars*, *Excel vs SQL*) y patrones rápidos de *Window Functions*. |
| **5. Monetización** | Productos Digitales | Empaquetado de alto valor: plantillas de producción para dbt/DuckDB, sistemas de conciliación modularizados, guías en Notion y newsletters técnicas avanzadas. |

---

## 3. Matriz de Proyectos por Experiencia Previa (Full Data Products)

Cada proyecto se concibe como un **Data Product integral** de punta a punta: desde la generación o ingestión del dato crudo, pasando por el modelado y testing, hasta la capa de visualización, auditoría y activos de difusión.

### Proyecto 1: Conciliación Financiera y Detección de Discrepancias
- **Contexto de Referencia:** Nubi (*Fintech / Cross-border payments*)
- **Foco Técnico:** Data Analytics, Excel Avanzado y SQL Analítico para auditoría financiera.
- **Dominio de Negocio:** Construcción de un motor de conciliación para parear transacciones de extractos heterogéneos (Wise, PayPal, adquirentes locales) contra el Core Ledger de la compañía, identificando diferencias por comisiones implícitas, tipos de cambio fluctuantes y desfases temporales.
- **Entregables:**
  - `Excel Audit Model`: Plantilla avanzada con `XLOOKUP`, `SUMIFS`, motores de agrupación dinámica vía Pivot Tables y reglas de Formato Condicional para banderas rojas de auditoría.
  - `SQL Reconciliation Pipeline`: Consultas estructuradas mediante CTEs modulares y *Window Functions* para calcular saldos acumulados y diferencias relativas entre fuentes (DuckDB + PostgreSQL).
  - `Contenido Publicable`: Caso de estudio en CMS y desglose de arquitectura de conciliación en LinkedIn.

### Proyecto 2: Motor de Detección de Anomalías y Métricas de Trading
- **Contexto de Referencia:** Bitex (*Crypto Exchange / Liquidity Provider*)
- **Foco Técnico:** SQL Avanzado para Time-Series y Machine Learning Supervisado / No Supervisado.
- **Dominio de Negocio:** Métricas de rendimiento de operaciones en tiempo real, cálculo de slippage operativo en libros de órdenes y detección de patrones atípicos de volumen/precio indicativos de lavados de activos (*wash trading*) o fallos en microservicios de ordenamiento.
- **Entregables:**
  - `Analytical SQL Suite`: Consultas de series temporales utilizando `LAG`, `LEAD`, y agregaciones sobre ventanas deslizantes de tiempo (`RANGE BETWEEN`).
  - `Python Anomaly Engine`: Pipeline en Scikit-Learn e Isolation Forest / XGBoost para la clasificación y aislamiento de transacciones fuera de distribución.
  - `Demo Showcase`: Dashboard interactivo embebible con mapa de calor de anomalías y métricas de dispersión de ejecución.

### Proyecto 3: Scoring de Riesgo Crediticio y Predicción de Default
- **Contexto de Referencia:** SeSocio (*Crowdfunding / Alternative Investments*)
- **Foco Técnico:** Machine Learning Clásico, Imbalanced Data & Feature Engineering.
- **Dominio de Negocio:** Evaluación predictiva de la tasa de default e incumplimiento en proyectos de inversión alternativa e instrumentos de financiamiento colectivo a partir del perfil del solicitante e indicadores macro del proyecto.
- **Entregables:**
  - `Feature Pipeline`: Transformaciones reproducibles utilizando `polars` / `pandas` para codificación de variables categóricas, imputación y creación de ratios financieros.
  - `Model Core`: Clasificador entrenado (LightGBM / XGBoost) con optimización de hiperparámetros orientada a maximizar la métrica Precision-Recall AUC sobre clases fuertemente desbalanceadas.
  - `Explicabilidad & Post`: Reporte de importancia de variables mediante explicabilidad global y local con SHAP, acompañado de un artículo sobre modelado de riesgo en finanzas no tradicionales.

### Proyecto 4: Dashboard Operacional y Analytics de Mensajería
- **Contexto de Referencia:** SchoolStatus (*EdTech / High-Volume Communications*)
- **Foco Técnico:** Business Intelligence, Modelado Dimensional y DAX Avanzado.
- **Dominio de Negocio:** Análisis multicanal del flujo de entrega de mensajes (SMS, llamadas, WhatsApp), monitoreo de degradación de infraestructura por proveedor (carriers como Twilio, Bandwidth) y análisis de costos operativos por cliente.
- **Entregables:**
  - `Dimensional Model`: Diseño en esquema estrella (*Star Schema*) separando tablas de hechos de mensajería masiva de las dimensiones de carriers, tiempo, clientes y distritos.
  - `Power BI Suite`: Dashboard ejecutivo interactivo con medidas complejas en DAX (`CALCULATE`, `USERELATIONSHIP`, Time Intelligence) y segmentadores con parámetros de campo.
  - `Visual Assets`: Reporte interactivo y capturas de interfaz adaptadas para exhibición profesional en CMS.

---

## 4. Hoja de Ruta Evolutiva (Matriz de Competencias)

En lugar de aislar el aprendizaje en fases lineales estancas de herramientas, las competencias se adquieren y validan de forma transversal a lo largo de los cuatro **Data Products**:

```mermaid
gantt
    title Roadmap de Implementación (Full Data Products)
    dateFormat  YYYY-MM-DD
    section Proj 01: Reconciliación (Fintech)
    Synthetic Ledger & Statements          :p1_1, 2026-11-01, 7d
    SQL Pipeline (CTEs, DuckDB)            :p1_2, after p1_1, 7d
    Excel Audit Model                      :p1_3, after p1_2, 5d
    Deliverables & Showcase                :p1_4, after p1_3, 4d
    section Proj 02: Anomalías (Trading)
    Order Book Time-Series                 :p2_1, after p1_4, 7d
    SQL Window Functions (LAG/LEAD)        :p2_2, after p2_1, 7d
    Isolation Forest & Anomaly Pipeline    :p2_3, after p2_2, 7d
    Deliverables & Showcase                :p2_4, after p2_3, 4d
    section Proj 03: Credit Scoring (Crowdfunding)
    Feature Pipeline (Polars)              :p3_1, after p2_4, 7d
    LightGBM / XGBoost & PR-AUC            :p3_2, after p3_1, 7d
    SHAP Explainability Report             :p3_3, after p3_2, 5d
    Deliverables & Showcase                :p3_4, after p3_3, 4d
    section Proj 04: Messaging BI (EdTech)
    Star Schema & Data Modeling            :p4_1, after p3_4, 7d
    DAX Advanced & Power Query             :p4_2, after p4_1, 7d
    Executive Dashboard & Visual Assets    :p4_3, after p4_2, 5d
    Deliverables & Showcase                :p4_4, after p4_3, 4d
```

### Competencias Clave por Eje

1. **Excel & Exploración Financiera:**
   - Búsquedas bidireccionales complejas (`XLOOKUP`, `INDEX/MATCH`, `SUMIFS`, `COUNTIFS`).
   - Tablas Dinámicas estructuradas con campos calculados sin mutar el origen de datos.
   - Reglas de Formato Condicional avanzadas para auditoría de discrepancias.
2. **SQL Analítico & OLAP Thinking:**
   - CTEs modulares legibles y reutilizables.
   - *Window Functions* de agregación y navegación (`ROW_NUMBER`, `RANK`, `DENSE_RANK`, `LAG`, `LEAD`, `RANGE BETWEEN`).
   - Optimización de planes de ejecución y transición de mentalidad OLTP a OLAP.
3. **Business Intelligence & Modelado:**
   - Granularidad, Claves Subrogadas, Tablas de Hechos y Dimensiones (*Star Schema*).
   - DAX avanzado: Contexto de Evaluación (Fila vs Filtro), Modificadores (`CALCULATE`, `ALL`, `KEEPFILTERS`).
4. **Analytics Engineering, Python & Machine Learning:**
   - Manipulación vectorizada con `polars`, `pandas` y motor local in-process `DuckDB`.
   - Modelado modular con `dbt` (Testing, Data Documentation, Lineage Graphs).
   - Modelos supervisados y no supervisados (`scikit-learn`, `xgboost`, `lightgbm`).
   - Explicabilidad con `SHAP` y empaquetado de inferencia con `FastAPI` / `Docker`.

---

## 5. Convenciones del Repositorio y Arquitectura de Carpetas

Para garantizar modularidad y reusabilidad sin duplicidad, el repositorio se estructura como un **Monorepo analítico**:

```text
├── .github/                     # Pipelines de CI/CD (linting, tests, data checks)
├── docker-compose.yml           # Servicios auxiliares (PostgreSQL OLTP local)
├── pyproject.toml               # Configuración unificada de dependencias (uv / poetry)
├── README.md                    # Landing page ejecutiva y presentación pública
├── docs/                        # Documentación técnica profunda
│   ├── architecture/            # Especificaciones técnicas y RFCs
│   │   └── lab-specification.md
│   └── cheatsheets/             # Guías rápidas (Excel, SQL, DAX, Polars)
├── shared/                      # Módulos, librerías y utilitarios comunes
│   ├── generators/              # Generadores de datos sintéticos con semillas fijas
│   ├── db/                      # Helpers de conexión (DuckDB, Postgres)
│   └── utils/                   # Funciones comunes de formateo y validación
└── projects/                    # Full Data Products independientes
    ├── proj-01-reconciliation/  # Fintech / Cross-border payments
    │   ├── src/                 # Pipelines de extracción, conciliación y testing
    │   ├── sql/                 # Consultas SQL analíticas y modelos dbt
    │   ├── notebooks/           # Exploración y validación de hipótesis
    │   ├── data/                # Datasets locales (synthetic y processed)
    │   └── deliverables/        # Activos del Content Engine
    │       ├── showcase/        # Capturas, mockups e interfaces interactivas
    │       ├── social-drafts/   # Borradores para LinkedIn y redes
    │       └── article.md       # Artículo técnico pilar de formato largo
    ├── proj-02-trading-anomaly/ # Crypto Exchange / Liquidity Provider
    ├── proj-03-credit-scoring/  # Crowdfunding / Alternative Investments
    └── proj-04-messaging-bi/    # EdTech / High-Volume Communications
```

---

## 6. Guía de Calidad y Estándares de Código

1. **Reproducibilidad Garantizada:** Todo cuaderno de Jupyter (`.ipynb`), script o pipeline de Python debe poder ejecutarse de principio a fin de forma secuencial sin requerir estados en memoria previos ni configuraciones no versionadas.
2. **Determinismo en Generación de Datos:** Los scripts que generen datasets sintéticos deben fijar explícitamente las semillas numéricas (`random_state` / `np.random.seed` / `Faker.seed(42)`).
3. **Estilo y Formato de Código:**
   - **Python:** Cumplimiento estricto de PEP 8, formateado mediante `ruff`. Uso obligatorio de *type hints* en funciones del pipeline y modelos `pydantic`.
   - **SQL:** Palabras clave en mayúsculas (`SELECT`, `FROM`, `WHERE`, `WITH`), alias explícitos en todos los campos calculados y uso preferente de CTEs sobre subconsultas anidadas.
4. **Seguridad y Privacidad:** Queda estrictamente prohibida la inclusión de credenciales, tokens API o datos reales de clientes de empresas pasadas. Se utilizarán únicamente técnicas de datos sintéticos, parametrizados y completamente anonimizados.
