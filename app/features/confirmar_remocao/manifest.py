"""Registro da feature no core.

O core varre app/features/, importa este arquivo e le o objeto `manifest`.
E assim que a feature passa a existir para a aplicacao, sem que nenhuma
linha de app/core/* precise ser alterada.

Como a feature funciona (Issue #49):
o botao "Remover" do carrinho (que pertence ao core) passa a abrir a
pagina de confirmacao. Isso e feito em routes.py pelo gancho
`exigir_confirmacao_na_remocao` (before_app_request). Por isso a feature
nao precisa acrescentar um segundo link no carrinho: existe UM unico
caminho de remocao, e ele sempre pede confirmacao.
"""

from app.core.types.features import FeatureManifest
from app.features.confirmar_remocao.routes import bp

manifest = FeatureManifest(
    id="confirmar-remocao",
    name="Confirmar Remocao",
    # O blueprint traz as rotas da confirmacao e o gancho que intercepta
    # o "Remover" do core.
    blueprint=bp,
    # Sem item de menu: a feature e acionada pelo botao Remover do carrinho.
    menu=None,
    # Sem slots: nao exibimos um segundo botao de remocao no carrinho.
    slots=[],
)
