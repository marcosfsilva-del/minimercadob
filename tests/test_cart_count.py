from types import SimpleNamespace

import pytest

from app.core import create_app
from app.core.routes import web


@pytest.fixture
def client(monkeypatch):
    product = SimpleNamespace(
        id=1,
        name="Produto de teste",
        description="Descrição",
        category="Mercearia",
        price=10.0,
        stock=10,
        promotional=False,
    )
    monkeypatch.setattr(web, "list_products", lambda _db: [product])
    return create_app().test_client()


def assert_cart_count(response, count: int) -> None:
    expected = f'aria-label="{count} itens no carrinho">{count}</span>'.encode()
    assert expected in response.data


def test_cart_menu_count_tracks_add_update_and_remove(client):
    response = client.post("/cart/add/1", follow_redirects=True)
    assert_cart_count(response, 1)

    response = client.post(
        "/cart/update/1",
        data={"quantity": "4"},
        follow_redirects=True,
    )
    assert_cart_count(response, 4)

    response = client.post(
        "/cart/update/1",
        data={"quantity": "2"},
        follow_redirects=True,
    )
    assert_cart_count(response, 2)

    response = client.post("/cart/remove/1", follow_redirects=True)
    assert_cart_count(response, 0)
