# Egas Lamoso: animação

Dez ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (64 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro. Todas ficam no lugar. `work-loop` não foi feito: fica para o fim.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–120 | 3,97 | sim | 0 | a prumo, ferro no chão, mão esquerda na corrente; do 50 ao 79 baixa os olhos e endireita a medalha |
| `walk-loop` | 1–36 | 1,17 | sim | **0,75 m/s** | pé D apoia no 1, pé E no ~19; cabeça nivelada, ombros quase parados, o ferro a um palmo do chão |
| `run-loop` | 1–24 | 0,77 | sim | **1,77 m/s** | pé D apoia no 1, pé E no ~12; não corre, apressa-se, e a esquerda ergue a garnacha |
| `attack` | 1–44 | 1,43 | não | 0 (o pé D recua, o E entra, e voltam) | ergue o ferro e deita a vara 1–8; **mede, com a ponta no alvo, 8 a 17 (0,23 a 0,53 s)**; a bacia arranca no 15, os braços no 17; **acerta entre o 20 e o 21 (0,65 s)**; segura até o 24; recolhe |
| `attack_2` | 1–66 | 2,17 | não | 0 (o pé D recua, entra e volta) | as mãos correm para perto da pedra e o corpo gira 1–16; **pesa, 16 a 27 (0,50 a 0,85 s)**; **a pedra acerta no 31 (1,00 s)**; vai atrás dela, tropeça e procura o prumo 34–55 |
| `hit` | 1–18 | 0,57 | não | 0 | não recua: **o peito é atirado para trás e para a direita, contra a vara, com a pose forte no 4 e 5 (0,10 a 0,13 s)**; o punho esquerdo salta da medalha; no 8 o peso cai para a frente e para os joelhos; endireita-se do 10 em diante; os pés e o ferro não saem do sítio |
| `alert` | 1–38 | 1,23 | não | 0 (o pé D entra e volta) | **a cabeça estala para o inimigo até o 4 (0,10 s)**, o corpo recua; **vara inclinada para ele, com a pedra à altura da cara, no 12 (0,37 s)**; segura até o 24 (0,77 s) |
| `order` | 1–58 | 1,90 | não | 0 (o pé D entra e volta) | **bate o ferro uma vez no 10 (0,30 s)**; endireita a medalha 13–20; a vara deita-se sobre a mão e **a ordem vale no 34 (1,10 s)**, com o ferro no alvo; segura até o 45 (1,47 s) |
| `call_group` | 1–46 | 1,50 | não | 0 | as duas mãos sobem a vara deitada; **o chamado vale no 20 (0,63 s)**, com ela parada acima da cabeça; a pedra puxa um lado no 24, ele endireita-a no 28 e segura até o 32 |
| `death` | 1–84 | 2,77 | não, segure o fim | 0 | agarra-se à vara e oscila como a agulha, cada vez menos, 3–28; as mãos soltam-na 28–32; joelhos cedem no 34; a vara bate no 45, ressalta e para no 49; o corpo chega ao chão no ~47 e assenta até o 52, a cabeça por último, no ~60; a mão esquerda volta à medalha e fica; saia parada do 67, tudo parado do 76 em diante |

- **Aviso do `attack`:** dura 0,30 s e não está morto: o peso ainda desce para o pé de trás. Para segurar mais, pare no **13 (0,40 s)** ou toque o 8–15 mais devagar.
- **Aviso do `attack_2`:** 0,35 s, com a pedra a balançar. Para segurar mais, pare no **22 (0,70 s)**.
- **Corpo do `attack`:** a medir, o tronco deita 10° para trás e o peito vira 46° para a direita. Do 15 ao 22 a bacia avança 37 cm (26 cm à frente do parado), o tronco cai 23° para a frente e destorce 50°. O pé esquerdo entra 27 cm.
- **Dano do `attack`:** quadros **20 a 22**. A estocada vai reta ao peito, a 1,31 m do chão, um palmo à direita dele. Alcance do ferro, à frente do ponto de partida: 1,21 m no 20, **1,33 m no 21** e 1,35 m no 22.
- **Corpo do `attack_2`:** a pesar, o peito vira 60° para a direita e o tronco deita 10° para trás; no golpe a bacia avança 30 cm e o peito destorce até 51° para a esquerda no 34.
- **Dano do `attack_2`:** quadros **28 a 34**, da direita dele para a esquerda, com a pedra entre 1,28 e 1,46 m do chão: ao lado dele no 28, a 1,19 m à frente no 30 e no **31** (à sua frente) e a 1,23 m no 34. O ferro varre atrás, a até 1,0 m dele. **Fica aberto do 36 ao 55** (0,63 s).
- **Corpo do `hit`:** a cabeça anda 238 mm, a bacia 100 para trás e 68 para a direita; o peito vira 23° e deita 19° para trás no 4, depois 20° para a frente no 8; a vara inclina 14° do prumo (parada, 5°). Do 11 em diante pode ser cortado.
  A 42°, contra o quadro 1, o contorno muda na leve 42% de frente (no 4), 32% de lado (no 5), 36% de costas (no 6) e 33% a 3/4; na cheia 41, 32, 36 e 33%. Passo por quadro: bacia até 52 mm, joelhos 38, cabeça 131, mão esquerda 126.
- **`alert`** é o aviso de que ele viu o jogador, que está à frente. Do 12 em diante o jogo pode emendar em `walk-loop` ou `attack`, com mistura de 0,12 a 0,20 s.
- **`order`:** no 34 o ferro fica a 1,65 m à frente e a 1,38 m de altura, na linha do alvo.
- **`death`:** ocupa 2,70 × 1,79 m com a vara e a pedra. Sem sangue.

## Medidas (pior quadro, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão à vara (até 3) | Vara na roupa ou no corpo | Barra ao chão (menor altura) | Emenda com o parado |
|---|---|---|---|---|---|
| `idle-loop` | 0,0 | 0,1 / 0,2 | não | 7 / 7 | 0,0 |
| `walk-loop` | 3,6 num quadro só, ao tirar o pé | 0,1 / 0,3 | roça a garnacha, 1 | 6 / 7 | 0,0 |
| `run-loop` | 0,1 | 0,1 / 0,4 | não | 5 / 4 | 0,0 |
| `attack` | 1,5 | 0,3 / 0,8 | 6 no 24; raspa a folha direita, 15 no 29 | 1 / 0 | 0,0 |
| `attack_2` | a planta do pé E gira 11° do 27 ao 34, com o golpe; o centro dela anda 2 | 0,6 / 0,9 | não | 1 / −1 (17 a 26) | 0,0 |
| `hit` | 0,0 | 0,2 / 0,2 | não | 0 / 0 | 0,0 |
| `alert` | 0,1 | 0,1 / 0,6 | não | 5 / 5 | 0,0 |
| `order` | 0,1 | 0,2 / 0,6 | não | 4 / 4 | 0,0 |
| `call_group` | 0,0 | 0,2 / 0,8 | não | 6 / 5 | 0,0 |
| `death` | 0,0 no apoio | 0,2 / 0,8 até largar | roça a fita da barra ao escorregar, 18 no 40 | no chão, de propósito | 0,0 no começo |

No último quadro do `attack` a pedra fica a 3 mm do sítio dela no `idle-loop`; tudo o mais emenda a 0.

Pouso no fim da `death` (`python3 personagens/camponeses/comum/pouso.py egas-lamoso [leve]`, mm entre o chão e o ponto mais baixo, cheia / leve): cabeça 12 / 14, ombro D 1 / 2, cotovelo D 4 / −3, mão D 0 / 0,
costas 35 / 33, bacia 33 / 32, pés 1 e 44 / 1 e 44. Está deitado sobre o lado direito: o braço esquerdo fica por cima, com os dedos pousados na corrente. A vara apoia-se na cabeça de ferro e na ponta, com a haste até 1 cm acima do chão, e a pedra a 2 / 5.
Por baixo dele, a manga da cota e a fita da folha direita entram 10 e 18 no chão.

Passo por quadro na `death` (juntas, igual nas duas versões): pé D até 72 mm (43), pé E 31 (45), joelhos 87 e 32, bacia 85 (37), cabeça 114 (37), mãos 179 (5) e 158 (31, a largar a vara). A meio de dois quadros, do 38 ao 50, o pior ponto é a fita da barra, 32 / 34 mm no chão (44 para 45; nos próprios quadros, 21 / 23), que é pano por baixo dele; o corpo não passa de 4, e a ponta da vara de 13 (40).

Braços (`comum/bracos.py`): `idle-loop`, `walk-loop`, `run-loop` e `hit` ficam dentro do alcance humano. Fora do limite: `attack`, ombro esquerdo torcido a 126° (limite 90°) do 28 ao 33, ao recolher, e no 26 e no 30 o cotovelo e o punho direitos 5 a 6° além;
`attack_2`, ombro esquerdo a 93° no 7; `alert`, punho direito a 48° (limite 45°) no 12; `order`, o mesmo punho até 43° de lado (limite 32°) do 32 ao 47, a apontar; `death`, ombro esquerdo a 126° do 6 ao 28, com as duas mãos na vara em pé, e punho esquerdo a 40° no 49 a 53.
Quando a mão dá meia-volta na haste para trocar de pega (`attack` 7–10 e 26–30, `attack_2` 28–31, `call_group` 6–11 e 35–39) há juntas que correm até 125° num quadro.

### O que pende
| Ação | Pedra: quanto sai do prumo | Folhas das mangas: idem (esquerda / direita) | Atravessam o corpo? |
|---|---|---|---|
| `idle-loop` / `walk-loop` / `run-loop` | 0° / 6° / 9° | 1 / 0; 7 / 22; 16 / 18 | não |
| `hit` | 32° | 23 / 19 | não |
| `attack` | 72° | 33 / 49, ao passar por trás da vara | não |
| `attack_2` | 88°, no arco do golpe | 27 / 33 | não |
| `alert` | 72° | 24 / 34 | não |
| `order` | 72° | 6 / 32 | não |
| `call_group` | 72° | 25 / 27 | não |
| `death` | cai com a vara e para no 50 | deitam-se no chão e param no 57 e no 54 | não |

Nada sobe acima do horizonte em ação nenhuma. A medalha pende a prumo e pousa no peito.

### Roupa sobre roupa
O `base` ajusta a cópia de trabalho (`acerto_malha` e `acerto_depois`, em `animacao.py`), sem mudar UV nem textura, nem triângulos, fora os dois do remendo:
- os dois elos de cada lado, debaixo da clavícula, andam em parte com a lã em que pousam e saem 9 mm: com os braços erguidos o pano tapava-os;
- a borda do forro das folhas encosta à fita: havia uma fenda de 8 mm entre os dois, à vista com a folha deitada no chão;
- o começo da mão, dentro do punho da cota, afina: com o pulso dobrado saía um bico de pele;
- o forro vermelho que coincidia com o forro creme da manga recolhe 7 mm;
- na cheia, um retalho solto do forro (dois triângulos), que aparecia de costas como um triângulo escuro na folha esquerda, sai (`REMENDO`);
- o avesso dos panos recua (`acerto_casca.json`), para não sair pela face de fora nas dobras.

O material tem de continuar com as duas faces (*double sided*), como vem no arquivo. O `_mixamo.fbx` não passa por isto e continua como estava.

Na leve, o `.glb` guarda só as chaves de dedo que a interpolação linear não refaz (erro até 0,2° por junta): é o que o põe em 1,2 MB. O `.fbx` traz todos os quadros.

Fraco ou simplificado:
- `death`, 39–40: a barra da saia corre até uns 32 cm num quadro, ao abrir-se na queda; depois fica aberta: visto dos pés, vê-se o avesso.
- `death`, 43 a 48: a perna roça a saia por dentro ao dobrar (até 76 numa medida de malha contra malha), e junto à barra da frente abre-se uma lasca do avesso; não achei a perna a sair pela face de fora.
- `death`, fim: a folha direita, dobrada no chão, tem um rasgo pequeno no forro, na dobra; só de perto.
- `attack`, 21, a 52°, e `call_group`: uma ponta de lã passa por cima de um elo da corrente; só de perto.
- Visto de costas, com o braço levantado ou para trás (`attack` 13, `attack_2` 20, `order` 36), o ombro direito mostra um remendo mais escuro com uma ponta clara: é a pintura da cava, que no parado fica escondida. A linha entre a saia e os ombros também se vê de perto.
- `call_group`, 20: de frente, o polegar direito fica ao lado do cabo; a 45° e a 52° fecha.
- Não há osso de olho: o olhar é a cabeça.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_arma` | `mixamorig:RightHand` | a vara: corre na mão e gira nela em todas as ações |
| `sec_pedra_1` | `sec_arma` | a corrente curta da pedra: peso num fio |
| `sec_pedra_2` | `sec_pedra_1` | a pedra |
| `sec_medalha` | `mixamorig:Spine2` | o arco da frente da corrente de ofício e a medalha |
| `sec_manga_E`, `sec_manga_D` | `mixamorig:LeftArm`, `mixamorig:RightArm` | as folhas das mangas: pendem a prumo, viradas com o peito, e passam por trás do cotovelo e por fora da vara |
| `sec_garnacha_FE`, `sec_garnacha_FD`, `sec_garnacha_F`, `sec_garnacha_T` | `mixamorig:Hips` | saia: esquerda, direita, meio e costas |
| `sec_garnacha_FF`, `sec_garnacha_TT` | `sec_garnacha_F`, `sec_garnacha_T` | a barra da frente e a de trás |

Os pesos são os do modelo (até 4 ossos por vértice), menos os dos dois elos de cada lado, que levam 0,5 a 0,9 da lã. Em cada folha, o peso passa do braço para o `sec_manga_*` ao longo da boca da manga.

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida, não testados numa engine. Desligue nas outras ações, e nunca ponha mola em `sec_arma`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_garnacha_*` | 1,8 / 0,7 / 0,6 / 0,05 | 0,35 / 0,1 / 0,6 / 0,3 |
| `sec_manga_*` | 1,0 / 0,5 / 0,8 / 0,04 | 0,25 / 0,08 / 0,3 / 0,2 |
| `sec_pedra_1` → `sec_pedra_2` | 0,2 / 0,2 / 2,0 / 0,10 | 0,08 / 0,02 / 0 / 0 |
| `sec_medalha` | 2,0 / 0,7 / 1,0 / 0,03 | 0,4 / 0,1 / 0,6 / 0,2 |

No Unity com Magica Cloth 2: *BoneCloth* com os `sec_garnacha_*` como raízes, coxas como *Capsule Collider*, *Gravity* 0,8 e *Damping* 0,5.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Não testei os arquivos dentro de Godot, Unity ou three.js.
Todo `sec_*` tem giro, posição e escala gravados nas dez ações. Não filtre esses canais na importação: sem eles a vara e as folhas saem do lugar.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos. Na importação, desligue *Remove Immutable Tracks*.
  `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. Marque *Loop Time* nos três `-loop`. Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*: sem eles a vara não corre na mão.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Nas sete que não são ciclo, `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `attack_2`, `hit`, `alert`, `order` e `call_group` começam e acabam na pose do quadro 1 do `idle-loop`. Ao acabar, emende sem mistura. Para cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Andar**: mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

## O que se perde no Mixamo
O `egas-lamoso_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, garnacha, folhas, medalha, vara e pedra vão presas ao osso-pai: sem balanço e sem a vara correr na mão. As dez ações daqui não passam pelo Mixamo.

## Regerar
Da raiz do repositório. `TRAB`: pasta de trabalho vazia, fora do git; `MAPAS`: a pasta com `cheia/` e `leve/` que o `materiais.py` grava; `TMP_IMG`: rascunho das imagens.

```
ANIM=personagens/egas-lamoso/animacao.py   DESTINO=personagens/egas-lamoso
python3 personagens/egas-lamoso/modelo.py              # só se a malha mudou; depois, materiais.py aplicar
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM medir $TRAB
python3 $ANIM exportar $TRAB $MAPAS $DESTINO
python3 $ANIM gifs $DESTINO $TMP_IMG
python3 $ANIM imagens $DESTINO $TMP_IMG
python3 estudio/inspecionar_glb.py personagens/egas-lamoso
```
- Só uma ação mudou: o nome dela no fim de `resolver` e de `medir`. Se foi o `idle-loop`, resolva todas: as outras saem dele.
- A malha mudou, ou alguma pose mudou muito: apague `acerto_casca.json`, faça `base`, `resolver`, `casca $TRAB`, `base` e `resolver` outra vez.
- A folha direita é sensível: 1 mm na malha pode mudar o giro dela em 30°. Depois de mexer, veja de costas o `attack` do 32 ao 41 e o `attack_2` do 34 ao 44; `C.folha_puxa` segura o giro.

As prévias com `_alto` são vistas a 42°, como no jogo; as poses-chave das duas versões estão em `rig_teste.png`.
