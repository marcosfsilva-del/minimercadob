import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.database import Base
from app.core.models import Product
from app.features.exibir_produtos_vistos.service import (
    MAX_DISPLAYED_RECENTLY_VIEWED,
    get_products_by_ids,
    select_ids_to_display,
)


# --- select_ids_to_display (regra pura) -------------------------------------


def test_returns_empty_list_when_nothing_was_viewed():
    assert select_ids_to_display([]) == []


def test_returns_empty_list_when_session_has_no_key():
    assert select_ids_to_display(None) == []


def test_preserves_order_most_recent_first():
    assert select_ids_to_display([3, 1, 2]) == [3, 1, 2]


def test_default_max_is_ten():
    assert MAX_DISPLAYED_RECENTLY_VIEWED == 10
    result = select_ids_to_display(list(range(1, 16)))
    assert result == list(range(1, 11))


def test_respects_custom_limit():
    assert select_ids_to_display([5, 4, 3, 2, 1], limit=3) == [5, 4, 3]


def test_ignores_duplicates():
    assert select_ids_to_display([1, 2, 1, 3, 2]) == [1, 2, 3]


def test_ignores_invalid_values():
    assert select_ids_to_display([1, "2", None, 3.5, True, 4]) == [1, 4]


def test_duplicates_do_not_consume_the_limit():
    assert select_ids_to_display([1, 1, 1, 2, 3], limit=3) == [1, 2, 3]


def test_invalid_limit_raises():
    with pytest.raises(ValueError):
        select_ids_to_display([1], limit=0)


def test_does_not_mutate_input_list():
    original = [1, 2, 2, 3]
    select_ids_to_display(original)
    assert original == [1, 2, 2, 3]


# --- get_products_by_ids (consulta ao banco, SQLite em memória) -------------


@pytest.fixture
def db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all(
            [
                Product(
                    id=i,
                    name=f"Produto {i}",
                    description="desc",
                    category="cat",
                    price=10.0 * i,
                    stock=5,
                )
                for i in (1, 2, 3)
            ]
        )
        session.commit()
        yield session


def test_products_come_back_in_the_requested_order(db):
    products = get_products_by_ids(db, [3, 1, 2])
    assert [p.id for p in products] == [3, 1, 2]


def test_only_requested_products_are_returned(db):
    products = get_products_by_ids(db, [2])
    assert [p.id for p in products] == [2]


def test_unknown_ids_are_ignored(db):
    products = get_products_by_ids(db, [99, 1])
    assert [p.id for p in products] == [1]


def test_empty_ids_returns_empty_list(db):
    assert get_products_by_ids(db, []) == []