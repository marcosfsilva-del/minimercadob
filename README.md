# DevOps Market Python

Mini mercado web para a disciplina de Integração DevOps, feito em Python para facilitar execução em laboratório.

O frontend usa Flask + Jinja. O backend usa Flask API. O banco é SQLite com SQLAlchemy.

## Primeira execução

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
python3 tasks.py db-seed
python3 tasks.py dev
```

Acesse `http://localhost:3000`.

## Comandos base para CI dos alunos

```bash
python3 -m pip install -r requirements-dev.txt
python3 tasks.py lint
python3 tasks.py test
python3 tasks.py build
python3 tasks.py docker-build
python3 tasks.py smoke
```

O comando `build` em Python faz uma construção/validação com `compileall`, garantindo que o código importa e compila para bytecode. O Dockerfile também tem um stage `builder`.

## Docker

```bash
docker compose up --build
```

Para preview em outra porta:

```bash
PORT=3101 docker compose up --build
```

## Features

```bash
python3 tasks.py feature-create product-search
python3 tasks.py feature-check product-search
```

Cada feature fica em um pacote Python. Slugs com hifen viram pasta com underscore.

```text
app/features/product_search/
  manifest.py
  routes.py
  service.py
  templates/
  tests/
  README.md
```

## Core protegido

Não altere `app/core/*` para implementar uma feature comum. O aluno deve trabalhar em `app/features/<slug>`.

## CI

O workflow `.github/workflows/pipeline.yml` executa Lint, Test, Build, Release
(Trivy e publicacao das tags `1.0`, `latest` e SHA curto no Docker Hub) e Deploy
no Render. Configure os Secrets `DOCKER_USER_M`, `DOCKER_TOKEN_MARCOS` e
`RENDER_DEPLOY_HOOK` no GitHub antes de executar o fluxo.

O servico do Render deve usar a imagem
`docker.io/SEU_USUARIO/minimercado-nomealuno:latest`. Consulte
[docs/pipeline-guide.md](docs/pipeline-guide.md) para detalhes e para a etapa
opcional do SonarQube Cloud.
