from sqlalchemy import select

from app.core import create_app
from app.core.database import session_scope
from app.core.models import Product
from app.features.produto_esgotado.service import EMPTY_OUT_OF_STOCK_MESSAGE


def _criar_produto(nome: str, stock: int) -> int:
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
        return product.id


def _remover_produto(product_id: int) -> None:
    with session_scope() as db:
        product = db.get(Product, product_id)
        if product:
            db.delete(product)


def _card_html(html: str, nome: str) -> str:
    start = html.index(nome)
    end = html.index("</article>", start)
    return html[start:end]


def test_produto_esgotado_mostra_texto_esgotado_e_desabilita_botao():
    app = create_app()
    client = app.test_client()

    product_id = _criar_produto("Produto Teste Esgotado", stock=0)
    try:
        response = client.get("/")
        html = response.data.decode()
        card = _card_html(html, "Produto Teste Esgotado")

        assert response.status_code == 200
        assert "esgotado" in card.lower()
        assert "disabled" in card
    finally:
        _remover_produto(product_id)


def test_produto_com_estoque_nao_mostra_esgotado_e_botao_habilitado():
    app = create_app()
    client = app.test_client()

    product_id = _criar_produto("Produto Teste Com Estoque", stock=5)
    try:
        response = client.get("/")
        html = response.data.decode()
        card = _card_html(html, "Produto Teste Com Estoque")

        assert response.status_code == 200
        assert "esgotado" not in card.lower()
        assert "disabled" not in card
    finally:
        _remover_produto(product_id)


def test_produto_esgotado_continua_visivel_no_catalogo():
    app = create_app()
    client = app.test_client()

    product_id = _criar_produto("Produto Teste Visivel Esgotado", stock=0)
    try:
        response = client.get("/")
        html = response.data.decode()

        assert "Produto Teste Visivel Esgotado" in html
    finally:
        _remover_produto(product_id)


def test_catalogo_exibe_link_para_filtro_de_esgotados():
    app = create_app()
    client = app.test_client()

    response = client.get("/")
    html = response.data.decode()

    assert response.status_code == 200
    assert 'href="/produto-esgotado"' in html
    assert "Filtrar esgotados" in html


def test_filtro_esgotados_lista_apenas_produtos_esgotados():
    app = create_app()
    client = app.test_client()

    esgotado_id = _criar_produto("Produto Filtro Esgotado", stock=0)
    disponivel_id = _criar_produto("Produto Filtro Disponivel", stock=10)
    try:
        response = client.get("/produto-esgotado")
        html = response.data.decode()

        assert response.status_code == 200
        assert "Produto Filtro Esgotado" in html
        assert "Produto Filtro Disponivel" not in html
        assert EMPTY_OUT_OF_STOCK_MESSAGE not in html

        card = _card_html(html, "Produto Filtro Esgotado")
        assert "esgotado" in card.lower()
        assert "disabled" in card
    finally:
        _remover_produto(esgotado_id)
        _remover_produto(disponivel_id)


def test_filtro_esgotados_permite_voltar_ao_catalogo_completo():
    app = create_app()
    client = app.test_client()

    esgotado_id = _criar_produto("Produto Voltar Esgotado", stock=0)
    disponivel_id = _criar_produto("Produto Voltar Disponivel", stock=8)
    try:
        filtered = client.get("/produto-esgotado")
        filtered_html = filtered.data.decode()

        assert filtered.status_code == 200
        assert 'href="/"' in filtered_html
        assert "Voltar ao catálogo completo" in filtered_html

        catalog = client.get("/")
        catalog_html = catalog.data.decode()
        assert catalog.status_code == 200
        assert "Produto Voltar Esgotado" in catalog_html
        assert "Produto Voltar Disponivel" in catalog_html
    finally:
        _remover_produto(esgotado_id)
        _remover_produto(disponivel_id)


def test_filtro_esgotados_exibe_mensagem_quando_nao_ha_esgotados():
    app = create_app()
    client = app.test_client()

    original_stocks: dict[int, int] = {}
    with session_scope() as db:
        out_of_stock = list(db.scalars(select(Product).where(Product.stock <= 0)))
        for product in out_of_stock:
            original_stocks[product.id] = product.stock
            product.stock = 1

    disponivel_id = _criar_produto("Produto Apenas Disponivel", stock=12)
    try:
        response = client.get("/produto-esgotado")
        html = response.data.decode()

        assert response.status_code == 200
        assert EMPTY_OUT_OF_STOCK_MESSAGE in html
        assert "Produto Apenas Disponivel" not in html
        assert 'href="/"' in html
        assert "Voltar ao catálogo completo" in html
    finally:
        _remover_produto(disponivel_id)
        if original_stocks:
            with session_scope() as db:
                for prod_id, old_stock in original_stocks.items():
                    product = db.get(Product, prod_id)
                    if product:
                        product.stock = old_stock


def test_filtro_esgotados_api_retorna_apenas_esgotados():
    app = create_app()
    client = app.test_client()

    esgotado_id = _criar_produto("Produto API Esgotado", stock=0)
    disponivel_id = _criar_produto("Produto API Disponivel", stock=7)
    try:
        response = client.get("/produto-esgotado/api")
        data = response.get_json()
        names = [item["name"] for item in data]

        assert response.status_code == 200
        assert "Produto API Esgotado" in names
        assert "Produto API Disponivel" not in names
    finally:
        _remover_produto(esgotado_id)
        _remover_produto(disponivel_id)
