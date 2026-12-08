# syntax=docker/dockerfile:1
FROM --platform=linux/arm64 python:3.11-slim-bookworm AS arm64_runtime

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    OMP_NUM_THREADS=1 \
    OPENBLAS_NUM_THREADS=1 \
    MKL_NUM_THREADS=1 \
    VECLIB_MAXIMUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Architecture assertion during build
RUN ARCH=$(uname -m) && \
    echo "Building for architecture: $ARCH" && \
    if [ "$ARCH" != "aarch64" ] && [ "$ARCH" != "arm64" ]; then \
        echo "ERROR: Target architecture must be aarch64/arm64, got $ARCH" >&2; \
        exit 1; \
    fi

COPY docker/arm64/requirements.lock /app/requirements.lock
RUN pip install --no-cache-dir -r requirements.lock

COPY src /app/src
COPY pyproject.toml /app/pyproject.toml
RUN pip install --no-cache-dir -e .

COPY research/contracts /app/research/contracts
COPY research/workloads/arm64-portability /app/research/workloads/arm64-portability
COPY scripts/portability /app/scripts/portability

ENTRYPOINT ["python", "/app/scripts/portability/run_arm64_compatibility.py"]
