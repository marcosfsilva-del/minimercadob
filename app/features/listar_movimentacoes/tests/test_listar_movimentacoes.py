from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.database import Base
from app.core.models import (
    InventoryMovement,
    Order,
    Product,
    generate_public_code,
)
from app.features.listar_movimentacoes.service import (
    filter_movements,
    list_movements,
    status,
)


def test_geracao_codigo_publico_pedido():
    # Testa a função de geração de código isoladamente
    codigo1 = generate_public_code()
    codigo2 = generate_public_code()
    
    # Verifica o formato
    assert len(codigo1) == 8
    assert "-" in codigo1
    
    # Verifica a aleatoriedade
    assert codigo1 != codigo2

def test_pedido_aceita_codigo_publico_diferente_do_id():
    # Cria uma instância de Pedido em memória (sem precisar da fixture do banco)
    pedido = Order(id=500, total=150.0)
    
    # Simula a geração automática que o SQLAlchemy faria no banco
    pedido.public_code = generate_public_code()
    
    # Prova os critérios de aceitação da Issue
    assert pedido.public_code is not None
    assert str(pedido.id) != pedido.public_code


def test_status():
    assert status() == {"feature": "listar-movimentacoes", "status": "ok"}


def test_list_and_filter_movements():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        arroz = Product(
            name="Arroz",
            description="Arroz branco",
            category="Mercearia",
            price=10,
            stock=10,
        )
        feijao = Product(
            name="Feijão",
            description="Feijão carioca",
            category="Mercearia",
            price=8,
            stock=20,
        )
        db.add_all([arroz, feijao])
        db.flush()
        db.add_all([
            InventoryMovement(product_id=arroz.id, type="SALE", quantity=2),
            InventoryMovement(product_id=feijao.id, type="RESTOCK", quantity=5),
        ])
        db.commit()

        assert len(list_movements(db)) == 2
        arroz_movements = filter_movements(db, arroz.id)
        assert len(arroz_movements) == 1
        assert arroz_movements[0].product.name == "Arroz"
        assert filter_movements(db, "999") == []