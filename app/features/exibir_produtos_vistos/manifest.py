from app.core.types.features import FeatureManifest, MenuItem
from app.features.exibir_produtos_vistos.routes import exibir_produtos_vistos_bp

manifest = FeatureManifest(
    id="exibir_produtos_vistos",
    name="Exibir produtos vistos recentemente",
    blueprint=exibir_produtos_vistos_bp,
    menu=MenuItem(
        label="Vistos recentemente",
        endpoint="exibir_produtos_vistos.page",
        order=40,
    ),
)