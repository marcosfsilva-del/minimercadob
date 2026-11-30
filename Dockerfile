# Base Alpine: menos pacotes de SO que a Debian slim -> menos vulnerabilidades no Trivy.
FROM python:3.12-alpine AS builder

WORKDIR /app
COPY requirements-dev.txt requirements.txt ./
RUN python -m pip install --upgrade pip && python -m pip install --prefix=/install -r requirements.txt

COPY . .
RUN python -m compileall -q app scripts tasks.py

FROM python:3.12-alpine

# Aplica correcoes de seguranca do SO publicadas depois da imagem base.
RUN apk upgrade --no-cache

WORKDIR /app

# Rastreabilidade: versao e commit informados pela pipeline (aparecem em /api/health).
ARG APP_VERSION=1.0.0
ARG COMMIT_SHA=local
ENV APP_VERSION=${APP_VERSION}
ENV COMMIT_SHA=${COMMIT_SHA}

ENV PORT=3000
ENV DATABASE_URL=sqlite:///data/devops_market.db

COPY --from=builder /install /usr/local
COPY . .

RUN mkdir -p data

EXPOSE 3000
CMD ["sh", "-c", "python tasks.py db-seed && python -m app.core.server"]
