"""Aplicación FastAPI y Control Plane HTTP para el Proyecto 01."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from reconciliation.interfaces.api.routers import (
    finops_router,
    reconciliation_router,
    reports_router,
    webhooks_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager para inicialización de recursos y warm-up."""
    # Warm-up o inicializaciones futuras
    yield


def create_app() -> FastAPI:
    """Fábrica de la aplicación web FastAPI con metadatos y routers registrados."""
    app = FastAPI(
        title="Fintech Multi-Source Reconciliation & Control Plane API",
        description=(
            "Plataforma analítica empresarial para auditoría, conciliación multi-pasarela "
            "(PayPal, Wise, Core Ledger), monitoreo de guardrails FinOps y descarga de "
            "entregables institucionales en Excel y HTML."
        ),
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # Configuración de CORS para clientes web y dashboards analíticos
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Healthcheck y redirección inicial
    @app.get("/", include_in_schema=False)
    def root():
        return RedirectResponse(url="/docs")

    @app.get("/health", tags=["System & Health"])
    def health_check() -> dict[str, Any]:
        return {
            "status": "HEALTHY",
            "product": "fintech-reconciliation-engine",
            "version": "0.1.0",
            "engine": "DuckDB-OLAP + Polars",
        }

    # Registro de Routers bajo /api/v1
    api_v1_prefix = "/api/v1"
    app.include_router(reconciliation_router, prefix=api_v1_prefix)
    app.include_router(finops_router, prefix=api_v1_prefix)
    app.include_router(reports_router, prefix=api_v1_prefix)
    app.include_router(webhooks_router, prefix=api_v1_prefix)

    return app


app = create_app()
