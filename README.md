# my-gift-list

Minha lista de presentes: uma página estática com produtos do Mercado Livre, publicada no GitHub Pages a partir de [app/](app/).

## Editando a lista

- `scripts/gift_list.py list`: lista os itens
- `scripts/gift_list.py add --url ... --title ... --price ... --image-url ...`: adiciona um item
- `scripts/gift_list.py remove <nome ou id MLB>`: remove um item
- `scripts/gift_list.py move <nome ou id MLB> [--position N]`: move um item (sem `--position`, vai para o topo)

No Claude Code também há as skills `/gift-add <link do ML>` e `/gift-remove <item>`.

Um push em `main` publica o site ([pages.yml](.github/workflows/pages.yml)).

## O sandbox

O `bypassPermissions` só é seguro com uma fronteira de isolamento. O sandbox em [.devcontainer/](.devcontainer/) é adaptado do [devcontainer oficial do Claude Code](https://github.com/anthropics/claude-code/tree/main/.devcontainer):

- **Firewall default-deny de saída** ([init-firewall.sh](.devcontainer/init-firewall.sh)): só Anthropic, GitHub, npm, Docker Hub e domínios do VS Code. Roda a cada start do container.
- **Docker-in-Docker**: serviços do projeto (banco, etc.) sobem _dentro_ do sandbox; o egress dos containers internos passa pelo mesmo firewall (chain `DOCKER-USER`).
- **Limites conhecidos**: o workspace montado continua gravável (a proteção do repo é o git e o PR review), e o Docker-in-Docker permite a um agente deliberadamente malicioso desativar o firewall por dentro — o firewall é guarda-corpo contra acidentes e exfiltração casual; a fronteira dura da máquina é o próprio container. A allowlist também resolve os domínios (não-GitHub) para IPs uma única vez, no start do container — serviços atrás de CDN/anycast (npm, Docker Hub) podem trocar de IP depois disso e causar falhas intermitentes de rede; se acontecer, reinicie o container para o firewall re-resolver.

## Licença

[MIT](LICENSE).
