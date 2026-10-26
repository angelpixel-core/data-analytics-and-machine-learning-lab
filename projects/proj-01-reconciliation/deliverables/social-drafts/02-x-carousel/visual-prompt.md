# Visual Asset Prompt: Carrusel de 6 Slides (Instagram / LinkedIn)

Especificaciones de diseño visual para generar los gráficos del carrusel técnico de conciliación financiera.

---

## 1. Paleta de Color y Tipografía

- **Background:** `#0B132B` (Obsidian Navy).
- **Cards & Superficies:** `#1C2541` con bordes sutiles en `#3A506B`.
- **Acentos de Color:**
  - Positivo / Coincidencia: `#00E676` (Mint Emerald).
  - Alerta / Varianza / Error: `#FF5252` (Coral Red) y `#FFD600` (Amber Gold).
  - Acento Analítico: `#00B4D8` (Electric Cyan).
- **Tipografía:**
  - Títulos: Space Grotesk / Outfit Bold.
  - Cuerpo & Código: JetBrains Mono / Fira Code.

---

## 2. Text Prompt para Slide 1 (Cover / Carátula Principal)

```text
Square 1:1 modern fintech carousel cover image. Dark futuristic financial dashboard background (#0B132B). Bold white typography in center: "Why Your Database Says $1,000 but the Bank Account Says $965?". High-tech split screen graphic: on the left, clean PostgreSQL database terminal rows with green checkmarks; on the right, a PayPal and Wise bank settlement statement with a red highlighted fee discrepancy. Sleek data visualization accents, cyan glowing lines, minimalist tech aesthetics, 8k render, dribbble trend.
```

---

## 3. Especificación de Diseño Slide a Slide

| Slide | Elemento Visual Principal | Prompt de Apoyo / Código |
| :--- | :--- | :--- |
| **Slide 1** | Cover con tipografía grande y split screen | *Ver prompt de arriba* |
| **Slide 2** | 4 tarjetas modulares con iconos y badges | Iconos para Reloj (Lag), Moneda (FX), Tijeras (Fees) y Fantasma (Orphans) |
| **Slide 3** | Mockup de Excel estilizado | Hoja de cálculo con celdas rojas de varianza y tooltip de límite de memoria |
| **Slide 4** | Diagrama de flujo de datos simplificado | `Parquet Files` $\rightarrow$ `DuckDB In-Memory Engine` $\rightarrow$ `Clean Ledger` |
| **Slide 5** | Bloque de código syntax-highlighted | Snippet de `SUM(gross_variance_cents) OVER (...)` con badge "Window Function" |
| **Slide 6** | Tarjeta de métricas y perfil personal | Badges de `100% Accuracy`, foto de perfil de Angel y link al repositorio |
