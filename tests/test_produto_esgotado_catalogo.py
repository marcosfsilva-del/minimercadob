from collections.abc import Callable, Generator
from html.parser import HTMLParser
from typing import Any

import pytest
from flask.testing import FlaskClient
from sqlalchemy import select

from app.core import create_app
from app.core.database import session_scope
from app.core.models import Product
from app.features.produto_esgotado.service import (
    EMPTY_OUT_OF_STOCK_MESSAGE,
    OUT_OF_STOCK_LABEL,
)


class _CatalogHTMLParser(HTMLParser):
    """Extrai cards de produtos e links de navegação do HTML renderizado."""

    def __init__(self) -> None:
        super().__init__()
        self.cards: list[dict[str, Any]] = []
        self.links: list[dict[str, str]] = []
        self._current_card: dict[str, Any] | None = None
        self._capture_h3 = False
        self._capture_badge = False
        self._capture_button = False
        self._current_button: dict[str, Any] | None = None
        self._current_link: dict[str, str] | None = None
        self._buffer: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        classes = (attr_map.get("class") or "").split()

        if tag == "a":
            self._current_link = {"href": attr_map.get("href") or "", "text": ""}

        if tag == "article" and "card" in classes:
            self._current_card = {
                "name": "",
                "out_of_stock_badges": [],
                "buttons": [],
                "text_parts": [],
            }
            return

        if self._current_card is None:
            return

        if tag == "h3":
            self._capture_h3 = True
            self._buffer = []
        elif tag == "span" and "badge-out-of-stock" in classes:
            self._capture_badge = True
            self._buffer = []
        elif tag == "button":
            self._capture_button = True
            self._buffer = []
            self._current_button = {
                "type": attr_map.get("type") or "",
                "disabled": "disabled" in attr_map,
                "text": "",
            }

    def handle_data(self, data: str) -> None:
        if self._current_link is not None:
            self._current_link["text"] += data

        if self._current_card is None:
            return

        self._current_card["text_parts"].append(data)
        if self._capture_h3 or self._capture_badge or self._capture_button:
            self._buffer.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._current_link is not None:
            self._current_link["text"] = " ".join(self._current_link["text"].split())
            self.links.append(self._current_link)
            self._current_link = None

        if self._current_card is None:
            return

        if tag == "h3" and self._capture_h3:
            self._current_card["name"] = " ".join("".join(self._buffer).split())
            self._capture_h3 = False
        elif tag == "span" and self._capture_badge:
            badge_text = " ".join("".join(self._buffer).split())
            self._current_card["out_of_stock_badges"].append(badge_text)
            self._capture_badge = False
        elif tag == "button" and self._capture_button and self._current_button is not None:
            self._current_button["text"] = " ".join("".join(self._buffer).split())
            self._current_card["buttons"].append(self._current_button)
            self._current_button = None
            self._capture_button = False
        elif tag == "article":
            self._current_card["text"] = " ".join("".join(self._current_card["text_parts"]).split())
            self.cards.append(self._current_card)
            self._current_card = None


def _parse_html(html: str) -> _CatalogHTMLParser:
    parser = _CatalogHTMLParser()
    parser.feed(html)
    return parser


def _find_card(html: str, product_name: str) -> dict[str, Any]:
    parsed = _parse_html(html)
    for card in parsed.cards:
        if card["name"] == product_name:
            return card
    raise AssertionError(f"Card não encontrado para o produto '{product_name}'.")


def _add_to_cart_button(card: dict[str, Any]) -> dict[str, Any]:
    for button in card["buttons"]:
        if button["text"] == "Adicionar ao carrinho":
            return button
    raise AssertionError(f"Botão 'Adicionar ao carrinho' não encontrado no card '{card['name']}'.")


@pytest.fixture()
def client() -> FlaskClient:
    app = create_app()
    return app.test_client()


@pytest.fixture()
def criar_produto() -> Generator[Callable[[str, int], int], None, None]:
    created_ids: list[int] = []

    def _factory(nome: str, stock: int) -> int:
        with session_scope() as db:
            product = Product(
                name=nome,
                description="Produto de teste",
                category="Teste",
                price=9.99,
                stock=stock,
                promotional=False,
            )
            db.add(product)
            db.flush()
            created_ids.append(product.id)
            return product.id

    yield _factory

    if created_ids:
        with session_scope() as db:
            for product_id in created_ids:
                product = db.get(Product, product_id)
                if product is not None:
                    db.delete(product)


