import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core import create_app, database
from app.core.database import Base
from app.core.models import Customer, Order, Product
from app.core.services.market_service import create_order, total_spent_by_customer


@pytest.fixture()
def session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    yield db
    db.close()


def test_create_order_rejects_empty_items():
    with pytest.raises(ValueError, match="pelo menos um item"):
        create_order(session=None, items=[])  # type: ignore[arg-type]


def test_total_spent_by_customer_sums_orders(session):
    customer = Customer(name="Maria Silva")
    session.add(customer)
    session.add(Order(customer_name="Maria Silva", total=50.0))
    session.add(Order(customer_name="Maria Silva", total=30.0))
    session.commit()

    total = total_spent_by_customer(session, customer.id)

    assert total == 80.0


def test_total_spent_by_customer_without_orders_is_zero(session):
    customer = Customer(name="Joao Souza")
    session.add(customer)
    session.commit()

    total = total_spent_by_customer(session, customer.id)

    assert total == 0.0


def test_total_spent_by_customer_raises_for_unknown_customer(session):
    with pytest.raises(ValueError, match="não encontrado"):
        total_spent_by_customer(session, 999)


def test_spending_page_shows_order_totals_for_the_requested_name(session, monkeypatch):
    session.add_all(
        [
            Product(
                id=1, name="Arroz", description="Arroz", category="Mercearia", price=24.90, stock=5
            ),
            Product(
                id=2, name="Café", description="Café", category="Bebidas", price=15.90, stock=5
            ),
            Order(customer_name="Outro Cliente", total=99.00),
        ]
    )
    session.commit()
    test_sessions = sessionmaker(bind=session.get_bind(), expire_on_commit=False)
    monkeypatch.setattr(database, "SessionLocal", test_sessions)
    client = create_app().test_client()

    for product_id in (1, 2):
        client.post(f"/cart/add/{product_id}")
        checkout = client.post(
            "/checkout", data={"customer_name": "Cliente Demo"}, follow_redirects=True
        )
        assert checkout.status_code == 200
        assert checkout.request.path == "/orders"

    result = client.get("/total-gasto", query_string={"cliente": "Cliente Demo"})
    empty_result = client.get("/total-gasto", query_string={"cliente": "Sem Pedidos"})

    assert result.status_code == empty_result.status_code == 200
    assert "R$ 40,80" in result.get_data(as_text=True)
    assert "R$ 0,00" in empty_result.get_data(as_text=True)
