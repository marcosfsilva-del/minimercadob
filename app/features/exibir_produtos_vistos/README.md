# Feature `exibir_produtos_vistos`

Exibe ao usuário a lista de produtos acessados recentemente, em uma página
própria (`GET /vistos-recentemente`) com item "Vistos recentemente" no menu
principal.

- `manifest.py` registra o blueprint e o item de menu.
- `routes.py` expõe a página, que lê a lista da sessão e renderiza o template.
- `service.py` concentra a regra de negócio: seleção dos ids a exibir
  (`select_ids_to_display`) e consulta dos produtos (`get_products_by_ids`).
- `templates/produtos_vistos.html` é a página com os cards dos produtos.
- `tests/` guarda os testes da feature.

## Quantidade máxima de itens

A lista exibe **no máximo 10 produtos** (`MAX_DISPLAYED_RECENTLY_VIEWED` em
`service.py`), do mais recente para o mais antigo. Para mudar o limite, altere
apenas essa constante (o README e o texto da página usam o mesmo valor).

## Contrato com a feature de registro

Esta feature **não grava nada**: apenas lê `session["recently_viewed"]` (lista
de ids de produto), preenchida pela feature que registra os produtos vistos.
Cada item da lista leva para a página do produto usando o endpoint
`recently_viewed.product_detail`.

Se a feature de registro mudar a chave da sessão ou o nome do endpoint, ajuste
`SESSION_KEY` e `PRODUCT_DETAIL_ENDPOINT` em `service.py`.

A lista só mostra produtos que estão registrados como vistos: ids inválidos,
repetidos ou de produtos que não existem mais são ignorados.