@pytest.fixture()
def sem_produtos_esgotados() -> Generator[None, None, None]:
    original_stocks: dict[int, int] = {}
    with session_scope() as db:
        out_of_stock = list(db.scalars(select(Product).where(Product.stock <= 0)))
        for product in out_of_stock:
            original_stocks[product.id] = product.stock
            product.stock = 1

    try:
        yield
    finally:
        if original_stocks:
            with session_scope() as db:
                for prod_id, old_stock in original_stocks.items():
                    product = db.get(Product, prod_id)
                    if product is not None:
                        product.stock = old_stock


# --- Exibição de mensagem de esgotado ---


@pytest.mark.parametrize("stock", [0, -1])
def test_exibicao_mensagem_esgotado_no_catalogo_quando_sem_estoque(
    client: FlaskClient,
    criar_produto: Callable[[str, int], int],
    stock: int,
):
    criar_produto("Café Especial Sem Estoque", stock=stock)

    response = client.get("/")
    html = response.data.decode()
    card = _find_card(html, "Café Especial Sem Estoque")

    assert response.status_code == 200
    assert card["out_of_stock_badges"] == [OUT_OF_STOCK_LABEL]


@pytest.mark.parametrize("stock", [1, 5])
def test_produto_com_estoque_nao_exibe_mensagem_esgotado(
    client: FlaskClient,
    criar_produto: Callable[[str, int], int],
    stock: int,
):
    criar_produto("Arroz Integral Disponível", stock=stock)

    response = client.get("/")
    html = response.data.decode()
    card = _find_card(html, "Arroz Integral Disponível")

    assert response.status_code == 200
    assert card["out_of_stock_badges"] == []
    assert "esgotado" not in card["text"].lower()


def test_produto_esgotado_continua_visivel_no_catalogo(
    client: FlaskClient,
    criar_produto: Callable[[str, int], int],
):
    criar_produto("Chá Verde Visível", stock=0)

    response = client.get("/")
    html = response.data.decode()
    card = _find_card(html, "Chá Verde Visível")

    assert response.status_code == 200
    assert card["name"] == "Chá Verde Visível"
    assert card["out_of_stock_badges"] == [OUT_OF_STOCK_LABEL]


# --- Botão desabilitado ---


@pytest.mark.parametrize("stock", [0, -2])
def test_botao_adicionar_desabilitado_no_catalogo_quando_sem_estoque(
    client: FlaskClient,
    criar_produto: Callable[[str, int], int],
    stock: int,
):
    criar_produto("Granola Sem Estoque", stock=stock)

    response = client.get("/")
    html = response.data.decode()
    card = _find_card(html, "Granola Sem Estoque")
    button = _add_to_cart_button(card)

    assert response.status_code == 200
    assert button["type"] == "submit"
    assert button["disabled"] is True


@pytest.mark.parametrize("stock", [1, 5])
def test_botao_adicionar_habilitado_no_catalogo_quando_tem_estoque(
    client: FlaskClient,
    criar_produto: Callable[[str, int], int],
    stock: int,
):
    criar_produto("Granola Com Estoque", stock=stock)

    response = client.get("/")
    html = response.data.decode()
    card = _find_card(html, "Granola Com Estoque")
    button = _add_to_cart_button(card)

    assert response.status_code == 200
    assert button["type"] == "submit"
    assert button["disabled"] is False


def test_botao_adicionar_desabilitado_na_pagina_filtro_esgotados(
    client: FlaskClient,
    criar_produto: Callable[[str, int], int],
):
    criar_produto("Mel Orgânico Sem Estoque", stock=0)

    response = client.get("/produto-esgotado")
    html = response.data.decode()
    card = _find_card(html, "Mel Orgânico Sem Estoque")
    button = _add_to_cart_button(card)

    assert response.status_code == 200
    assert card["out_of_stock_badges"] == [OUT_OF_STOCK_LABEL]
    assert button["type"] == "submit"
    assert button["disabled"] is True


