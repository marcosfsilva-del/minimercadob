import logging
import uuid

import pytest

from app.core import create_app


@pytest.fixture
def app():
    app = create_app()

    @app.get("/api/teste-erro-interno")
    def api_falha():
        raise RuntimeError("falha simulada")

    @app.get("/teste-erro-interno")
    def web_falha():
        raise RuntimeError("falha simulada")

    return app


@pytest.fixture
def client(app):
    return app.test_client()


def test_erro_api_retorna_request_id_no_json(client):
    response = client.get("/api/rota-inexistente")

    body = response.get_json()
    assert response.status_code == 404
    assert body["status"] == 404
    assert body["request_id"] == response.headers["X-Request-ID"]
    uuid.UUID(body["request_id"])


def test_erro_api_usa_request_id_enviado_pelo_cliente(client):
    response = client.get("/api/rota-inexistente", headers={"X-Request-ID": "rastreio-abc"})

    assert response.get_json()["request_id"] == "rastreio-abc"
    assert response.headers["X-Request-ID"] == "rastreio-abc"


def test_erro_interno_api_retorna_500_com_request_id(client):
    response = client.get("/api/teste-erro-interno")

    body = response.get_json()
    assert response.status_code == 500
    assert body["request_id"] == response.headers["X-Request-ID"]
    assert "falha simulada" not in response.get_data(as_text=True)


def test_erro_web_mostra_codigo_de_rastreio(client):
    response = client.get("/pagina-inexistente", headers={"X-Request-ID": "web-123"})

    html = response.get_data(as_text=True)
    assert response.status_code == 404
    assert "text/html" in response.content_type
    assert "Código de rastreio" in html
    assert "web-123" in html


def test_erro_interno_web_mostra_codigo_de_rastreio(client):
    response = client.get("/teste-erro-interno")

    html = response.get_data(as_text=True)
    assert response.status_code == 500
    assert response.headers["X-Request-ID"] in html


def test_logs_incluem_request_id(app, client, caplog):
    app.logger.addHandler(caplog.handler)
    with caplog.at_level(logging.INFO, logger=app.logger.name):
        client.get("/api/teste-erro-interno", headers={"X-Request-ID": "log-777"})

    registros = [r for r in caplog.records if r.request_id == "log-777"]
    assert any(r.levelno == logging.ERROR for r in registros)
    assert any("-> 500" in r.getMessage() for r in registros)


def test_request_id_invalido_do_cliente_e_substituido(client):
    response = client.get("/api/health", headers={"X-Request-ID": "x" * 300})

    request_id = response.headers["X-Request-ID"]
    assert request_id != "x" * 300
    uuid.UUID(request_id)
