# Visual Asset Prompt: LinkedIn Banner / Carátula de Publicación

Este documento contiene la especificación de diseño y los prompts exactos para generar los activos visuales que acompañan la publicación de LinkedIn en el feed y en el showcase del CMS.

---

## 1. Especificación del Activo

- **Formato:** Imagen 1200 x 627 px (Ratio 1.91:1) o Carátula Cuadrada 1080 x 1080 px (1:1).
- **Estilo:** *Dark Mode / Modern Data Architecture* con acentos de color neón sutiles (Emerald Green para coincidencias, Navy corporativo `#1F4E79` de base, y Slate Gray para código).
- **Elementos Clave:**
  - Lado izquierdo: Diagrama estilizado de flujo de datos (*Core Ledger* $\rightarrow$ *DuckDB Engine* $\rightarrow$ *Reconciled Results*).
  - Lado derecho: Tarjeta de métricas flotante con efecto *Glassmorphism* mostrando `100.00% Accuracy` y `1,500 Transactions Reconciled`.
  - Tipografía: Inter / Outfit, limpia, moderna y legible en móviles.

---

## 2. Text Prompt para Generación de Imagen (DALL-E / Midjourney / AI Tool)

```text
A sleek, modern, ultra-high-resolution technical dashboard mockup showcasing a fintech data reconciliation engine. Dark slate-blue and obsidian background (#0A1128). In the center, an elegant translucent glassmorphism card displays database nodes and data pipelines flowing from PostgreSQL and Parquet files into a glowing DuckDB analytics core. On the right, clean KPI badges highlight "100% Reconciliation Match" in subtle emerald green and "Window Functions OLAP" in cyan. Crisp minimalist typography, subtle neon accents, enterprise financial software aesthetics, 8k resolution, cinematic studio lighting, dribbble-quality UI design, no cartoon elements.
```

---

## 3. Guía de Composición Manual (Figma / Canva / CMS Banner)

| Zona | Contenido | Estilo Visual |
| :--- | :--- | :--- |
| **Header** | `Fintech Engineering & Analytics Lab` | 14px Uppercase, `#8892B0`, tracking ancho |
| **Título Principal** | `Multi-Source Reconciliation with DuckDB & Window Functions` | 36px Bold, blanco `#FFFFFF`, Inter/Outfit |
| **Subtítulo** | `De extractos bancarios a pipelines analíticos reproducibles en memoria` | 18px Regular, `#A8B2D1` |
| **Badges de Stack** | `[DuckDB]` `[Python]` `[Parquet]` `[SQL Window Functions]` | Chips oscuros con borde sutil de 1px |
| **Métrica Flotante** | `1500 / 1500 (100.00% Ground Truth Accuracy)` | Card de vidrio esmerilado con icono de check verde |
