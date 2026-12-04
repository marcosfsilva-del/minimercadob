import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core import create_app, database
from app.core.models import Product
from app.core.services.market_service import create_order


@pytest.fixture
def order_lookup(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{(tmp_path / 'orders.db').as_posix()}")
    monkeypatch.setattr(database, "engine", engine)
    monkeypatch.setattr(database, "SessionLocal", sessionmaker(bind=engine, expire_on_commit=False))
    app = create_app()
    app.config["TESTING"] = True

    with database.session_scope() as db:
        product = Product(
            name="Arroz", description="Arroz branco", category="Mercearia", price=10, stock=5
        )
        db.add(product)
        db.flush()
        items = [{"product_id": product.id, "quantity": 2}]
        order = create_order(db, items, "Cliente da consulta")
        other_order = create_order(db, items, "Outro cliente")

    yield app.test_client(), order, other_order
    engine.dispose()


def test_lookup_returns_only_the_order_matching_the_public_code(order_lookup):
    client, order, other_order = order_lookup
    response = client.get("/orders/lookup", query_string={"code": f" {order.public_code.lower()} "})
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert f"Pedido {order.public_code}" in page
    assert "Cliente da consulta" in page
    assert "2x Arroz" in page
    assert "R$ 20,00" in page
    assert other_order.public_code not in page
    assert "Outro cliente" not in page


def test_lookup_does_not_return_an_order_by_internal_id(order_lookup):
    client, order, other_order = order_lookup
    for code in ("INVALIDO", str(order.id), "   "):
        response = client.get("/orders/lookup", query_string={"code": code})
        page = response.get_data(as_text=True)

        assert response.status_code == 200
        assert "Pedido não encontrado" in page
        assert order.public_code not in page
        assert other_order.public_code not in page
