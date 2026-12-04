# Guia De Pipeline

O workflow `.github/workflows/pipeline.yml` executa a entrega na ordem abaixo:

```text
Lint → Test → SonarQube (opcional) → Build → Release → Deploy → Health check → DAST (opcional)
```

Os jobs Lint, Test e Build instalam as dependencias e executam, respectivamente:

```bash
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m pytest -v
python -m compileall -q app scripts tasks.py
```

O job SonarQube roda depois dos testes e antes do Release. Ele gera a cobertura
(`coverage.xml`), envia a analise ao SonarQube Cloud e espera o Quality Gate
(`sonar.qualitygate.wait=true`): se o Quality Gate reprovar, o Release nao roda.
Sem o secret `SONAR_TOKEN_LUCASVIEIRA`, o job apenas registra que foi ignorado.

O job Release constroi a imagem `minimercado:1.0` passando o commit
(`--build-arg COMMIT_SHA`), executa o Trivy para registrar vulnerabilidades
HIGH/CRITICAL no log e publica no Docker Hub as tags `latest` e o SHA curto do
commit. A politica atual do Trivy usa `exit-code: 0`: os achados ficam
visiveis, mas nao bloqueiam a publicacao.

O job Deploy solicita uma nova implantacao no Render usando o Deploy Hook. O
servico Render deve estar configurado para buscar
`docker.io/SEU_USUARIO/minimercado:latest`.

O job Health check consulta `/api/health` ate que o campo `commit` seja o commit
da execucao. Assim ele confirma que o Render esta servindo a versao nova, e nao
apenas que respondeu HTTP 200.

Configure em Settings → Secrets and variables → Actions:

| Nome | Tipo | Uso |
| --- | --- | --- |
| `DOCKERHUB_USERNAME_LUCASVIEIRA` | Secret | Usuario do Docker Hub e prefixo da imagem |
| `DOCKERHUB_TOKEN_LORDEXZINN` | Secret | Token de acesso do Docker Hub (Read & Write) |
| `RENDER_DEPLOY_HOOK_LUCASVIEIRA` | Secret | URL do Deploy Hook do servico Render |
| `RENDER_APP_URL_LUCASVIEIRA` | Variable | URL publica, ex.: `https://SEU-SERVICO.onrender.com` |
| `SONAR_TOKEN_LUCASVIEIRA` | Secret | Token do SonarQube Cloud (opcional, para SS) |
| `SONAR_ORGANIZATION_LUCASVIEIRA` | Variable | Chave da organizacao no SonarQube Cloud |
| `SONAR_PROJECT_KEY_LUCASVIEIRA` | Variable | Chave do projeto no SonarQube Cloud |

O job DAST (opcional) roda o ZAP Baseline contra a URL publicada, depois do
health check. E um scan passivo com `fail_action: false`: os alertas aparecem no
log, mas nao reprovam a pipeline.
