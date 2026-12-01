from types import SimpleNamespace

from app.features.produto_esgotado.manifest import (
    render_out_of_stock_badge,
    render_out_of_stock_filter_button,
)
from app.features.produto_esgotado.service import filter_out_of_stock, is_out_of_stock


def _product(stock: int, name: str = "Produto"):
    return SimpleNamespace(name=name, stock=stock)


def test_is_out_of_stock_true_quando_estoque_zero():
    assert is_out_of_stock(_product(0)) is True


def test_is_out_of_stock_true_quando_estoque_negativo():
    assert is_out_of_stock(_product(-1)) is True


def test_is_out_of_stock_false_quando_tem_estoque():
    assert is_out_of_stock(_product(5)) is False


def test_badge_mostra_texto_esgotado_quando_sem_estoque():
    html = render_out_of_stock_badge(product=_product(0))
    assert "esgotado" in html.lower()


def test_badge_vazio_quando_tem_estoque():
    assert render_out_of_stock_badge(product=_product(3)) == ""


def test_badge_vazio_quando_produto_nao_informado():
    assert render_out_of_stock_badge() == ""


def test_filter_out_of_stock_mantem_apenas_esgotados():
    produtos = [
        _product(0, "Café"),
        _product(5, "Arroz"),
        _product(-2, "Açúcar"),
        _product(1, "Feijão"),
    ]
    resultado = filter_out_of_stock(produtos)
    assert [p.name for p in resultado] == ["Café", "Açúcar"]


def test_filter_out_of_stock_vazio_quando_todos_tem_estoque():
    produtos = [_product(2, "Arroz"), _product(10, "Feijão")]
    assert filter_out_of_stock(produtos) == []


def test_render_out_of_stock_filter_button_aponta_para_rota_do_filtro():
    html = render_out_of_stock_filter_button()
    assert 'href="/produto-esgotado"' in html
    assert "esgotados" in html.lower()
