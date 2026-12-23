# Constança Gil: foice, dedais e chapéu

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm.
Regravar os avulsos: `python3 personagens/constanca-gil/props.py` (~1 min). Folha: `... props.py folha`.

| Função | Osso | Triângulos cheia / leve (teto) | Materiais |
|---|---|---|---|
| `foice` | `sec_arma` | **1192** / **266** (1200 / 320) | `madeira`, `ferro`, `ferro__fio` |
| `dedais` | falange 2 de cada dedo | **340** na mão, 328 avulso / **48** (240 / 48) | `palha__cana`, `linho` |
| `chapeu` | `mixamorig:Head` | **1406** / **322** (1500 / 360) | `palha`, `linho` |

**Os dedais passam 100 do teto e o chapéu devolve 94:** com 240 o canudo ficava de 8 lados, visível no close. A soma dos três é 2938,
contra 2940 do design.

## Uso
```python
import props
ob = props.foice("cheia", m); props.posicionar(ob, arm, "sec_arma")
props.matriz_na_pose()                             # foice -> mundo na pose parada
dd = props.dedais_na_mao("cheia", corpo, arm, m)   # no DESCANSO: mede os dedos, monta, pesa e prende
ch = props.chapeu("cheia", m, cordao=pontos)       # pontos em mm no referencial do chapéu; sem eles, o rosto do design
props.posicionar(ch, arm, "mixamorig:Head", mt)
```
- **Foice:** origem = eixo do cabo no centro da palma direita (62 do fim). +Z para a lâmina, **-Y para onde o fio aponta na base**,
  lâmina num plano 35 para **-X** (embaixo da mão), +X = face dos três talhos.
- **Dedal:** origem = boca de trás, +Z para a ponta do dedo, +X = costas da mão, -Y = polegar. Grupos de vértices já com o nome dos
  ossos; o cordão segue o dedo junto ao canudo e `LeftHand` no resto.
- **Chapéu:** origem = centro da copa no plano da aba, +Z para cima, -Y frente. Avulso: `chapeu(..., com_cordao=False)`.

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Foice: total; cabo | 430; 125, oval 32 × 28 | 430,5; 125, 32 × 28 na barriga, lábio 33 × 29, 25 × 24 na virola |
| Virola; pescoço | 14 × Ø 27; 35 | iguais |
| Lâmina: arco, corda, fundo, volta para trás | 400, 285, 135, 30 | 399, 286, 136, 30 (pela meia largura) |
| Larguras; espessura | 26, 32, 8; 3,5 a 1 | iguais; 4,3 na nervura, 2,5 na beirada das costas, fio em aresta |
| Dedais: comprimento; diâmetro; parede | 62/58/48; 23/22/19; 2 | iguais, bocas cortadas a faca com até 1,8 de inclinação |
| Chapéu: aba; copa; queda; ondulação | Ø 320; 165 × 70; 12° na frente; 6 | Ø 336 (±2, com o fim da trança recuado 5); oval 170 × 196 × 70 (162 × 188 por dentro); 12°; 5,6 |

## UV, atributos e pintura
- UV único de 0 a 1 por prop, sem sobreposição nem espelho. Densidade em 1024 px: foice 4140 px/m, dedais 5250, chapéu 1720.
  No atlas de 2048, lados de **410, 205 e 680 px** deixam os três entre 1050 e 1650 px/m. O avesso do chapéu tem 60% da densidade
  e o fundo da copa 40%, porque a cabeça tapa.
- `zona`, `loc` e `rel` como no Estêvão. `rel` na lâmina = mm da base e mm das costas ao fio; na palha = ângulo e mm do centro.
- `pintor_foice`, `pintor_dedais`, `pintor_chapeu` são a receita por texel. A trança em espiral e o dente de 1,2 estão só no relevo.
  Metálico 1,0 na lâmina e no fio, 0,95 na virola. Precisa de painel claro e vão escuro para ler como metal.

## Conferido no corpo do design (T-pose, sem roupa)
- **Dedais:** folga do dedo ao canudo de -0,5 (médio), 0,2 (anelar) e 0,2 (mínimo). O negativo entra na parede de cana, não aparece.
- **Chapéu:** enfiado 48 mm no lenço, origem em (0, -43, 1585), topo em z 1655, borda da copa logo acima da dobra da testa.

## Divergências e avisos
- **Copa aumentada na rodada 2 (Modelador, a pedido do Diretor):** com 165 ela só descia 33 e parecia pousada na cabeça. Agora é
  oval 170 × 196 por fora e a aba tem 336. Desenho, trança, queda e número de triângulos não mudaram.
- **Pose da foice:** os três alvos do design (palma, curva, ponta) não cabem numa foice com estas medidas. `matriz_na_pose` acerta a
  palma; a curva erra 33 e a ponta 70. O plano sai a **10° do chão, e não a 35°**. De cima (52°) o arco aparece bem assim.
- Na leve: sem cordão dos dedais, boca do canudo pintada, talhos em pintura.
- **Não conferido:** dedos fechados no cabo da foice e dedais com a mão posada. Dependem do Modelador.
