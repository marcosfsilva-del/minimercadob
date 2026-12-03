from app.core.types.features import FeatureManifest, MenuItem, SlotContribution
from app.features.low_stock_filter.routes import bp
from app.features.low_stock_filter.service import render_filter_toolbar_action

manifest = FeatureManifest(
    id="low-stock-filter",
    name="Filtro de Estoque Baixo",
    blueprint=bp,
    menu=MenuItem(label="Filtrar Estoque Baixo", endpoint="low_stock_filter.page", order=61),
    slots=[
        SlotContribution(
            slot="PRODUCT_LIST_TOOLBAR",
            renderer=render_filter_toolbar_action,
        )
    ],
)