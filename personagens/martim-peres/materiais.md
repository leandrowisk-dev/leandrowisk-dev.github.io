# Martim Peres: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade,
azul = metal, sempre 0 nele). Atlas de 2048 na cheia e 512 na leve. Malha, UV e pesos são os do modelo aprovado: conferidos vértice a
vértice, diferença 0. Fotos em `materiais.png` (pose parada, com os mesmos mapas do `.glb`); origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa final da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| `barro` | túnica, mangas | sarja barata e rala: o fio manda, meada que varia de tom, lugar gasto com a urdidura à vista | fio de 1,9 mm | 0,93 / 0,95 / 0,97 | #876B4D; ombro #94795A |
| `barro__avesso` | avesso da barra e da manga | o mesmo pano, na sombra | fio de 1,9 mm | 0,96 | #3E2E1F |
| `burel` | calça; fita do chapéu | tafetá aberto de lã cinza com mescla; joelheira lisa | fio de 2,6 mm | 0,95; joelho 0,87 | #605A4F |
| `linho` | gola e punhos | tafetá irregular com foto Hessian; punho encardido | fio de 1,3 mm | 0,93 | #998D72 |
| `palha` | chapéu | trança em espiral, copa manchada, aba clara de sol e escura onde a mão pega | volta de 12 mm | 0,59 / 0,64 / 0,76 | #A2864D |
| `madeira` | cabo do forcado, argola | galho: pega amarela e lisa, resto prateado de chuva | veio de 0,4 a 3 mm | 0,44 / 0,55 / 0,77 | #846845 |
| `madeira__dentes` | forquilha e dentes | veio que abre em três, polido por cima, ponta queimada | idem | 0,47 / 0,69 / 0,82 | #A59171 |
| `couro` | cinto, sapatos | grão, quina clara, ponta nova do cinto; barro seco na gáspea | grão de 0,6 a 2 mm | 0,54 / 0,72 / 0,93 | #705134 |
| `fita` | fita da Aldonça | seda gasta: canelado, ourela, brilho atravessado | canelado de 1,1 mm | 0,37 / 0,45 / 0,50 | #BE8770 |
| `pele`, `olhos`, `cabelo` | rosto, mãos, tornozelos; cabelo | poro, sol por igual, barba de quatro dias em pontos; fio liso | poro de ~1 mm | 0,59; 0,26; 0,67 | #A67659; #473A2D |

Densidade na cheia: rosto 1,4 ponto por mm, fita 1,1, mãos 1,0, forcado 0,9, túnica e chapéu 0,7, calça 0,5. Na leve, um ponto mede 4 a 8 mm.

## O que conta história
- **Não é o burel da Maria:** o dela é ocre, feltro, sem fio à vista; este é castanho cinzento, ralo, com a sarja e as meadas aparecendo.
- **Sol de cima:** ombros, alto dos braços e copa do chapéu desbotados; o fundo das rugas guarda a cor velha.
- **Barra:** fio aberto em dentes desiguais, poeira nos 150 mm de baixo, respingo de terra e palhinhas presas. Na calça, o mesmo mais fraco.
- **Chapéu:** mais velho e mais largo que o da Constança; as voltas da trança se leem a 52°, a aba comida tem palha partida e escura.
- **Rosto:** sol por igual do nariz para baixo, testa mais clara sob a aba. A mancha escura saiu; a sombra da aba fica por conta da luz da cena.
- **Fita:** o único pano que brilha, mais vermelha e mais limpa que tudo em volta.

## Diferenças do design
- Barro 3% mais frio que #8F6B47 e ombro mais claro (#A9906F em vez de #9E805E), para afastar da Maria.
- Fita mais funda que #C79A83 (#C27A60 na base): na cor do design ela sumia contra a pele do pulso.
- A palha presa na barra foi pedido da direção; o design não previa.

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem fio, poro nem palhinha (viraria ponto claro); manchas maiores; barba como tom; ourela e
pesponto mais largos; ponta queimada dos dentes reforçada; voltas da trança em faixas mais largas.

## Tamanhos (KB)
| Arquivo | Antes | Com o material final |
|---|---|---|
| `martim-peres.glb` | 2214 | 3386 |
| `martim-peres.fbx` | 7166 | 3344 |
| `martim-peres_mixamo.fbx` | 7150 | 3328 |
| `martim-peres_leve.glb` | 428 | 509 |
| `martim-peres_leve.fbx` | 712 | 522 |

Ainda sem as ações, que somam o seu próprio peso.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    martim-peres cheia   # campos por ponto e oclusão (uma vez por malha)
python3 personagens/camponeses/comum/materiais.py pintar  martim-peres cheia   # grava as cinco imagens
python3 personagens/camponeses/comum/materiais.py aplicar martim-peres cheia   # .glb, .fbx e _mixamo.fbx (se já há ações, só troca imagem)
python3 personagens/camponeses/comum/materiais.py trocar  <pasta de mapas> <arquivo .glb ou .fbx> ...
```
O mesmo com `leve`. `MAT_TRABALHO` muda a pasta de trabalho. Onde cada coisa vai: `martim-peres/materiais.py`. As receitas novas de
`comum/pintura.py` servem aos outros: `la_rala`, `palhinhas`, `barba_rala`, `boca_entreaberta`.
No Unity, use `_metal.png` (metal no RGB, lisura no alfa) com o `.fbx`; Godot e web leem o ORM do `.glb` direto.

## Limites
- **Canto de fora dos olhos (malha):** a pálpebra abre demais e deixa um vão sem luz. Pintei o globo cor de pele ali; em render com raios
  (Cycles) ainda se vê um risco escuro de ~3 mm. Some fechando a pálpebra nesse canto.
- Na leve, a sobrancelha se parte em duas pela malha; de perto lê-se irregular.
