# Arte do mundo: Vilar do Ermo

O cenário novo está hoje só nas **Covas dos Roçadores**. O resto do vale ainda tem o de sempre.
Fotos: `revisao/imagem/antes-depois.jpg`, `luta-24.jpg`, `luta-24-cinza.jpg`.

## Tom
Gótico, sério, bonito e triste. Nada de sangue. O personagem lê primeiro: chão e parede mais escuros e menos saturados que o elenco.

## Paleta das Covas
| O quê | Vivo | Tomado |
|---|---|---|
| Sol | `#FFC98A`, baixo (31 graus) | `#A8CFC8` (36 graus) |
| Luz da sombra | `#7F92BC` | `#6A8696` |
| Névoa ao longe | `#232B36` | `#122322` |
| Céu na poça | `#8E8A86` | `#3F8A74` |
| Bruma | `#A3AEBF` | `#5C8F82` |
| Feixe de luz | `#FFC070` | `#6FE0BC` |

Reservados para a leitura da luta, o cenário não os usa em mancha grande: laranja vivo do aviso de golpe e verde-água do anel do Venâncio.
Os valores moram em `projeto/dados/locais.json`, em `imagem`.

## Luz
Uma luz só com sombra, o sol, vindo da esquerda da tela. Velas, feixes e clarões são pintados (`ar.gdshader`), não são luzes. O pé de tudo o que toca o chão escurece na cor do vértice e na pele do chão.

## Peças (triângulos por peça, contados ao montar o mundo)
| Peça | Antes | Agora |
|---|---|---|
| Campa com lápide ou cruz (7) | 24 a 36 | 378 a 583 |
| Cruzeiro com degraus e velas | 48 | 767 |
| Troço de muro de pedra solta (7) | 32 | 376 a 474 |
| Árvore seca com raízes | 112 | 1490 |
| Lápide velha (9) | não havia | 110 a 129 |
| Ossada (3) | não havia | 145 a 147 |
| Cerca caída (3) | não havia | 80 a 112 |
| Penedo (7) | 28 a 32 (no vale) | 77 a 85 |
| Velas de cova (3) | não havia | 140 |
| Tufos, bruma e folhas no ar | | não contados à parte |

O lugar inteiro, na câmera do jogo, só com o exército: 66 816 antes, 92 283 agora.

## Origem e licença
Tudo o que é novo foi feito aqui, por código, e não tem nada de terceiros:
- `projeto/mundo/relevo/*.png`: desenhadas por `arte_relevo.py`. Refazer: `python3 arte_relevo.py`.
- Peças: `projeto/mundo/casario_novo.gd`. Ar: `ar_do_lugar.gd` e `sombreadores/ar.gdshader`.

Personagens e criaturas são do Estúdio de Personagens; o cenário não lhes muda cor nem material.
