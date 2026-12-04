# Guia De Pipeline

O workflow `.github/workflows/pipeline.yml` executa a entrega na ordem abaixo:

```text
Lint → Test → Build → Release → Deploy
```

Os jobs Lint, Test e Build instalam as dependencias e executam, respectivamente:

```bash
python3 -m pip install -r requirements-dev.txt
python3 tasks.py lint
python3 tasks.py test
python3 tasks.py build
```

O job Release constrói a imagem `minimercado-nomealuno:1.0`, executa o Trivy
para registrar vulnerabilidades HIGH/CRITICAL no log e publica no Docker Hub
as tags `1.0`, `latest` e o SHA curto do commit. A politica atual do Trivy usa
`exit-code: 0`: os achados ficam visiveis, mas nao bloqueiam a publicacao.

O job Deploy solicita uma nova implantacao no Render usando um Deploy Hook. O
servico Render deve estar configurado para buscar
`docker.io/SEU_USUARIO/minimercado-nomealuno:latest`.

Configure estes GitHub Actions Secrets antes de executar a pipeline:

| Secret | Uso |
| --- | --- |
| `DOCKER_USER_M` | Usuario do Docker Hub e prefixo do repositorio da imagem |
| `DOCKER_TOKEN_MARCOS` | Token de acesso do Docker Hub |
| `RENDER_DEPLOY_HOOK` | URL do Deploy Hook do servico Render |

O SonarQube Cloud nao faz parte do workflow padrao. Para buscar o conceito SS,
conecte o projeto ao SonarQube Cloud, configure as credenciais e adicione a
analise antes do Release; o Quality Gate precisa estar aprovado para a mudanca
avaliada.
