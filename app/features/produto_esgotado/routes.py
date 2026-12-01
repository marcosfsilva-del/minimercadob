from flask import Blueprint, jsonify, render_template

from app.core.database import session_scope
from app.core.services.market_service import product_to_dict
from app.features.produto_esgotado.service import (
    EMPTY_OUT_OF_STOCK_MESSAGE,
    list_out_of_stock_products,
)

bp = Blueprint(
    "produto_esgotado",
    __name__,
    url_prefix="/produto-esgotado",
    template_folder="templates",
)


@bp.get("")
def list_out_of_stock():
    with session_scope() as db:
        products = list_out_of_stock_products(db)
    return render_template(
        "produto-esgotado.html",
        products=products,
        empty_message=EMPTY_OUT_OF_STOCK_MESSAGE,
    )


@bp.get("/api")
def api_out_of_stock():
    with session_scope() as db:
        products = list_out_of_stock_products(db)
    return jsonify([product_to_dict(product) for product in products])
