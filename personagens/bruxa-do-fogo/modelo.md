# Bruxa do Fogo: modelo do jogo, entregue à pintura

Forma aprovada, em cinzento. Cheia: 17 596 triângulos, atlas 2048. Leve: 5 981, atlas 1024. As duas: 64 ossos, no máximo 4 pesos por vértice, uma malha, um material opaco, T-pose. A partir daqui a malha e o UV não mudam: a pintura trabalha só em `tinta.py`.

## Correr
```bash
bash estudio/setup.sh
cd personagens/bruxa-do-fogo
export BRUXA_TRAB=<pasta de trabalho fora do repositório>
python3 modelo.py                 # tudo de raiz, as duas versões; obrigatório uma vez, enche a pasta de trabalho
python3 modelo.py --exporta       # só pinta e grava: é este o ciclo da pintura
python3 modelo.py --exporta --versao cheia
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
| `corpo` | 0, 0 | 1024 x 1024 | cara 1418, cabelo 1245, trança 785, mãos 1044 |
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
| `cabelo` | casco, madeixas, trança e pincel |
| `la_ferrugem` | casaco, mangas, cabeça da manga |
| `la_carvao` | canhões, calças |
| `saia` | saia (à parte, para as pregas ferrugem sobre carvão) |
| `couro_queimado` | gola, painel, ombreira, botas |
| `correia` | cinto, correias das botas, atilho da trança |
| `cobre` | fechos, rebites, fivelas |

Não há máscara para `linho`, `brasa` e fuligem: a costura, as fendas e a fuligem desenham-se pela posição `P`.

## O que chega a `tinta.pinta(m, encaixe, versao)`
`ids`, `P`, `tela` e `n0` vêm ao dobro da janela, para reduzir no fim (como já faz `media`); `normal`, `id` e `cheio` vêm ao tamanho final.
- `P`: ponto no modelo em descanso, em metros (x > 0 lado esquerdo dela, -y frente, z 0 no chão).
- `tela`: no cabelo e na saia, metros ao longo da planta. No cabelo, u atravessa a mecha e v vai da raiz à ponta. Na saia, u é a volta em radianos x 0,22: vai de 0,78 a 2,16, com a racha nas duas pontas, o meio das costas em 1,38 e o lado esquerdo dela em 1,73, e v é o pano desde o cós. Nas outras peças é zero.
- `n0`: normal lisa da malha do jogo, no mundo. `normal`: relevo já assado, em espaço de tangente, de -1 a 1.
- `cheio`: quanto do texel tem malha. Fora das ilhas a cor já transborda.
- Prontos em `tinta.py`: `_cara` (sombra, lábios, rugas, sobrancelhas, raiz do cabelo), `_olho` (íris) e `fios` (altura dos fios, de `relevo.py`).

## Onde ligar cada mapa
`pinta` devolve um dicionário de imagens, de 0 a 1, no tamanho final da janela; `exporta.py` monta o atlas e o material.

| Mapa | Chave | Hoje | Na pintura |
|---|---|---|---|
| Cor | `cor` (sRGB, 3 canais) | `CINZA`, um tom por matéria | a paleta; converter com `srgb` no fim |
| Oclusão | `orm`, canal vermelho | 1 em toda a parte: **falta assar** | calcular com a personagem vestida; no `.glb` já está ligada |
| Aspereza, metal | `orm`, verde e azul | `ASPERO`; cobre 0,35 | cobre 0,90 e os valores do design |
| Relevo | `normal` | só a forma fina | somar a trama, o grão e os papos do franzido à inclinação (x, y) de `m["normal"]`, normalizar, e só então `* .5 + .5` |
| Emissão | `emissao` (sRGB, 3 canais) | não existe | devolver a chave em **todas** as peças (preto onde não há) e pôr `FORCA = 1.6` |

- O `.fbx` não leva a oclusão: quem o usar tem de a ligar à mão ou tê-la também na cor.
- Emissão só nas três zonas do design: mão direita, botas e orla da saia. A orla não é uma linha de v fixo, porque a barra é roída; tira-se da distância à beira da ilha (`cheio`), sem contar o cós, em cima.

## Para a pintura resolver
- **Franzido sob o cinto, à frente:** na malha os papos atravessavam o cinto; ficam para o relevo (v entre 0,04 e 0,12 na saia).
- **Cabelo:** o casco é liso; os fios soltos do conceito não existem na malha.
- **Rosto:** em cinzento lê-se duro; as rugas e a sombra de `_cara` podem baixar.

## Uso nas engines
- **Godot:** BoneMap com `SkeletonProfileHumanoid`; os ossos `sec_*` (saia, trança, ombro) ficam fora do mapa.
- **Unity:** Rig Humanoid. **Mixamo:** enviar o `.fbx`. **Web:** `GLTFLoader`.
- Limites da cabeça: virar 30, baixar 10, levantar 20, tombar 10 graus.
