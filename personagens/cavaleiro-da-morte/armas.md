# Armas do Cavaleiro da Morte

Cinco armas, iguais a `conceitos/armas.jpg` e `conceitos/espada_grande.jpg`. Imagem: `renders/armas_modelo.jpg`. Código: `armas_jogo.py` (faz) e `provas_armas.py` (prova).

| Arma | Ficheiro | Cheia (`pecas/`) | Leve (`pecas_leve/`) | Comprimento | Mãos |
|---|---|---|---|---|---|
| Espada grande | `arma_espada.glb` | 942 tri, 470 KB | 360 tri, 92 KB | 1,44 m | 1 |
| Escudo | `arma_escudo.glb` | 1116 tri, 635 KB | 400 tri, 104 KB | 0,78 x 0,51 m | braço esquerdo |
| Machado de guerra | `arma_machado.glb` | 1246 tri, 509 KB | 400 tri, 106 KB | 1,56 m | 2 |
| Lança | `arma_lanca.glb` | 1207 tri, 474 KB | 363 tri, 94 KB | 2,41 m | 2 |
| Maça | `arma_maca.glb` | 1468 tri, 510 KB | 488 tri, 115 KB | 0,92 m | 1 |

Espada e escudo juntos na leve: 760 triângulos. Cada ficheiro tem 1 malha e 1 material opaco, sem esqueleto. Textura 1024x512 na cheia (o quadro `arma` do atlas do personagem) e 512x256 na leve. Só a espada e a maça têm brasa (emissão).

## Encaixe
Os números estão em `armas.json`: osso, posição (m) e rotação (quaternião x, y, z, w), locais ao osso, nos eixos do glTF. Servem às duas versões.

- **No ficheiro:** origem no meio da pega da direita, haste em +Z, gume em +Y. No escudo, +Y é para cima e +Z é a face.
- **Godot:** `BoneAttachment3D` no osso, a arma como filha, com essa posição e esse quaternião.
- **Rotação à volta da haste**, para a chapa se ver de frente e de costas: espada -30, machado -45, lança +40, maça 0 (é igual em toda a volta).
- **Escudo:** no `LeftForeArm`, preso por duas correias. Os 0,05 m pedidos já estão incluídos, mais 0,03 m para livrar a ombreira.

| Chapa visível na câmera do jogo | Frente | Costas |
|---|---|---|
| Espada | 81% | 54% |
| Escudo | 61% | 60% (o avesso) |
| Machado (pose de prova) | 88% | 50% |
| Lança (pose de prova) | 56% | 60% |

**Duas mãos:** a direita segura na origem; a esquerda, em `pega_esquerda` ao longo de +Z: machado -0,49 m, lança +0,60 m. O ponto da palma esquerda é `encaixe_da_mao_esquerda`.

## Para o animador
- **Parado:** o pomo da espada e o da maça entram na placa da anca direita em todo o `idle-loop`, e nos quadros das ações que partem dele. Resolve-se com a mão 4 cm mais para fora, 3 para a frente e 2 para cima.
- **Também tocam a anca:** `walk-loop` q4 a 10 e `hit`. No `attack_1`, perto do q13, o pomo roça a coxa esquerda.
- **Escudo:** livre em todas as ações, menos num quadro do `dash` (q16, roça a ombreira, só na cheia) e na `death` a partir do q67 (toca na coxa).
- **Machado e lança:** ainda não há ações de duas mãos. As poses da folha são só de prova.

## Simplificado
- A crina da lança é rígida, com cerca de metade do comprimento do desenho.
- No escudo leve, os incisivos são um bloco só, com os dentes pintados.
- As seis abas da maça partilham duas pinturas.
- O avesso do escudo é a mesma casca da frente: o material tem de ficar com duas faces.

## Refazer
`LACAIO_CACHE=<pasta> python3 personagens/cavaleiro-da-morte/armas_jogo.py --so espada` (`--versao leve`; `--pinta` só repinta; `--registo` só refaz o `armas.json`).

Pintura gerada pelo estúdio, CC0: `tinta.py`, mais o fio e a madeira de `armas_jogo.py`. Nenhuma imagem baixada.
