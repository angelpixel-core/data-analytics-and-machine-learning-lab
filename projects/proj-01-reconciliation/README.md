# Proyecto 01: Conciliación Financiera y Detección de Discrepancias

**Dominio:** Fintech & Cross-border Payments  
**Contexto de Referencia:** Nubi (*PayPal, Wise, adquirentes locales*)  
**Stack Principal:** DuckDB, PostgreSQL, Python (Polars/Pandas), Excel Avanzado

---

## 🎯 Objetivo de Negocio

Construir un motor de conciliación automatizado para parear transacciones multi-fuente heterogéneas contra el libro mayor contable (*Core Ledger*), detectando y categorizando automáticamente:
1. **Comisiones implícitas / discrepancias de fees:** Diferencias entre el monto esperado y el liquidado por el proveedor.
2. **Fluctuación cambiaria (FX spread / slippage):** Diferencias en el tipo de cambio aplicado en transacciones cross-border vs tipo de cambio de referencia.
3. **Desfases temporales (Timing lag / Unsettled funds):** Operaciones registradas en el ledger cuya confirmación bancaria ocurre con 24-72h de retraso.
4. **Fantasmas y duplicados (Orphan records):** Transacciones presentes en extractos de pasarelas sin asiento contable correspondiente y viceversa.

---

## 📦 Entregables del Data Product

- [ ] **Generador de Datos Sintéticos:** Scripts deterministas para simular Core Ledger y extractos bancarios de Wise/PayPal con ruido e inconsistencias controladas.
- [ ] **SQL Reconciliation Engine:** Modelos analíticos (CTEs y Window Functions) implementados sobre DuckDB y PostgreSQL.
- [ ] **Excel Audit Model:** Modelo interactivo con `XLOOKUP`, `SUMIFS`, Tablas Dinámicas y reglas de formato condicional de auditoría.
- [ ] **Deliverables & Content Engine:**
  - `deliverables/article.md`: Post técnico de arquitectura de conciliación financiera.
  - `deliverables/showcase/`: Capturas y diagramas de flujo de fondos.
  - `deliverables/social-drafts/`: Lecciones aprendidas y comparativas técnicas para LinkedIn.

---

## 📂 Estructura del Proyecto

```text
proj-01-reconciliation/
├── src/
│   ├── generator.py         # Generador de transacciones y extractos sintéticos
│   └── reconciler.py        # Pipeline de conciliación automatizado
├── sql/
│   ├── 01_schema.sql        # Esquema relacional para ledger y statements
│   └── 02_reconciliation.sql # Consultas CTEs y Window Functions
├── notebooks/
│   └── 01_audit_exploration.ipynb
├── data/
│   ├── raw/                 # Extractos sintéticos CSV (Wise, PayPal, Ledger)
│   └── processed/           # Resultados de conciliación y discrepancias
└── deliverables/
    ├── article.md           # Artículo técnico pilar
    ├── showcase/            # Mockups y diagramas para CMS
    └── social-drafts/       # Micro-contenido para redes
```
