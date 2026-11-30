from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.models import Order


def list_customer_spending(session: Session) -> list[tuple[str, float]]:
    total_spent = func.sum(Order.total)
    ranking = (
        select(Order.customer_name, total_spent)
        .where(func.trim(Order.customer_name) != "")
        .group_by(Order.customer_name)
        .order_by(total_spent.desc(), Order.customer_name)
    )
    return [(name, total) for name, total in session.execute(ranking)]
