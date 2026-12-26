# Lobo ibérico: modelo

`python3 personagens/lobo/modelo.py [cheia] [leve] [imagens]`: sem argumentos exporta as duas versões, mede e tira as imagens; com `imagens` só fotografa.

## Ficheiros
| Ficheiro | O que é |
|---|---|
| `lobo_leve.glb` / `.fbx` | a do jogo |
| `lobo.glb` / `.fbx` | a de trabalho |
| `forma.py`, `malha.py`, `pintura.py`, `poses.py`, `fotos.py` | só do lobo: tabelas do corpo, anéis e peças, pelagem, poses de prova, imagens |
| `../animais/` `forma.py`, `canino.py`, `pose.py`, `saida.py`, `pelo.py` | servem ao cão de guarda sem mudanças: corpo por perfis, malha e pesos caninos, poses com cinemática inversa, UV e exportação, pelo pintado |

## Números
| | leve | cheia | limite |
|---|---|---|---|
| Triângulos | 2 734 | 4 930 | 2 900 / 6 000 |
| Atlas | 512 | 1024 | |
| `.glb` | 249 KB | 577 KB | 1 200 KB com as sete ações |
| Malhas / materiais / ossos / influências | 1 / 1 opaco / 30 / 4 | 1 / 1 opaco / 30 / 4 | |

`inspecionar_glb.py` nas duas versões: `"problemas": []` (o limite da leve no `design.json` passou a 2 900 por decisão do Diretor). O `design.json` não tem chave `rig`, por isso ele **não confere o esqueleto** (só sabe o Mixamo). Ossos, pesos e influências foram conferidos à parte, no `.glb`.

| Medida (mm, descanso, versão leve) | Modelo | Alvo |
|---|---|---|
| Cernelha, com o pelo da juba | 742 | 735 |
| Alto da juba, atrás da cabeça | 783 | |
| Cabeça, da nuca ao nariz | 248 | 245–250 |
| Largura nas faces, com pelo | 209 (cheia 211) | 190–210 |
| Largura / fundo do focinho a 3/4 | 82 / 89 | |
| Ponta da orelha | 840 | 868 (design) |
| Pescoço com pelo: fundo / largura | 290 / 220 | ~280 / mais largo que o crânio |
| Quilha do peito | 361 | 385 no design, ~30 a menos |
| Largura do peito / da barriga | 190 / 155 | 190 / 150 |
| Barriga recolhida até | 435 | 440 |
| Mão: comprimento × largura | 125 × 89 | |
| Pé: comprimento × largura | 110 × 79 | |
| Cauda, no mais grosso | 110 (cheia 114) | 110–120 |
| Ponta da cauda | 239 | 240 |
| Nariz na pose parada | 454 | ~470 |

## Peças
Tudo é o objeto `corpo`, ligado ao esqueleto por pesos.

| Peça | Técnica | Ossos |
|---|---|---|
| Tronco, pescoço, cabeça | tubo de anéis assentes na forma; o relevo sai da forma lisa | `pelvis`, `lombo`, `peito`, `pescoco_1/2`, `cabeca`; a escápula, o úmero e o fêmur também puxam a pele do flanco |
| Queixo, boca, língua, dentes | o focinho abre no beiço; céu, chão, língua, 4 caninos, blocos de dentes | `cabeca`, `queixo` |
| Braços, pernas | tubos soldados ao tronco, com anéis dos dois lados de cada junta | `escapula`, `umero`, `radio`, `mao`, `dedos_mao`; `femur`, `tibia`, `metatarso`, `dedos_pe` |
| Cauda | tubo soldado à garupa | `cauda_1` a `cauda_3` |
| Orelhas, olhos, dedos (4 por pata), 16 pontas de pelo | peças enterradas na pele, não soldadas | `orelha_*`; dedos e pontas copiam os pesos da pele onde nascem |

## Simplificações
- Os quatro dedos são malha, mas mexem juntos: há um só osso `dedos_*` por pata. Unhas e costelas são pintura.
- As pernas e as orelhas esquerda e direita usam a mesma zona do atlas (espelhada).
- A sombra de contacto está na cor. O mapa ORM traz a oclusão no vermelho, mas não vai ligado como oclusão, para não escurecer duas vezes.

