import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.database import Base
from app.core.models import Product
from app.core.services.market_service import list_products


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        session.add_all(
            [
                Product(
                    name="Arroz",
                    description="Arroz tipo 1",
                    category="Alimentos",
                    price=25.0,
                    stock=10,
                ),
                Product(
                    name="Feijao",
                    description="Feijão carioca",
                    category="Alimentos",
                    price=8.0,
                    stock=10,
                ),
                Product(
                    name="Macarrao",
                    description="Macarrão",
                    category="Alimentos",
                    price=12.0,
                    stock=10,
                ),
            ]
        )
        session.flush()
        yield session

    Base.metadata.drop_all(engine)
    engine.dispose()


def test_products_sorted_by_price_ascending(db_session):
    products = list_products(db_session, order="price_asc")

    assert [product.price for product in products] == [8.0, 12.0, 25.0]


def test_products_sorted_by_price_descending(db_session):
    products = list_products(db_session, order="price_desc")

    assert [product.price for product in products] == [25.0, 12.0, 8.0]


def test_products_default_sort_by_name(db_session):
    products = list_products(db_session)

    assert [product.name for product in products] == ["Arroz", "Feijao", "Macarrao"]