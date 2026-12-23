# Domingos Vasques: martelo, tenaz e ferradura

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm.
Regravar os avulsos: `python3 personagens/domingos-vasques/props.py` (~1 min). Folha: `... props.py folha`. Folgas: `... props.py folga`.

| Função | Osso | Triângulos cheia / leve (teto) | Materiais |
|---|---|---|---|
| `martelo` | `sec_arma` | **686** / **152** (700 / 170) | `madeira`, `ferro__martelo`, `ferro__face` |
| `tenaz` → [a, b] | `sec_tenaz`, `sec_tenaz_b` | **564 + 428 = 992** / **142 + 116 = 258** (1000 / 260) | `ferro__forja`, `ferro__atrito` |
| `ferradura` | `mixamorig:Spine2` ou os pesos do couro | **270** / **60** (300 / 60) | `ferro__ferradura` |

Avulsos: `props/<nome>.glb` e `props/<nome>_leve.glb`, sem esqueleto, com pintura provisória. Em `tenaz.glb` o nó `tenaz_b` é filho de
`tenaz`, com o pivô no rebite: gire-o em X para abrir.

## Uso
```python
import props as PR
p["martelo"] = MO.de_prop(PR.martelo(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_martelo)
p["tenaz"]   = MO.de_prop(PR.tenaz_a(versao), c, "sec_tenaz", b["sec_tenaz"].matrix_local, PR.pintor_tenaz)
p["tenaz_b"] = MO.de_prop(PR.tenaz_b(versao), c, "sec_tenaz_b", b["sec_tenaz_b"].matrix_local, PR.pintor_tenaz_b)
p["ferradura"] = MO.de_prop(PR.ferradura(versao, couro=3), c, "Spine2", mt, PR.pintor_ferradura)
PR.matriz_martelo_na_pose(); PR.matriz_tenaz_na_pose()        # prop -> mundo na pose parada
Ma, Mb = PR.abertura(16)                                      # matrizes locais de sec_tenaz e sec_tenaz_b
```

## Eixos e pegas
| Prop | Origem | Eixos | Osso na T-pose (cabeça, cauda, Z local) |
|---|---|---|---|
| Martelo | eixo do cabo na palma direita, a **70** do pé | +Z para a cabeça (centro em z 233); **-Y = face redonda**; +Y = cunha | `pal, pal + [.10, 0, 0], (0, -1, 0)`; raio 12,5 |
| Tenaz `a` | meio das duas hastes na palma esquerda, a **90** da ponta delas | +Z para a boca (ponta em z 390); **X = eixo do rebite**, em (0, 0, 250) | `pal, pal + [0, 0, -.10], (0, -1, 0)`; raio **37,6** |
| Tenaz `b` | centro do rebite | os mesmos eixos de `a` | `pal + [0, -.250, 0]`, cauda `+ [0, 0, -.10]`, `(0, -1, 0)` |
| Ferradura | centro da peça, na face de fora do couro | -Y para fora; +Z para cima; pontas para cima | — |

- **Metades:** `a` (polegar) tem a haste em -Y, encostada na palma, e a boca em +Y. `b` (dedos) é a mesma peça girada 180° em Z.
- **Abrir = girar `sec_tenaz_b` em +X local.** O descanso é **5°**: para θ, gire θ - 5 (16° = +11). Para o meio das hastes não sair da
  palma, `sec_tenaz` gira -(θ - 5)/2 em volta do rebite; `abertura(θ)` já devolve os dois.

## Tenaz de 0° a 16° (medido na malha, `props.py folga`)
| Ângulo | 0° | 2° | 3° | 5° | 8° | 11° | 14° | 16° |
|---|---|---|---|---|---|---|---|---|
| Boca, na ponta | 0,3 | 5,1 | 7,5 | 12,3 | 19,5 | 26,7 | 33,8 | 38,6 |
| Entre os eixos das hastes, na palma | 42,0 | 50,7 | 55,1 | 63,9 | 77,0 | 90,3 | 103,6 | 112,6 |
| Hastes por fora, na palma | 53,5 | 62,2 | 66,5 | 75,3 | 88,4 | 101,6 | 114,9 | 123,8 |
| Menor folga entre as metades | 0,3 | 0,6 | 0,6 | 0,6 | 0,6 | 0,6 | 0,6 | 0,6 |
| Triângulos que se cruzam | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

As metades nunca se cruzam, nas duas versões. A menor folga, 0,6, é a do rebite, onde uma desliza sobre a outra. Um cabo de Ø 33 cabe na
meia-cana a **14°**, como no design.

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Martelo: cabo | 32 × 25; 26 × 20 junto à cabeça | iguais; pé 33 × 26, esgarçado |
| Cabeça: ponta a ponta; altura; face; gume; parede do olho | 110; 35; Ø 34; 30 × 6; 6 | 110; 35; Ø 33 polida, com a beirada amassada até Ø 36; 30 × 6; 6 |
| Tenaz: total; boca; hastes; mordida | 480; 140; 340; 60 × 26 | iguais |
| Meia-cana | Ø 30 | raio 15, **atravessada**, 3,4 de fundo em cada metade, a 110 do rebite |
| Hastes; ponta; calombo; rebite | 16 × 12; Ø 10; Ø 13; Ø 20, 5 fora | iguais |
| Ferradura; ferro; furos | 80 × 70 × 6; 17; 6 | iguais; 12 nos talões e 15 na pinça gasta; cravos nos dois de cima, 2,2 para fora |

## UV, atributos e pintura
- UV único de 0 a 1 por malha, sem sobreposição nem espelho (cada metade da tenaz tem o seu). Em 1024 px: martelo 3511 px/m, tenaz 5607,
  ferradura 5035. No atlas de 2048, lados de **330, 210 + 210 e 230 px** deixam tudo entre 1130 e 1150 px/m.
- `loc` da tenaz = mm a partir do rebite, com ela fechada; `rel` da ferradura = mm ao longo do aro e mm da beirada de fora.
- Metálico: martelo 0,92; forja 0,90; ferradura 0,95; face, gume, boca e pega 1,0. Madeira e ferrugem, 0. Cores do `design.json`.
- **Metal:** só lê como metal com painel claro e vão escuro (`props_base.estudio`).

## Divergências e avisos
- **Martelo com 328 no total, e não 320:** centro da cabeça a 303, altura 35 e 8 de madeira acima não cabem em 320. Mantive o centro,
  que é o que a pose e o golpe usam.
- **Cravos da ferradura** saem até 5,2 atrás da face do couro (3 de couro, mais a dobra). Folga menor que isso até a camisa: use
  `cravos=False` ou diminua `couro`.
- Na leve: sem meia-cana funda, furos e cravos pintados, corpo da tenaz de quatro lados.
- **Arestas abertas** (martelo 48, tenaz 28, ferradura 14): topo do cabo dentro do olho, base do rebite e espiga do cravo, enterradas.
- **Não conferido:** dedos nas hastes. A 16° elas têm 124 por fora; se a mão não fechar, o ponto fraco é a mão, não a tenaz.
