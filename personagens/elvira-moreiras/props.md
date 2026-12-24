# Elvira Moreiras: rodilha e vassoura de giesta

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm; `s` = distância à ponta do cabo.
Regravar os avulsos: `python3 personagens/elvira-moreiras/props.py`. Folha: `... props.py folha`.

| Função | Osso | Triângulos cheia / leve | Teto do design | Materiais |
|---|---|---|---|---|
| `rodilha` | `sec_rodilha` | **680** / **172** | 700 / 190 | `linho`, `lenco__fundo` |
| `vassoura` | `sec_arma` | **1576** / **151** | 1600 / 400 | `giesta`, `madeira` |

Avulsos: `props/rodilha.glb`, `props/vassoura.glb` e os `_leve`.

## Uso
```python
import props as PR
p["rodilha"] = MO.de_prop(PR.rodilha(versao, fundo_z=14), c, "sec_rodilha", PR.matriz_rodilha((0, 0, 1558)), PR.pintor_rodilha)
p["vassoura"] = MO.de_prop(PR.vassoura(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_vassoura)
PR.matriz_na_pose(), PR.matriz_na_tpose(palma)             # vassoura -> mundo
```

## Eixos e pegas
**Rodilha:** origem = pivô `sec_rodilha`, no meio da base; eixos do mundo. Tem disco escuro por cima e por baixo: lê-se também caída, dos dois lados.
**Vassoura:** origem = eixo do cabo na palma direita parada (s 470); +Z para o molho; +X = face larga do leque, para o inimigo na pose.

| Pega | Esquerda, s (z local) | Direita, s (z local) |
|---|---|---|
| parada | 190 (-280) | 470 (0) |
| andar, correr | | 700 (230) |
| `attack` | 120 (-350) | 560 (90) |
| `alert` | | 620 (150) |

Ø 30 em todas. O cabo ondula 6 para cada lado em Y (`eixo(s)`): na palma esquerda o desvio é de 6.

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Rodilha | Ø 250, buraco 122, rolo 64, cinco voltas | 254 × 247, rolo 63; cinco voltas de dois gomos; ponta de 30 atrás, à esquerda dela |
| Cabo | Ø 30, curva de 12 | iguais; nós aparados, restos de casca, pegas claras e lisas |
| Atado | três voltas de vime de 14 em s 980 a 1060 | três voltas de 22, em malha |
| Molho | 90 a 380 de largo, 120 de grosso, 14 tufos, três tortos | 90 a 396, 126 de grosso; 16 tufos de seis bicos (dois a mais, à frente, no vão que os tortos das beiras deixavam) e 26 hastes soltas |

**O molho está gasto a direito pelo chão da pose parada.** Do lado -Y (o de fora, à direita dela) acaba até 70 antes; do outro chega a 1500. Com `matriz_na_pose()`, o ponto mais
baixo fica a z 4 e o lado gasto assenta todo; o outro fica no ar. Se a pose mudar de inclinação, ajuste `_gasto`.

## UV e pintura
- UV único de 0 a 1 por peça, sem sobreposição. Em 1024 px: rodilha 2340 px/m, vassoura 710.
- A pintura da rodilha segue a torção por `rel` = (volta da seção, volta do anel).
- Os tufos separam-se por sombra nos flancos: não a perca no atlas.
- Giesta sempre castanha seca, nunca verde.

## Avisos
- **O alto do lenço tem de ficar abaixo de `fundo_z`** (14 acima da base, no meio do anel); se a cabeça subir mais, passe um valor maior.
- Voltas de vime de 22 em vez de 14: três de 14 não enchem os 80 do atado.
- Na leve, o molho é um volume só com oito bicos, sem hastes soltas; o atado é uma peça.
- Falta conferir no corpo: assento da rodilha no lenço, dedos no cabo.
