from types import SimpleNamespace

from app.core import create_app
from app.core.routes import web as web_routes


def _product():
    return SimpleNamespace(id=123, name="Café", price=12.3, stock=20)


def test_cart_renders_initial_subtotal_in_brl(monkeypatch):
    monkeypatch.setattr(web_routes, "list_products", lambda _db: [_product()])
    client = create_app().test_client()

    with client.session_transaction() as session:
        session["cart"] = {"123": 2}

    response = client.get("/cart")

    assert response.status_code == 200
    assert b"Subtotal: R$ 24,60" in response.data


def test_cart_subtotal_for_one_unit_matches_product_price(monkeypatch):
    monkeypatch.setattr(web_routes, "list_products", lambda _db: [_product()])
    client = create_app().test_client()

    with client.session_transaction() as session:
        session["cart"] = {"123": 1}

    response = client.get("/cart")

    assert response.status_code == 200
    assert b"Subtotal: R$ 12,30" in response.data


def test_cart_subtotal_updates_when_quantity_changes(monkeypatch):
    monkeypatch.setattr(web_routes, "list_products", lambda _db: [_product()])
    client = create_app().test_client()

    with client.session_transaction() as session:
        session["cart"] = {"123": 2}

    response = client.post("/cart/update/123", data={"quantity": "3"})

    assert response.status_code == 302
    response = client.get("/cart")
    assert b"Subtotal: R$ 36,90" in response.data