# --- Filtro de esgotados ---


def test_catalogo_exibe_acesso_ao_filtro_de_esgotados(client: FlaskClient):
    response = client.get("/")
    html = response.data.decode()
    parsed = _parse_html(html)

    assert response.status_code == 200
    assert {"href": "/produto-esgotado", "text": "Filtrar esgotados"} in parsed.links
    assert {"href": "/produto-esgotado", "text": "Esgotados"} in parsed.links


def test_filtro_esgotados_lista_apenas_produtos_esgotados(
    client: FlaskClient,
    criar_produto: Callable[[str, int], int],
):
    criar_produto("Zimbro Sem Estoque", stock=0)
    criar_produto("Azeite Sem Estoque", stock=-1)
    criar_produto("Farinha Disponível", stock=10)
    criar_produto("Sal Disponível", stock=1)

    response = client.get("/produto-esgotado")
    html = response.data.decode()
    parsed = _parse_html(html)
    rendered_names = [card["name"] for card in parsed.cards]

    assert response.status_code == 200
    assert "Azeite Sem Estoque" in rendered_names
    assert "Zimbro Sem Estoque" in rendered_names
    assert rendered_names.index("Azeite Sem Estoque") < rendered_names.index("Zimbro Sem Estoque")
    assert "Farinha Disponível" not in rendered_names
    assert "Sal Disponível" not in rendered_names
    assert EMPTY_OUT_OF_STOCK_MESSAGE not in html

    for name in ("Azeite Sem Estoque", "Zimbro Sem Estoque"):
        card = _find_card(html, name)
        assert card["out_of_stock_badges"] == [OUT_OF_STOCK_LABEL]
        assert _add_to_cart_button(card)["disabled"] is True


def test_filtro_esgotados_permite_voltar_ao_catalogo_completo(
    client: FlaskClient,
    criar_produto: Callable[[str, int], int],
):
    criar_produto("Biscoito Sem Estoque", stock=0)
    criar_produto("Biscoito Disponível", stock=8)

    filtered = client.get("/produto-esgotado")
    filtered_html = filtered.data.decode()
    filtered_parsed = _parse_html(filtered_html)

    assert filtered.status_code == 200
    assert {"href": "/", "text": "Voltar ao catálogo completo"} in filtered_parsed.links

    catalog = client.get("/")
    catalog_html = catalog.data.decode()
    catalog_names = [card["name"] for card in _parse_html(catalog_html).cards]

    assert catalog.status_code == 200
    assert "Biscoito Sem Estoque" in catalog_names
    assert "Biscoito Disponível" in catalog_names


def test_filtro_esgotados_exibe_mensagem_quando_nao_ha_esgotados(
    client: FlaskClient,
    sem_produtos_esgotados: None,
    criar_produto: Callable[[str, int], int],
):
    criar_produto("Iogurte Apenas Disponível", stock=12)

    response = client.get("/produto-esgotado")
    html = response.data.decode()
    parsed = _parse_html(html)

    assert response.status_code == 200
    assert EMPTY_OUT_OF_STOCK_MESSAGE in html
    assert parsed.cards == []
    assert "Iogurte Apenas Disponível" not in html
    assert {"href": "/", "text": "Voltar ao catálogo completo"} in parsed.links


def test_filtro_esgotados_api_retorna_apenas_esgotados(
    client: FlaskClient,
    criar_produto: Callable[[str, int], int],
):
    criar_produto("Achocolatado Sem Estoque", stock=0)
    criar_produto("Leite Disponível", stock=7)

    response = client.get("/produto-esgotado/api")
    data = response.get_json()
    names = [item["name"] for item in data]

    assert response.status_code == 200
    assert "Achocolatado Sem Estoque" in names
    assert "Leite Disponível" not in names
    assert all(item["stock"] <= 0 for item in data)


def test_filtro_esgotados_api_retorna_lista_vazia_quando_nao_ha_esgotados(
    client: FlaskClient,
    sem_produtos_esgotados: None,
    criar_produto: Callable[[str, int], int],
):
    criar_produto("Suco Disponível", stock=4)

    response = client.get("/produto-esgotado/api")

    assert response.status_code == 200
    assert response.get_json() == []
