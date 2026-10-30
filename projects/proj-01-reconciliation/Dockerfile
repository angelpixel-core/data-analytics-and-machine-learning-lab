# ==============================================================================
# Multi-Stage Dockerfile for Fintech Reconciliation Control Plane & API
# Base: Python 3.11 on Alpine Linux (Production-Grade, Minimal Footprint)
# ==============================================================================

# ------------------------------------------------------------------------------
# Stage 1: Builder (Musl build-tools and dependency compilation)
# ------------------------------------------------------------------------------
FROM python:3.11-alpine AS builder

WORKDIR /build

# Paquetes esenciales para compilar wheels sobre musl libc
RUN apk add --no-cache \
    build-base \
    musl-dev \
    gcc \
    g++ \
    libffi-dev \
    postgresql-dev \
    curl

# Copiar binario de uv para resolución ultra-rápida de dependencias
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copiar archivos de definición de dependencias del workspace
COPY pyproject.toml uv.lock ./

# Crear entorno virtual e instalar dependencias productivas (sin dev dependencies)
ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy
RUN uv venv /opt/venv && \
    uv sync --frozen --no-dev --no-install-project --python /opt/venv/bin/python

# ------------------------------------------------------------------------------
# Stage 2: Runtime (Ultra-lightweight execution container)
# ------------------------------------------------------------------------------
FROM python:3.11-alpine AS runtime

LABEL maintainer="Angel Szymczak <angel.szymczak@hotmail.com>"
LABEL service="fintech-recon-api"

WORKDIR /app

# Librerías dinámicas necesarias en runtime sobre Alpine
RUN apk add --no-cache \
    libpq \
    libstdc++ \
    libgcc \
    curl

# Copiar virtualenv optimizado desde el stage builder
COPY --from=builder /opt/venv /opt/venv

ENV PATH="/opt/venv/bin:$PATH"
ENV PYTHONPATH="/app:/app/projects/proj-01-reconciliation/src"
ENV PYTHONUNBUFFERED=1

# Crear usuario de sistema sin privilegios para ejecución segura
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

# Copiar código fuente y artefactos requeridos
COPY shared/ /app/shared/
COPY projects/proj-01-reconciliation/ /app/projects/proj-01-reconciliation/

# Asegurar permisos correctos sobre el directorio de trabajo
RUN chown -R appuser:appgroup /app

USER appuser

EXPOSE 8000

WORKDIR /app/projects/proj-01-reconciliation

HEALTHCHECK --interval=15s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/api/v1/health || exit 1

ENTRYPOINT ["python", "bin/api", "--host", "0.0.0.0", "--port", "8000"]

