from app.core.types.features import FeatureManifest, MenuItem
from app.features.customer_ranking.routes import customer_ranking_bp

manifest = FeatureManifest(
    id="customer-ranking",
    name="Ranking de clientes",
    blueprint=customer_ranking_bp,
    menu=MenuItem(label="Ranking de clientes", endpoint="customer_ranking.page"),
)
