# Visual Asset Prompt: Video Short / Reel / TikTok

Especificaciones para la miniatura (*thumbnail*), carátula de video y clips de apoyo (B-roll).

---

## 1. Miniatura / Thumbnail (Vertical 9:16 o 1:1)

- **Composición:**
  - Mitad superior: Primer plano del presentador (o desarrollador frente al monitor) con expresión intrigada / sorprendida.
  - Mitad inferior: Pantalla de laptop brillando con un dashboard de conciliación en modo oscuro y un gran cartel rojo con un desvío contable `-$4,310.20`.
  - Texto superpuesto grande y de alto impacto: `"¿A DÓNDE FUE LA PLATA?"` o `"POSTGRES VS BANCO"`.
  - Colores: Amarillo eléctrico `#FFD600` para el texto principal sobre fondo azul marino profundo.

---

## 2. Text Prompt para Miniatura / Thumbnail con IA

```text
Vertical 9:16 YouTube Shorts / TikTok thumbnail graphic. A modern tech workspace at night with subtle purple and cyan ambient LED lights. In the foreground, an expressive software engineer pointing at a laptop screen. The laptop screen displays a glowing financial data dashboard with DuckDB queries and a giant neon red alert badge that reads "DISCREPANCY: -$4,310 USD". Clean cinematic depth of field, high contrast, bold yellow text banner at the top reading "POSTGRES VS BANK", professional YouTube tech creator aesthetic, 8k resolution.
```

---

## 3. Guía de Clips B-Roll a Grabar

1. **Clip 1 (0:00 - 0:05):** Grabación de pantalla con zoom a una celda de Excel mostrando `#N/A` en una fórmula de `XLOOKUP`.
2. **Clip 2 (0:22 - 0:28):** Grabación de pantalla ejecutando en la terminal de VS Code:
   ```bash
   uv run python projects/proj-01-reconciliation/src/run_sql_reconciliation.py
   ```
   Enfocar la línea: `Validación contra Ground Truth: 1500/1500 (100.00% coincidencia)`.
3. **Clip 3 (0:28 - 0:38):** Scroll suave sobre `projects/proj-01-reconciliation/src/reconciliation/infrastructure/persistence/sql/reconcile_movements.sql` resaltando las líneas del `FULL OUTER JOIN` y `SUM(gross_variance_cents) OVER (...)`.
4. **Clip 4 (0:40 - 0:45):** Vista previa del archivo `Fintech_Reconciliation_Audit_Model.xlsx` abierto en Excel con las tarjetas de métricas en azul y celdas en verde.
