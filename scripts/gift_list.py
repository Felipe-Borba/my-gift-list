#!/usr/bin/env python3
"""Edita a lista de presentes em app/index.html.

Uso:
  gift_list.py list
  gift_list.py add --url URL --title TITULO --price 349.90 --image-url URL
                   [--old-price 499.90] [--discount 30] [--seller NOME]
                   [--official] [--position N]
  gift_list.py remove TERMO [--all]
  gift_list.py move TERMO [--position N]

`remove` e `move` casam TERMO (sem diferenciar maiúsculas/acentos) com o título ou com o
id MLB do link. `add` insere no topo; --position N põe o item na posição N
(um N maior que a lista põe no fim); `move` usa a mesma regra. Imagens que ficarem sem uso em app/assets são apagadas.
"""
import argparse
import html
import os
import re
import secrets
import sys
import unicodedata
import urllib.request
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "app", "index.html")
ASSETS = os.path.join(ROOT, "app", "assets")
LI_OPEN = '<li class="build-list__list-item" data-testid="card-item">'
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"


def read():
    with open(INDEX, encoding="utf-8") as f:
        return f.read()


def write(s):
    with open(INDEX, "w", encoding="utf-8") as f:
        f.write(s)


def items(s):
    """Lista de (start, end, title, href, img) de cada card."""
    out = []
    pos = 0
    while (start := s.find(LI_OPEN, pos)) != -1:
        end = s.find("</li>", start) + len("</li>")
        block = s[start:end]
        title = re.search(r'class="poly-component__title">(.*?)</a>', block)
        href = re.search(r'<a href="([^"]*)"', block)
        img = re.search(r'src="\./assets/([^"]+)"', block)
        out.append((start, end,
                    html.unescape(title.group(1)) if title else "",
                    html.unescape(href.group(1)) if href else "",
                    img.group(1) if img else None))
        pos = end
    return out


def update_count(s):
    n = len(items(s))
    label = f"{n} produto" + ("" if n == 1 else "s")
    return re.sub(r">\d+ produtos?<", f">{label}<", s, count=1)


