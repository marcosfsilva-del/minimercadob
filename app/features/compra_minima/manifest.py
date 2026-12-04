from markupsafe import escape

from app.core.types.features import FeatureManifest, MenuItem, SlotContribution
from app.features.compra_minima.routes import bp
from app.features.compra_minima.service import mensagem_carrinho, mensagem_checkout


def _aviso(mensagem: str) -> str:
    if not mensagem:
        return ""
    return f'<p class="badge compra-minima-aviso" role="alert">{escape(mensagem)}</p>'


def aviso_carrinho(total: float = 0.0, **_context) -> str:
    return _aviso(mensagem_carrinho(total))


def aviso_checkout(total: float = 0.0, **_context) -> str:
    return _aviso(mensagem_checkout(total))


manifest = FeatureManifest(
    id="compra-minima",
    name="Compra Minima",
    blueprint=bp,
    menu=MenuItem(label="Compra Minima", endpoint="compra_minima.page", order=50),
    slots=[
        SlotContribution(slot="CART_SUMMARY", renderer=aviso_carrinho),
        SlotContribution(slot="CHECKOUT_FORM", renderer=aviso_checkout),
    ],
)
