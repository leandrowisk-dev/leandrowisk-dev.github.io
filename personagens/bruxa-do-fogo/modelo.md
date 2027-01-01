# Bruxa do Fogo: modelo do jogo, pintado

Forma aprovada e pintada. Cheia: 17 545 triângulos (teto 17 800), atlas 2048. Leve: 5 984, atlas 1024. As duas: 64 ossos, no máximo 4 pesos por vértice, uma malha, um material opaco, T-pose. A partir daqui a malha e o UV não mudam: a pintura vive em `tinta.py` e `superficie.py`.

## Correr
```bash
bash estudio/setup.sh
cd personagens/bruxa-do-fogo
export BRUXA_TRAB=<pasta de trabalho fora do repositório>
python3 modelo.py                 # tudo de raiz, as duas versões; obrigatório uma vez, enche a pasta de trabalho
python3 modelo.py --pinta --exporta              # só pinta e grava: é este o ciclo da pintura
python3 modelo.py --pinta pes --exporta --versao cheia   # uma peça, uma versão
python3 provas_pintura.py pintura | prova | preview      # imagens da pintura
python3 provas_pintura.py ver --vista rosto botas        # closes soltos (`VISTAS`); --apagada desliga a brasa
python3 provas.py forma           # renders/forma.png
python3 provas.py prova           # renders/forma_prova.jpg, ao lado do conceito
python3 medir.py                  # critérios do design
```
`--so` e `--assa` refazem malha, UV e relevo de uma peça (`corpo`, `peito`, `bracos`, `pernas`, `pes`): não são precisos para pintar.
Inspetor, na raiz do repositório: `python3 estudio/inspecionar_glb.py personagens/bruxa-do-fogo` (e com `leve` no fim).

## Ficheiros
- Vestida: `bruxa-do-fogo.glb/.fbx`, `bruxa-do-fogo_leve.glb/.fbx`.
- Peças de troca: `pecas/` e `pecas_leve/`, com `corpo`, `peito_t1`, `bracos_t1`, `pernas_t1`, `pes_t1`. Cada peça leva a sua janela como textura própria, com UV de 0 a 1.

## Janelas do atlas (px, a contar do canto de cima; na leve é tudo metade)
| Peça | Canto | Tamanho | Densidade (px/m, cheia) |
|---|---|---|---|
| `corpo` | 0, 0 | 1024 x 1024 | cara 1350, cabelo 1180, trança 750, mãos 1000 |
| `peito` | 1024, 0 | 1024 x 1024 | casaco 598, gola 823, painel 689, fechos 1235, cinto 623 |
| `pernas` | 0, 1024 | 1024 x 1024 | saia 644, calças 386 |
| `bracos` | 1024, 1024 | 1024 x 512 | 1032 |
| `pes` | 1024, 1536 | 512 x 512 | botas 669, correias 602 |
| livre (arma) | 1536, 1536 | 512 x 512 | |

## UV partilhado: o que se pinta à esquerda aparece à direita
- Partilham: `manga`, `canhao`, `calca`, `bota` e as correias e fivelas das botas. `P` traz aí só o lado esquerdo (x > 0).
- Têm UV próprio: mão direita e mão esquerda (a brasa da mão fica só na direita, x < 0), cara, cabelo, tudo no peito, `cabeca_da_manga`, e a saia inteira, incluindo a racha.
- A saia é uma folha simples de duas faces: por dentro vê-se a mesma pintura.

## Máscaras por matéria
São números na imagem `m["ids"]`: `m["ids"] == IDS.index("saia")`. A ordem está em `relevo.IDS`.

| Máscara | Onde |
|---|---|
| `pele` | cabeça e pescoço, mãos e antebraços |
| `olhos` | os dois olhos |
| `cabelo` | casco, tiras da testa e fios soltos (`madeixa_*`), trança e pincel |
| `la_ferrugem` | casaco, mangas, cabeça da manga |
| `la_carvao` | canhões, calças |
| `saia` | saia (à parte, para as pregas ferrugem sobre carvão) |
| `couro_queimado` | gola, painel, ombreira, botas |
| `correia` | cinto, correias das botas, atilho da trança |
| `cobre` | fechos, rebites, fivelas |

Não há máscara para `linho`, `brasa` e fuligem: a costura, as fendas e a fuligem desenham-se pela posição `P`.

## Pintura
Tudo pintado por código, pela posição em descanso; nenhuma imagem de fora (`licencas.md`). `superficie.py` mede por texel peça, tamanho, oclusão com a personagem vestida, curvatura, aresta e beira solta, e guarda na pasta de trabalho; `tinta.py` tem uma função por matéria. Trocar uma superfície é mudar a função dela e correr `--pinta <peça> --exporta`.

| Matéria | Função | Escala | Cheia / leve |
|---|---|---|---|
| Lã ferrugem e carvão | `la`, `la_ferrugem`, `la_carvao` | fio 5 mm (9 mm na leve), feltragem de 45 mm | 2048 / 1024 (atlas) |
| Saia | `saia` | 71% carvão, 29% ferrugem em três panos largos (`PANOS`), queimada de baixo para cima; franzido v 0,01 a 0,17 | idem |
| Couro queimado, costura | `couro`, `couro_queimado` | poro 4 mm, estalado 21 mm; ponto de 16 mm a cada 27 mm | idem |
| Cinto e correias | `correia` | vincos de 17 mm, dois furos | idem |
| Cobre | `cobre` | pancadas de 12 mm | idem |
| Pele, olhos, cabelo | `pele`, `olhos`, `cabelo` | fuligem dos braços do cotovelo aos dedos; raiz do cabelo só um pouco mais escura; um fio por texel, cerca de 1 mm (2 mm na leve) | idem |
| Brasa | `_rede`, `fendas_da_bota`, `brasa` | células de 54 e 24 mm na bota, 26 e 10 mm na mão | idem |

- **Mapas:** cor (sRGB), normal (tangente, OpenGL), oclusão/aspereza/metal, emissão (sRGB). Multiplicador da emissão: 1,6 (`tinta.FORCA`); com 0 nada brilha e as fendas ficam cinza e carvão.
- **Emissão** só na mão direita, nas botas abaixo de z 0,35 e em troços da orla da saia (um quarto da beira; `TROCOS`).
- **`.fbx`:** leva cor, normal, aspereza, metal e emissão. A oclusão não vai ligada; parte dela já está na cor.
- **Tamanhos:** cheia `.glb` 7,0 MB, leve 3,6 MB, já com as 29 ações (`animacao.md`). Armas à parte: `armas.md`.

## Limites da malha que a pintura não resolve
- **Leve, olhos:** as pálpebras tapam parte da íris vista de cima; o olho continua pintado na beira da pálpebra.
- **Leve, correias das botas:** ficam 3 a 5 mm afastadas nos cantos para a bota não as furar; de muito perto vê-se a folga.
- **Leve, lado do pé:** o UV estica (texel até 7 mm); aí a rede de brasa é apagada de propósito.

## Uso nas engines
- **Godot:** BoneMap com `SkeletonProfileHumanoid`; os ossos `sec_*` (saia, trança, ombro) ficam fora do mapa.
- **Unity:** Rig Humanoid. **Mixamo:** enviar o `.fbx`. **Web:** `GLTFLoader`.
- Limites da cabeça: virar 30, baixar 10, levantar 20, tombar 10 graus.
