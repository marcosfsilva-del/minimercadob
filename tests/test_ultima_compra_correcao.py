from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core import create_app
from app.core.database import Base
from app.core.models import Order
from app.core.routes import web
from app.core.services.market_service import list_orders


def test_apenas_ultima_compra_de_cada_cliente(monkeypatch):
    app = create_app()
    client = app.test_client()

    pedidos = [
        Order(
            id=3,
            customer_name="Joao",
            total=120.0,
            created_at=datetime(2026, 9, 25),
        ),
        Order(
            id=2,
            customer_name="Maria",
            total=90.0,
            created_at=datetime(2026, 9, 24),
        ),
        Order(
            id=1,
            customer_name="Joao",
            total=80.0,
            created_at=datetime(2026, 9, 20),
        ),
    ]

    monkeypatch.setattr(web, "list_orders", lambda db: pedidos)

    response = client.get("/orders")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert html.count("\u00daltima compra:") == 2
    assert html.count("Data da compra:") == 1

    recente = html.split("Pedido #3")[1].split("Pedido #2")[0]
    antigo = html.split("Pedido #1")[1]

    assert "\u00daltima compra:" in recente
    assert "Data da compra:" in antigo


def test_pedido_sem_cliente_nao_recebe_rotulo(monkeypatch):
    app = create_app()
    client = app.test_client()

    pedido = Order(
        id=4,
        customer_name=None,
        total=50.0,
        created_at=datetime(2026, 9, 25),
    )

    monkeypatch.setattr(web, "list_orders", lambda db: [pedido])

    response = client.get("/orders")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "\u00daltima compra:" not in html
    assert "Data da compra:" in html


def test_banco_ordena_pedidos_por_data():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as db:
        db.add_all([
            Order(
                customer_name="Joao",
                total=80.0,
                created_at=datetime(2026, 9, 20),
            ),
            Order(
                customer_name="Joao",
                total=120.0,
                created_at=datetime(2026, 9, 25),
            ),
        ])
        db.commit()

        pedidos = list_orders(db)

        assert len(pedidos) == 2
        assert pedidos[0].total == 120.0
        assert pedidos[0].created_at > pedidos[1].created_at

    engine.dispose()
