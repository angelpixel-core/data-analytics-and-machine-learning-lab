# 003 - Preguntas de Negocio e Insights para el CFO (Análisis de Auditoría) 💼

---

## 1. El Rol del Data Analyst en FinTech: De los Datos Crudos a las Decisiones

En un entorno financiero o de pagos digitales, la ingeniería de datos (DuckDB, Parquet, Python) construye la tubería técnica para unificar fuentes dispersas, pero el valor estratégico del **Data Analyst** consiste en responder con rigor matemático y perspectiva de negocio a las preguntas críticas de la alta dirección:

* *¿Cuánto dinero está en riesgo real?*
* *¿Qué tan eficiente es nuestra conciliación automática?*
* *¿Nuestros proveedores de pago nos están cobrando de más?*
* *¿Estamos perdiendo transacciones por fallas técnicas invisibles?*

Este documento analiza los hallazgos del modelo de auditoría interactivo [`Fintech_Reconciliation_Audit_Model.xlsx`](../deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx) generado sobre la muestra representativa de 100 movimientos cruzados entre el **Core Ledger** y los extractos de **PayPal** y **Wise**.

---

## 2. Cuadro de Mando Ejecutivo (Executive Summary Snapshot)

Al abrir la pestaña **Executive Summary** del libro Excel, el comité ejecutivo se encuentra con las siguientes métricas clave de control:

| Métrica / Celda | Valor Auditado | Lectura Contable e Impacto de Negocio |
| :--- | :---: | :--- |
| **Total Core Ledger Records** (`B5`) | **100** | Transacciones comerciales auditadas en el corte de liquidación. |
| **Matched Records (STP)** (`C5`) | **61 (61.0%)** | Operaciones liquidadas con varianza cero ($0.00) sin fricción manual. |
| **Discrepancy / Orphan Count** (`D5`) | **39 (39.0%)** | Transacciones que no cuadraron de forma directa y requieren intervención. |
| **Total Ledger Gross Volume** (`E5`) | **($15.983,25)** | Flujo de fondos neto contabilizado internamente (egreso neto en la muestra). |
| **Net Reconciliation Variance** (`F5`) | **($96.840,38)** | **Exposición financiera neta** acumulada entre el libro y los extractos bancarios. |

---

## 3. Desglose de Estado de Auditoría (Audit Status Breakdown)

Distribución analítica por categoría de anomalía extraída de la tabla ejecutiva (`B9:F15`):

| Reconciliation Status | Record Count | % of Total | Total Ledger Amount | Net Variance ($) |
| :--- | :---: | :---: | :---: | :---: |
| **`EXACT_MATCH`** | 61 | 61,0% | $26.638,14 | $0,00 |
| **`SETTLEMENT_LAG`** | 0 | 0,0% | $0,00 | $0,00 |
| **`FEE_DRIFT`** | 7 | 7,0% | $10.417,50 | $0,00 |
| **`FX_SLIPPAGE`** | 29 | 29,0% | ($49.085,36) | ($92.886,85) |
| **`ORPHAN_LEDGER`** | 3 | 3,0% | ($3.953,53) | ($3.953,53) |
| **Total** | **100** | **100,0%** | **($15.983,25)** | **($96.840,38)** |

---

## 4. Las 5 Preguntas Estratégicas que Responde este Modelo

### ❓ Pregunta 1: ¿Cuál es nuestra tasa de conciliación automática (Straight-Through Processing - STP)?

* **Hallazgo:** **61.0%** de las operaciones se concilian de manera totalmente desatendida (`EXACT_MATCH`), canalizando $26.638,14 sin discrepancias ni demoras.
* **Diagnóstico para el CFO:** Un 61% de STP es una línea base funcional, pero implica que el **39% del volumen transaccional exige gestión manual de excepciones**. A una escala de 500.000 operaciones mensuales, este 39% saturaría los equipos de operaciones y auditoría con tickets repetitivos, justificando plenamente automatizaciones de nivel 2 (tolerancias dinámicas y auto-clearing).

---

### ❓ Pregunta 2: ¿Cuánto capital de la empresa está en riesgo o pendiente de cobro?

* **Hallazgo:** Existe una **varianza neta negativa de ($96.840,38)**.
* **Diagnóstico para el CFO:** Las pasarelas de pago y proveedores financieros liquidaron $96,8K USD menos de lo que nuestro Core Ledger esperaba registrar. Este saldo no es necesariamente pérdida definitiva de capital, sino una **exposición que impacta el capital de trabajo**, la planificación de liquidez diaria y las conciliaciones bancarias ante auditores externos.

