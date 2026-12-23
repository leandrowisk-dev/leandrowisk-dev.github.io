# Estêvão Gil: materiais

Um material opaco, uma face só, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde =
rugosidade, azul = metal). Atlas de 2048 na cheia e 512 na leve. A UV é a do modelo aprovado; depois da pintura só mudaram
vértices da gola e, na leve, das pálpebras (`comum/gola.py`), sem tocar UV nem mapas. Fotos em `materiais.png`, tiradas do `.glb` entregue; origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa final da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Metal | Cor mediana |
|---|---|---|---|---|---|---|
| `velo`, `velo__mecha` | colete | mechas em telha: raiz #8C7650 na sombra, meio, ponta | mecha de 6 a 10 mm | 0,92 / 0,94 / 0,95 | 0 | #CFC2A7 |
| `ruivo` (e avesso) | túnica, mangas, remendo | sarja 2/2 com foto Caban | fio de 1,8 mm | 0,94 / 0,96 / 0,98 | 0 | #7D4931 |
| `castanho` | calça | tafetá grosso com mescla | fio de 2,4 mm | 0,93 / 0,96 / 0,98; joelho 0,80 | 0 | #5E4936 |
| `linho` | camisa, linha | tafetá irregular com foto Hessian | fio de 1,3 mm | 0,90 / 0,93 / 0,95 | 0 | #A79B7F |
| `couro` | botas, tiras, cinto | grão, vinco, quina clara, lustro irregular | grão de 0,6 a 2 mm | 0,54 / 0,65 / 0,82 | 0 | #634027 |
| `couro__camurca` | beirada e forro do colete | camurça, beirada escurecida pela mão | grão fino | 0,73 / 0,85 / 0,89 | 0 | #9C805A |
| `madeira`, `madeira__carvalho` | cabo, cunha | veio ao longo do cabo, topo com anéis | veio de 0,5 a 3 mm | 0,44 / 0,53 / 0,79 | 0 | #7A5B38 |
| `ferro__olho` | corpo do machado | martelado | batida de 18 mm | 0,37 / 0,48 / 0,56 | 0,92 | #68696C |
| `ferro__aco`, `ferro__fio` | aço e fio | risco de pedra; bisel liso | bisel de 15 mm | 0,27 e 0,16 | 1,0 | #9A9B9E, #C7C8CA |
| `pele`, `olhos`, `cabelo` | rosto, mãos, cabelo, barba | poro, corado, rugas da testa, nó e unha; fio na direção da mecha | poro de ~1 mm | 0,59; 0,26; 0,69 | 0 | #A67355; íris #5A4632; #482D1F |

Densidade na cheia: rosto 0,61 ponto por mm, machado 0,51, mãos 0,47, velo e túnica 0,35, calça 0,25. Na leve, um ponto do mapa mede cerca de 5 mm.

## O que conta história
- Ombro direito do colete deitado e encardido, onde ele carrega a lenha; velo sujo na linha do cinto.
- Cabo do machado escuro e liso de 80 a 650 mm do pé, mais nas duas pegas; a ponta segue clara.
- Joelhos da calça lustrosos; poeira só na canela, na sola e nos 6 cm da barra da túnica.
- Pesponto cru a 14 mm da barra; remendo ruivo no joelho com ponto em cruz.
- Bico da bota raspado; vinco e furos no cinto, com o furo do uso rasgado.
- Rosto, nuca e antebraço queimados; bochecha e nariz corados; a barba morre em fios na pele.

## Ruivo dos Gil
Alvo do design: #8F4A30, crista #9C5438, vale #5C2C1C. O mapa leva #8B5034, #9A5A3D e #592D1D: a lã rebate luz nela mesma e a
luz quente empurra o tom para o vermelho, então a cor pintada vai 3 graus para o castanho. No mesmo trecho da saia, a foto dava
#864A37 (matiz 15, saturação 0,59) e agora dá #87513B (matiz 17, saturação 0,56). A tintura pega desigual em manchas de 5 a 15 cm. O código é o mesmo nos dois irmãos (`la_ruiva`).

## A leve não é a cheia reduzida
É pintada de novo a 512, a partir da malha leve: sem trama nem poro, prega e raiz mais escuras, mecha e batida de martelo maiores,
pesponto mais largo, remendo com ponto em cruz pintado, íris maior e mais escura, metal com menos variação para não cintilar.
Os pontos pretos da gola não eram tinta: são faces 1 mm atrás de um avesso, que o Cycles deixava sem luz nenhuma. No mapa a cor delas
é a da camisa (#ABA084); as fotos agora tratam o avesso como o motor de jogo (`como_no_jogo`).

## Tamanhos (KB)
| Arquivo | Antes das texturas | Final, com as sete ações |
|---|---|---|
| `estevao-gil.glb` | 2629 | 4860 |
| `estevao-gil.fbx` | 8827 | 7498 |
| `estevao-gil_mixamo.fbx` | 8815 | 4044 |
| `estevao-gil_leve.glb` | 539 | 1175 |
| `estevao-gil_leve.fbx` | 879 | 4074 |

O `_mixamo.fbx` é sem ações, 52 ossos.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    estevao-gil cheia   # campos por ponto e oclusão (uma vez por malha)
python3 personagens/camponeses/comum/materiais.py pintar  estevao-gil cheia   # grava as cinco imagens
python3 personagens/camponeses/comum/materiais.py aplicar estevao-gil cheia   # .glb, .fbx e _mixamo.fbx (se já há ações, só troca imagem)
python3 personagens/camponeses/comum/materiais.py trocar  <pasta de mapas> <arquivo .glb ou .fbx> ...
```
O mesmo com `leve`. `MAT_TRABALHO` muda a pasta de trabalho. Para mudar uma superfície: a receita está em `comum/pintura.py`; onde ela
vai e o que gastou, em `estevao-gil/materiais.py`. No código: `ligar(objeto, pasta, fbx=False)` e `trocar(pasta, [arquivos])`.
`trocar` mexe só nos bytes das imagens: malha, pesos e ações ficam iguais (ida e volta devolve o arquivo idêntico).

No Unity, use `_metal.png` (metal no RGB, lisura no alfa) com o `.fbx`; Godot e web leem o ORM do `.glb` direto.

## Limites
- Um fio de 1,8 mm ocupa menos de um ponto do mapa (0,35 ponto por mm): na cheia a sarja aparece como diagonal fina e irregular, não fio a fio.
- O metal depende do que há para refletir: em cena de fundo todo escuro ele escurece. As fotos usam contraluz larga, como painel.
