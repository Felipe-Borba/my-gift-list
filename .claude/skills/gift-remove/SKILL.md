---
name: gift-remove
description: Remove um ou mais produtos da lista de presentes (app/index.html) pelo nome, por parte do nome ou pelo link/id MLB do Mercado Livre. Use quando o usuário pedir para tirar ou remover algo da lista.
argument-hint: <nome, parte do nome ou link do item>
---

# Remover item da lista de presentes

Use `scripts/gift_list.py`. Ele apaga o card de `app/index.html`, atualiza o contador "N produtos" e apaga de `app/assets/` a imagem que ficar sem uso.

1. Rode `scripts/gift_list.py list` para ver os itens e os ids MLB de cada um.
2. Ache o item que o usuário quis dizer. O pedido costuma ser informal ("a lavadora", "o kit de mandris"), então escolha um termo que case com **um único** item:
   - parte do título, sem diferenciar maiúsculas nem acentos: `scripts/gift_list.py remove "lavadora"`
   - ou um id MLB, quando o usuário mandar o link: `scripts/gift_list.py remove MLB4466334401`
3. Se o script disser que o termo casou com vários itens, refine o termo. Use `--all` só se o usuário quiser mesmo remover todos. Se não estiver claro qual é o item, pergunte.
4. Para remover vários itens, rode o comando uma vez para cada.
5. Diga ao usuário o que foi removido e quantos produtos sobraram. Não faça commit nem push sem o usuário pedir. Um push em `main` publica o site.
