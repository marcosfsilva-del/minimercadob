from contextlib import contextmanager

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core import create_app
from app.core.database import Base
from app.core.models import Product
from app.core.routes import web


@pytest.fixture
def ambiente(monkeypatch):
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    @contextmanager
    def sessao():
        with Session(engine, expire_on_commit=False) as db:
            yield db
            db.commit()

    with sessao() as db:
        produto = Product(
            name="Arroz",
            description="Arroz de teste",
            category="Alimentos",
            price=10.0,
            stock=20,
        )
        db.add(produto)
        db.flush()
        produto_id = produto.id

    monkeypatch.setattr(web, "session_scope", sessao)

    app = create_app()
    app.config["TESTING"] = True

    yield app.test_client(), produto_id

    engine.dispose()


def test_historico_com_pedido_real(ambiente):
    client, produto_id = ambiente

    client.post(f"/cart/add/{produto_id}")
    response = client.post(
        "/checkout",
        data={"customer_name": "Cliente Teste"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert "Cliente Teste" in response.get_data(as_text=True)
    assert "Arroz" in response.get_data(as_text=True)


def test_detalhes_com_itens_reais(ambiente):
    client, produto_id = ambiente

    client.post(f"/cart/add/{produto_id}")
    client.post(
        "/checkout",
        data={"customer_name": "Cliente Teste"},
    )

    response = client.get("/orders/1")

    assert response.status_code == 200
    assert "Arroz" in response.get_data(as_text=True)


def test_checkout_com_carrinho_vazio(ambiente):
    client, _ = ambiente

    response = client.post(
        "/checkout",
        data={"customer_name": "Cliente Teste"},
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/cart")
