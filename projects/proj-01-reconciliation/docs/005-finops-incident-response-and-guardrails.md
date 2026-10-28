# 005 — Guía de Monitoreo FinOps, Guardrails y Respuesta a Incidentes 🚨

> **Entrypoint ejecutable:** [`../bin/monitor`](../bin/monitor) (`make stack/monitor`)  
> **Caso de uso y adaptadores:** [`EvaluateFinOpsGuardrailsCommand`](../src/reconciliation/application/commands/evaluate_finops_guardrails.py), [`MultiChannelWebhookAdapter`](../src/reconciliation/infrastructure/notifications/webhook_notifier_adapter.py), [`RichConsoleAdapter`](../src/reconciliation/infrastructure/notifications/rich_console_adapter.py)  
> **Configuración de SLAs:** [`../config/finops_thresholds.json`](../config/finops_thresholds.json)  
> **Payload de salida:** `projects/proj-01-reconciliation/data/processed/latest_alert_payload.json`  
> **Roadmap de referencia:** [`docs/roadmap/007-finops-threshold-monitoring-and-alerting.md`](../../../docs/roadmap/007-finops-threshold-monitoring-and-alerting.md)

---

## 1. Propósito del Motor de Guardrails FinOps

El caso de uso `EvaluateFinOpsGuardrailsCommand` (invocado vía `make stack/monitor` o `bin/monitor`) actúa como una **compuerta automatizada de observabilidad financiera (SLA Gate)** sobre el dataset conciliado `reconciled_movements.parquet`. Evalúa en tiempo real 4 indicadores críticos y despacha alertas visuales en terminal (`RichConsoleAdapter`) junto con payloads listos para webhooks corporativos (**Slack Block Kit**, **Microsoft Teams Adaptive Cards** y **WhatsApp Cloud API** vía `MultiChannelWebhookAdapter`).

---

## 2. Matriz de Umbrales Financieros (SLA Gates)

| ID de Regla | Indicador Evaluado | Umbral `WARNING` | Umbral `CRITICAL` | Impacto Operativo |
| :--- | :--- | :--- | :--- | :--- |
| **`SLA-01-STP-RATE`** | Straight-Through Processing (STP) Rate | `< 80.0%` | `< 50.0%` | Sobrecarga operativa en el equipo de conciliación manual. |
| **`SLA-02-NET-VARIANCE`** | Varianza Neta Acumulada (USD) | `> $10,000 USD` | `> $50,000 USD` | Exposición material en el balance de tesorería y cierre contable. |
| **`SLA-03-ORPHAN-SURGE`** | Eventos `ORPHAN_LEDGER` y Ráfaga Horaria | `> 5 txs` o `>= 3/hora` | `> 100 txs` o `>= 6/hora` | Caída de webhooks de pasarela o pérdida de mensajes en cola. |
| **`SLA-04-FEE-DRIFT`** | Proporción de Transacciones con `FEE_DRIFT` (>5% fee) | `> 2.0%` del lote | `> 20.0%` del lote | Violación de tiers tarifarios acordados con PayPal / Wise. |

---

## 3. Ejecución desde Terminal y CI/CD

```bash
# Ejecución estándar mediante el target canónico agnóstico (exit code 1 únicamente ante violaciones CRITICAL)
make stack/monitor STRICT=false

# Modo estricto (falla con exit code 2 también ante alertas WARNING)
make stack/monitor STRICT=true
# (O vía entrypoint CLI en bin/: uv run python projects/proj-01-reconciliation/bin/monitor --fail-on-warning)

# Ejecutar la suite de pruebas automatizadas del guardrail
uv run pytest projects/proj-01-reconciliation/tests/test_finops_guardrails.py -v
```

---

## 4. Protocolo de Respuesta a Incidentes (Runbook de Escalamiento)

### Nivel 1: `INFO` (`overall_status = PASSED`)
- **Estado:** Todos los indicadores se encuentran dentro de los parámetros contractuales.
- **Acción:** Ninguna intervención manual requerida; el lote continúa hacia el cierre contable automatizado.

### Nivel 2: `WARNING` (`overall_status = WARNING`)
- **Estado:** Degradación moderada detectada (como ocurre intencionalmente en el dataset sintético de prueba donde `STP = 67.65%` y hay 43 registros huérfanos).
- **Acción:**
  1. Revisar el desglose por causa raíz en el [Dashboard RCA Interactivo](004-rca-dashboard-usage-guide.md) (`rca_dashboard.html`).
  2. Auditar las transacciones señaladas en el [Modelo de Auditoría en Excel](002-excel-audit-guide.md) (`Fintech_Reconciliation_Audit_Model.xlsx`).
  3. Exportar la muestra filtrada en CSV para reclamo comercial o ajuste contable dentro del SLA de **24 a 48 horas**.

### Nivel 3: `CRITICAL` (`overall_status = FAILED` — Exit Code `1`)
- **Estado:** Violación catastrófica de umbrales (ej. caída masiva de STP `< 50%`, exposición neta `> $50,000 USD` o ráfaga horaria severa de `ORPHAN_LEDGER`).
- **Acción Inmediata (SLA < 4 horas):**
  1. El pipeline de CI/CD detiene automáticamente el despliegue (`exit code 1`).
  2. El payload `latest_alert_payload.json` incluye mención `<!channel>` en `#finops-reconciliation-alerts` y botones de acción directa (**"📊 Ver en Excel Audit Model"** y **"🎫 Abrir Ticket DLQ"**).
  3. **Ingeniería de Plataforma:** Inspeccionar la *Dead-Letter Queue (DLQ)* de webhooks y ejecutar el job de *backfill* contra las APIs de PayPal y Wise.
  4. **Tesorería / FinOps:** Congelar la liquidación automática de lotes con `FX_SLIPPAGE` hasta validar la fuente de cotización cambiaria.

