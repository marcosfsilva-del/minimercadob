from typing import Any

LOW_STOCK_LIMIT = 5


def get_low_stock_items(products: list[Any], limit: int = LOW_STOCK_LIMIT) -> list[Any]:
    """Retorna apenas os produtos com estoque igual ou inferior ao limite."""
    return [
        p
        for p in products
        if getattr(p, "stock", None) is not None and p.stock <= limit
    ]


def render_filter_toolbar_action(**_kwargs: Any) -> str:
    """Injeta o botão de filtro na barra de ferramentas do catálogo."""
    return (
        '<a href="/low-stock-filter" class="button-link" style="font-size: 13px;">'
        "Filtrar Estoque Baixo</a>"
    )