# Soeiro Nogueira: animação

Oito ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (64 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro. Todas ficam no lugar. `work-loop` não foi feito: fica para o fim.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–100 | 3,30 | sim | 0 | vara no ombro, peso na perna boa, mão esquerda na corda; olha por cima dos outros |
| `walk-loop` | 1–36 | 1,17 | sim | **1,15 m/s** | pé D apoia no 1, pé E no 19; a perna dura vai por fora e o corpo passa por cima dela |
| `run-loop` | 1–22 | 0,70 | sim | **2,50 m/s** | pé D apoia no 1, pé E no 12; trote de coxo |
| `attack` | 1–45 | 1,47 | não | 0 (pé D recua, avança e volta) | o pé bom recua um palmo e a vara sobe a duas mãos 1–8; **pose armada 8 a 17 (0,23 a 0,53 s)**; a bacia arranca no 15, os braços no 17; **acerta no 21 (0,67 s)**; o choque segura até o 24, com a vara a tremer; recolhe devagar |
| `hit` | 1–16 | 0,50 | não | 0 | o ombro do couro leva o golpe no 3; a vara salta na almofada e bate de volta no 6 |
| `alert` | 1–36 | 1,17 | não | 0 (pé D recua e volta) | **a cabeça vira para o inimigo até o 4 (0,10 s)**, o corpo recua; **vara apontada à garganta dele, a duas mãos, no 12 (0,37 s)**; segura até o 23 (0,73 s) |
| `order` | 1–58 | 1,90 | não | 0 | **a vara bate no chão no 8 (0,23 s) e no 13 (0,40 s)**; no alto no 23 (0,73 s), pano aberto; **a ordem vale no 36 (1,17 s)**, com a vara apontada; segura até o 46 (1,50 s) |
| `death` | 1–78 | 2,57 | não, segure o fim | 0 | crava a vara no 8 e agarra-se a ela; joelho D no chão no 24; levanta o queixo e conta os seus 29–36; a esquerda escapa no 38, apara a queda no 45 e cede; do 39 ao 53 a perna direita passa de trás para a frente, com o joelho rente ao chão; o corpo bate no ~50 e assenta até ao 53; a vara bate no 52, o chapéu no 56 e para no 64; tudo parado do 65 em diante |

- **Aviso do `attack`:** a pose armada dura 0,30 s e não está morta: o peso ainda desce para o pé de trás e a ponta recua 11 cm. Para segurar mais, pare no **13 (0,40 s)** ou toque o 8–15 mais devagar.
  O pedido era acertar em 0,60 s; ficou em **0,67 s**, porque a subida já está em 0,23 s e menos que isso não se lê.
- **Corpo do `attack`:** armado, o tronco deita 11 a 13° para trás e o peito vira 50° para o lado da vara, com o joelho de trás a 50°. Do 15 ao 22 a bacia avança 43 cm (30 cm à frente do parado) e fica 5 cm abaixo dele, o tronco cai 24° para a frente e destorce 84°, e a cabeça continua virada para o alvo. O pé bom passa à frente (48 cm); a perna fraca fica atrás, a escorar, e dobra até 40°.
- **Dano do `attack`:** quadros **20 a 21**. A ponta desce em diagonal, da direita dele para a frente: 2,1 m do chão no 20 e 1,47 m no 21 (peito de quem está de pé). Alcance 1,33 m no 20 e **1,63 m no 21**, à frente do ponto de partida (era 1,43 m).
- **`alert`** é o aviso de que ele viu o jogador, que está à frente. Do 12 em diante o jogo pode emendar em `run-loop` ou `attack`, com mistura de 0,12 a 0,20 s.
- **`order`:** a palma direita sobe a (-0,340, -0,240, 2,000) m, como no design. No 36 a ponta fica a 1,73 m à frente e a 1,70 m de altura, reta para o alvo.
- **`death`:** o corpo ocupa 1,45 × 1,74 m; com a vara caída ao lado, 2,55 × 3,56 m. Sem sangue.

## Medidas (pior quadro, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão à vara (até 3) | Vara dentro do corpo ou da roupa | Emenda com o parado |
|---|---|---|---|---|
| `idle-loop` | 0,0 | 0,1 / 0,1 | não; pousa na almofada | 0,0 |
| `walk-loop` | 3,2 num quadro só, ao tirar o pé | 0,1 / 0,1 | roça a capa, 3 | 0,0 |
| `run-loop` | 6,4 num quadro só, ao tirar o pé | 0,1 / 0,1 | roça a capa, 3 | 0,1 |
| `attack` | 0,0 | 0,4 / 2,3 | capa, 5 / 8 no 35 e no 40, ao pousar no ombro | 0,0 |
| `hit` | 0,0 | 0,1 / 0,1 | capa, 13 no 6, na batida | 0,0 |
| `alert` | 0,0 | 0,5 / 1,3 | **ponta da capa, 9 a 27 do 11 ao 25** | 0,0 |
| `order` | 0,0 | 0,5 / 2,4 | capa, 27 num quadro (33), com a vara a descer; 3 a 8 nas batidas (10 a 14) | 0,2 |
| `death` | 0,0 no apoio | 0,4 / 1,7 até largar | não | 0,0 no começo |

No quadro 1 das ações que não são ciclo, a ponta do pano de sinal fica a 2 mm da do `idle-loop`; tudo o mais emenda como na tabela.

Pouso no fim da `death` (`python3 personagens/camponeses/comum/pouso.py soeiro-nogueira [leve]`, mm entre o chão e o ponto mais baixo, cheia / leve): cabeça 2 / 7, ombro E 22 / 26, cotovelo E 18 / 26, mão E 16 / 16,
bacia 20 / 19, joelhos 23 e 18 / 28 e 21, pés 1 / 1, mão D 0 / 1. Está deitado sobre o lado esquerdo: o ombro e o cotovelo direitos ficam por cima, e a mão desce até o chão. A barra de trás da túnica entra 10 / 9 mm no chão, por baixo dele.

Braços (`comum/bracos.py`): `idle-loop`, `walk-loop` e `hit` ficam dentro do alcance humano. Fora do limite: `run-loop`, punho esquerdo de lado a 36° (limite 32°) no 13 e 14; `order`, punho direito de lado até 55° (limite 45°) do 21 ao 33, com a vara a prumo acima da cabeça;
`attack`, punho direito de lado até 55° na pose armada (7 a 18) e antebraço direito torcido a 89° (limite 85°) no 18 e 19; `alert`, punho direito de lado a 49° no 11 e 12; `death`, o mesmo punho a 50° do 28 ao 31.
No golpe e na queda há juntas que correm mais de 30° num quadro. Na `death` o ombro esquerdo torce 112° e corre 66° num quadro.

Passo por quadro na `death` (juntas, igual nas duas versões): pé direito até 189 mm (46), joelho direito 80 (5), pé esquerdo 73 (43), joelho esquerdo 70 (43), bacia 51 (46), cabeça 140 (44). A meio de dois quadros, do 38 ao 50, o ponto mais baixo fica a 11 / 10 mm dentro do chão (o pé da vara, no 45); o corpo, a 6 mm (a coxa esquerda).
O pano (túnica e capa) para no 65 e não mexe mais.

### O que pende
| Ação | Tiras do pano de sinal: ângulo mais alto (0 = horizonte) | Atravessam o corpo? |
|---|---|---|
| `idle-loop` / `walk-loop` / `run-loop` | −77° / −47° / −10° | não |
| `hit` | −23° | não |
| `attack` | +18°, 2 quadros, com a vara a descer | não |
| `alert` | +8°, 4 quadros | não |
| `order` | +7°, 3 quadros | não |
| `death` | +33° ao bater no chão (54); parado no fim | não |

As pontas do cinto andam com a túnica. O chapéu só sai na `death`.

### Roupa sobre roupa
O `base` ajusta a cópia de trabalho (`roupa_junta`, em `animacao.py`), sem mudar triângulos, UV nem textura:
- o couro que cobre o braço anda com a manga, e a manga e a túnica por baixo dele recolhem 3 a 5 cm (a metade de baixo da manga, junto à axila, afina mais): eram elas que saíam pelo couro com o braço erguido ou cruzado. Só se nota levantando a capa;
- as pontas do cinto ficam 12 mm mais à frente e levam os pesos do pano atrás delas; o alto da calça, sempre debaixo da túnica, afina 26 mm;
- a cava da túnica, junto ao ombro direito, entra 4,5 cm, e a barriga da túnica, debaixo da beira da capa, 11 mm: na `death`, na `order` e no `alert` saíam pelo couro;
- o avesso do couro cobre só uma faixa de 10 cm junto à beira; o resto recolhe para dentro do braço. Nas dobras fundas o couro vira, e o avesso ficava por cima como uma mancha escura. Vista por baixo, a capa mostra a faixa e depois a face de trás do próprio couro: o material tem de continuar com as duas faces (*double sided*), como vem no arquivo;
- o avesso dos panos recua até 32 mm (`acerto_casca.json`), para não sair pela face de fora nas dobras.

O `_mixamo.fbx` não passa por isso e continua como estava.

Fraco ou simplificado:
- `death`, 47–49: a bota direita atravessa a canela e a bota esquerdas (até 58 mm na cheia e 62 na leve), ao passar para a frente; a 52° parecem pernas que se cruzam.
- `death`, 43–46: a ponta da frente da túnica amarrota-se entre a coxa e a mão direita, com lascas do avesso à vista; quatro quadros, só de perto. A coxa já não sai pelo pano.
- `death`, fim: a capa faz ponte entre as costas e o braço de cima, até uns 6 cm acima da túnica; a beira da túnica sobre a coxa é dura, com lascas do forro escuro por baixo dela, à vista só de perto e de frente.
- `alert`: a ponta da frente da capa encosta na vara, como na tabela; no 28, de costas, duas lascas pequenas da manga no couro.
- `order`, 17 a 48, visto de costas: o antebraço sai pela face do couro, à altura do cotovelo, em vez de sair por baixo da beira; a capa não tem ossos para se abrir ali. De frente e de cima não se nota.
- `walk-loop` e `run-loop`: as pontas do cinto entram em parte nas pregas da túnica.
- `attack`, 23–24: a mão direita passa pela frente da corda.
- A capa tem dois ossos: dobra em duas abas pesadas, sem vincos miúdos. Não há osso de olho: o olhar é a cabeça.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_capa_F`, `sec_capa_T` | `mixamorig:Spine2` | abas da frente e de trás do couro: caem com o braço, escala de 0,7 a 1,1 |
| `sec_tunica_FE`, `sec_tunica_FD`, `sec_tunica_F`, `sec_tunica_T` | `mixamorig:Hips` | saia da túnica: esquerda, direita, meio e costas |
| `sec_tunica_TT` | `sec_tunica_T` | a barra de trás |
| `sec_arma` | `mixamorig:RightHand` | a vara: corre na mão e gira nela em todas as ações |
| `sec_pano_1` | `sec_arma` | o nó do pano de sinal, em volta da vara |
| `sec_pano_A`, `sec_pano_B` | `sec_pano_1` | as duas tiras: peso, atraso e vento |
| `sec_chapeu` | `mixamorig:Head` | parado na cabeça; cai na `death` |

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida, não testados numa engine. Desligue nas outras ações, e nunca ponha mola em `sec_arma`, `sec_pano_1` e `sec_chapeu`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_capa_*` | 3,0 / 0,8 / 0,6 / 0,05 | 0,5 / 0,1 / 0,8 / 0,3 |
| `sec_tunica_*` | 1,6 / 0,6 / 0,5 / 0,05 | 0,3 / 0,1 / 0,5 / 0,3 |
| `sec_pano_A`, `sec_pano_B` | 0,4 / 0,3 / 1,0 / 0,02 | 0,15 / 0,05 / 0,1 / 0 |

No Unity com Magica Cloth 2: *BoneCloth* com os `sec_tunica_*` como raízes, coxas como *Capsule Collider*, *Gravity* 0,8 e *Damping* 0,5.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Não testei os arquivos dentro de Godot, Unity ou three.js.
Todo `sec_*` tem giro, posição e escala gravados nas oito ações. Não filtre esses canais na importação: sem eles a capa e a vara saem do lugar.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos. Na importação, desligue *Remove Immutable Tracks*.
  `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. Marque *Loop Time* nos três `-loop`. Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*: sem eles a vara não sai do ombro nem corre na mão.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert`, `order` e `death`, `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `hit`, `alert` e `order` começam e acabam na pose do quadro 1 do `idle-loop`. Ao acabar, emende sem mistura. Para cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Andar**: mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

## O que se perde no Mixamo
O `soeiro-nogueira_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, capa, túnica, chapéu, vara e pano vão presos ao osso-pai: sem balanço e sem a vara correr na mão. As oito ações daqui não passam pelo Mixamo.

## Regerar
Da raiz do repositório. `TRAB`: pasta de trabalho vazia, fora do git; `MAPAS`: a pasta com `cheia/` e `leve/` que o `materiais.py` grava; `TMP_IMG`: rascunho das imagens.

```
ANIM=personagens/soeiro-nogueira/animacao.py   DESTINO=personagens/soeiro-nogueira
python3 personagens/soeiro-nogueira/modelo.py          # só se a malha mudou; depois, materiais.py aplicar
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
RETOQUE=1 python3 $ANIM base $TRAB                     # a malha que se entrega; não apaga as ações resolvidas
python3 $ANIM medir $TRAB
python3 $ANIM exportar $TRAB $MAPAS $DESTINO
python3 $ANIM gifs $DESTINO $TMP_IMG
python3 $ANIM imagens $DESTINO $TMP_IMG
python3 estudio/inspecionar_glb.py personagens/soeiro-nogueira
```
- **São duas malhas de propósito.** A queda da capa e o braço direito são muito sensíveis: 1 mm na manga muda a aba em até 26 cm num quadro. As ações resolvem-se sempre com a malha sem retoque e a tabela `acerto_casca_resolver.json`, e assim saem iguais às entregues; os retoques que só escondem pontas de pano (`RETOQUE=1`, tabela `acerto_casca.json`) entram depois.
- **A `order` vem gravada**, em `order_aprovada.npz`: `resolver` repõe-na no fim, porque com a malha de hoje o punho direito dobra demais. Para mudar a ação, use `ORDER_NOVA=1`, veja o punho no 33 e as costas, e grave de novo.
- Só uma ação mudou: o nome dela no fim de `resolver` e de `medir`. Se foi o `idle-loop`, resolva todas: as outras saem dele.
- Alguma pose mudou: apague `acerto_casca.json`, faça `RETOQUE=1 base`, `RETOQUE=1 casca $TRAB` e `RETOQUE=1 base` outra vez.
- A malha mudou: apague as duas tabelas e refaça as duas do mesmo modo, a de resolver sem `RETOQUE`. A capa vai cair diferente: veja todas as ações de frente, de costas e a 52°, sobretudo `alert` e `order`.
- `COURO_PARADO`, em `animacao.py`, é o caimento da capa que o Modelador aprovou, escrito para os pesos de hoje: se a capa mudar, tem de ser ajustado de novo.

As prévias com `_alto` são vistas a 52°; as poses-chave das duas versões estão em `rig_teste.png`.
