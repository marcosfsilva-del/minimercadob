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


@pytest.fixture()
def client(session, monkeypatch):
    test_sessions = sessionmaker(bind=session.get_bind(), expire_on_commit=False)
    monkeypatch.setattr(database, "SessionLocal", test_sessions)
    return create_app().test_client()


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


def test_total_spent_by_customer_with_one_order(session):
    customer = Customer(name="Maria Silva")
    session.add_all(
        [
            customer,
            Order(customer_name="Maria Silva", total=24.90),
            Order(customer_name="Outro Cliente", total=80.0),
        ]
    )
    session.commit()

    assert total_spent_by_customer(session, customer.id) == 24.90


def test_total_spent_by_customer_without_orders_is_zero(session):
    customer = Customer(name="Joao Souza")
    session.add(customer)
    session.commit()

    total = total_spent_by_customer(session, customer.id)

    assert total == 0.0


def test_total_spent_by_customer_raises_for_unknown_customer(session):
    with pytest.raises(ValueError, match="não encontrado"):
        total_spent_by_customer(session, 999)


def test_spending_page_shows_order_totals_for_the_requested_name(session, client):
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


def test_ranking_shows_customers_in_descending_order_of_total_spending(session, client):
    session.add_all(
        [
            Order(customer_name="Ana Demo", total=24.90),
            Order(customer_name="Ana Demo", total=15.90),
            Order(customer_name="Bia Demo", total=24.90),
            Order(customer_name=None, total=99.00),
            Order(customer_name=" ", total=99.00),
        ]
    )
    session.commit()

    response = client.get("/ranking-clientes")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    ana = '<tr><th scope="row">Ana Demo</th><td>R$ 40,80</td></tr>'
    bia = '<tr><th scope="row">Bia Demo</th><td>R$ 24,90</td></tr>'
    assert page.index(ana) < page.index(bia)
    assert "R$ 99,00" not in page


def test_ranking_shows_friendly_message_when_empty(client):
    response = client.get("/ranking-clientes")

    assert response.status_code == 200
    assert "Ainda não há pedidos" in response.get_data(as_text=True)
