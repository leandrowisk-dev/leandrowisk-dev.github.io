# Brás Carvalhal: cesto, correias, quatro cargas e pau de carvalho

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm; `s` = distância à ponta lisa do pau.
Regravar os avulsos: `python3 personagens/bras-carvalhal/props.py`. Folha: `... props.py folha`.

| Função | Osso | Triângulos cheia / leve | Teto do design | Materiais |
|---|---|---|---|---|
| `cesto` | `sec_cesto` | **904** / **140** | 1300 / 330 | `cesto`, `cesto__boca` |
| `correias` | túnica no ombro, `sec_cesto` da axila para trás | **332** / **110** | 400 / 120 | `couro` |
| `opc_raios` | `sec_cesto` | **288** / **50** | 500 / 130 | `carvalho` |
| `opc_cabos` | `sec_cesto` | **360** / **60** | 450 / 120 | `carvalho` |
| `opc_corda` | `sec_cesto` | **468** / **80** | 550 / 140 | `linho`, `carvalho` |
| `opc_tabuas` | `sec_cesto` | **76** / **20** | 250 / 80 | `carvalho` |
| `pau` | `sec_arma` | **218** / **60** | 400 / 110 | `carvalho` |

Avulsos: um `.glb` por linha em `props/`, e os `_leve`.

## Uso
```python
import props as PR
C = PR.matriz_cesto()                                      # pivô em (0, 140, 1300)
p["cesto"] = MO.de_prop(PR.cesto(versao), c, "sec_cesto", C, PR.pintor_cesto)
for n in ("opc_raios", "opc_cabos", "opc_corda", "opc_tabuas"):       # já nascem no lugar, com a mesma matriz
    p[n] = MO.de_prop(getattr(PR, n)(versao), c, "sec_cesto", C, PR.pintor_carga)
co = PR.correias(versao, caminhos=[esquerda, direita], normal=n)      # em mm, sobre a túnica já afundada 6
p["pau"] = MO.de_prop(PR.pau(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_pau)
PR.matriz_na_pose(), PR.matriz_na_tpose(palma)             # pau -> mundo
```

## Eixos e pegas
**Cesto e cargas:** origem = pivô `sec_cesto`, no meio da parede da frente; eixos do mundo; +Y para trás.
**Pau:** origem = eixo da haste na palma direita (s 250); +Z para o encaixe; +X de um dente do rasgo para o outro. Na pose, o rasgo vê-se de frente.
Pegas de todas as ações: direita s 250 (0), esquerda s 640 (z local 390), Ø 46, sem golpes de enxó.
**Correias:** sem pesos. A primeira da lista é a **esquerda** dele e leva o nó (`no_em` = fração do caminho). O caminho padrão é estimado: **o Modelador dá o verdadeiro**.

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Cesto | boca 340 × 270, base 290 × 230, 460 de alto, quinas de 40 | iguais (344 × 274 por fora do aro); barriga de 6 |
| Entrançado | seis tiras verticais de 34 por lado, nove fiadas de 40 | seis por lado, em malha; nove fiadas de 48, pintadas em xadrez |
| Aro; fundo falso | 26, dobrado e atado a vime; 70 abaixo | iguais; dezesseis laçadas em malha |
| Raios | cinco Ø 30, um de ponta quadrada, topo 1560 a 1740 | iguais |
| Cabos | três Ø 34 e maço de 130 × 90, topo 1540 a 1700 | iguais; punho cheio na ponta |
| Corda | rolo de 230 na boca e dois raios, topo 1580 a 1720 | iguais; o rolo monta no aro de trás |
| Tábuas | duas de 120 × 22, topo 1640 e 1700 | iguais |
| Pau | 1300, Ø 46; cabeça 62 × 62 em s 1140 a 1300; rasgo 24 × 70 | iguais, oitavado |

Medido, cheia e leve: nenhuma carga atravessa a parede do cesto; a mais avançada fica em y 173 e as varas em y 212 ou mais, com a cabeça à frente disso.
Nada passa de z 1740 nem de 184 para cada lado.

## UV e pintura
- UV único de 0 a 1 por peça, sem sobreposição. Em 1024 px: cesto 980 px/m, cargas 1770 a 2310, pau 1480, correias 3400.
- O pintor do cesto trabalha em mm à volta (`rel`: 24 tiras de 37) e fecha certo na emenda.
- A sombra das varas dentro da boca é pintada: não a perca ao juntar no atlas.

## Avisos
- **Fiadas de 48, não 40:** nove de 40 não enchem os 434 por baixo do aro. Mantive o número.
- **O rolo da corda** é menor do que a boca: em vez de pousar plano, está encostado, atrás no aro e à frente 60 abaixo.
- As varas são abertas em baixo, dentro do cesto. As duas pontas de tira levantadas só têm a face de fora.
- Falta conferir no corpo: 5 de folga nas costas, 40 à cabeça virada, dedos no pau.
