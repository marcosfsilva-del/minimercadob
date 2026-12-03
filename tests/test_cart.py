from unittest.mock import patch

from app.core import create_app
from app.core.models import Product


def test_clear_cart_requires_confirmation():
    app = create_app()
    client = app.test_client()

    with client.session_transaction() as session:
        session["cart"] = {"1": 2}

    product = Product(
        id=1,
        name="Arroz",
        description="Pacote de arroz branco 5kg",
        category="Mercearia",
        price=24.90,
        stock=30,
        promotional=True,
    )
    with patch("app.core.routes.web.list_products", return_value=[product]):
        response = client.get("/cart")

    assert response.status_code == 200
    assert b"Arroz" in response.data
    assert (
        b"onsubmit=\"return confirm('Tem certeza que deseja limpar o carrinho?');\""
        in response.data
    )

    with client.session_transaction() as session:
        assert session["cart"] == {"1": 2}


def test_clear_cart_removes_all_items_and_shows_empty_message():
    app = create_app()
    client = app.test_client()

    with client.session_transaction() as session:
        session["cart"] = {"1": 2, "2": 1}

    response = client.post("/cart/clear", follow_redirects=True)

    assert response.status_code == 200
    assert b"Seu carrinho est\xc3\xa1 vazio." in response.data
    assert b"Limpar carrinho" not in response.data

    with client.session_transaction() as session:
        assert session["cart"] == {}