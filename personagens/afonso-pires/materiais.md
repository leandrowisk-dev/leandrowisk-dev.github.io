# Afonso Pires: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade,
azul = metal). Atlas de 2048 na cheia e 512 na leve. Malha, UV e pesos são os do modelo aprovado: conferidos vértice a vértice,
diferença 0. Fotos em `materiais.png` (pose parada, com os mesmos mapas do `.glb`); origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa final da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| **`burel`** | capa, capuz | lã parda sem tingir: sarja pisoada, com fibra crua e fibra preta no mesmo fio | fio de 2,2 mm | 0,95 / 0,96 / 0,98 | capa #715F46; capuz #7C684E |
| `burel__avesso` | avesso da capa e do capuz | o mesmo pano, sem sol; terra e dobra da bainha embaixo | fio de 2,2 mm | 0,97 | #75634C |
| `burel__remendo` | remendo das costas | lã mais aberta e escura | fio de 2,8 mm | 0,95 | #5B4D33 |
| **`linho`** | camisa, mangas, gola, punhos | tafetá irregular, quase sem quadrícula; suor no peito | fio de 1,5 mm | 0,91 / 0,93 / 0,95 | #B5A685 |
| `linho__faixa` | faixas das pernas | tira com ourela, lama de baixo para cima | fio de 1,6 mm | 0,93 | #87795A |
| `terra` | calça | trama aberta, joelho ralo e liso | fio de 2 mm | 0,93 / 0,96 / 0,98 | #584C3C |
| `couro` | correia, bolsa, cinto, bainha, sapatos | grão e pesponto; meio da correia e boca da bolsa lustrados | grão de 0,6 a 2 mm | 0,49 / 0,63 / 0,83 | #6B4D2F |
| `la` | funda, tampão do chocalho | trança de três com um fio castanho; malhete e pega escuros | gomo de 12 mm | 0,74 / 0,88 / 0,92 | #BCAC89 |
| `pedra` | seixos | granito rolado, cinza morno | pinta de 2 mm | 0,69 / 0,73 / 0,78 | #746C5C |
| `ferro` | chocalho, virola da faca | chapa de forja baça, ferrugem nos rebites e na boca | mossa de 9 mm | 0,51 / 0,58 / 0,73; metal 0,84 | #544C47 |
| `pele`, `olhos`, `cabelo` | rosto, mãos; cabelo | poro, barba rala, pé de galinha, veia da mão | poro de ~1 mm | 0,59; 0,26; 0,74 | #9F6E50; #312115 |

Densidade na cheia, em pontos por mm: rosto 1,1, mãos 0,8, funda e pedra 0,7, camisa e bolsa 0,6, capa 0,5, calça 0,4. O atlas só tem 29% ocupado.

## Oclusão
Assada em quatro poses (T-pose, braço esquerdo abaixado e acima da cabeça, braço direito na volta da funda); cada ponto fica com a vez em que
esteve mais aberto. Só com a T-pose, a camisa saía cinza na axila quando o braço subia. Lista em `poses_de_oclusao`, no `materiais.py`.

## O que conta história
- **Capa contra camisa:** eram dois cinzas claros iguais. A capa desceu para lã parda (#715F46) e a camisa subiu (#B5A685): perto de três vezes mais luz.
- **Capa:** ombros e capuz desbotados de sol, com escorrido de chuva; a barra escurece em línguas de terra molhada, com crosta clara seca,
  mato preso e fio puído. A bainha solta guarda a marca da dobra velha.
- **Avesso:** castanho pintado, com menos oclusão que o resto, porque a cena já o põe na sombra.
- **Ofício:** correia lisa no meio, pega e malhete da funda escuros, cotovelo e punho encardidos, joelho de quem espera no chão.

## Diferenças do design
- Capa um tom abaixo de #8B7B65 e camisa um acima de #B3A488, para separar as duas; o desbotado dos ombros fica perto da base do design.
- Pele 3 graus mais amarela, couro menos vermelho e pedra morna em vez de neutra: a luz fria do render azulava a pedra e avermelhava o resto.

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem fio nem mato; dobras, barra e gomos da funda mais largos; o ponto do remendo vira alinhavo. A
pala do ombro esquerdo é malha nova, sem dobra na cor: recebeu dobra, mescla e menos desbotado, para casar com o resto da capa.

## Tamanhos (KB)
| Arquivo | Antes | Com o material final |
|---|---|---|
| `afonso-pires.glb` | 1843 | 2496 |
| `afonso-pires.fbx` | 4475 | 2426 |
| `afonso-pires_mixamo.fbx` | 4452 | 2403 |
| `afonso-pires_leve.glb` | 429 | 485 |
| `afonso-pires_leve.fbx` | 608 | 501 |

Ainda sem as ações, que somam o seu próprio peso.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    afonso-pires cheia   # campos por ponto e oclusão (uma vez por malha)
python3 personagens/camponeses/comum/materiais.py pintar  afonso-pires cheia   # grava as cinco imagens
python3 personagens/camponeses/comum/materiais.py aplicar afonso-pires cheia   # .glb, .fbx e _mixamo.fbx (se já há ações, só troca imagem)
python3 personagens/camponeses/comum/materiais.py trocar  <pasta de mapas> <arquivo .glb ou .fbx> ...
```
O mesmo com `leve`. `MAT_TRABALHO` muda a pasta de trabalho. Onde cada coisa vai: `afonso-pires/materiais.py`; as receitas, em `comum/pintura.py`.
No Unity, use `_metal.png` (metal no RGB, lisura no alfa) com o `.fbx`; Godot e web leem o ORM do `.glb` direto.

## Limites
- O alto da calça (acima de 720 mm, sempre coberto) é pintado em linho: se a coxa encostar na fralda num movimento, não se vê.
- A UV repete-se de propósito nos remendos da camisa (axilas) e no topo das faixas: manda sempre o desenho da face original.
- O remendo afunda na prega; o mesmo retalho está pintado na capa por baixo.
- O interior do capuz e da capa lê escuro nas fotos por sombra da cena; a cor do mapa é castanha.
