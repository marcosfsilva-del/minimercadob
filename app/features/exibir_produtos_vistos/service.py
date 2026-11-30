from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.models import Product

# --- Contrato com a feature que REGISTRA os produtos vistos -----------------
# Se a feature de registro mudar a chave da sessão ou o nome do endpoint da
# página de produto, ajuste apenas estas duas constantes.
SESSION_KEY = "recently_viewed"
PRODUCT_DETAIL_ENDPOINT = "recently_viewed.product_detail"

# Quantidade máxima de produtos exibidos na lista (documentada no README).
MAX_DISPLAYED_RECENTLY_VIEWED = 10


def select_ids_to_display(
    raw_ids: object,
    limit: int = MAX_DISPLAYED_RECENTLY_VIEWED,
) -> list[int]:
    """Retorna os ids que devem ser exibidos, na ordem recebida.

    Regras:
    - Mantém a ordem (a lista da sessão já vem do mais recente ao mais antigo).
    - Descarta valores inválidos (não inteiros) e repetidos.
    - Nunca devolve mais que `limit` ids.
    - Qualquer coisa que não seja lista (ex.: None) resulta em lista vazia.

    Função pura (sem Flask/sessão/banco) para ser fácil de testar isolada.
    """
    if limit < 1:
        raise ValueError("limit deve ser maior que zero.")
    if not isinstance(raw_ids, list):
        return []

    selected: list[int] = []
    for value in raw_ids:
        if isinstance(value, bool) or not isinstance(value, int):
            continue
        if value in selected:
            continue
        selected.append(value)
        if len(selected) == limit:
            break
    return selected


def get_products_by_ids(session: Session, product_ids: list[int]) -> list[Product]:
    """Busca produtos por uma lista de ids, preservando a ordem recebida.

    Ids que não existem mais no banco são simplesmente ignorados.
    """
    if not product_ids:
        return []

    products = session.scalars(select(Product).where(Product.id.in_(product_ids))).all()
    product_by_id = {product.id: product for product in products}
    return [product_by_id[pid] for pid in product_ids if pid in product_by_id]