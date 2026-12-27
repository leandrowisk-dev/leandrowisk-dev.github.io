# hordap = cópia de horda/projeto
export XDG_DATA_HOME=$PWD/u_h
G=${RAIZ:?raiz do repositório}/estudio-jogos/vendor/godot-4.7.2-stable
r(){ R=$1;shift; timeout 1500 xvfb-run -a -s "-screen 0 2560x1600x24" $G --path hordap --rendering-driver opengl3 --audio-driver Dummy --resolution $R --fixed-fps 30 -- "$@"; }
r 2560x1440 n=40 guia=1 fotos=$PWD/h40,60,100,140,180,220,260 > h40.log 2>&1
r 2560x1184 n=24 guia=1 semente=4 fotos=$PWD/h592,60,100,140,180,220 > h592.log 2>&1
r 2560x1440 n=24 guia=1 semente=11 onde=vilar_do_ermo fotos=$PWD/h24,60,100,140,180,220 > h24.log 2>&1
