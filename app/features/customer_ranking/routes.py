from flask import Blueprint, render_template

from app.core.database import session_scope
from app.features.customer_ranking.service import list_customer_spending

customer_ranking_bp = Blueprint("customer_ranking", __name__, template_folder="templates")


@customer_ranking_bp.get("/ranking-clientes")
def page():
    with session_scope() as db:
        ranking = list_customer_spending(db)

    return render_template("customer_ranking.html", ranking=ranking)
