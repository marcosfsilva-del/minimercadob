from types import SimpleNamespace

from app.core import create_app
from app.features.desconto_por_categoria.service import (
    DISCOUNT_CATEGORY,
    cart_discount,
    discounted_price,
    has_discount,
)


def test_categoria_definida_recebe_desconto():
    assert has_discount(DISCOUNT_CATEGORY) is True
    assert discounted_price(100.0, DISCOUNT_CATEGORY) == 90.0


def test_outras_categorias_nao_recebem_desconto():
    for category in ["Bebidas", "Limpeza", "Higiene"]:
        assert has_discount(category) is False
        assert discounted_price(100.0, category) == 100.0


def test_desconto_no_carrinho_so_conta_categoria_definida():
    arroz = SimpleNamespace(price=20.0, category="Mercearia")
    cafe = SimpleNamespace(price=15.0, category="Bebidas")
    items = [
        {"product": arroz, "quantity": 2},
        {"product": cafe, "quantity": 1},
    ]

    assert cart_discount(items) == 4.0


def test_criterio_produto_de_100_reais_da_categoria_custa_90():
    assert discounted_price(100.0, "Mercearia") == 90.0
    assert discounted_price(24.90, "Mercearia") == 22.41


def test_borda_categoria_com_maiusculas_e_espacos_recebe_desconto():
    assert has_discount("  MERCEARIA ") is True
    assert discounted_price(100.0, "  MERCEARIA ") == 90.0


def test_borda_categoria_parecida_nao_recebe_desconto():
    assert has_discount("Mercearia Fina") is False
    assert has_discount("") is False


def test_borda_carrinho_vazio_nao_tem_desconto():
    assert cart_discount([]) == 0.0


def test_rotas_da_feature_respondem():
    client = create_app().test_client()

    api = client.get("/desconto-por-categoria/api")
    page = client.get("/desconto-por-categoria")

    assert api.status_code == 200
    assert api.get_json() == {"category": "Mercearia", "percent": 10}
    assert page.status_code == 200
    assert b"Desconto Por Categoria" in page.data
