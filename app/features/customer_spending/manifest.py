from app.core.types.features import FeatureManifest, MenuItem
from app.features.customer_spending.routes import customer_spending_bp

manifest = FeatureManifest(
    id="customer-spending",
    name="Total gasto por cliente",
    blueprint=customer_spending_bp,
    menu=MenuItem(label="Total gasto", endpoint="customer_spending.page"),
)
