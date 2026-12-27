# Mécia Andrade, "a que diz não": modelo

Mulher de 50 anos, 1,64 m, seca e direita: vestido escuro, faixa clara em diagonal com quatro molhos de ervas, mãos vazias. Corpo e roupa em `pecas.py`, faixa com nó e pontas em `faixa.py`,
poses de prova em `pose.py`; colheres e molhos vêm de `props.py`. O resto é de `../camponeses/comum/`, sem alteração. Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/mecia-andrade/modelo.py             # cheia, leve, imagens, medidas e tamanho de jogo (~35 min)
... modelo.py cheia | leve                              # só uma versão, com as imagens dela
... modelo.py imagens cheia | leve                      # refaz as imagens sem exportar
... modelo.py jogo                                      # só tamanho_jogo.png (precisa das duas versões já renderizadas)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências | `.glb` |
|---|---:|---:|---|---:|---|---|---:|
| Cheia | 17 218 (limite 18 000) | 9 999 | 2048, 51% ocupado | 0,89 px/mm | 52 + 8 | 4, soma 1,0 | 2 095 kB |
| Leve | 4 984 (limite 5 000) | 3 121 | 512, 43% ocupado | 0,22 px/mm | 52 + 8 | 4, soma 1,0 | 439 kB sem ações |

Uma malha, um material opaco de duas faces, escala 1, T-pose. Altura 1,646 m com a touca. `_mixamo.fbx`: só os 52 ossos. UV: 0 texels repetidos na cheia, 47 na leve; nenhum triângulo
de UV fechado (266 e 174, de menos de um texel) cai em cima de outra peça.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| corpo, olhos | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida, com mais malha nas mãos; sob a roupa não existe | os do corpo | 5 593 |
| cabelo | `cabelo`, `sobrancelha` | 28 à vista entre touca e testa; por baixo da touca não há nada | `Head` | 539 |
| touca | `touca`, `touca_barra`, `touca_atilho` | casca justa com franzido na nuca, debrum, carrapicho e dois atilhos | `Head` | 1 099 |
| vestido (corpo) | `vestido_corpo`, `vestido_cintura`, `gola` | casca do tronco cosida à manga e à cintura; aba de 4 a 9 por baixo de cada emenda; gola com fundo por dentro | tronco | 1 727 |
| mangas | `manga_*`, `rolo_*` | manga com rugas; três voltas acima do cotovelo | `Arm` | 1 560 |
| vestido (saia) | `vestido_saia`, `saia_avesso` | grade de oito pregas que nascem no cinto; avesso nos de baixo | `Hips`, `UpLeg`, `sec_saia_*` | 1 824 |
| cinto | `cinto` | tira de couro | cintura | 418 |
| faixa | `faixa`, `faixa_no`, `faixa_pontas` | pano de duas peles assente no corpo vestido, 120 de largo e 70 em cada molho; rugas a sair dos atilhos; nó de dois bojos; pontas de 360 e 300 | tronco; pontas `sec_faixa` | 1 862 |
| quatro molhos | `molho_*` | Props, rígidos | os do ponto da faixa | 1 195 |
| duas colheres | `colheres` | Props | `sec_colheres` | 436 |
| sapatos | `sapato_*`, `meia_*` | casca do pé e sola | `Leg`, `Foot`, `ToeBase` | 800 |
| (sem peça) | `forro` | versos que alguma pose mostra (`comum/avesso.py`) | os da peça de fora | 165 |

Superfícies para Materiais: chaves de `design.json["superficies"]`, no atributo de face `superficie`; `castanha__avesso` é o verso da saia. Cor e relevo são provisórios: o vestido sai mais
vermelho e mais claro do que #80503F, e é ele que tem de ficar escuro. **Não há faces `castanha__puido`:** o joelho gasto faz-se com máscara.

## Para o Animador
As poses estão em `pose.POSES`; chamam-se com `c.pecas` montado, e `pose.fim` trata do que pende.
- **Saia:** `a_prumo` desfaz em `FE`, `FD`, `F` e `T` 85% da inclinação da bacia; depois `comum/pose.soltar_saia`. Nunca copie a inclinação do corpo para a saia.
- **Pontas da faixa:** `sec_faixa` a 80% de prumo, depois `soltar_saia` contra a saia (folga 4).
- **Colheres soltas:** a prumo, depois `soltar_saia` contra a saia (folga 2).
- **Colheres na mão (`refuse`):** `pose.pegar`. Rodam 16° para a frente na laçada, para os dedos caberem atrás dos cabos; sem isso os nós dos dedos entram 16 na saia. No aperto sobem 15.
  Entre um estado e o outro, misture o ângulo em 2 ou 3 quadros, com a mão já nos cabos.
- **Polegar:** `polegar_por_cima` parte sempre do mesmo ponto, para não saltar entre quadros.
- **Altura:** joelho de 22° na parada (topo a 1619) e 18° no fim do `refuse` (1638). O ângulo é entre coxa e perna, que na T-pose já é 13°.
- **Palmas, em mm:** parada (±256, -165, 838). `alert`, 13: esquerda (585, 50, 1085). Fim do `refuse`: esquerda (264, -150, 842), direita (-256, -150, 842).

