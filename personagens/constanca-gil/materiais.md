# Constança Gil: materiais

Um material opaco, uma face só, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde =
rugosidade, azul = metal). Atlas de 2048 na cheia e 512 na leve. A UV é a do modelo aprovado; depois da pintura só mudaram
vértices da gola (`comum/gola.py`), sem tocar UV nem mapas. Fotos em `materiais.png`, tiradas do `.glb` entregue; origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa final da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Metal | Cor mediana |
|---|---|---|---|---|---|---|
| `ruivo` (e avesso) | vestido, mangas, saia apanhada, remendo | sarja 2/2 com foto Caban | fio de 1,8 mm | 0,94 / 0,96 / 0,98 | 0 | #874E33 |
| `aveia` (e avesso) | saia de baixo, meias | tafetá de lã aberta com mescla | fio de 2,2 mm | 0,93 / 0,95 / 0,97 | 0 | #8B7A60 |
| `linho` | lenço, camisa, punhos, linha | tafetá irregular com foto Hessian | fio de 1,3 mm | 0,90 / 0,92 / 0,94 | 0 | #AA9E82 |
| `palha` | chapéu | trança em espiral, sombra entre as voltas | trança de 12 mm | 0,66 / 0,71 / 0,84 | 0 | #AE9051 |
| `palha__cana` | dedais | cana lisa, nó, três talhos de faca | fibra de ~1 mm | 0,41 / 0,45 / 0,85 | 0 | #C0AC7D |
| `couro` | sapatos, tiras, cinto | grão, vinco, quina clara, lustro irregular | grão de 0,6 a 2 mm | 0,54 / 0,65 / 0,83 | 0 | #644228 |
| `madeira` | cabo da foice | veio ao longo do cabo, escuro na pega | veio de 0,5 a 3 mm | 0,49 / 0,54 / 0,79 | 0 | #8B6A44 |
| `ferro` | corpo da foice | martelado | batida de 12 mm | 0,27 / 0,35 / 0,47 | 1,0 | #747579 |
| `ferro__fio` | fio | bisel polido | faixa interna da lâmina | 0,15 / 0,17 / 0,21 | 1,0 | #C7C8CA |
| `pele`, `olhos`, `cabelo` | rosto, mãos, cabelo | poro, corado, nó e unha; fio na direção da mecha | poro de ~1 mm | 0,59; 0,26; 0,71 | 0 | #A97B5E; íris #5A4632; #442B1D |

Densidade na cheia: rosto 0,76 ponto por mm, dedais 0,72, foice 0,63, mãos 0,55, vestido, lenço e chapéu 0,42, saia de baixo 0,28. Na leve, um ponto do mapa mede cerca de 5 mm.

## O que conta história
- Vestido desbotado de sol nos ombros e no alto das costas; dobra do rolo da manga puída.
- Pesponto cru na gola e em toda a barra apanhada; bainha dupla na saia de baixo.
- Remendo atrás com ponto em cruz da mesma linha do irmão.
- Poeira só na barra da saia, nas meias e nos sapatos; bico do sapato raspado.
- Cabo da foice escuro onde a mão fecha; corpo batido e escuro, fio claro.
- Rosto menos queimado que o do irmão (chapéu e lenço); antebraço e mão mais escuros que o rosto.

## Ruivo dos Gil
Alvo do design: #8F4A30, crista #9C5438, vale #5C2C1C. O mapa leva #8B5034, #9A5A3D e #592D1D: a lã rebate luz nela mesma e a
luz quente empurra o tom para o vermelho, então a cor pintada vai 3 graus para o castanho. No mesmo trecho da saia, a foto dava
#864A37 (matiz 15, saturação 0,59) e agora dá #87513B (matiz 17, saturação 0,56). A tintura pega desigual em manchas de 5 a 15 cm. O código é o mesmo nos dois irmãos (`la_ruiva`).

## A leve não é a cheia reduzida
É pintada de novo a 512, a partir da malha leve: sem trama nem poro, prega e raiz mais escuras, mecha e batida de martelo maiores,
pesponto mais largo, remendo com ponto em cruz pintado, íris maior e mais escura, metal com menos variação para não cintilar.
O pesponto da gola sai na leve: 10 mm são dois pontos do mapa e viravam um borrão claro. Ficou só o vinco da dobra.

## Tamanhos (KB)
| Arquivo | Antes das texturas | Final, com as sete ações |
|---|---|---|
| `constanca-gil.glb` | 2309 | 4243 |
| `constanca-gil.fbx` | 8847 | 7416 |
| `constanca-gil_mixamo.fbx` | 8827 | 3806 |
| `constanca-gil_leve.glb` | 476 | 1107 |
| `constanca-gil_leve.fbx` | 878 | 4201 |

O `_mixamo.fbx` é sem ações, 52 ossos.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    constanca-gil cheia   # campos por ponto e oclusão (uma vez por malha)
python3 personagens/camponeses/comum/materiais.py pintar  constanca-gil cheia   # grava as cinco imagens
python3 personagens/camponeses/comum/materiais.py aplicar constanca-gil cheia   # .glb, .fbx e _mixamo.fbx (se já há ações, só troca imagem)
python3 personagens/camponeses/comum/materiais.py trocar  <pasta de mapas> <arquivo .glb ou .fbx> ...
```
O mesmo com `leve`. `MAT_TRABALHO` muda a pasta de trabalho. Para mudar uma superfície: a receita está em `comum/pintura.py`; onde ela
vai e o que gastou, em `constanca-gil/materiais.py`. No código: `ligar(objeto, pasta, fbx=False)` e `trocar(pasta, [arquivos])`.
`trocar` mexe só nos bytes das imagens: malha, pesos e ações ficam iguais (ida e volta devolve o arquivo idêntico).

No Unity, use `_metal.png` (metal no RGB, lisura no alfa) com o `.fbx`; Godot e web leem o ORM do `.glb` direto.

## Limites
- Um fio de 1,8 mm ocupa menos de um ponto do mapa (0,42 ponto por mm): na cheia a sarja aparece como diagonal fina e irregular, não fio a fio.
- O metal depende do que há para refletir: em cena de fundo todo escuro ele escurece. As fotos usam contraluz larga, como painel.
