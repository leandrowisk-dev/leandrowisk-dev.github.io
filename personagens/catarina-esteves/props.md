# Catarina Esteves: batedor de roupa e cordel de sete nós

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm.
Regravar os avulsos: `python3 personagens/catarina-esteves/props.py` (~1 min). Folha: `... props.py folha`.

| Função | Osso | Triângulos cheia / leve (teto) | Material |
|---|---|---|---|
| `batedor` | `sec_arma` | **884** / **204** (900 / 240) | `madeira` |
| `cordel` | `sec_cordel` | **610** / **120** (620 / 130) | `linho__cordel` |

Avulsos: `props/<nome>.glb` e `props/<nome>_leve.glb`, sem esqueleto, com pintura provisória. Nenhum metal.

## Uso
```python
import props as PR
p["batedor"] = MO.de_prop(PR.batedor(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_batedor)
p["cordel"]  = MO.de_prop(PR.cordel(versao), c, "sec_cordel", np.array(PR.matriz_cordel()), PR.pintor_cordel)
PR.matriz_na_pose()                          # batedor -> mundo na pose parada
PR.pega("parada", "esquerda")                # palma no referencial do prop, em metros
```

## Eixos e pegas
| Prop | Origem | Eixos |
|---|---|---|
| Batedor | eixo do cabo na palma **direita**, a **195** do pé | +Z para a pá; **-Y = face de bater**; +Y = costas, com a nervura |
| Cordel | laçada na faixa, pivô (125, -165, 905) | pende em -Z; -Y para fora da saia |

- Palma **esquerda** em `(0, 0, -125)`; as mãos não correm. Cabo Ø 34 na pega esquerda, 32 a 33 na direita, 37 no pé.
- `matriz_na_pose()` acerta as duas palmas e o pé sem erro; a pá e a ponta ficam a até 3 dos alvos. A face olha para baixo e para a
  esquerda dela (0,57; -0,02; -0,82), e as costas da pá ficam a 34,5° do horizontal, para a câmera.
- **O cordel pende reto.** `sec_cordel` gira a peça toda; não há osso no meio dele. O nó mais grosso avança 10 para trás do eixo.

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Total; pá; ombro | 600; s 270 a 600; s 240 a 285 | 600; igual; s 238 a 312, em curva nos dois sentidos |
| Largura junto ao cabo / na ponta | 118 / 130 | 118 / 129, antes das mossas |
| Espessura no meio / na borda | 30 / 20 | 29,5 com a nervura / 11 na quina viva, 20 a 4 da borda |
| Cantos | raio 25 | 25 e 31: um deles perdeu uma lasca |
| Racha | 80 | 80, **aberta de lado a lado**, 3 de largura na ponta |
| Mossas | 4 | 4, de 2,6 a 5,2 de fundo, com vértice próprio (aparecem na silhueta) |
| Cordel; nós | 380, Ø 4; 11, 16, 9, 20, 13, 10, 18 | iguais; laçada 27 acima do pivô |

## UV e pintura
- UV único de 0 a 1, sem sobreposição nem espelho. Em 1024 px: batedor 2136 px/m, cordel 8200. No atlas de 2048, ~540 px para o batedor
  e ~140 para o cordel deixam os dois em ~1130 px/m.
- `loc` = mm no referencial do prop. `rel` do cordel = (perímetro, comprimento), para a torção acompanhar o fio.
- **Veio levantado:** o duro 0,8 para fora, o mole 0,4 para dentro; no cabo e no centro da face o relevo morre e a rugosidade cai a
  0,42 e 0,55. Ponta e bordas encharcadas, com a linha onde secou. Cores do `design.json`.
- Nos três nós pequenos, e em todos na leve, o cruzamento do fio é cor, não malha.

## Divergências e avisos
- **Ombro 27 mais comprido** que no design: em 45, com esta malha, a curva lia como um corte reto.
- **Leitura a 52°** (leve, ~18 mm por pixel): o batedor lê inteiro, é a peça mais clara dela. O cordel é uma linha pontilhada; os nós
  separam-se só no enquadramento próximo (~11 mm por pixel).
- **Arestas abertas** no cordel (90): pontas de fio enterradas nos nós.
- **Não conferido:** dedos no cabo, cordel sobre a saia e a faixa (faltam o corpo e a roupa dela).