def norm(t):
    t = unicodedata.normalize("NFKD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def mlb_ids(href):
    return {m.replace("-", "").upper() for m in re.findall(r"MLB[U-]?\d+", href, re.I)}


def money(value, size, previous=False, label_prefix=""):
    reais, cents = f"{value:.2f}".split(".")
    fraction = f"{int(reais):,}".replace(",", ".")
    aria = f"{label_prefix}{int(reais)} reais" + (f" com {int(cents)} centavos" if cents != "00" else "")
    rid = f"_r_{secrets.token_hex(3)}_"
    currency = ('<span class="andes-money-amount__currency" aria-hidden="true" data-andes-money-amount-currency="true">'
                '<span class="andes-money-amount__currency-symbol">R$</span></span>')
    frac = f'<span class="andes-money-amount__fraction" aria-hidden="true" data-andes-money-amount-fraction="true">{fraction}</span>'
    if previous:
        tail = (f'<span aria-hidden="true">,</span><span class="andes-money-amount__cents" aria-hidden="true" '
                f'data-andes-money-amount-cents="true">{cents}</span>') if cents != "00" else ""
        return (f'<s class="andes-money-amount andes-money-amount--previous andes-money-amount--cents-comma" role="img" '
                f'id="{rid}" aria-label="{aria}" aria-roledescription="Valor" data-andes-money-amount="true" '
                f'data-andes-money-amount-size="{size}" style="font-size: {size}px;">{currency}{frac}{tail}</s>')
    tail = (f'<span class="andes-visually-hidden" aria-hidden="true">,</span><span class="andes-money-amount__cents '
            f'andes-money-amount__cents--superscript-24" aria-hidden="true" data-andes-money-amount-cents="true" '
            f'style="font-size: 12px; margin-top: 4px;">{cents}</span>') if cents != "00" else ""
    return (f'<span class="andes-money-amount andes-money-amount--cents-superscript" role="img" id="{rid}" '
            f'aria-label="{aria}" aria-roledescription="Valor" data-andes-money-amount="true" '
            f'data-andes-money-amount-size="{size}" style="font-size: {size}px;">{currency}{frac}{tail}</span>')


def download_image(url):
    name = os.path.basename(urlparse(url).path)
    if not re.fullmatch(r"[\w.-]+\.(webp|jpe?g|png)", name):
        sys.exit(f"nome de imagem inesperado: {name!r}")
    dest = os.path.join(ASSETS, name)
    if not os.path.exists(dest):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r, open(dest, "wb") as f:
            f.write(r.read())
    return name


def build_card(a, img):
    title = html.escape(a.title)
    href = html.escape(a.url)
    seller = ""
    if a.seller:
        badge = ('<svg aria-label="Loja oficial" role="img" class="polylabel-icon" width="10" height="10" '
                 'viewBox="0 0 14 14" style="--polylabel-icon-half-height: 5px;"><use href="#poly_cockade"></use></svg>'
                 if a.official else "")
        seller = f'<span class="poly-component__seller">Por {html.escape(a.seller)} {badge}</span>'
    if a.old_price:
        price = money(a.old_price, 12, previous=True, label_prefix="Antes: ")
        current = money(a.price, 24, label_prefix="Agora: ")
    else:
        price, current = "", money(a.price, 24)
    discount = a.discount
    if a.old_price and discount is None:
        discount = round((1 - a.price / a.old_price) * 100)
    disc = (f'<span class="poly-price__disc_label andes-money-amount__discount poly-price__disc_label--pill" '
            f'style="color: rgb(255, 255, 255); background-color: rgb(0, 166, 80);">{discount}% OFF</span>'
            if a.old_price and discount else "")
    return (f'{LI_OPEN}<div id="{secrets.token_hex(9)}{secrets.choice("0123456789abcdef")}" '
            f'class="build-list__list-item__card poly-card poly-card--list poly-card--xlarge">'
            f'<div class="poly-card__portada"><span class="poly-component__image-overlay"></span>'
            f'<img class="poly-component__picture" alt="{title}" aria-hidden="true" data-testid="picture" '
            f'loading="lazy" data-id="_r_{secrets.token_hex(3)}_" decoding="async" is="n-img" src="./assets/{img}"></div>'
            f'<div class="poly-card__content"><a href="{href}" target="_self" class="poly-component__title">{title}</a>'
            f'{seller}<div class="poly-content"><div class="poly-content__column"><div class="poly-component__price">'
            f'{price}<div class="poly-price__current">{current}{disc}</div></div></div>'
            f'<div class="poly-content__column"></div></div></div></div></li>')


def cmd_list(_):
    for i, (_, _, title, href, _) in enumerate(items(read()), 1):
        print(f"{i:2}. {title}  [{', '.join(sorted(mlb_ids(href)))}]")


def cmd_add(a):
    s = read()
    new_ids = mlb_ids(a.url)
    for _, _, title, href, _ in items(s):
        if new_ids & mlb_ids(href):
            sys.exit(f"já está na lista: {title}")
    card = build_card(a, download_image(a.image_url))
    cards = items(s)
    if not cards:
        sys.exit("não achei a lista de cards em app/index.html")
    if 1 <= a.position <= len(cards):
        at = cards[a.position - 1][0]
    else:
        at = cards[-1][1]
    s = update_count(s[:at] + card + s[at:])
    write(s)
    print(f"adicionado: {a.title} ({len(items(s))} produtos)")


def find(s, raw, allow_many=False):
    term = norm(raw)
    term_id = raw.replace("-", "").upper()
    hits = [it for it in items(s) if term in norm(it[2]) or term_id in mlb_ids(it[3])]
    if not hits:
        sys.exit(f"nenhum item casa com {raw!r}")
    if len(hits) > 1 and not allow_many:
        print(f"{len(hits)} itens casam com {raw!r}; refine o termo:", file=sys.stderr)
        for h in hits:
            print(f"  - {h[2]}", file=sys.stderr)
        sys.exit(1)
    return hits


def cmd_remove(a):
    s = read()
    hits = find(s, a.term, a.all)
    for start, end, *_ in sorted(hits, reverse=True):
        s = s[:start] + s[end:]
    s = update_count(s)
    write(s)
    for _, _, title, _, img in hits:
        print(f"removido: {title}")
        if img and f"./assets/{img}" not in s and os.path.exists(os.path.join(ASSETS, img)):
            os.remove(os.path.join(ASSETS, img))
            print(f"  imagem apagada: app/assets/{img}")
    print(f"{len(items(s))} produtos")


def cmd_move(a):
    s = read()
    start, end, title, _, _ = find(s, a.term)[0]
    card = s[start:end]
    s = s[:start] + s[end:]
    cards = items(s)
    at = cards[a.position - 1][0] if 1 <= a.position <= len(cards) else cards[-1][1]
    write(s[:at] + card + s[at:])
    print(f"movido: {title}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(func=cmd_list)
    ad = sub.add_parser("add")
    ad.add_argument("--url", required=True)
    ad.add_argument("--title", required=True)
    ad.add_argument("--price", type=float, required=True)
    ad.add_argument("--old-price", type=float)
    ad.add_argument("--discount", type=int)
    ad.add_argument("--seller")
    ad.add_argument("--official", action="store_true")
    ad.add_argument("--image-url", required=True)
    ad.add_argument("--position", type=int, default=1)
    ad.set_defaults(func=cmd_add)
    rm = sub.add_parser("remove")
    rm.add_argument("term")
    rm.add_argument("--all", action="store_true")
    rm.set_defaults(func=cmd_remove)
    mv = sub.add_parser("move")
    mv.add_argument("term")
    mv.add_argument("--position", type=int, default=1)
    mv.set_defaults(func=cmd_move)
    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
