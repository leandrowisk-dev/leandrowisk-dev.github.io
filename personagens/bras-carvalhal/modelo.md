# Brás Carvalhal, "o Lasca": modelo

Aprendiz de 23 anos, magro, 1,68 m: cesto quadrado às costas com cinco raios de roda, avental claro que era do mestre, pau de carvalho atravessado à frente. O corpo e a
roupa estão em `pecas.py`; o avental e a correia da cintura em `avental_mestre.py`; as poses de prova em `pose.py`; cesto, cargas, correias e pau vêm de `props.py`. O resto
vem de `../camponeses/comum/`, sem alteração. Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/bras-carvalhal/modelo.py            # cheia, leve, imagens, medidas e tamanho de jogo (~45 min)
... modelo.py cheia | leve                              # só uma versão, com as imagens dela
... modelo.py imagens cheia | leve                      # refaz as imagens sem exportar
... modelo.py jogo                                      # só tamanho_jogo.png (precisa das duas versões já renderizadas)
... modelo.py carga=opc_corda                           # com outra carga no cesto: opc_raios (padrão), opc_cabos, opc_corda, opc_tabuas
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 080 (limite 18 000) | 11 172 | 2048, 67% ocupado | 0,79 px/mm | 52 + 6 | 4, soma 1,0 |
| Leve | 4 931 (limite 5 000) | 3 724 | 512, 60% ocupado | 0,19 px/mm | 52 + 6 | 4, soma 1,0 |

Uma malha, um material opaco de duas faces, escala 1. `_leve.glb`: 469 kB. UV: 18 texels repetidos na cheia, 66 na leve. `_mixamo.fbx`: só os 52 ossos.
Corpo 1,68 m; com o cabelo e as varas, 1,74 m.

