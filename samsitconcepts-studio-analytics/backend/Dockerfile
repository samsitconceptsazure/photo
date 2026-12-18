# syntax=docker/dockerfile:1
# Locks target CPython 3.12 on Linux amd64; use explicit digest pin for registry publication.
ARG PYTHON_BASE=python:3.12-slim-bookworm
FROM ${PYTHON_BASE} AS wheels
WORKDIR /build
COPY requirements.lock .
RUN python -m pip download --no-cache-dir --only-binary=:all: --require-hashes -r requirements.lock -d /wheels

FROM ${PYTHON_BASE} AS verify
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
COPY requirements-dev.lock .
RUN python -m pip install --no-cache-dir --only-binary=:all: --require-hashes -r requirements-dev.lock
COPY app ./app
COPY tests ./tests
COPY pyproject.toml .
RUN python -m ruff check app tests && python -m pytest -q

FROM ${PYTHON_BASE} AS deps
WORKDIR /build
COPY requirements.lock .
COPY --from=wheels /wheels /wheels
RUN python -m venv --without-pip /opt/venv && \
    python -m pip --python /opt/venv install --no-cache-dir --no-index --find-links=/wheels --require-hashes -r requirements.lock && \
    /opt/venv/bin/python -c "import fastapi, uvicorn, pydantic"

FROM ${PYTHON_BASE} AS runtime
ARG APP_VERSION=0.1.0
ARG GIT_COMMIT=local-untracked
ARG BUILD_NUMBER=local
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH="/opt/venv/bin:${PATH}" \
    APP_VERSION=${APP_VERSION} GIT_COMMIT=${GIT_COMMIT} BUILD_NUMBER=${BUILD_NUMBER}
LABEL org.opencontainers.image.title="SamsITConcepts Studio Analytics API" \
      org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.revision="${GIT_COMMIT}"
RUN groupadd --gid 10001 app && useradd --uid 10001 --gid app --no-create-home app
WORKDIR /app
COPY --from=deps /opt/venv /opt/venv
COPY --from=verify /app/app ./app
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=15s --retries=5 \
  CMD ["python","-c","import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/ready',timeout=2).close()"]
CMD ["uvicorn","app.main:app","--host","0.0.0.0","--port","8000","--timeout-graceful-shutdown","20","--no-access-log"]
