from app.core.types.features import FeatureManifest, MenuItem
from app.features.buscar_pedido.routes import buscar_pedido_bp

manifest = FeatureManifest(
    id="buscar-pedido",
    name="Buscar pedido por código",
    blueprint=buscar_pedido_bp,
    menu=MenuItem(label="Consultar pedido", endpoint="buscar_pedido.page"),
)
