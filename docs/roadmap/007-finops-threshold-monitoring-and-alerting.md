# 007 - Sistema de Monitoreo FinOps y Alertas Automáticas de Umbrales 🚨

---

## 1. Visión y Objetivos

Este roadmap formaliza la arquitectura de observabilidad financiera y calidad de datos continua para el **Proyecto 01**, transformando el pipeline de conciliación en un **motor de monitoreo proactivo (FinOps Guardrails)**:

1. **Definición de Umbrales Financieros (SLA Gates):** Formalizar umbrales matemáticos estrictos para detectar degradaciones operativas antes de que impacten el cierre contable mensual:
   - **Tasa STP Crítica:** Alerta si la tasa de Straight-Through Processing cae por debajo del 80.0%.
   - **Exposición Neta Máxima:** Alerta si la varianza acumulada en ventana móvil supera los $10.000 USD.
   - **Ráfaga de Huérfanos (*Orphan Surge*):** Alerta inmediata ante $\ge 3$ eventos `ORPHAN_LEDGER` en un lapso de 1 hora (alerta de caída de webhook / indisponibilidad de API).
   - **Violación Contractual de Comisiones:** Alerta si más del 2.0% del volumen transaccionado sufre `FEE_DRIFT` (>5.0% de fee).
2. **Motor de Evaluación en DuckDB / Polars:** Módulo de validación de reglas de calidad (`src/finops_guardrails.py`) que calcula el score de salud financiera en segundos sobre datasets Parquet.
3. **Despachador Multi-Canal de Alertas:**
   - **Terminal Rich Console:** Banner de incidente interactivo con código de colores semafórico y tabla de anomalías prioritarias.
   - **Payload Webhook Simulado:** Generación de payloads estructurados en formato **Slack Block Kit** y **Microsoft Teams Adaptive Cards** listos para integración real con canales de operaciones.
4. **Integración con CI/CD:** Guardrail automatizado en GitHub Actions que falla el build si se detecta una degradación catastrófica de los umbrales de conciliación.

---

## 2. Matriz de Decisiones Técnicas

| Dimensión | Decisión Acordada | Justificación |
| :--- | :--- | :--- |
| **Ubicación del Motor** | `projects/proj-01-reconciliation/src/finops_guardrails.py` | Módulo ejecutable e importable desacoplado del generador de reportes. |
| **Definición de Umbrales** | Archivo de configuración tipado (`finops_thresholds.json` o dataclass Pydantic) | Permite ajustar los SLAs sin modificar la lógica del motor analítico. |
| **Formato de Alertas Terminal** | **Rich Console** (Banners, Paneles de Severidad y Tablas de Impacto) | Experiencia de usuario inmediata en terminales de desarrollo y runners de CI. |
| **Formato de Alertas Externas** | JSON / Slack Block Kit compatible con webhooks estándar | Facilita la adopción plug-and-play en entornos productivos de FinOps y DevOps. |
| **Criterio de Falla en CI** | Falla condicionada (`exit code 1`) solo ante violaciones de severidad `CRITICAL` | Evita bloqueos en desarrollo por alertas informativas (`WARNING`). |

---

## 3. Checklist de Implementación Paso a Paso

### 3.1 Especificación de Umbrales y Contratos
- [x] **Definir dataclasses o modelos Pydantic de umbrales:**
  - `min_stp_rate: float = 0.80` (80% mínimo de transacciones automáticas).
  - `max_net_variance_usd: float = 10000.0` (Límite máximo de exposición).
  - `max_orphan_count: int = 5` (Tolerancia máxima de transacciones huérfanas).
  - `max_fee_drift_percentage: float = 0.05` (5% de comisión tope).
- [x] **Crear archivo de configuración base:** `projects/proj-01-reconciliation/config/finops_thresholds.json`.

### 3.2 Motor de Evaluación (`finops_guardrails.py`)
- [x] **Implementar evaluador de métricas en DuckDB/Polars:**
  - Cálculo de KPIs sobre `reconciled_movements.parquet`.
  - Comparación de valores reales vs umbrales configurados.
  - Clasificación de severidad: `INFO`, `WARNING`, `CRITICAL`.
- [x] **Generar resumen estructurado:** Diccionario/objeto con el estado general de salud (`PASSED`, `WARNING`, `FAILED`).

### 3.3 Despachador de Alertas (Alert Dispatcher)
- [x] **Reportero Visual Rich para Terminal:**
  - Panel rojo de alerta ante violaciones `CRITICAL`.
  - Tabla de métricas violadas con delta porcentual y monto en riesgo.
- [x] **Generador de Payloads para Slack/Teams:**
  - Formato JSON con bloques de texto, botones de acción ("Ver en Excel", "Abrir Ticket DLQ") y mención a `@channel` ante incidentes críticos.
  - Exportación de payload a `data/processed/latest_alert_payload.json`.

### 3.4 Suite de Pruebas de Guardrails (`test_finops_guardrails.py`)
- [x] **Crear pruebas unitarias:** Validar que cada umbral dispare la alerta correcta ante datos sintéticos manipulados.
- [x] **Asignar marcador Pytest:** `@pytest.mark.unit` y `@pytest.mark.integration`.
- [x] **Verificar integración con reportero Rich.**

### 3.5 Integración en CI y Documentación
- [x] **Agregar step en `.github/workflows/ci.yml`:** Ejecución de `finops_guardrails.py` con validación de salida.
- [x] **Documentar guía de respuesta a incidentes:** Actualizar documentación del proyecto con el protocolo de escalamiento ante alertas.
- [x] **Actualizar `docs/README.md` y `TREE.txt`.**

---

## 4. Entregables Asociados

1. Roadmap Técnico: [`docs/roadmap/007-finops-threshold-monitoring-and-alerting.md`](007-finops-threshold-monitoring-and-alerting.md)
2. Motor de Guardrails: `projects/proj-01-reconciliation/src/finops_guardrails.py`
3. Configuración de Umbrales: `projects/proj-01-reconciliation/config/finops_thresholds.json`
4. Pruebas Automatizadas: `projects/proj-01-reconciliation/tests/test_finops_guardrails.py`
