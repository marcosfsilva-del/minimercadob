from flask import Blueprint, jsonify, render_template, request

from app.core.database import session_scope
from app.features.listar_movimentacoes.service import (
    list_movements,
    list_products,
    status,
)

bp = Blueprint(
    "listar_movimentacoes",
    __name__,
    url_prefix="/listar-movimentacoes",
    template_folder="templates",
)


@bp.get("")
def page():
    product_id = request.args.get("product_id")
    with session_scope() as db:
        movements = list_movements(db, product_id)
        products = list_products(db)
    return render_template(
        "listar-movimentacoes.html",
        movements=movements,
        products=products,
        selected_product_id=product_id or "",
    )


@bp.get("/api")
def api():
    product_id = request.args.get("product_id")
    with session_scope() as db:
        movements = list_movements(db, product_id)
    return jsonify(
        [
            {
                "id": movement.id,
                "productId": movement.product_id,
                "productName": movement.product.name,
                "type": movement.type,
                "quantity": movement.quantity,
                "createdAt": (
                    movement.created_at.isoformat() if movement.created_at else None
                ),
            }
            for movement in movements
        ]
    )


@bp.get("/api/status")
def api_status():
    return jsonify(status())
