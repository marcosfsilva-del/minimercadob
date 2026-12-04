from types import SimpleNamespace

from app.features.estoque_carrinho.manifest import estoque_disponivel


def _item(stock, quantity):
    return SimpleNamespace(
        product=SimpleNamespace(id=1, name="Cafe", price=10.0, stock=stock),
        quantity=quantity,
    )


def test_mostra_estoque_atual():
    assert "Estoque disponivel: 12" in estoque_disponivel(item=_item(12, 2))


def test_mensagem_muda_ao_alterar_quantidade():
    com_dois = estoque_disponivel(item=_item(12, 2))
    com_cinco = estoque_disponivel(item=_item(12, 5))
    assert com_dois != com_cinco
    assert "(10 ainda" in com_dois
    assert "(7 ainda" in com_cinco


def test_quantidade_no_maximo():
    assert "maximo" in estoque_disponivel(item=_item(3, 3))


def test_produto_sem_estoque():
    assert "sem estoque" in estoque_disponivel(item=_item(0, 1))


def test_sem_item_nao_quebra():
    assert estoque_disponivel(item=None) == ""