# Maria Afonso: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade,
azul = metal, sempre 0 nela). Atlas de 2048 na cheia e 512 na leve. Malha, UV e pesos são os do modelo aprovado: conferidos vértice a
vértice, diferença 0. Fotos em `materiais.png` (pose parada, com os mesmos mapas do `.glb`); origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa final da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| `farinha` | avental, beirada, remendo | linho cru encorpado, amassado, lavagem desigual; farinha em pó | fio de 1,5 mm (remendo 1,9) | 0,91 / 0,93 / 0,96 | #CFC1A4; remendo #BAAA87 |
| `farinha__avesso` | avesso do avental | o mesmo pano, na sombra | fio de 1,5 mm | 0,95 | #847963 |
| `codea` | vestido, gola, mangas | burel: lã batida, trama sumida sob o pelo, bolinha de uso; prega de crista clara e fundo escuro | fio de 2 mm, bolinha de 9 mm | 0,95 / 0,96 / 0,98 | #9B6F41 |
| `codea__avesso` | avesso da saia | o mesmo pano, escuro | fio de 2 mm | 0,97 | #452D19 |
| `linho` | lenço, barra, nó, pontas | linho fino, liso e mais frio que o avental | fio de 0,9 mm | 0,82 / 0,86 / 0,88 | #B4A98E |
| `linho` | rolos, camisa, saia de baixo, tira, alça, laço, meias, cordão | tafetá irregular com foto Hessian | fio de 1,3 mm | 0,92 | #A19478 |
| `madeira` | cabo da pá | veio ao longo do cabo; pega escura e lisa | veio de 0,4 a 3 mm | 0,43 na pega; 0,71 | #A0835D |
| `madeira__paleta` | disco | veio claro, farinha no poro, arco tostado | tostado de 25 mm | 0,78 / 0,86 / 0,95 | #BBA684 |
| `madeira__carimbo` | carimbo | castanheiro encerado, massa seca no sulco | veio miúdo | 0,44 / 0,59 / 0,64 | #7E5633 |
| `couro` | sapatos e tiras | grão, bico gasto, farinha no peito do pé e na costura | grão de 0,6 a 2 mm | 0,54 / 0,72 / 0,81 | #694C32 |
| `pele`, `olhos`, `cabelo` | rosto, mãos, antebraços; cabelo e sobrancelha | poro, corado de forno, véu de farinha; fio penteado | poro de ~1 mm, fio de 2 mm | 0,60 (farinha 0,84); 0,26; 0,67 | #AD7D63; #4D3B2C |

Densidade na cheia: rosto 1,5 ponto por mm, carimbo 1,4, mãos 1,1, lenço 0,9, avental e pá 0,8, sapatos 0,7, saia 0,6. Na leve, um ponto mede 4 a 6 mm.

## O que conta história
- **Três panos pela matéria:** o avental é grosso, amassado e fosco; o lenço é fino, liso e frio; o burel é feltro, sem trama à vista.
  A Constança tem sarja ruiva e linho aveia com barra de terra; aqui não há sarja nem linho escuro.
- **Avental sem quadrícula:** a trama saiu quase toda da cor e ficou no relevo miúdo. De longe se leem a prega, o franzido e a farinha.
- **Farinha:** nuvem no colo, linha presa na tira e o arrasto das duas mãos, que desce e se desfaz. É pó em grão, some no fundo da
  prega. A mão de cinco dedos do desenho provisório saiu.
- **Mãos e pele:** farinha em véu, mais presa no nó; antebraço, bochecha e nariz corados; três queimaduras finas, atravessadas, de uma
  beira só, no antebraço direito; vinco de riso, testa mais clara, pinta no queixo.
- **Cabelo:** o fio sai da testa e corre para o nó da nuca, pela direção no espaço e não pela UV; por isso sumiu o tijolinho. Risca no
  meio e alguns fios grisalhos.
- **Pá:** pega escura e lisa entre as duas mãos, pó onde a mão corre, borda tostada. **Lenço:** suor na testa. **Barra:** poeira só nos 70 mm de baixo.

## Diferenças do design
- A côdea leva 3 graus para o amarelo (#A07140), como o próprio design previa: a luz quente a empurrava para o ruivo dos Gil.
- A prega da frente da saia, sob o avental, é pintada (cor e relevo): ali a malha é quase lisa.
- A meia é mais escura que o linho, para o sapato não emendar na saia de baixo.

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem poro nem fio de trama; mecha de cabelo mais larga e contrastada; queimaduras viram um
tom, sem risco; íris mais clara; massa do carimbo rebaixada (acendia de longe); X do remendo mais grosso; arco tostado da pá reforçado.

## Tamanhos (KB)
| Arquivo | Antes | Com o material final |
|---|---|---|
| `maria-afonso.glb` | 2280 | 3554 |
| `maria-afonso.fbx` | 8924 | 3476 |
| `maria-afonso_mixamo.fbx` | 8899 | 3451 |
| `maria-afonso_leve.glb` | 450 | 553 |
| `maria-afonso_leve.fbx` | 783 | 564 |

Ainda sem as ações, que somam o seu próprio peso.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    maria-afonso cheia   # campos por ponto e oclusão (uma vez por malha)
python3 personagens/camponeses/comum/materiais.py pintar  maria-afonso cheia   # grava as cinco imagens
python3 personagens/camponeses/comum/materiais.py aplicar maria-afonso cheia   # .glb, .fbx e _mixamo.fbx (se já há ações, só troca imagem)
python3 personagens/camponeses/comum/materiais.py trocar  <pasta de mapas> <arquivo .glb ou .fbx> ...
```
O mesmo com `leve`. `MAT_TRABALHO` muda a pasta de trabalho. Onde cada coisa vai: `maria-afonso/materiais.py`. As receitas novas de
`comum/pintura.py` servem aos outros: `burel`, `farinha`, `penteado`, `marca_de_forno` e o parâmetro `trama` de `linho`.
No Unity, use `_metal.png` (metal no RGB, lisura no alfa) com o `.fbx`; Godot e web leem o ORM do `.glb` direto.

## Limites
- **Furo atrás da orelha (malha):** ali o cabelo dobra sobre si e três triângulos ficam num bolso sem luz. A cor e a oclusão já estão
  claras, então só aparece em render com raios (Cycles). Para sumir de vez, é preciso achatar essas faces. Na leve há um caso igual entre o pescoço e a gola, à direita.
- A sobrancelha é uma peça solta; pintei pelo miúdo na pele em volta para ela não parecer colada.
- Poro e fio de 1 mm ficam no limite do mapa: aparecem como grão irregular, não um a um.
