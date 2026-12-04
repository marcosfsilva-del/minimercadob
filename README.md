# DevOps Market Python

Mini mercado web para a disciplina de Integração DevOps, feito em Python para facilitar execução em laboratório.

O frontend usa Flask + Jinja. O backend usa Flask API. O banco é SQLite com SQLAlchemy.

## Primeira execução

```bash
python -m pip install -r requirements-dev.txt
python tasks.py db-seed
python tasks.py dev
```

Acesse `http://localhost:3000`.

## Comandos base para CI dos alunos

```bash
python -m pip install -r requirements-dev.txt
python tasks.py lint
python tasks.py test
python tasks.py build
python tasks.py docker-build
python tasks.py smoke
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
python tasks.py feature-create product-search
python tasks.py feature-check product-search
```

Cada feature fica em um pacote Python. Slugs com hífen viram pasta com underscore.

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
