FROM python:3.12-slim AS builder

WORKDIR /app
COPY requirements-dev.txt requirements.txt ./
RUN python -m pip install --upgrade pip && python -m pip install --prefix=/install -r requirements.txt

COPY . .
RUN python -m compileall -q app scripts tasks.py

FROM python:3.12-slim

# atualiza os pacotes do Debian da imagem base. Sem isso, a imagem fica com
# libzstd1 vulneravel (CVE-2026-124851); com o --ignore-unfixed do Trivy essa
# e a unica HIGH que sobra e faz o job de release falhar.
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# recebe o SHA do commit e a versao como argumentos de build (vem do
# --build-arg no docker build do workflow). O valor padrao "local" e usado
# quando alguem constroi a imagem na mao, sem passar os argumentos.
ARG COMMIT_SHA=local
ARG APP_VERSION=1.0.0

ENV PORT=3000
ENV DATABASE_URL=sqlite:///data/devops_market.db

# expoe os argumentos como variaveis de ambiente dentro do container,
# para o app/core/config.py ler em COMMIT_SHA e APP_VERSION.
ENV COMMIT_SHA=$COMMIT_SHA
ENV APP_VERSION=$APP_VERSION

COPY --from=builder /install /usr/local
COPY . .

RUN mkdir -p data

EXPOSE 3000
CMD ["sh", "-c", "python tasks.py db-seed && python -m app.core.server"]
