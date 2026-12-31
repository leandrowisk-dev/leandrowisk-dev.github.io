#!/bin/bash
# Refaz tudo. Precisa de NOVA_TMP (pasta de trabalho, com tex/ e nova/ ligados à de nova/) e de EST (modelos do Estúdio de Personagens).
# As fotos da luta (T/luta/*.png) são tiradas do jogo por uma cópia do robô, sem HUD.
set -e; cd "$(dirname "$0")"; ln -sfn "$NOVA_TMP" T; mkdir -p T/s T/ic T/classe
if [ "$1" = render ]; then
  python3 emblemas.py; for f in ferro canto pecas_de_classe medalhas icones_de_classe porta pendoes heroi capa; do python3 $f.py; done
  python3 porta.py luz; python3 heroi.py itens; python3 capa.py longe; python3 esmalte.py; python3 lume.py T/ic
  python3 -c "import lume; lume.ponta_acesa('T/ic/fogo_golpe.png', 190, 78, 96, -22)"; python3 nevoa.py
fi
t() { node ../../nova/fonte/tiro.js "$1" T/s/$2.png 1280 592 2; }
for c in necromante cavaleiro fogo; do t "luta.html?c=$c" luta_$c; done
for c in necromante cavaleiro; do t "arvore.html?c=$c" arvore_$c; done
t tres.html tres; t emblemas.html emblemas; t arvores.html arvores; t inicio.html inicio; t "heroi.html?c=cavaleiro" heroi; t capa.html capa