## Desvios
Decisões do Diretor na segunda ronda, que valem sobre o design:
- **Cabeça:** faces com pelo a 209 mm (design 135 mais o pelo), crânio mais largo, testa com degrau, focinho mais curto e quadrado, 248 mm ao todo (design 262). Orelhas menores, redondas e afastadas. Olhos oblíquos, sob a arcada.
- **Pescoço e juba:** 290 mm de fundo, mais largo que o crânio; a juba acaba em degrau no ombro. Quilha 24 mm mais baixa que no design.
- **Patas** maiores, com dedos na malha; punho e canela mais grossos. **Cauda** em fuso.
- **Cor:** sela e crina quase pretas, com borda nítida e "V" no ombro; flanco cinzento; máscara clara maior; risca dos braços mais larga e escura; focinho pardo-cinzento. Patas pardo-cinzentas, com pelo curto, vãos escuros entre os dedos e unhas quase pretas. Os hex do design são o ponto de partida, não o resultado.
- **Câmera a 42°** em tudo (o design diz 52). O Diretor aceitou 27 cm para o `deitado`; com a forma nova bastaram 23, os do design.

Do Modelador:
- Mãos a 122 mm de centro a centro no osso, não 110: é onde o esqueleto as põe.
- Nariz com rugosidade 0,62 e olho 0,30 (design 0,35 e 0,12): brilhavam como plástico. O brilho do olho é pintado.

## Pontos fracos
- De frente, a 42°, o que lê o lobo é a máscara clara: o dorso tem quase o tom de um chão cinzento-escuro e o flanco mal aparece.
- Perna de trás toda esticada (`bote_esticado`, `galope_esticado`): ondulação de cerca de 15 mm atrás da coxa, um a dois píxeis no jogo.
- No `bote_encolhido` o joelho faz um degrau curto contra o flanco.
- As unhas são só pintura: veem-se de perto, no jogo fundem-se com a ponta do dedo.
- De perto, na leve: facetas no pescoço e nas orelhas, e as pontas de pelo da juba e da bochecha veem-se como lascas.
- A forma foi feita por medidas e descrição; não se viram fotografias de lobo ibérico.

## Uso
- **Não é Mixamo nem humanoide.** Não serve o BoneMap `SkeletonProfileHumanoid`, o Humanoid do Unity nem o site do Mixamo.
- **Godot 4:** importar `lobo_leve.glb`; as ações usam os nomes de osso tal como estão.
- **Unity:** `lobo_leve.fbx`, Rig = **Generic**, Root node = `pelvis`. O `.fbx` não leva o mapa ORM: pôr a rugosidade a 0,85 à mão ou importar o `.glb`.
- **three.js:** `GLTFLoader`. Frente do bicho = +Z no `.glb`.

## Para o Animador
- **Eixos:** em todos os ossos o X é o da direita para a esquerda do bicho. **+X** leva a ponta da perna para trás, o focinho e o queixo para baixo e a cauda para cima. A mesma regra vale para os dois lados: não espelhar sinais em X.
- **Só têm posição animada:** `pelvis` e as escápulas.
- **Poses prontas em `poses.py`:** `parada`, `bote_encolhido`, `bote_esticado`, `galope_encolhido`, `galope_esticado`, `trote`, `uivo`, `deitado`. São extremos de partida, não animação.
```python
from lobo import poses; from animais import saida
p = poses.trote(M["oss"]); saida.posar(arm, p)      # escreve matrix_basis em cada osso
p.gira(cabeca=-10).move(pelvis=(0, 0, -15))         # graus por osso; mm do mundo
erro = p.pata("mao_E", (y, z), dedos)               # pousa a cabeça dos dedos em (y, z) mm; devolve o erro em mm
p.mirar(lambda A: p.ponta("cabeca", A), (y, z), ["pescoco_1", "pescoco_2", "cabeca"])   # leva o nariz a um ponto
p.angulos("E")                                      # ângulos das juntas, para comparar com os limites
```
- **Ponta do focinho:** acaba 14 mm antes da ponta do osso `cabeca`; `ponta("cabeca")` fica essa distância à frente do nariz. Nenhum osso mudou de nome, número ou sítio.
- **Pata no chão:** a cabeça dos dedos fica a z 32 mm. Com a pata a rodar sobre os dedos, subir até 54.
- **Mais frágil:** passar de 150° no joelho ou no jarrete engrossa a ondulação da coxa; o ombro só foi visto até 81° fechado, daí para baixo está por provar.
- **Orelhas coladas:** X = -70. Deitado sobre o lado esquerdo, `orelha_E` = (-65, 60, 0): sem isso a orelha fura o chão.
- **`queixo`:** até +26 foi visto sem rasgar. A boca tem língua e dentes.
- **`deitado`** é a única com giros em Y e Z. Encosta no chão com até 9 mm enterrados; afundar mais 10 a 15 disfarça a rigidez do pelo.
