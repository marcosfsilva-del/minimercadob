from flask import has_request_context, url_for

from app.core.types.features import FeatureManifest, MenuItem, SlotContribution
from app.features.produto_esgotado.routes import bp
from app.features.produto_esgotado.service import OUT_OF_STOCK_LABEL, is_out_of_stock


def render_out_of_stock_badge(product=None, **_context) -> str:
    if product is None or not is_out_of_stock(product):
        return ""
    return f'<span class="badge badge-out-of-stock">{OUT_OF_STOCK_LABEL}</span>'


def render_out_of_stock_filter_button(**_context) -> str:
    href = (
        url_for("produto_esgotado.list_out_of_stock")
        if has_request_context()
        else "/produto-esgotado"
    )
    return f'<a class="button-link" href="{href}">Filtrar esgotados</a>'


manifest = FeatureManifest(
    id="produto-esgotado",
    name="Produto Esgotado",
    blueprint=bp,
    menu=MenuItem(label="Esgotados", endpoint="produto_esgotado.list_out_of_stock", order=30),
    slots=[
        SlotContribution(slot="PRODUCT_CARD", renderer=render_out_of_stock_badge),
        SlotContribution(slot="PRODUCT_LIST_TOOLBAR", renderer=render_out_of_stock_filter_button),
    ],
)