---

### ❓ Pregunta 3: ¿Dónde se origina el principal sangrado financiero? (Análisis de Causa Raíz)

* **Hallazgo:** El **95.9% de la fuga total ($92.886,85)** proviene exclusivamente de **`FX_SLIPPAGE`** (29 transacciones multidivisa).
* **Diagnóstico para el CFO:** 
  1. No existe fuga por fraude ni robo hormiga: el dinero se pierde por **descalce cambiario** entre el tipo de cambio pactado en la orden comercial y la tasa spot aplicada por la pasarela en el instante de la compensación final.
  2. **Acción Estratégica:** Tesorería y Producto deben renegociar con los proveedores de liquidez ventanas de cambio congeladas (*guaranteed FX rates*) o ampliar el spread de protección cambiaria en el checkout para transferencias transfronterizas.

---

### ❓ Pregunta 4: ¿Nuestras pasarelas están respetando los acuerdos contractuales de tarifas (Fee SLAs)?

* **Hallazgo:** **7 transacciones (7.0%) sufrieron desvíos de comisión (`FEE_DRIFT`)** sobre un volumen bruto de $10.417,50.
* **Diagnóstico para el CFO:** Las pasarelas debitaron comisiones superiores al umbral contractual pactado del 5.0%. Gracias a que la pestaña `Ledger Reconciliation` identifica nominalmente el `Transaction ID` y el `Provider ID` de cada caso, FinOps puede emitir un **reclamo formal de retrocesión de comisiones (*fee clawback*)** con evidencia reproducible ante los Account Managers de PayPal y Wise.

---

### ❓ Pregunta 5: ¿Presentamos fallas de integración técnica o pérdida de eventos críticos (Webhooks)?

* **Hallazgo:** **3 transacciones (3.0%) quedaron clasificadas como transacciones huérfanas (`ORPHAN_LEDGER`)** por un importe acumulado de **($3.953,53)**.
* **Diagnóstico para el CFO:** Movimientos que fueron debitados o acreditados en el sistema contable interno pero nunca tuvieron confirmación ni extracto correspondiente en la pasarela. Esto evidencia caídas de red, webhooks no procesados (*dropped events*) o fallas en colas de mensajes (Dead Letter Queues). El equipo de Backend/DevOps debe auditar los logs de eventos de esas fechas para recuperar o anular contablemente dichos movimientos.

---

## 5. Matriz de Decisiones Operativas y Plan de Acción (Playbook)

| Anomalía Identificada | Varianza en Muestra | Área Responsable | Acción Correctiva Inmediata | SLA de Resolución |
| :--- | :---: | :--- | :--- | :---: |
| **`EXACT_MATCH`** | $0,00 | Contabilidad | Cierre de libro contable sin intervención humana. | Automático (0 min) |
| **`FX_SLIPPAGE`** | ($92.886,85) | Tesorería / FX Desk | Revisar contrato de cobertura cambiaria y sincronizar tasa spot del backend. | 48 horas |
| **`FEE_DRIFT`** | Variable | FinOps / Compras | Abrir disputa comercial con la pasarela para reintegro de comisión excedente. | 5 días hábiles |
| **`ORPHAN_LEDGER`** | ($3.953,53) | DevOps / Backend | Reintentar webhooks fallidos desde DLQ o consultar REST API de la pasarela. | 24 horas |
| **`SETTLEMENT_LAG`** | $0,00 | Operaciones / Clearing | Verificar estado de retención preventiva o feriado bancario en destino. | 72 horas |

---

## 6. Conclusión y Valor para el Portafolio

Este análisis demuestra que un **Data Analyst** no se limita a manipular SQL o exportar archivos `.xlsx`, sino que actúa como el puente entre la infraestructura tecnológica y la rentabilidad del negocio:

1. **Aislamiento de Causas:** Convierte un descuadre genérico de $96K en causas precisas (95.9% cambiario, 4.1% webhooks).
2. **Acción Concreta:** Provee a cada departamento (DevOps, Tesorería, FinOps) la lista exacta de transacciones a remediar.
3. **Auditabilidad Total:** El libro Excel preserva fórmulas vivas y trazabilidad contable lista para auditorías Big Four o reguladores financieros.
