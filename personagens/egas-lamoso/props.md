# Egas Lamoso: balança romana e corrente de ofício

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm; `s` = distância à ponta de ferro.
Regravar os avulsos: `python3 personagens/egas-lamoso/props.py`. Folha: `... props.py folha`. Pedra contra a haste: `... props.py folgas`.

> ## ANIMADOR: leia isto antes de mexer na pedra
> 1. **Pivô da pedra a 131, não a 170.** `sec_pedra_2` fica **131 mm** abaixo de `sec_pedra_1`: é onde a argola encosta no último elo. (O 170 do design é o comprimento da corrente, não a distância entre pivôs.)
> 2. **Nunca ponha a pedra a prumo à mão: use `PR.pendurar_livre(vara_no_mundo)`.** Com a cabeça da vara tombada para trás do braço, a prumo ela entra 20 a 23 na haste. A função devolve as
>    matrizes locais de `sec_pedra_1` e `sec_pedra_2` com o menor desvio que a encosta sem atravessar.
>
> Pormenores em "Pedra: o que o Animador precisa saber".

| Função | Osso | Triângulos cheia / leve | Teto do design | Materiais |
|---|---|---|---|---|
| `vara` (haste, riscas, ferragem, braço, olhal) | `sec_arma` | **762** / **96** | 800 / 200 | `madeira`, `ferro` |
| `corrente_curta` | `sec_pedra_1` | **500** / **120** | 500 / 120 | `ferro` |
| `pedra` (com cinta, cravos e argola) | `sec_pedra_2` | **802** / **164** | 800 / 200 | `pedra`, `pedra__raspada`, `ferro` |
| `corrente_de_oficio` (com a medalha) | pesos da garnacha, arco da frente em `sec_medalha` | **1804** / **390** | 1900 / 480 | `estanho` |
| **total** | | **3868** / **770** | 4000 / 1000 | |

Avulsos: `props/balanca.glb` (pedra filha da corrente, corrente filha da vara, na pose parada), `props/corrente_de_oficio.glb` e os `_leve`.

## Uso
```python
import props as PR
A = b["sec_arma"].matrix_local; E, P = PR.pendurar(A)      # a prumo no descanso
p["vara"] = MO.de_prop(PR.vara(versao), c, "sec_arma", A, PR.pintor_vara)
p["corrente_curta"] = MO.de_prop(PR.corrente_curta(versao), c, "sec_pedra_1", A @ E, PR.pintor_corrente_curta)
p["pedra"] = MO.de_prop(PR.pedra(versao), c, "sec_pedra_2", A @ E @ P, PR.pintor_pedra)
of = PR.corrente_de_oficio(versao, caminho=linha, normal=n, medalha_em=(0, y, 1250))   # caminho aberto por cima do pano, em mm
PR.matriz_na_pose(), PR.matriz_na_tpose()                  # vara -> mundo
PR.pendurar_livre(vara_no_mundo, para=(0, 0, -1))          # (matriz local de sec_pedra_1, de sec_pedra_2, graus de desvio)
```

## Eixos e pegas
**Vara:** origem = eixo da haste no centro da palma **direita** parada (s 1150); +Z para a cabeça de ferro; **+Y para onde sai o braço** (a frente
dele na pose parada); +X para cima na T-pose. **Corrente:** pivô em (0, 150, 780) da vara, na garganta do braço; -Z desce. **Pedra:** pivô 131
abaixo, onde a argola encosta no último elo. Pega: 44 entre faces, quinas comidas.

| Pega | Direita, s (z local) | Esquerda, s (z local) |
|---|---|---|
| parada, andar, correr, `order` | 1150 (0) | |
| estocada | 900 (-250) | 400 (-750) |
| varrida | 1250 (100) | 850 (-300) |
| `alert` | 1200 (50) | |
| `call_group` | 1400 (250) | 800 (-350) |

## Pedra: o que o Animador precisa saber
- **A prumo com a cabeça tombada para trás do braço, a pedra entra 20 a 23 na haste.** Aí, em vez de atravessar, ela encosta: use
  `pendurar_livre`, que desvia a corrente o mínimo (12° a 33°) e deixa 4 ou mais de vão.
- Com a cabeça tombada para o lado do braço ou de lado, de 0 a 120°, nunca toca. A direito, sobram **24** até à cinta.
- A corrente tem **um osso só**: dobra em `sec_pedra_1` e na argola, não elo a elo. O primeiro elo corre à volta do braço.
- Balanço do design: período de 29 quadros; pedra até 40° da corrente.

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Haste | 2050, oitavada, 44 entre faces | iguais, quina de 2 a 6, mais comida onde as mãos correm |
| Riscas | oito de 40, finas de 6 a cada 40 | iguais, embutidas: metal, fio escuro à volta e relevo pintados |
| Ponta; cabeça; braço | s 0 a 190; 1860 a 2050; 150 em s 1930 | iguais, com luva de reforço, cravos, garganta e cabeça no braço, olhal atrás |
| Corrente curta | cinco elos 40 × 24, arame 6, 170 | elos iguais; 131 entre pivôs |
| Pedra | Ø 190 × 130, fundo Ø 110, centro a 235 | iguais; talhada à mão, uma lasca; fundo chato, mais claro, com riscos paralelos de escopro a cada 9 |
| Cinta; cravos | 34 × 5; três Ø 14 | iguais, emenda caldeada atrás |
| Corrente de ofício | 15 elos 74 × 44 × 5, argolas Ø 18, medalha Ø 100 × 6 | iguais se o caminho tiver cerca de 1250; mais curto, o elo encolhe |

## Corrente de ofício
- Cada elo é rígido. O atributo de vértice **`elo`** diz a peça (0 a 14 elos, 20 a 35 argolas, 99 medalha) e `ob["centros"]` onde ela assenta:
  copie **um peso só** por peça, senão o estanho entorta como pano.
- `normal(p)` = para fora do pano; sem ela, a peça foge do eixo do tronco.
- Medalha: balança de dois pratos em relevo pintado, sem letra e sem escudo; polida do lado do polegar.

## UV e pintura
- UV único de 0 a 1 por peça, sem sobreposição. Em 1024 px: vara 1400 px/m, corrente curta 10 600, pedra 1600, corrente de ofício 2000.
- A risca é `madeira` na malha: o pintor da vara devolve o metal dela. Quem usar material por peça, sem atlas, perde o estanho.
- O avulso pinta as três peças uma a uma: os materiais levam o nome da peça no fim (`ferro_vara`).

## Divergências e avisos
- **Pivô da pedra a 131 do primeiro, não 170:** 170 é o comprimento da corrente; a argola roda onde encosta no elo. Com 170 soltava-se.
- **Vão de 24 e não 33:** os 33 contam da pedra nua; a cinta e os cravos comem o resto.
- **O caminho padrão da corrente de ofício é estimado** e sai sem pesos: o Modelador passa o que assentar na garnacha.
- Arestas abertas: ferragem por dentro da madeira, base dos elos chatos, pé da argola.
- Falta conferir no corpo: dedos na haste, mão esquerda no elo, corrente no pano. O modelo ainda não existia.
