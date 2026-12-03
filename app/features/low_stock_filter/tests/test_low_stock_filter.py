from unittest.mock import MagicMock, patch

import pytest

from app.core.app_factory import create_app
from app.features.low_stock_filter.service import get_low_stock_items


@pytest.fixture
def client():
    app = create_app()
    app.config.update({"TESTING": True})
    return app.test_client()


def test_get_low_stock_items_filters_correctly():
    p1 = MagicMock(stock=2)
    p2 = MagicMock(stock=5)
    p3 = MagicMock(stock=6)
    p4 = MagicMock(stock=15)

    result = get_low_stock_items([p1, p2, p3, p4])

    assert result == [p1, p2]


def test_catalog_displays_filter_button(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b'href="/low-stock-filter"' in response.data
    assert b"Filtrar Estoque Baixo" in response.data


@patch("app.features.low_stock_filter.routes.list_products")
def test_filter_page_shows_only_matching_products(mock_list_products, client):
    p_low = MagicMock(
        id=1,
        name="Item Escasso",
        description="Teste",
        category="Geral",
        price=10.0,
        stock=4,
        promotional=False,
    )
    p_ok = MagicMock(
        id=2,
        name="Item Sobrando",
        description="Teste",
        category="Geral",
        price=20.0,
        stock=20,
        promotional=False,
    )
    mock_list_products.return_value = [p_low, p_ok]

    response = client.get("/low-stock-filter")
    assert response.status_code == 200
    assert b"Item Escasso" in response.data
    assert b"Item Sobrando" not in response.data


@patch("app.features.low_stock_filter.routes.list_products")
def test_filter_page_empty_state(mock_list_products, client):
    mock_list_products.return_value = [MagicMock(stock=30)]

    response = client.get("/low-stock-filter")
    assert response.status_code == 200
    assert b"Nenhum resultado encontrado" in response.data