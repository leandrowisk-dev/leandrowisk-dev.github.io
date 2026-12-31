#!/bin/bash
# guarda.sh tela nome: passa a tela montada para ../nome.jpg
cd "$(dirname "$0")"; T=${NOVA_TMP:-/tmp/claude-0/s/801518026779/scratchpad/nova}
python3 -c "from PIL import Image; Image.open('$T/$1.png').convert('RGB').save('../$2.jpg', quality=91, subsampling=0)"
