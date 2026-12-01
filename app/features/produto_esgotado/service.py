from collections.abc import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.models import Product

OUT_OF_STOCK_LABEL = "Esgotado"
EMPTY_OUT_OF_STOCK_MESSAGE = "Nenhum produto esgotado no momento."


def is_out_of_stock(product: Product) -> bool:
    """Retorna True quando o estoque do produto é zero (ou negativo)."""
    return product.stock <= 0


def filter_out_of_stock(products: Iterable[Product]) -> list[Product]:
    """Filtra uma sequência de produtos mantendo apenas os esgotados."""
    return [product for product in products if is_out_of_stock(product)]


def list_out_of_stock_products(session: Session) -> list[Product]:
    """Consulta no banco apenas os produtos com estoque zero ou negativo."""
    return list(
        session.scalars(select(Product).where(Product.stock <= 0).order_by(Product.name))
    )
