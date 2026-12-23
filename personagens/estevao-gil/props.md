# Estêvão Gil: machado, cunha e fivela

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm.
Regravar os avulsos: `python3 personagens/estevao-gil/props.py` (~1 min). Folha: `... props.py folha`.

| Função | Osso | Triângulos cheia / leve (teto) | Materiais |
|---|---|---|---|
| `machado` | `sec_arma` | **1076** / **248** (1400 / 370) | `madeira`, `ferro__olho`, `ferro__aco`, `ferro__fio` |
| `cunha` (com a tira) | `sec_cunha` | **258** / **42** (260 / 50) | `madeira__carvalho`, `couro` |
| `fivela` | `mixamorig:Hips` | **252** / **54** (dentro dos 600 / 110 do cinto) | `ferro` |

Avulsos: `props/<nome>.glb` e `props/<nome>_leve.glb`, origem na pega, sem esqueleto, com pintura provisória.
Reuso na engine: prenda no osso com matriz identidade; para largar no chão, solte o objeto.

## Uso
```python
import props
ob = props.machado("cheia", m)              # m = {nome: material}; o que faltar nasce provisório
props.posicionar(ob, arm, "sec_arma")       # peso 100%, no descanso; mt = matriz, se o osso não tiver os eixos do prop
props.matriz_na_pose()                      # machado -> mundo na pose parada
props.pega("ataque_no_acerto", "direita")   # centro da palma (m), sobre o eixo curvo; ver PEGAS e PEGAS_LOCAL
props.cunha("cheia", m, cinto=(38, 4))      # altura e espessura por onde a tira passa
```
- **Machado:** origem = eixo do cabo no centro da palma direita parada (610 do pé). +Z para a cabeça, **-Y para o fio**,
  +X = face dos três talhos, virada para cima na pose. Pegas do pé: parado 110 e 610; andar 130 e 600; acerto 110 e 230.
- **Cunha:** origem = pivô do `sec_cunha`. Borda de baixo do cinto em z -4, face de fora do cinto em y 0. -Z para a ponta,
  -Y para fora do corpo. Topo a -45, ponta a -195, como no design (955 e 805).
- **Fivela:** origem = centro da argola, na face de fora do cinto. -Y para fora, pino apontando para +X.

## Medidas na malha cheia
| Machado | Design | Malha |
|---|---|---|
| Total; talão ao fio | 840; 205 | 840,8; 205,5 |
| Altura no pescoço; no fio | 62; 118 | 62; 116,4 (as duas pontas do fio estão gastas) |
| Barba | 30 | 30 abaixo das orelhas (44 abaixo do olho); a ponta de cima sobe 12 |
| Espessura no olho, meio, bisel | 38, 16, 4 | 38, 16, 4, com até 0,7 de forja para cada lado |
| Orelhas; aço; bisel; flecha do fio | 14; 48; 15; 9 | iguais; a solda anda ±3 e tem 0,8 de degrau |
| Cabo: pega, pé, olho; curva | 38 × 30, 44 × 36, 52 × 30; 14 | iguais; 14 para trás, a um terço do cabo |

Talão de 34 × 45 com beirada amassada 1,5 a 2,9 para fora. Dentes no fio: 1,9 e 1,3. Cunha 150 × 55 × 38, ponta 3 a 4,6.
Fivela Ø 46, arame 6, com a emenda da forja mais grossa.

## UV, atributos e pintura
- UV único de 0 a 1 por prop, sem sobreposição nem espelho. Densidade em 1024 px: machado 2140 px/m, cunha 5110, fivela 16 000.
  No atlas de 2048, lados de **710, 256 e 64 px** deixam os três entre 1000 e 1500 px/m (`props_base.no_atlas(ob, x, y, lado, 2048)`).
- `zona` (face; ver `ZONAS`), `loc` (vértice, mm no referencial do prop, não muda ao posicionar) e `rel` (canto; no ferro, u e s).
- `pintor_machado`, `pintor_cunha`, `pintor_fivela` são a receita por texel (cor, rugosidade, metálico, relevo em mm) e podem ser
  chamados no atlas final com `props_base.campos`. Metálico: olho 0,92; aço, fio e fivela 1,0. Cores do `design.json`.
- **Metal:** só lê como metal com painel claro e vão escuro (`props_base.estudio`). O bisel é levemente abaulado para a luz correr nele.

## Divergências e avisos
- **Cabo e olho não fecham na vida real:** "entra por cima" pede que o pé passe no olho, e o pé tem 36 de largura contra 30.
  Mantive as medidas do design; ninguém vê. Para ficar exato, pé de 44 × 30.
- **Parede do olho:** 6 na frente e atrás, 4 nos lados. Com 6 nos lados a cabeça teria 42, e não os 38 do design.
- **Cunha e velo:** a tira sai do cinto para a frente (o meio da cunha fica 14 à frente do cinto). Se o velo estufar mais que isso
  abaixo do cinto, avance o osso; não gire a cunha.
- Na leve: talhos, dentes, degrau da solda e o nó viram pintura ou somem; a tira é um corpo só.
- **Não conferido:** dedos fechados no cabo. Depende da mão posada do Modelador.
