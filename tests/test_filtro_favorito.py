"""Testes do Requisito 089 - Filtro De Favoritos (Issue #137)."""

from types import SimpleNamespace
from unittest.mock import patch

import pytest

from app.core import create_app


def criar_produto(produto_id: int, nome: str):
    """Cria um produto fictício, sem depender do banco de dados."""
    return SimpleNamespace(
        id=produto_id,
        name=nome,
        description=f"Descrição do {nome}.",
        price=10.00,
        category="Teste",
        stock=5,
        promotional=False,
    )


PRODUTOS = [criar_produto(1, "Arroz Teste"), criar_produto(2, "Feijao Teste")]


@pytest.fixture
def client():
    """Cliente HTTP de teste com a lista de produtos substituída pelos fictícios."""
    app = create_app()
    with patch("app.core.routes.web.list_products", return_value=PRODUTOS):
        yield app.test_client()


def test_lista_mostra_apenas_produtos_favoritos(client):
    """Critério 1: o usuário vê os favoritos, e só eles."""
    with client.session_transaction() as sess:
        sess["favoritos"] = [1]

    response = client.get("/favoritos")

    assert response.status_code == 200
    assert b"Arroz Teste" in response.data
    assert b"Feijao Teste" not in response.data


def test_lista_vazia_mostra_mensagem_amigavel(client):
    """Critério 3: sem favoritos, aparece uma mensagem amigável."""
    response = client.get("/favoritos")

    assert response.status_code == 200
    assert "Você ainda não tem produtos favoritos." in response.get_data(as_text=True)


def test_remover_favorito_tira_produto_da_lista(client):
    """Critério 2: o usuário consegue remover um favorito pela lista."""
    with client.session_transaction() as sess:
        sess["favoritos"] = [1, 2]

    response = client.post("/favoritos/remover/1", follow_redirects=True)

    assert response.status_code == 200
    assert b"Arroz Teste" not in response.data
    assert b"Feijao Teste" in response.data
    with client.session_transaction() as sess:
        assert sess["favoritos"] == [2]


def test_remover_produto_que_nao_e_favorito_nao_gera_erro(client):
    """Remover algo que não está na lista não quebra nem altera a lista."""
    with client.session_transaction() as sess:
        sess["favoritos"] = [2]

    response = client.post("/favoritos/remover/1")

    assert response.status_code == 302
    with client.session_transaction() as sess:
        assert sess["favoritos"] == [2]


def test_menu_tem_link_para_favoritos(client):
    """O usuário encontra a tela de favoritos pelo menu."""
    response = client.get("/")

    assert b'href="/favoritos"' in response.data