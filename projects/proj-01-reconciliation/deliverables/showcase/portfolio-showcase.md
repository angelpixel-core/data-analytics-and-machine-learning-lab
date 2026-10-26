# Showcase: Multi-Source Fintech Reconciliation Engine

**Proyecto:** 01 — Conciliación Financiera y Detección de Discrepancias  
**Dominio:** Fintech & Cross-border Payments (Nubi / PayPal / Wise)  
**Rol:** Senior Backend Engineer & Applied Analytics Practitioner  
**Stack:** DuckDB, SQL (OLAP Window Functions), Python 3.11+, Polars, Parquet, Excel Avanzado  

---

## 📌 Resumen Ejecutivo (CMS Overview)

En plataformas de pagos transfronterizos y marketplaces financieros, las discrepancias entre el libro contable interno (*Core Ledger*) y los extractos de pasarelas de pago externas representan un riesgo operativo y financiero crítico.

Este proyecto implementa una solución integral **Engineering-First**: un motor de conciliación determinista y continuo que procesa transacciones heterogéneas en memoria utilizando **DuckDB** y **SQL Analítico**, sustituyendo los flujos tradicionales manuales basados en hojas de cálculo frágiles por un pipeline automatizado, testeable y de alto rendimiento.

---

## 📊 Métricas Clave y Resultados de Producción

| Métrica | Valor | Impacto / Significado |
| :--- | :---: | :--- |
| **Registros Conciliados** | `1,500` | Cobertura total de transacciones sintéticas generadas determinísticamente. |
| **Precisión vs Ground Truth** | `100.00%` | Concordancia matemática exacta en la suite automatizada de `pytest`. |
| **Tiempo de Ejecución OLAP** | `< 0.25 s` | Ejecución en memoria con DuckDB sobre archivos Parquet particionados. |
| **Error por Redondeo Flotante** | `$0.00` | Erradicación total mediante Minor Currency Units (`amount_cents: BIGINT`). |
| **Modelos de Auditoría** | `Dual` | Persistencia en Parquet columnar y Excel interactivo con KPIs y semáforos. |

---

## 🛠️ Arquitectura del Pipeline

```mermaid
flowchart TD
    subgraph S1["1. Orígenes de Datos"]
        CL["Core Ledger<br/>(Internal Truth)"]
        PP["PayPal Statements<br/>(External Gross/Fees)"]
        WS["Wise Statements<br/>(Multi-currency FX)"]
    end

    subgraph S2["2. Motor Analítico DuckDB"]
        CTE1["CTEs: Normalización Multi-Proveedor<br/>(Minor Units: amount_cents)"]
        CTE2["FULL OUTER JOIN<br/>(Aislamiento de huérfanos bi-direccionales)"]
        CTE3["Window Functions OLAP<br/>(Running totals & Dense Rank)"]
    end

    subgraph S3["3. Entregables & Visualización"]
        PQT["data/processed/<br/>reconciled_movements.parquet"]
        XLS["deliverables/showcase/<br/>Fintech_Reconciliation_Audit_Model.xlsx"]
        CMS["deliverables/<br/>article.md & social-drafts/"]
    end

    CL --> CTE1
    PP --> CTE1
    WS --> CTE1
    CTE1 --> CTE2
    CTE2 --> CTE3
    CTE3 --> PQT
    CTE3 --> XLS
    CTE3 --> CMS
```

---

## 🎯 Las 4 Fricciones Reales Resueltas

1. **Settlement Lag (Desfase de Liquidación):** Identificación de fondos pendientes de acreditación bancaria (24 a 72 horas) sin falsos positivos de pérdida de capital.
2. **Fee Drift (Deriva de Comisiones):** Detección automática de discrepancias entre comisiones contractuales y deducciones efectivas de adquirentes.
3. **FX Slippage (Deslizamiento Cambiario):** Aislamiento de variaciones cambiarias entre la autorización en checkout y la liquidación neta.
4. **Orphan Records (Movimientos Huérfanos):** Detección inmediata tanto de cobros bancarios sin asiento contable como de ventas internas sin confirmación de fondos.

---

## 📂 Enlaces a Entregables y Código

- 📖 **Artículo Técnico Completo:** [`deliverables/article.md`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/deliverables/article.md)  
- 📗 **Modelo de Auditoría en Excel:** [`deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/deliverables/showcase/Fintech_Reconciliation_Audit_Model.xlsx)  
- ⚡ **Consultas SQL Analíticas:** [`sql/reconcile_movements.sql`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/sql/reconcile_movements.sql)  
- 🧪 **Generador Sintético Determinista:** [`shared/generators/reconciliation_generator.py`](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/shared/generators/reconciliation_generator.py)  
- 📱 **Social Drafts & Content Engine:**
  - [LinkedIn Post & Visual Asset](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/deliverables/social-drafts/01-linkedin/)
  - [X / Instagram Thread, Carousel & Visual Asset](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/deliverables/social-drafts/02-x-carousel/)
  - [TikTok / Reels Video Script & Visual Asset](file:///Users/angel.szymczak/Vaults/Harvis/300-MEMORIA_DIGITAL/475-Sites/AngelSolutions/Company/apps/sites/portfolio/data-analytics-and-machine-learning-lab/projects/proj-01-reconciliation/deliverables/social-drafts/03-short-video/)

---

## 🎨 Especificación de Activos Visuales para CMS

Para renderizar la ficha en el portfolio web:
1. **Hero Banner:** Mockup en modo oscuro del dashboard analítico y arquitectura modular (`1920x1080 px` o `1200x630 px`).
2. **KPI Cards:** Renderizado CSS de 4 tarjetas flotantes con bordes sutiles y efectos de glassmorphism.
3. **Embed Interactivo:** Visor de consultas SQL con pestañas para CTEs y Window Functions con syntax highlighting.
