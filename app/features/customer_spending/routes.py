from flask import Blueprint, render_template, request

from app.core.database import session_scope
from app.core.services.market_service import total_spent_by_name

customer_spending_bp = Blueprint("customer_spending", __name__, template_folder="templates")


@customer_spending_bp.get("/total-gasto")
def page():
    customer_name = request.args.get("cliente", "")
    total = None
    if customer_name.strip():
        with session_scope() as db:
            total = total_spent_by_name(db, customer_name)

    return render_template("customer_spending.html", customer_name=customer_name, total=total)
