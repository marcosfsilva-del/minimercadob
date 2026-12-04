from app.core.types.features import FeatureManifest, SlotContribution


def _ler(obj, nome, padrao=None):
    if isinstance(obj, dict):
        return obj.get(nome, padrao)
    return getattr(obj, nome, padrao)


def estoque_disponivel(*, item=None, **context) -> str:
    if item is None:
        return ""

    produto = _ler(item, "product")
    if produto is None:
        return ""

    estoque = _ler(produto, "stock", 0)
    quantidade = _ler(item, "quantity", 0)
    restante = estoque - quantidade

    if estoque <= 0:
        return '<p class="muted">Produto sem estoque disponivel.</p>'

    if restante <= 0:
        return (
            f'<p class="muted">Estoque disponivel: {estoque} unidades '
            "&mdash; voce ja esta com o maximo no carrinho.</p>"
        )

    return (
        f'<p class="muted">Estoque disponivel: {estoque} unidades '
        f"({restante} ainda pode ser adicionada).</p>"
    )


manifest = FeatureManifest(
    id="estoque_carrinho",
    name="Mensagem de Estoque no Carrinho",
    slots=[SlotContribution(slot="CART_ITEM", renderer=estoque_disponivel)],
)
