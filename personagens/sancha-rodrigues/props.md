# Sancha Rodrigues: arco, corda, flecha, aljava e pena

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm.
Regravar os avulsos: `python3 personagens/sancha-rodrigues/props.py` (~2 min). Folha: `... props.py folha`.

| Função | Osso | Triângulos cheia / leve (teto) | Materiais |
|---|---|---|---|
| `arco` | `sec_arco`, `_cima`, `_baixo`, por grupos | **1002** / **178** (1100 / 260) | `madeira`, `couro` |
| `corda` | `sec_corda` e as lâminas, por grupos | **80** / **18** (90 / 30) | `linho` |
| `flecha` | `sec_arma` | **138** / **47** (200 / 50) | `madeira`, `pena` |
| `aljava` (com flechas) | `sec_aljava` | **844** / **298** (800 + 660 / 200 + 180) | `couro`, `madeira`, `pena` |
| `pena` | `sec_tranca3` | **198** / **48** (200 / 50) | `pena`, `linho` |

Avulsos: `props/<nome>.glb` e `props/<nome>_leve.glb`, sem esqueleto, sem a textura final, menos a flecha. **Projétil: `props/flecha.glb`**, 138
triângulos, com a textura final recortada do atlas (`flecha_solta.py`; rode-o de novo se regravar os avulsos), origem no entalhe. Nenhum prop dela tem metal.

## Uso
```python
import props as PR
T = b["sec_arco"].matrix_local                                       # arco e corda no mesmo referencial
p["arco"]   = MO.de_prop(PR.arco(versao), c, None, T, PR.pintor_arco)
p["corda"]  = MO.de_prop(PR.corda(versao), c, None, T, PR.pintor_corda)
p["flecha"] = MO.de_prop(PR.flecha(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_flecha)
p["aljava"] = MO.de_prop(PR.aljava(versao), c, "sec_aljava", np.array(PR.matriz_aljava()), PR.pintor_aljava)
p["pena"]   = MO.de_prop(PR.pena(versao), c, "sec_tranca3", np.array(PR.matriz_pena(ponta_da_tranca)), PR.pintor_pena)
```
`PR.aljava(versao, flechas=False)` dá o saco vazio.

## Eixos e origem
| Prop | Origem | Eixos |
|---|---|---|
| Arco, corda | centro da pega, na palma **esquerda** | +Z lâmina de cima; **+Y = lado da corda**; -Y para o alvo |
| Flecha | fundo do entalhe, onde a corda encosta | **+Z para a ponta**; a corda passa ao longo de X; pena-guia em +Y |
| Aljava | meio da boca | +Z para fora da boca; -Y para fora da anca |
| Pena | ponta da trança | pende em -Z; -Y = face à vista (`matriz_pena` vira-a para trás) |

## Arco: pivôs, pesos e limites (para o Animador)
| Osso (pai) | Pivô no referencial do arco | Peso |
|---|---|---|
| `sec_arco` (`LeftHand`) | (0, 0, 0) | pega, até 90 do centro |
| `sec_arco_cima`, `sec_arco_baixo` (`sec_arco`) | (0, 0, ±90) | 0 a 100% de 90 até à presa da corda, a 619 |
| `sec_corda` (`sec_arco`) | (0, 150, 0) | só os anéis do meio da corda (±12) |

- **`PR.dobra(mm)`** dá o giro das lâminas pela distância da corda à pega, resolvido para a corda não mudar de comprimento. `sec_arco_cima` gira
  **-graus** em X local, `sec_arco_baixo` **+graus**, e `sec_corda` anda (mm - 150) em +Y.

| Corda à pega | Giro (design) | Ponta: altura; recuo (design) | Corda na malha |
|---|---|---|---|
| 150 | 0 | 627; 151 (625; 150) | 1238 |
| 325 | 4,7° (4,8) | 613; 195 (611; 195) | +0,6 |
| 400 | 8,0° (8,1) | 601; 224 (600; 224) | +1,0 |
| 500 | **12,9°** (12,9) | 580; 267 (580; 267) | +1,8 |

