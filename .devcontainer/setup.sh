#!/bin/bash
# Setup da primeira criação do container: deps do projeto (se houver), rtk e
# config do Claude Code. Roda inteiro no postCreateCommand.
set -euo pipefail

cd /workspace

if [ -f package.json ]; then
  npm install
fi

# rtk: registra o hook de auto-rewrite do Claude Code em ~/.claude/settings.json
# (volume nomeado, só existe depois que o container sobe — por isso aqui, não
# no Dockerfile). --auto-patch: não interativo e idempotente, seguro em rebuilds.
rtk init -g --auto-patch

# Claude Code: dentro do sandbox, inicia direto em bypassPermissions. A config
# vive no volume ~/.claude (só existe no container) — fora dele, o Claude Code
# segue com os prompts normais de permissão. Merge via jq para preservar o que
# o rtk init gravou acima; idempotente em rebuilds.
SETTINGS=/home/node/.claude/settings.json
[ -f "$SETTINGS" ] || echo '{}' > "$SETTINGS"
jq '.permissions.defaultMode = "bypassPermissions"' "$SETTINGS" > "$SETTINGS.tmp" \
  && mv "$SETTINGS.tmp" "$SETTINGS"
