from app.core import create_app
from app.features.compra_minima.manifest import aviso_carrinho, aviso_checkout
from app.features.compra_minima.service import mensagem_carrinho, mensagem_checkout


def test_carrinho_mostra_regra_de_compra_minima():
    mensagem = mensagem_carrinho(total=30.0, minimo=50.0)
    assert "Compra mínima de R$ 50,00" in mensagem
    assert "Faltam R$ 20,00" in mensagem


def test_checkout_mostra_bloqueio_quando_necessario():
    mensagem = mensagem_checkout(total=30.0, minimo=50.0)
    assert "Checkout bloqueado" in mensagem
    assert "R$ 20,00" in mensagem


def test_mensagem_desaparece_quando_total_e_suficiente():
    assert mensagem_carrinho(total=50.0, minimo=50.0) == ""
    assert mensagem_checkout(total=80.0, minimo=50.0) == ""


def test_slots_renderizam_aviso_apenas_abaixo_do_minimo():
    assert "compra-minima-aviso" in aviso_carrinho(total=10.0)
    assert "compra-minima-aviso" in aviso_checkout(total=10.0)
    assert aviso_carrinho(total=100.0) == ""
    assert aviso_checkout(total=100.0) == ""


def test_pagina_de_checkout_exibe_bloqueio_com_carrinho_vazio():
    app = create_app()
    client = app.test_client()

    response = client.get("/checkout")

    assert response.status_code == 200
    assert "Checkout bloqueado" in response.get_data(as_text=True)
