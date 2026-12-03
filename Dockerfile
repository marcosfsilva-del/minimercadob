# =============================================================================
# Imagem Docker do Minimercado (estagio 1 = builder, estagio 2 = imagem final)
# Base Alpine: menos pacotes de sistema que a Debian slim, portanto menos
# vulnerabilidades apontadas pelo Trivy no job Release.
# =============================================================================
FROM python:3.12-alpine AS builder

WORKDIR /app
# Instala somente as dependencias de producao em /install (fica fora da imagem final)
COPY requirements-dev.txt requirements.txt ./
RUN python -m pip install --upgrade pip && python -m pip install --prefix=/install -r requirements.txt

# Copia o codigo e confirma que todo o Python compila (mesma checagem do job Build)
COPY . .
RUN python -m compileall -q app scripts tasks.py

FROM python:3.12-alpine

# Aplica as correcoes de seguranca do sistema publicadas depois da imagem base
RUN apk upgrade --no-cache

WORKDIR /app

# Rastreabilidade: a pipeline informa a versao e o commit no docker build
# (--build-arg). Eles viram variaveis de ambiente e aparecem em /api/health.
ARG APP_VERSION=1.0.0
ARG COMMIT_SHA=local
ENV APP_VERSION=${APP_VERSION}
ENV COMMIT_SHA=${COMMIT_SHA}

# Porta e banco usados pela aplicacao (o Render injeta PORT se necessario)
ENV PORT=3000
ENV DATABASE_URL=sqlite:///data/devops_market.db

# Traz as dependencias ja instaladas no estagio builder e o codigo da aplicacao
COPY --from=builder /install /usr/local
COPY . .

RUN mkdir -p data

EXPOSE 3000
# Popula o banco com dados de exemplo e sobe o servidor
CMD ["sh", "-c", "python tasks.py db-seed && python -m app.core.server"]
