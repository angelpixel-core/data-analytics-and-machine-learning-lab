# Proyecto 02: Motor de Detección de Anomalías y Métricas de Trading

**Dominio:** Crypto Exchange & Liquidity Provider  
**Contexto de Referencia:** Bitex  
**Stack Principal:** DuckDB / Time-Series SQL, Python (Scikit-Learn, Isolation Forest, XGBoost), Streamlit / Evidence

---

## 🎯 Objetivo de Negocio

Procesar flujos de series temporales de alta frecuencia en libros de órdenes (*order books*) para calcular métricas de ejecución (slippage, spread dinámico) y detectar patrones atípicos de volumen/precio indicativos de lavados de activos (*wash trading*), spoofing o desvíos en microservicios de ordenamiento.

---

## 📦 Entregables del Data Product

- [ ] **Analytical SQL Suite:** Consultas de series temporales (`LAG`, `LEAD`, `RANGE BETWEEN`) sobre ticks y órdenes.
- [ ] **Python Anomaly Engine:** Pipeline no supervisado (Isolation Forest) y supervisado para clasificación de anomalías.
- [ ] **Interactive Showcase:** Dashboard embebible con mapa de calor de anomalías y métricas de dispersión.
- [ ] **Deliverables:** Artículo madre y borradores para redes sociales.
