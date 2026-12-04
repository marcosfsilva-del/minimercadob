FROM python:3.12-slim AS builder

WORKDIR /app
COPY requirements-dev.txt requirements.txt ./
RUN python -m pip install --upgrade pip && python -m pip install --prefix=/install -r requirements.txt

COPY . .
RUN python -m compileall -q app scripts tasks.py

FROM python:3.12-slim

# Aplica as correcoes de seguranca do Debian que ainda nao estao na imagem base
# (o Trivy reprova a imagem com vulnerabilidade HIGH/CRITICAL que ja tem correcao).
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# Versao e commit gravados pela pipeline; aparecem em /api/health.
ARG COMMIT_SHA=local
ARG APP_VERSION=1.0.0

WORKDIR /app
ENV PORT=3000
ENV COMMIT_SHA=$COMMIT_SHA
ENV APP_VERSION=$APP_VERSION
ENV DATABASE_URL=sqlite:///data/devops_market.db

COPY --from=builder /install /usr/local
COPY . .

RUN mkdir -p data

EXPOSE 3000
CMD ["sh", "-c", "python tasks.py db-seed && python -m app.core.server"]
