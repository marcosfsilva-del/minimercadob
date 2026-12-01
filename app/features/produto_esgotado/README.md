# Produto Esgotado

Sinaliza no catálogo quando um produto está com estoque zero (requisito 019),
oferece um filtro dedicado para listar apenas produtos esgotados (requisito 020)
e disponibiliza cobertura de testes unitários e de integração (requisito 021).

## Comportamento

- **Sinalização no catálogo (`PRODUCT_CARD`)**: quando `product.stock <= 0`, o card
  exibe o selo "Esgotado", o botão "Adicionar ao carrinho" fica desabilitado e o
  produto continua visível no catálogo completo.
- **Filtro de esgotados (`PRODUCT_LIST_TOOLBAR` e menu)**: o catálogo e o menu
  principal oferecem acesso à rota `/produto-esgotado`, que exibe somente os
  produtos com estoque zero ou negativo.
- **Retorno ao catálogo completo**: a página filtrada mantém o botão
  "Voltar ao catálogo completo" apontando para `/`.
- **Estado vazio**: quando não existem produtos esgotados, a página exibe a
  mensagem `"Nenhum produto esgotado no momento."`.

## Rotas HTTP

- `GET /produto-esgotado`: página HTML listando apenas produtos esgotados (ou
  mensagem de estado vazio) com link para voltar ao catálogo completo.
- `GET /produto-esgotado/api`: endpoint JSON retornando apenas os produtos
  esgotados.

## Testes

- `app/features/produto_esgotado/tests/test_produto_esgotado.py`: testes
  unitários de detecção de estoque zerado/negativo, renderização do selo
  "Esgotado", filtragem em memória e no banco, botão de filtro e manifesto.
- `tests/test_produto_esgotado_catalogo.py`: testes de integração cobrindo
  exibição da mensagem de esgotado no catálogo, botão "Adicionar ao carrinho"
  desabilitado (catálogo e página filtrada) e filtro de produtos esgotados
  (HTML e API, com e sem produtos esgotados).