- **Limite: 500, 12,9°.** Entre 150 e 500 a lâmina estica no máximo 6% por fora. Abaixo de 150 (corda a vibrar) a função devolve 0.
- A corda não tem anéis entre o meio e as pontas: é o que a mantém reta. Os dedos levam `sec_corda` também para o lado, até ao entalhe.
- **Flecha isolada:** nada além dela tem peso em `sec_arma`. Encolhe para o entalhe, entre os dedos. Chaves como no design: 1 no
  4 e no 21, 0,001 no 22, e 0,001 nas ações em que está escondida. `matriz_flecha()` é o ponto do 22: entalhe (-40, -170, 1455), ponta
  (-40, -820, 1455).
- **Aljava:** a flecha do quadro 4 nasce sobre `matriz_flecha_na_aljava(5)`, a do meio, que na leve não existe (o lugar fica livre).

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Arco: altura; pega | 1250; 100, 28 × 30, tira em espiral | 1250 nas presas, 1267 com os topos; 106, 32,7 × 32,3 (couro sobre madeira de 25 × 20) |
| Lâminas | 30 × 20 a 14 × 11 | iguais; na leve 34 de largo (o design deixa ir a 34) |
| Entalhes; nós | dois cortes de 4; dois nós; uma falha de casca | cortes de ~3,5 de cada lado; a 214 e a -338; casca de 85 na de cima, nas costas |
| Corda | Ø 5, 150 da pega, meio de 80 | iguais; o reforço é cor e relevo |
| Flecha | 650, Ø 9, três penas 90 × 14, ponta 22 × 48 | iguais; entalhe aberto, 7 de fundo |
| Aljava | 460 × 95 × 60; seis flechas, 190 fora | 460 × 95 × 60, 104 na boca revirada; 170 a 196 fora |
| Pena | 150 × 22, duas falhas | 150 × 22; recortada, com verso |

## UV, atributos e pintura
- UV único de 0 a 1, sem sobreposição nem espelho. Em 1024 px: arco 2520 px/m, corda e flecha 1660, aljava 1820, pena 6620. A flecha e a
  corda usam só 5 a 7% do quadrado, por serem compridas: no atlas geral, gire-as ou corte a ilha.
- `rel` das penas = (mm do eixo, mm ao longo); as barbas a 35° saem de `_barbas`. Cores do `design.json`.

## Divergências e avisos
- **Pesos das lâminas até à ponta, não até 350:** com o pivô a 90, parar em 350 fazia um cotovelo de 13° na madeira ao puxar. Assim ela
  verga num arco só e a ponta cai no mesmo lugar. Para voltar: `MACIA`.
- **Pontas do arco na pose:** os alvos do design, (510, -135, 1599) e (-10, -445, 521), são a reta da pega, sem os 150 de recuo da corda. Com o
  recuo, as pontas caem em **(598, -32, 1535) e (72, -345, 445)**. Usei a pega, a direção e o meio da corda do design, que batem a menos de 5.
- **Pega no quadro 22 em x -61, não -56** (`matriz_arco_no_tiro`): a -56 a haste entrava 3 no couro da pega.
- **Leitura a 52°** (leve, ~18 mm por pixel): o arco lê inteiro como uma curva clara. A corda quase some, como o design prevê. Penas da
  flecha e da aljava leem como pontos claros. A pena de garça fica atrás e não se vê de frente.
- **Aberto de propósito:** entalhes, laços e base das penas.
- **Não conferido nesta etapa** (visto depois, em `animacao.md` e `revisao.md`): dedos na pega e na corda, corda contra a tira do antebraço e o peito, ponta de baixo do arco contra a saia ao andar,
  pena na ponta da trança (faltam o corpo, o cabelo e a roupa dela).
