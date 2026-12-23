# Catarina Esteves: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade,
azul = metal). Atlas de 2048 na cheia e 512 na leve. Malha, UV e pesos são os do modelo aprovado: conferidos vértice a vértice,
diferença 0. Fotos em `materiais.png` (pose parada, com os mesmos mapas do `.glb`); origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa final da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| `mostarda` | manto em X, nó, pontas | sarja de cobertor já feltrada, bolinha de uso, pelo curto na beira; tinta desigual | fio de 2,4 mm, diagonal de 7 | 0,95 / 0,97 / 0,99 | #977438 |
| `aveia` | vestido, mangas, saia seca | tafetá aberto com mescla | fio de 2 mm | 0,93 / 0,95 / 0,97 | #836E4F |
| **`molhada`** | barra encharcada | o mesmo fio, 40% mais raso | fio de 2 mm | **0,47 / 0,56 / 0,70** | #46382B |
| `molhada__avesso`, `aveia__avesso` | avesso da saia e das mangas | o mesmo pano, na sombra | fio de 2 mm | 0,57; 0,96 | #2C2219; #2E251C |
| `aveia__remendo` | remendo do joelho | lã mais fechada, puída no meio | fio de 2,6 mm | 0,95 | #725D43 |
| `linho` | lenço, gola, faixa, anágua, meias | tafetá irregular, quase sem quadrícula | fio de 1,2 mm | 0,91; anágua 0,68 | lenço #BAAC91; anágua #9D9278 |
| `linho__cordel` | cordel de sete nós | torcido de duas pernas | volta de 3 mm | 0,88; nó gasto 0,62 | #B4A68B |
| `madeira` | batedor | amieiro lavado: veio duro em pé, cinza claro; cabo pardo de mão | veio de 0,4 a 6 mm | 0,50 / 0,73 / 0,85 | #A89A80 |
| `couro` | sapatos | grão; empapado nos 30 mm de baixo, com a risca da água | grão de 0,6 a 2 mm | 0,34 / 0,39 / 0,65 | #503622 |
| `pele`, `olhos`, `cabelo` | rosto, antebraços, mãos; cabelo | poro, ruga de quem aperta os olhos, nó rachado | poro de ~1 mm | 0,59; 0,26; 0,68 | rosto #AD8362; #2D1F16 |

Densidade na cheia: rosto 1,5 ponto por mm, cordel 1,3, mãos 1,1, batedor 0,9, manto 0,9, vestido 0,7. Na leve, um ponto mede 3 a 6 mm.

## O que conta história
- **Barra encharcada:** a água sobe em dedos desiguais, com um úmido por cima, o risco claro da água que secou e a maré falhada de outro
  dia. Do seco ao molhado a rugosidade cai de 0,95 para 0,56: brilho largo, nunca espelho. A anágua clara fecha a beirada.
- **Vestido:** respingo de sabão seco na barriga, gota nova e escura perto da água, punho da manga úmido, areia fina na bainha.
- **Manto:** único ponto de cor; desbotado nos ombros, com tinta fraca e forte em manchas largas. O volume vem do fundo da prega.
- **Pele:** o rosa saiu do rosto e dos braços. O vermelho de água fria começa num véu no antebraço e só fecha na mão: nó dos dedos e pontas.
- **Batedor:** a peça de madeira mais clara do grupo, polida onde a roupa bate, escura só na mão e nas mossas.

## Diferenças do design
- Pele 4 graus mais amarela que #B98E76 e mostarda um pouco menos viva (#AC833C na base): a luz do render empurra as duas para o rosa e o
  laranja.
- Barra molhada a 0,56, não 0,50: a 0,50 a prega estourava vista de baixo.

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem fio, poro nem bolinha; pregas, linha da água e anágua mais largas; molhado a 0,65. O
retalho do joelho mergulha na prega da malha leve: pintei o mesmo retalho na saia por baixo, para ele fechar.

## Tamanhos (KB)
| Arquivo | Antes | Com o material final |
|---|---|---|
| `catarina-esteves.glb` | 2106 | 3879 |
| `catarina-esteves.fbx` | 7464 | 3853 |
| `catarina-esteves_mixamo.fbx` | 7439 | 3827 |
| `catarina-esteves_leve.glb` | 439 | 564 |
| `catarina-esteves_leve.fbx` | 722 | 576 |

Ainda sem as ações, que somam o seu próprio peso.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    catarina-esteves cheia   # campos por ponto e oclusão (uma vez por malha)
python3 personagens/camponeses/comum/materiais.py pintar  catarina-esteves cheia   # grava as cinco imagens
python3 personagens/camponeses/comum/materiais.py aplicar catarina-esteves cheia   # .glb, .fbx e _mixamo.fbx (se já há ações, só troca imagem)
python3 personagens/camponeses/comum/materiais.py trocar  <pasta de mapas> <arquivo .glb ou .fbx> ...
```
O mesmo com `leve`. `MAT_TRABALHO` muda a pasta de trabalho. Onde cada coisa vai: `catarina-esteves/materiais.py`; as receitas, em `comum/pintura.py`.
No Unity, use `_metal.png` (metal no RGB, lisura no alfa) com o `.fbx`; Godot e web leem o ORM do `.glb` direto.

## Limites
- O cordel só se lê de perto (aceito pela direção).
- A beira do manto na leve precisa do material de duas faces, que já vem ligado no `.glb`. No Unity, ligue "Render Face: Both".
