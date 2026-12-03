from flask import Blueprint, jsonify, render_template

from app.core.database import session_scope
from app.core.services.market_service import list_products, product_to_dict
from app.features.low_stock_filter.service import get_low_stock_items

bp = Blueprint(
    "low_stock_filter",
    __name__,
    url_prefix="/low-stock-filter",
    template_folder="templates",
)


@bp.get("")
def page():
    with session_scope() as db:
        all_products = list_products(db)
    filtered = get_low_stock_items(all_products)
    return render_template("low-stock-filter.html", products=filtered)


@bp.get("/api")
def api():
    with session_scope() as db:
        all_products = list_products(db)
    filtered = get_low_stock_items(all_products)
    return jsonify([product_to_dict(p) for p in filtered])