FROM python:3.12-slim AS builder

WORKDIR /app
COPY requirements-dev.txt requirements.txt ./
RUN python -m pip install --upgrade pip && python -m pip install --prefix=/install -r requirements.txt

COPY . .
RUN python -m compileall -q app scripts tasks.py

FROM python:3.12-slim

# Versao da imagem: o SHA curto do commit chega pelo --build-arg da pipeline
# e vira a variavel lida pelo /api/health. Precisa estar no estagio final.
ARG COMMIT_SHA=local
ENV COMMIT_SHA=${COMMIT_SHA}
LABEL org.opencontainers.image.revision=${COMMIT_SHA}

# Aplica as correcoes de seguranca do Debian que ja existem (achados do Trivy)
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# Usuario sem privilegio de root para rodar a aplicacao
RUN groupadd --system app && useradd --system --gid app --no-create-home app

WORKDIR /app
ENV PORT=3000
ENV DATABASE_URL=sqlite:///data/devops_market.db

COPY --from=builder /install /usr/local
COPY --chown=app:app . .

RUN mkdir -p data && chown app:app data

USER app

EXPOSE 3000
CMD ["sh", "-c", "python tasks.py db-seed && python -m app.core.server"]