## Poses testadas (mm; cheia, e leve entre parênteses quando muda)
Menor folga; em nenhuma das da tabela, salvo a nota, há pontos a furar.

| Pose | Topo | Perna × saia | Vestido × faixa | Saia × pontas | Saia × colheres | Mão esq. e dir. ao corpo | Barra ao chão |
|---|---:|---:|---:|---:|---:|---|---:|
| parada | 1619 | 14 | 1,8 (0,3) | 4,3 (3,4) | 1,6 | 34 e 72 (37 e 77) | 78 |
| passo, esquerdo à frente | 1623 | 7 (6) | 1,6 (0,3) | 3,3 (3,0) | 1,5 (1,8) | 19 e 61 (22 e 67) | 58 |
| passo, direito à frente | 1623 | 6 | 1,5 (0,2) | 3,5 (3,7) | 2,1 (1,5) | 24 e 43 (29 e 48) | 63 |
| alerta (`alert`, 13) | 1637 | 14 | 1,7 (0,4) | 2,8 (3,4) | 1,7 (1,8) | 126 e 54 (130 e 55) | 79 |
| pega (`refuse`, 17) | 1618 | 14 | 0,1 (-1,5) | 4,2 (3,3) | 11 (10) | 34 e 3 (37 e 6) | 80 |
| aperta (`refuse`, 36) | 1620 | 13 | 0,2 (-1,1) | 3,8 (3,4) | 18 (23) | 32 e 4 (35 e 8) | 77 |
| não (`refuse`, 54), aos dois lados | 1630 | 14 | 0,4 (-0,7) | 3,9 (3,4) | 17 (22) | 36 e 4 (35 e 7) | 79 |
| fica (`refuse`, 76) | 1638 | 14 | 1,8 (0,4) | 3,0 (3,3) | 1,7 (1,8) | 27 e 53 (25 e 56) | 82 |
| cabeça 40° aos dois lados, 25° para baixo | 1619 | 14 | 0,2 (0,3) | 4,3 (3,4) | 1,6 | 34 e 72 (37 e 77) | 78 |
| braços 40° acima da T-pose (prova) | | 0,3 (0,5) | -15, 8 pontos (-13, 5) | 3,5 (3,4) | 1,8 | 145 (143) | 94 |

Nota: na leve, com a direita nas colheres, **um** ponto da faixa entra até 1,5 no ombro. Não se vê nas imagens.
A folga mede-se nos vértices. Cruzando triângulos, parada, a faixa toca o vestido em 2 pares na cheia (peito) e 15 na leve (ombro e costas), sem buraco à vista.

## Ossos extras
`sec_colheres` (na laçada), `sec_faixa` (no nó), `sec_saia_FE`/`FD`, `sec_saia_F` com `FF`, `sec_saia_T` com `TT`. No `_mixamo.fbx` os pesos deles voltam a `Hips` e `UpLeg`.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Material de duas faces.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap "SkeletonProfileHumanoid" só conhece os 52).
- **Mixamo:** enviar `mecia-andrade_mixamo.fbx`. As ações voltam sem saia, pontas nem colheres animadas: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `mecia-andrade.glb` ou `_leve.glb` (no jogo).

## Desvios do design
- **Barra com 510 de largo, e não 600; anca 350, e não 400.** A 42°, com 600, a saia lia-se como sino.
- **Rosto e pescoço:** com os alvos do design saía manequim de pescoço comprido. `pecas.ALVOS` encurta o pescoço, envelhece a cara e encosta a orelha.
- **Joelhos:** 22° entre coxa e perna (9° além da T-pose), em vez de 14°: é o que dá os 1620 pedidos.
- **Passo:** a mão que vem à frente fica a 19 da saia, e não a 20 ou mais.
- **Faixa:** a beira de cima recolhe entre o alecrim e a marcela; direita, fazia um bico no peito.
- **Pega:** as colheres rodam 16° para fora, além dos 15 para cima.
- **Câmera:** provas a 42°, como mandou o Diretor; o design ainda fala em 52°.

## Limites conhecidos
- **Colheres a 64 px:** duas manchas de 2 a 4 px. Só se leem como colheres de perto.
- **Passo a 45° e 225°:** o pé de trás empurra a saia e faz uma ponta na barra.
- **Cabeça a 40° e 25°:** o pescoço dobra sobre si e abre uma prega de 8 junto à gola, só com zoom. A 24°, o máximo das ações, não a procurei com o mesmo zoom.
- **Leve:** mãos facetadas, com frestas entre dedos no punho fechado; de perto, use a cheia. O canto escuro do olho foi corrigido: depois do atlas, `pecas.olho_a_palpebra` avança os 12 pontos da beira dos globos até à pálpebra, sem triângulos a mais; resta um traço fino.
- **De frente a 42°** a cabeça baixa mostra touca, testa e nariz; os olhos quase não se veem.
- **Tronco × vestido:** a medida acusa 3 a 6 pontos na axila; a pele ali não existe no ficheiro.

## Dúvidas para o Designer
1. A barra de 510 serve, ou prefere mais roda mesmo com risco de sino?
2. O cabelo curto sob a touca, com o rosto seco, pode ler-se masculino de perto. Quer uma madeixa a sair na nuca ou na têmpora?
