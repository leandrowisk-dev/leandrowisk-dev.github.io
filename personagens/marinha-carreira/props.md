# Marinha Carreira: canudo de recados, correia e faca de mato

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm.
Regravar os avulsos: `python3 personagens/marinha-carreira/props.py`. Folha: `... props.py folha`.

| Função | Osso | Triângulos cheia / leve | Teto do design | Materiais |
|---|---|---|---|---|
| `canudo` | `mixamorig:Spine2` | **458** / **52** | 700 / 200, com a correia | `cana`, `couro` |
| `correia` | pesos da capinha | **154** / **58** | (soma: 612 / 110) | `couro` |
| `faca` | `sec_arma` | **309** / **49** | 350 / 90 | `ferro`, `couro` |

Avulsos: `props/canudo.glb`, `props/correia.glb`, `props/faca.glb` e os `_leve`.

## Uso
```python
import props as PR
p["canudo"] = MO.de_prop(PR.canudo(versao), c, "mixamorig:Spine2", PR.matriz_canudo(), PR.pintor_canudo)
co = PR.correia(versao, caminho=linha, normal=n)           # linha: pontos em mm sobre a capinha já afundada 5; n(p) = para fora do pano
p["faca"] = MO.de_prop(PR.faca(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_faca)
PR.matriz_na_pose(), PR.matriz_na_tpose(palma)             # faca -> mundo
```

## Eixos e pegas
**Canudo:** origem = o meio; +Z para a ponta de cima, a do lacre; +X para longe das costas. `matriz_canudo()` põe as pontas em (-160, 185, 956) e (200, 185, 1384).
**Faca:** origem = centro da palma, a meio do cabo; +Z para a ponta, a 270; **-Y = o fio**; +X = face esquerda da lâmina. Pega única, na direita, Ø 27 × 30.
Na pose parada, `matriz_na_pose()` vira o fio para o chão.

**Correia:** sem osso e **sem pesos**: copie os da capinha, ponto a ponto. O caminho padrão é estimado, só para a folha: **o Modelador dá o verdadeiro**.

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Canudo | 560 × Ø 66, tampas de 60, dois nós | iguais; nós em z -118 e 74 a contar do meio |
| Tampa de cima | atada e lacrada | franzida, duas voltas de cordel, lacre com a marca de um polegar |
| Riscos de unha | — | nove, a meio da cana, do lado de fora |
| Correia | 24 | 24 × 3 |
| Faca | 340; lâmina 210 × 46 × 4; cabo 130, Ø 28 | iguais; dorso de 4, bisel de 15, fio de 5 comido 3 a meio |

## UV e pintura
- UV único de 0 a 1 por peça, sem sobreposição. Em 1024 px: canudo 2430 px/m, correia 2920, faca 4700.
- **O que faz a lâmina ler como metal** é o contraste: corpo com a casca escura da forja, bisel claro e liso (0,30) com risco de pedra, fio a 0,24. Se tudo ficar a meio cinza, volta a parecer plástico.
- A cana é a única coisa lustrosa (0,42). `lacre` é pintado dentro de `couro`.

## Avisos
- O cordão da faca cai para o lado do fio, que é o chão na pose parada e na corrida. Está rígido, sem osso.
- Na leve saem o cordão, o lacre e o cordel em malha; as tampas são degraus da cana.
- Falta conferir no corpo: canudo contra trança e capinha, dedos no cabo.
