# my-gift-list

Página estática com a minha lista de presentes (produtos do Mercado Livre), publicada no GitHub Pages.

## Estrutura

- `app/index.html` — a página. Os cards foram copiados da wishlist do ML. Cada item é um `<li class="build-list__list-item">`.
- `app/assets/` — imagens dos produtos e o CSS do ML.
- `scripts/gift_list.py` — adiciona, remove, move e lista itens (`list`, `add`, `remove`, `move`). Use o script em vez de editar os cards à mão.
- `.github/workflows/pages.yml` — publica `app/` no GitHub Pages a cada push em `main` que mexa em `app/`.

## Como trabalhar neste projeto

- Para adicionar um item a partir de um link do ML, use a skill `/gift-add`. Para remover, use `/gift-remove`.
- O ML bloqueia acesso automático (curl, WebFetch e a API sem token). Para ler a página de um produto, use o Chrome do usuário (`claude-in-chrome`) ou peça os dados ao usuário.
- Não faça push sem o usuário pedir. Um push em `main` publica o site.
