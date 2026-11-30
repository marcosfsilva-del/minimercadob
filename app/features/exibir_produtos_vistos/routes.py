from flask import Blueprint, render_template, session

from app.core.database import session_scope
from app.features.exibir_produtos_vistos.service import (
    MAX_DISPLAYED_RECENTLY_VIEWED,
    PRODUCT_DETAIL_ENDPOINT,
    SESSION_KEY,
    get_products_by_ids,
    select_ids_to_display,
)

exibir_produtos_vistos_bp = Blueprint(
    "exibir_produtos_vistos",
    __name__,
    url_prefix="/vistos-recentemente",
    template_folder="templates",
)


@exibir_produtos_vistos_bp.get("")
def page():
    # session.get (e não setdefault): esta feature só LÊ, nunca altera a sessão.
    ids = select_ids_to_display(session.get(SESSION_KEY))

    with session_scope() as db:
        products = get_products_by_ids(db, ids)

    return render_template(
        "produtos_vistos.html",
        products=products,
        max_items=MAX_DISPLAYED_RECENTLY_VIEWED,
        product_endpoint=PRODUCT_DETAIL_ENDPOINT,
    )