---
name: gift-add
description: Adiciona um ou mais produtos à lista de presentes (app/index.html) a partir de links do Mercado Livre. Use quando o usuário mandar um link do ML (mercadolivre.com.br / mercadolibre / meli.la) pedindo para incluir na lista.
argument-hint: <link do ML> [mais links...] [posição]
---

# Adicionar item à lista de presentes

A página é `app/index.html` (cards copiados da wishlist do ML). Não edite o HTML à mão: use `scripts/gift_list.py`, que monta o card, baixa a imagem para `app/assets/` e atualiza o contador "N produtos".

## 1. Pegar os dados do produto

O ML bloqueia acesso automático: `curl` cai em `account-verification` e o WebFetch recebe 403. A API (`api.mercadolibre.com`) exige token. **Não perca tempo tentando de novo.**

Abra o link no Chrome do usuário (skill `claude-in-chrome`), que passa pelo bloqueio, e extraia:

- **título**: o `h1.ui-pdp-title`
- **preço atual**: o primeiro preço em `.ui-pdp-price__second-line` (ou o `meta[itemprop=price]`)
- **preço antigo** (se houver promoção): o `s.andes-money-amount--previous` em `.ui-pdp-price`
- **vendedor**: o nome da loja e se ela tem o selo de "Loja oficial" (opcional)
- **imagem**: a primeira foto da galeria (`figure.ui-pdp-gallery__figure img` ou `meta[property="og:image"]`), um link de `http2.mlstatic.com`. O CDN de imagens não bloqueia e o script baixa a foto direto.
- **link final**: a URL que ficou na barra depois de redirecionamentos (links curtos `meli.la/...` redirecionam)

Se o Chrome não estiver disponível ou a página não carregar, peça ao usuário: título, preço (e preço antigo, se houver) e o link ou print da imagem. Nunca invente dados.

## 2. Inserir o card

```bash
scripts/gift_list.py add \
  --url "<link do produto>" \
  --title "<título>" \
  --price 349.90 \
  [--old-price 499.90] [--discount 30] \
  [--seller "<loja>"] [--official] \
  --image-url "<https://http2.mlstatic.com/...webp>" \
  [--position N]
```

- Preços com ponto decimal (`1299.90`). Sem `--discount`, o script calcula o desconto a partir de `--old-price`.
- Sem `--position`, o item vai para o topo da lista. `--position N` coloca na posição N; um N maior que a lista coloca no fim.
- O script recusa um produto que já esteja na lista (compara os ids MLB do link).

## 3. Conferir e reportar

- Rode `scripts/gift_list.py list` e confirme que o item aparece na posição certa.
- Diga ao usuário o que foi adicionado: título, preço e posição.
- Não faça commit nem push sem o usuário pedir. Um push em `main` publica o site no GitHub Pages.
