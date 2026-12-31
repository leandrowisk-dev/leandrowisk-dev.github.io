#!/bin/bash
# monta.sh tela [escala]: junta as peças de $NOVA_TMP numa imagem
cd "$(dirname "$0")"; T=${NOVA_TMP:-/tmp/claude-0/s/801518026779/scratchpad/nova}; ln -sfn $T T
node tiro.js $1.html $T/$1.png 1280 592 ${2:-2}
