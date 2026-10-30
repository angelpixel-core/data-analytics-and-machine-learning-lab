# Shared Kernel & Librerías Transversales (`shared/`) 🏛️

Bienvenido a la capa transversal del monorepo **Data Analytics & Machine Learning Lab**.

Este directorio contiene utilidades, tipos base y adaptadores de infraestructura compartidos entre múltiples proyectos (`proj-01-reconciliation`, `proj-02-...`, `proj-03-...`).

---

## 1. Misión y Propósito

El propósito de `shared/` es actuar como una **biblioteca interna agnóstica** de utilidades transversales.

> [!IMPORTANT]
> **Autonomía de Proyectos:** Cada proyecto (`projects/proj-XX`) debe ser conceptualmente autónomo y funcionalmente autocontenido. Ningún proyecto debe depender de `shared/` para su lógica de negocio central o modelos de dominio propios.

---

## 2. Principios de Gobernanza y Arquitectura

Para evitar que `shared/` se convierta en una "caja de sastre" (*junk drawer*) o genere acoplamiento indebido, se aplican los siguientes cuatro principios innegociables:

### 1. Rule of Three (Regla de Tres)
Un componente, adaptador o utilidad **no se extrae a `shared/` hasta que al menos dos o tres proyectos independientes lo requieran con la misma semántica**.
* Si solo un proyecto lo necesita, reside dentro de `projects/proj-XX/src/...`.
* Una duplicación incipiente de 10 líneas de código es infinitamente más económica que una abstracción compartida prematura o incorrecta.

### 2. YAGNI (You Aren't Gonna Need It) & Cero Carpetas Vacías
* **Prohibido crear carpetas "fantasma"** o módulos vacíos con solo `__init__.py` o `.gitkeep` a la espera de un uso hipotético en el futuro.
* Cada directorio o archivo existente en `shared/` debe contar con un propósito activo, tests automatizados y consumidores reales.

### 3. Zero Domain Leakage (Cero Fugas de Dominio)
* **Prohibido ubicar modelos de negocio específicos** en `shared/` (por ejemplo, extractos de PayPal, reglas contables de Core Ledger o esquemas de conciliación financiera).
* Esos modelos pertenecen estrictamente a las capas de dominio de sus respectivos proyectos (`projects/proj-01-reconciliation/.../domain/`).

### 4. Transparencia de Infraestructura
* Los adaptadores de infraestructura interactúan contra interfaces estándar (`BlobStorageClient`, `SqlDatabaseConnection`, `NotificationChannel`).
* Es transparente para la aplicación si en desarrollo local interactúa con emuladores (`Floci` para Azure Blob Storage, Docker Postgres) o servicios reales de nube en producción. No existen jerarquías intermedias innecesarias como `cloud/`.

---

## 3. Taxonomía Canónica de Referencia

A medida que los proyectos del laboratorio requieran componentes compartidos (cumpliendo la *Regla de Tres*), se incorporarán siguiendo esta estructura estándar:

```text
shared/
├── __init__.py                                 # Versión y metadatos del paquete compartido
├── README.md                                   # Esta especificación de gobernanza y catálogo
│
├── domain/                                     # Value Objects y primitivas universales de dominio
│   ├── money.py                                # Representación de dinero con Minor Currency Units
│   ├── currency.py                             # Enums ISO 4217 y tipos de redondeo financiero
│   └── percentage.py                           # Aritmética exacta de tasas y base points (bps)
│
├── infrastructure/                             # Adaptadores agnósticos a tecnología externa
│   ├── channels/                               # Canales y protocolos de notificación saliente
│   │   ├── base.py                             # Puerto/interfaz abstracta NotificationChannel
│   │   ├── slack/                              # Adaptador Slack Block Kit & Webhooks
│   │   ├── teams/                              # Adaptador Microsoft Teams Message Cards
│   │   ├── whatsapp/                           # Adaptador WhatsApp Business API / Twilio
│   │   └── email/                              # Adaptador SMTP / SendGrid / SES
│   │
│   ├── persistence/                            # Conectores y adaptadores de almacenamiento
│   │   ├── sql/                                # Conexiones SQLAlchemy/psycopg y pools PostgreSQL
│   │   ├── blob_storage/                       # Cliente Blob Storage (Azure Blob / AWS S3 vía Floci o Cloud)
│   │   └── filesystem/                         # Manejo seguro y atómico de archivos locales y temporales
│   │
│   └── telemetry/                              # Observabilidad, métricas y presentación en consola
│       ├── rich_console.py                     # Tablas ejecutivas, semáforos ANSI y formateo Rich
│       └── logger.py                           # Logger estructurado JSON con correlación de trazas
│
└── testing/                                    # Fixtures, aserciones y factories transversales
    └── assertions.py                           # Validaciones matemáticas y tolerancias de punto flotante
```

---

## 4. Catálogo de Candidatos a Extracción para Proyectos Futuros

Durante la construcción de `proj-01-reconciliation`, se identificaron varios componentes de alta calidad que son candidatos inmediatos a migrar a `shared/` tan pronto como se inicie `proj-02`:

| Componente en `proj-01` | Ubicación Actual | Destino Planificado en `shared/` | Beneficio Transversal |
| :--- | :--- | :--- | :--- |
| **`Money` & `Currency`** | `src/reconciliation/shared_kernel/` | `shared/domain/` | Aritmética segura con céntimos enteros (Minor Units) previniendo errores de punto flotante en cualquier pipeline analítico. |
| **`DuckDBAdapter`** | `src/reconciliation/reconciliation_engine/infrastructure/persistence/` | `shared/infrastructure/persistence/` | Motor OLAP ultra-rápido en memoria para consultar datasets Parquet de millones de filas sin aprovisionar servidores. |
| **`MultiChannelWebhookAdapter`** | `src/reconciliation/finops_monitoring/infrastructure/notifications/` | `shared/infrastructure/channels/` | Disparo unificado de alertas y resúmenes ejecutivos a Slack, Teams y webhooks genéricos con idempotencia y retries. |
| **`RichConsoleAdapter`** | `src/reconciliation/finops_monitoring/infrastructure/notifications/` | `shared/infrastructure/telemetry/` | Visualización en terminal de KPIs, barras de progreso y tablas semafóricas profesionales con la librería `Rich`. |
| **Firma Digital SHA-256** | `src/reconciliation/audit_reporting/` | `shared/domain/` o `shared/infrastructure/` | Generación de digests criptográficos inmutables para pistas de auditoría y validación de integridad de datos. |

---

## 5. Proceso de Extracción a `shared/`

Cuando surja la necesidad de extraer un componente hacia `shared/`:

1. **Verificar Necesidad Real:** Confirmar que al menos 2 proyectos activos consumen o consumirán inmediatamente el componente.
2. **Desacoplar de Dominio Específico:** Asegurarse de que el componente no importe ninguna entidad, DTO o regla de negocio particular de `reconciliation` ni de ningún otro vertical.
3. **Mover a la Taxonomía Canónica:** Ubicar el código bajo el submódulo correspondiente (`domain/`, `infrastructure/channels/`, `infrastructure/persistence/`, `infrastructure/telemetry/`).
4. **Implementar Suite de Tests Dedicada:** Crear pruebas unitarias específicas dentro de una suite dedicada (e.g. `tests/shared/` o submódulo testeable).
5. **Actualizar este README:** Registrar la extracción y documentar el uso en el catálogo oficial.

