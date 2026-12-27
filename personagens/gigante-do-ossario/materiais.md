# Besta do Ossário: materiais

Um material opaco de duas faces, `besta`, com quatro mapas por versão. Tudo por código (`licencas.md`). `materiais_preview.png` mostra o desenho, as duas versões, os closes e a câmera do jogo.

## Ordem
1. `modelo.py`: só se a forma mudar. Faz a malha, regrava os `.glb` e `.fbx` **sem acções** e no fim chama `materiais.py`.
2. `animacao.py exportar`: põe as acções.
3. `materiais.py`: muda só as imagens e a força da luz **dentro** dos quatro ficheiros. Malha, UV, ossos, pesos e acções ficam como estão. Pode correr antes ou depois do passo 2.

```
python3 personagens/gigante-do-ossario/materiais.py                  # tudo
python3 personagens/gigante-do-ossario/materiais.py pintar trocar    # só a pintura
python3 personagens/gigante-do-ossario/retratos.py materiais preview # as imagens
```
Tempo nesta máquina, partilhada: a primeira vez uns 13 minutos (10 são oclusão e procura na forma pesada, guardados em `BESTA_TRAB`); depois, 2 minutos por afinação de cor.

O passo pára sem mudar nada se a malha do `.glb` não for a de `modelo.py`.

**Ações:** `animacao.py exportar` junta-as aos quatro ficheiros sem tocar no material nem nas imagens. A `modelo.exportar_fbx`, que ele chama, põe no `.fbx` as cinco imagens de que a troca precisa. Um `.fbx` com acções e sem elas não é tocado: o comando pára e diz porquê.

## Superfícies
| Superfície | O que tem | Aspereza | Escala do detalhe |
|---|---|---|---|
| Osso | base #DDD0AE; metade de cada osso ocre, do lado que esteve enterrado; mel junto das juntas; osso lavado e queimado do sol; quinas claras; veio ao comprido | 0,40 a 0,85 | manchas de 20 a 40 cm, veio de 3 cm |
| Rachas e poros | rachas compridas que abrem e fecham, com o lábio gasto; poros só nas pontas dos ossos e na testa | até 0,95 | racha de 5 a 12 mm |
| Terra | punhos, pés e canelas até z 0,55, mais nas covas do que nas quinas | 0,93 | |
| Chifre | anéis de 4,5 cm iguais aos da forma, puídos em bocados; ponta escura com fio gasto em cima | 0,40 a 0,75 | fibra de 1,3 cm |
| Ferro | ferrugem em três tons, fosca; metal (metálico 1) só onde os aros roçam | 0,34 a 0,95 | manchas de 5 cm |
| Corda | três cordões torcidos, uma volta a cada 18 cm, fundo escuro entre voltas | 0,87 a 0,97 | fibra de 1 cm |
| Mortalha | dobras claras e fundas, fios grossos desiguais nos dois sentidos, beira e ponta escuras | 0,88 a 0,97 | fio de 1,2 cm |
| Olhos | miolo claro que morre para a beira; órbita quase preta, com a luz só na parede junto do disco | 0,55 | |

**Profundidade pintada:** pé das pontas da crista, raiz e lado de dentro das costelas, ventre da espinha, entre dedos, dentro das omoplatas. Costelas, espinha e bacia são 15 a 30% mais escuras do que crânio, punhos e crista.

**Luz:** força 3,0 no ficheiro (era 5,0, que desbotava para branco). O brilho derramado fica entre 3 e 15% dos olhos: parede da órbita, costelas 4 a 6, omoplatas, corda e queixo. Apaga-se com a mesma força.

## Tamanhos
| | cheia | leve |
|---|---|---|
| Mapas | 2048 | 1024 |
| `.glb` sem ações, antes / depois da pintura | 3 668 / 4 688 KB | 1 236 / 1 453 KB |
| `.fbx` sem ações, antes / depois da pintura | 10 942 / 4 066 KB | 3 631 / 1 299 KB |
| **`.glb` final, com as ações** | **5 042 KB** | **1 807 KB** |
| **`.fbx` final, com as ações** | **6 324 KB** | **3 557 KB** |

O `.glb` leva cor, normal (OpenGL), oclusão/aspereza/metal e emissão. O `.fbx` leva a aspereza e o metal em imagens à parte; antes não os levava. No Unity, a aspereza tem de ser invertida para suavidade.

## Trocar algo
Cores na tabela `C` de `pintura.py`; valor por peça em `VALOR`; manchas, ocre e rachas em `MEL`, `OCRE` e `RACHAS`; força da luz em `FORCA` (`materiais.py` e `modelo.py`); peso das imagens em `QUALI`.

## Limites
- O pano só tem uns 140 px por metro na cheia e 70 na leve: a trama é de fio grosso, não de linho.
- Os lados direito e esquerdo de punhos, braços, costelas, pernas e pés têm as mesmas manchas, porque partilham o atlas.
- O relevo dos cordões da corda é pintado de novo: o assado misturava voltas vizinhas. O dos outros é o aprovado, com o relevo fino por cima.
