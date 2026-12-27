#!/bin/bash
# Uso: fotografar.sh <largura>x<altura> <argumentos da prova...>    ex.: fotografar.sh 1280x592 n=40 fotos=/tmp/x,120,240
AQUI=$(cd "$(dirname "$0")" && pwd); TELA=$1; shift
exec xvfb-run -a -s "-screen 0 1920x1920x24" "$AQUI"/../../../estudio-jogos/vendor/godot-4.7.2-stable --path "$AQUI/projeto" --rendering-driver opengl3 --audio-driver Dummy --resolution "$TELA" --fixed-fps 30 -- "$@"