**Silhueta à câmera do jogo (42°) e 64 px:** de frente, a boca escura do cesto faz moldura quadrada atrás da cabeça e as cinco varas saem por cima; de lado, é uma caixa pendurada às costas; de costas, tapa-as até à barra da túnica. O avental claro e o pau grosso em diagonal fecham a leitura. Nem o Soeiro, nem o Martim, nem o Pero têm volume ali. Ver `tamanho_jogo.png`: frente, lado e costas, em cor e em cinza.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| corpo, olhos | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; sob a roupa não existe | os do corpo | 3 835 |
| cabelo_curto | `cabelo`, `cabelo_mechas`, `sobrancelha` | calota e madeixas curtas sem pente | `Head`, `Neck` | 1 264 |
| gola | `gola`, `punho_*`, `punho_boca_*` | tira com fundo de 45 por dentro; um dedo de linho no punho | tronco, `ForeArm` | 700 |
| tunica | `tunica_corpo`, `tunica_cintura`, `manga_*` | casca do tronco e do braço, costuradas vértice a vértice; franzido de 25 por cima da correia; o pano cede 6 debaixo das correias do cesto | tronco, `Arm`, `ForeArm` | 3 330 |
|  | `tunica_saia`, `saia_avesso` | grade de oito pregas que nascem na correia; avesso na barra | `Hips`, `UpLeg`, `sec_saia_*` | 1 016 |
| avental | `avental`, `avental_beirada`, `avental_avesso` | folha de couro medida em arco: três canudos, cantos virados, debrum, riscos e mancha de mão | os da túnica, no mesmo sítio | 740 |
| avental (correia) | `correia_cinta` | duas voltas, nó à esquerda, duas pontas | cintura, `sec_saia_*` nas pontas | 1 104 |
| calca | `calca_*`, `calca_boca_*`, `remendo` | tubo com joelho e pregas no tornozelo; o remendo é malha na cheia e tinta na leve | `UpLeg`, `Leg` | 1 502 |
| sapatos | `sapato_*`, `tira_*` | casca do pé, sola; tira com nó só na cheia | `Leg`, `Foot`, `ToeBase` | 1 215 |
| cesto e carga | `cesto`, `opc_raios` | Props | `sec_cesto` | 1 192 |
| cesto (correias) | `correias` | Props, assentes na túnica por cima do ombro e por baixo do braço | os da túnica por baixo de cada ponto; das costas em diante, `sec_cesto` | 332 |
| pau_de_carvalho | `pau_de_carvalho` | Props | `sec_arma` | 218 |
| (sem peça) | `forro` | versos que alguma pose mostra (`comum/avesso.py`) | os da peça de fora | 632 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`. `tunica__avesso` e `avental__avesso` são os versos. Cores e relevo do
atlas são provisórios; riscos, mancha de mão, serradura, debrum, vermelho no pescoço e cola nos dedos já estão no sítio certo.

## Variações: o que a malha já aceita
- **Tom da túnica e do cabelo:** as faces são separáveis pelo atributo `superficie` (`tunica`, `cabelo`; a sobrancelha é `cabelo`). O atlas de agora é provisório e **não** junta a
  túnica num retângulo só: quem fizer a textura final tem de a empacotar assim, ou gravar uma máscara.
- **Carga:** as quatro entram com a mesma matriz e o mesmo osso, sem tocar no resto. Exportada: `opc_raios`. As outras três foram medidas em nove poses, nas duas versões: nunca a menos de 121 da cabeça nem de 74 da túnica. Não foram renderizadas no corpo.
- **Cabelo comprido e barba:** ainda não existem. O atlas tem folga e a leve tem 69 triângulos livres, mais os 422 do forro, que se podem ceder.

## Para o Animador
As poses estão em `pose.POSES`; todas se podem chamar com `c.pecas` montado.
- **Pau:** `pose.pau(ps, PR.matriz(palma_direita_mm, direção))` leva as duas palmas às pegas e fecha os dedos. **Direita s 250, esquerda s 640, sempre.** `sec_arma` tem a origem na
  palma direita e +Z para o encaixe. Polegares para o encaixe; só na `alert` a direita e a esquerda escolhem o lado que menos torce.
- **Uma mão só:** `esq=False`. A esquerda na correia do peito é `pose._na_correia`: o ponto anda com `Spine2`.
- **Posições provadas** (mm, palma direita; direção do encaixe):

  | Ação, quadro | Palma direita | Direção | Tronco |
  |---|---|---|---|
  | parada | (-230, -260, 900) | (0,70; -0,05; 0,712) | 8° à frente |
  | `idle-loop`, 44 | (-230, -260, 860), só ela | a mesma | 8° à frente |
  | `walk-loop`, contato | (-230, -285, 885) | a mesma | 10° à frente; cesto 3° |
  | `run-loop`, contato | (-300, -250, 930), só ela | (-0,10; -0,49; 0,866) | 14° à frente |
  | `attack`, 12 | (-150, -330, 1330) | (0,04; 0,10; 0,995) | 12° à direita |
  | `attack`, 18 | (-233, -160, 1064) | (0,22; -0,866; 0,45) | 12° à frente; bacia 10° + tronco 24° à direita |
  | `hit` | (-215, -260, 1010) | (0,76; -0,10; 0,64) | 15° atrás; pé direito recua 140 |
  | `alert`, 13 | (-195, -180, 1720) | (0,995; -0,05; 0,10) | 3° atrás; ombros sobem 16° |

- **Na corrida** o pau vai 10° virado para fora: a direito, o encaixe passava à frente da cara.
- **Cesto (`sec_cesto`):** encosta às costas, a 17 da túnica. Provado com 3° em Y (passo) e 4° em X (`hit`); para lá disso
  não medi. As correias vão com a túnica do ombro ao peito e com o cesto das costas em diante: um giro grande estica-as.
- **`sec_saia_*`:** de pé, `comum/pose.soltar_saia` (já dentro de `pose.fim`). O avental usa os mesmos pesos da túnica e não se separa dela.
- **Coxa dobrada a mais de 40° (sentado, deitado de lado):** `pose.no_colo(ps, desce)`: `FE` e `FD` copiam giro **e posição** das coxas, `F` a média; depois descem 16° (sentado) ou 8° (de lado). `T`:
  78° sentado, 6° de lado, 30° ajoelhado, -18° de bruços.
- **Queda:** sentado, a base do cesto fica a 47 do chão, com a bacia a 142: ainda não pousa; é o Animador que o assenta. De lado, o cesto fica deitado entre z 52 e 430. De bruços,
  por cima dele, até 551.

## Poses testadas (mm; cheia, e leve entre parênteses quando muda)
Perna × túnica: menor folga, e quantos pontos furam. O resto é a distância menor.

| Pose | Perna × túnica | Pau ao pano | Pau à cabeça | Cesto às costas | Carga à cabeça | Cotovelo ao cesto |
|---|---|---:|---:|---:|---:|---:|
| parada | 5, 0 de 204 | 120 (224) | 219 (346) | 17 (18) | 110 (114) | 80 (99) |
| passo (`walk-loop`) | 6, 0 de 194 | 115 (221) | 208 (336) | 18 (17) | 111 (115) | 80 (98) |
| corrida (`run-loop`) | 6, 0 de 185 | 44 | 381 (540) | 18 | 102 (106) | 57 (67) |
| mão na correia (`idle-loop`, 44) | 5, 0 de 204 | 120 (214) | 235 (347) | 17 (18) | 110 (114) | 90 (104) |
| arma (`attack`, 12) | 6, 0 de 201 | 169 (189) | 148 (377) | 7 (17) | 144 | 94 (105) |
| golpe (`attack`, 18) | 6, 0 de 206 | 45 (127) | 237 (448) | 16 (15) | 110 (112) | 77 (94) |
| dano (`hit`) | 5, 0 de 205 | 194 (262) | 344 (509) | 1 (14) | 149 (153) | 85 (90) |
| alerta (`alert`, 13) | 5, 0 de 198 | 310 (378) | 101 (384) | 2 (19) | 128 (132) | 123 (137) |
| cabeça 40° à esquerda, 25° para baixo | 5, 0 de 204 | 120 (224) | 189 (246) | 17 (18) | 158 (162) | 80 (99) |
| cabeça 40° à direita, 25° para baixo | 5, 0 de 204 | 120 (224) | 221 (378) | 17 (18) | 156 (158) | 80 (99) |
| braços erguidos (prova) | 13, 0 de 203 | 501 (616) | 453 (537) | 10 (18) | 131 (134) | 99 (114) |
| ajoelhado (prova) | 3, 0 de 182 | 172 (178) | 365 (496) | 18 | 137 (138) | 90 (103) |
| sentado contra o cesto (`death`, 26) | -48, 47 de 213 | 339 (394) | 820 (858) | 2 (8) | 158 (162) | 80 (93) |
| deitado de lado (`death`, repouso) | -4, 6 de 225 | 246 (253) | 619 | 19 (20) | 130 (132) | 156 (163) |
| de bruços (prova) | -25, 27 de 289 | 388 (470) | 185 (459) | 11 (18) | 134 (137) | 105 (118) |

Parada: 946 de largo, 343 à frente, 409 atrás. Barra do avental a z 572. Solas a 0.

## Ossos extras
`sec_arma` (filho de `RightHand`, na palma), `sec_cesto` (filho de `Spine2`, em (0, 112, 1300)), `sec_saia_FE`/`FD` (filhos de `Hips`, em (±92, -130, 900)), `sec_saia_F` (0, -145, 900) e `sec_saia_T`
(0, 110, 900). Todos aceitam giro, posição e escala.

Na T-pose o pau está deitado para a frente, na palma. No `_mixamo.fbx` ele vai com `RightHand`, o cesto com `Spine2` e a túnica com `Hips` e `UpLeg`.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Material de duas faces.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap "SkeletonProfileHumanoid" só conhece os 52).
- **Mixamo:** enviar `bras-carvalhal_mixamo.fbx`. As ações voltam sem cesto nem túnica animados: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `bras-carvalhal.glb` ou `_leve.glb` (longe, muitas em cena).

## Desvios do design
- **Uma malha só.** O design pede as `opc_*` como malhas à parte no mesmo arquivo; o pedido do Diretor é uma malha. `opc_raios` vai dentro dela.
- **`sec_cesto` 28 mais à frente** (y 112, e não 140): com 140 o cesto ficava a 46 das costas, pendurado no ar.
- **Ombros:** com os alvos do design saíam estreitos e caídos. `pecas.ALVOS` alarga-os, junta também o pescoço, os olhos e as orelhas; a costura do ombro cai 22 para fora da junta, como roupa folgada.
- **Repouso da `death` a 465 de alto,** e não 430: é a largura dos ombros dele, de lado.
- **Pau na T-pose:** deitado, com o encaixe do lado do polegar (`pecas.matriz_pau`), e não para trás.
- **Corrida a 790 à frente,** e o design pede até 600 em ciclo: é o pau inclinado. Mais a prumo encurta, mas o encaixe sobe para junto da cara.
- **Mão na correia** em (112, -150, 1180), e não (120, -160, 1130): é onde a correia passa de facto.
- **`sec_saia_T`** a y 110, e não 135.
- **Câmera:** as provas são a 42°, como manda a fila; o design ainda fala em 52°.
- **Correias dos Props:** a tira saía com as faces viradas para dentro. `pecas.cesto` vira-as; `props.py` ficou como estava.

## Limites conhecidos
- **`attack`, 12:** visto de frente, o antebraço esquerdo passa à frente da cara. É a pega de 390 entre mãos com o pau a prumo.
- **Sentado:** as coxas entram na túnica até 48 por dentro. Vê-se só por baixo; da câmera, não.
- **Ajoelhado:** a prova paira 21 acima do chão; falta assentar a bacia.
- **Túnica × avental:** na corrida e no golpe a medida acusa um ponto isolado cada (17 e 44 para dentro). Não o encontrei nas imagens.
- **Deitado de lado:** a túnica abre entre as pernas e, com a câmera rente ao chão, vê-se o escuro por dentro.
- **De bruços:** dedos e barra do avental entram até 26 no chão. É só prova.
- **`hit` e `alert`, cheia:** o franzido das costas chega a 1,4 do cesto. Não toca.
- **Leve:** o rosto é simples e o olho esquerdo tem o canto borrado; de perto, use a cheia.
- **Barba por fazer e pele:** o relevo provisório faz um xadrez miúdo no pescoço. Deve sair com a pintura final.

## Dúvidas para o Designer
1. As outras cargas ficam em `.glb` à parte (uma leve por carga) ou o jogo troca malhas no mesmo arquivo? Uma malha só obriga à primeira.
2. A corrida pode ir a 790 à frente, ou prefere o pau mais a prumo?
