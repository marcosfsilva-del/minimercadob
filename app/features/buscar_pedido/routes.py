from flask import Blueprint, render_template, request
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import session_scope
from app.core.models import Order, OrderItem

buscar_pedido_bp = Blueprint("buscar_pedido", __name__, template_folder="templates")


@buscar_pedido_bp.get("/orders/lookup")
def page():
    submitted_code = request.args.get("code")
    code = submitted_code.strip().upper() if submitted_code is not None else ""
    order = None

    if code:
        with session_scope() as db:
            query = (
                select(Order)
                .where(Order.public_code == code)
                .options(selectinload(Order.items).joinedload(OrderItem.product))
            )
            order = db.scalars(query).one_or_none()

    return render_template(
        "buscar_pedido/lookup.html", code=code, order=order, searched=submitted_code is not None
    )
