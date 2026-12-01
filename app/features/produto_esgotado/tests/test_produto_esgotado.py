from types import SimpleNamespace

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.database import Base
from app.core.models import Product
from app.features.produto_esgotado.manifest import (
    manifest,
    render_out_of_stock_badge,
    render_out_of_stock_filter_button,
)
from app.features.produto_esgotado.service import (
    OUT_OF_STOCK_LABEL,
    filter_out_of_stock,
    is_out_of_stock,
    list_out_of_stock_products,
)


def _product(stock: int, name: str = "Produto"):
    return SimpleNamespace(name=name, stock=stock)


@pytest.fixture()
def db_session() -> Session:
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    session = session_factory()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def _add_db_product(session: Session, name: str, stock: int) -> Product:
    product = Product(
        name=name,
        description="Produto de teste unitário",
        category="Mercearia",
        price=12.50,
        stock=stock,
        promotional=False,
    )
    session.add(product)
    session.commit()
    return product


def test_is_out_of_stock_true_quando_estoque_zero():
    assert is_out_of_stock(_product(0)) is True


def test_is_out_of_stock_true_quando_estoque_negativo():
    assert is_out_of_stock(_product(-1)) is True


@pytest.mark.parametrize("stock", [1, 5, 100])
def test_is_out_of_stock_false_quando_tem_estoque(stock: int):
    assert is_out_of_stock(_product(stock)) is False


@pytest.mark.parametrize("stock", [0, -1])
def test_badge_mostra_texto_esgotado_quando_sem_estoque(stock: int):
    html = render_out_of_stock_badge(product=_product(stock, "Café Torrado"))
    assert 'class="badge badge-out-of-stock"' in html
    assert OUT_OF_STOCK_LABEL in html


@pytest.mark.parametrize("stock", [1, 3])
def test_badge_vazio_quando_tem_estoque(stock: int):
    assert render_out_of_stock_badge(product=_product(stock, "Café Torrado")) == ""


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


def test_filter_out_of_stock_vazio_quando_lista_vazia():
    assert filter_out_of_stock([]) == []


def test_list_out_of_stock_products_retorna_apenas_esgotados_ordenados(db_session: Session):
    _add_db_product(db_session, "Milho", stock=0)
    _add_db_product(db_session, "Arroz", stock=10)
    _add_db_product(db_session, "Aveia", stock=-1)
    _add_db_product(db_session, "Feijão", stock=1)

    resultado = list_out_of_stock_products(db_session)

    assert [produto.name for produto in resultado] == ["Aveia", "Milho"]
    assert all(produto.stock <= 0 for produto in resultado)


def test_list_out_of_stock_products_vazio_quando_todos_disponiveis(db_session: Session):
    _add_db_product(db_session, "Arroz", stock=5)
    _add_db_product(db_session, "Feijão", stock=1)

    assert list_out_of_stock_products(db_session) == []


def test_render_out_of_stock_filter_button_aponta_para_rota_do_filtro():
    html = render_out_of_stock_filter_button()
    assert 'href="/produto-esgotado"' in html
    assert "Filtrar esgotados" in html


def test_manifest_registra_menu_e_slots_esperados():
    slot_names = {slot.slot for slot in manifest.slots}

    assert manifest.id == "produto-esgotado"
    assert manifest.menu is not None
    assert manifest.menu.label == "Esgotados"
    assert manifest.menu.endpoint == "produto_esgotado.list_out_of_stock"
    assert {"PRODUCT_CARD", "PRODUCT_LIST_TOOLBAR"}.issubset(slot_names)
