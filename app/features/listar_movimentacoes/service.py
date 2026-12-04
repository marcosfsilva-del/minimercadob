from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.models import InventoryMovement, Product


def status() -> dict[str, str]:
    return {"feature": "listar-movimentacoes", "status": "ok"}


def list_movements(
    session: Session, product_id: int | str | None = None
) -> list[InventoryMovement]:
    statement = (
        select(InventoryMovement)
        .options(joinedload(InventoryMovement.product))
        .order_by(InventoryMovement.created_at.desc(), InventoryMovement.id.desc())
    )

    if product_id not in (None, ""):
        try:
            normalized_id = int(product_id)
        except (TypeError, ValueError):
            return []
        statement = statement.where(InventoryMovement.product_id == normalized_id)

    return list(session.scalars(statement))


def filter_movements(
    session: Session, product_id: int | str | None = None
) -> list[InventoryMovement]:
    return list_movements(session, product_id)


def list_products(session: Session) -> list[Product]:
    return list(session.scalars(select(Product).order_by(Product.name)))
