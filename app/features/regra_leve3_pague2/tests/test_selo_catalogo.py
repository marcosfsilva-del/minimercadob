"""Selo "Leve 3 Pague 2" no catalogo (issue #138)."""

from types import SimpleNamespace

from app.core import create_app
from app.features.regra_leve3_pague2.manifest import selo_catalogo
from app.features.regra_leve3_pague2.service import CATEGORIA_PROMOCIONAL
from scripts.seed_database import main as seed_database

SELO = 'data-promocao="leve3-pague2"'


def produto(categoria):
    return SimpleNamespace(name="Produto", category=categoria, price=1.0)


def cards_do_catalogo(html):
    """Separa o HTML do catalogo em um trecho por card de produto."""
    return html.split('<article class="card">')[1:]


def test_selo_aparece_para_produto_de_higiene():
    app = create_app()
    with app.test_request_context():
        html = selo_catalogo(product=produto(CATEGORIA_PROMOCIONAL))

    assert SELO in html
    assert "Leve 3 Pague 2" in html


def test_selo_nao_aparece_para_outra_categoria():
    app = create_app()
    with app.test_request_context():
        assert selo_catalogo(product=produto("Mercearia")) == ""
        assert selo_catalogo(product=produto("Limpeza")) == ""


def test_selo_nao_aparece_sem_produto():
    app = create_app()
    with app.test_request_context():
        assert selo_catalogo() == ""


def test_catalogo_mostra_selo_so_nos_produtos_de_higiene():
    seed_database()
    app = create_app()

    html = app.test_client().get("/").get_data(as_text=True)
    cards = cards_do_catalogo(html)
    higiene = [card for card in cards if f"Categoria: {CATEGORIA_PROMOCIONAL}" in card]
    outras = [card for card in cards if f"Categoria: {CATEGORIA_PROMOCIONAL}" not in card]

    assert higiene, "o catalogo precisa ter ao menos um produto de Higiene"
    assert outras, "o catalogo precisa ter produtos de outras categorias"
    assert all(SELO in card for card in higiene)
    assert not any(SELO in card for card in outras)
