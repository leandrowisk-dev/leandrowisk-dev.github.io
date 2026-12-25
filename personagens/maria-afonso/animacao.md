# Maria Afonso: animação

Onze ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (64 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–105 | 3,47 | sim | 0 | respira fundo e troca o peso; a mão E corre 25 mm no cabo 14–26 e volta 36–50; olha de lado para o vizinho 46–90 |
| `walk-loop` | 1–35 | 1,13 | sim | **0,95 m/s** | pé D apoia no 1, pé E no 18; pá em pé, disco no alto |
| `run-loop` | 1–23 | 0,73 | sim | **2,15 m/s** | pé D apoia no 1, pé E no 12; mesma pega, pá mais alta |
| `attack` | 1–42 | 1,37 | não | 0 (pé D avança 35 cm e volta) | a pá sobe para trás do ombro esquerdo 1–8; segura 8–10; investe com o pé direito e **varre 11–15**, de cima para baixo, da esquerda para a direita dela; **acerta no 14 (0,43 s)**; segura 16–20; recua o pé 24–30 e volta à guarda; cancelável do 24 |
| `attack_2` | 1–62 | 2,03 | não | 0 (pé E avança 28 cm e volta) | vira a pá por cima, da esquerda para trás à direita 1–12, e as duas mãos correm para o pé do cabo; **antecipação 12–22 (0,37 a 0,70 s): agachada e torcida, disco deitado à direita, na altura do ombro**; o quadril solta no 22, o pé E entra e a pá **varre 23–28 na horizontal, da direita para a esquerda dela; acerta no 26 (0,83 s)**; segura 29–33; larga a mão E 33–47 e volta à guarda; cancelável do 34 |
| `hit` | 1–17 | 0,53 | não | 0 | dobra sobre a pá e o cabo sobe para aparar 2–6; olha por cima do ombro D, para o forno, no 9; endireita |
| `alert` | 1–34 | 1,13 | não | 0 (pé D recua e volta) | **viu o inimigo:** a cabeça fica de frente e o corpo leva o susto 1–5; o pé D recua 4–10 e a pá desce como lança; **pose forte no 12 (0,37 s)**, o disco apontado para o inimigo; segura até o 22; volta à guarda até o 34 |
| `death` | 1–74 | 2,43 | não, segure o fim | 0 | o pé do cabo bate no chão no 9 (som) e ela se apoia nele, disco no alto; as mãos escorregam; joelho D no 17, joelho E no 23; larga a pá no 27, que tomba para a frente e bate no 36 (som), para no 42; mão D no chão no 44; deita de frente até o 54, a cabeça no chão, os braços dobrados aos lados, pousados no 61; o pano assenta até o 62 e para no 70 |
| `work-loop` | 1–54 | 1,77 | sim | 0 (pé E avança 36 cm e volta) | mete o pão: recua 1–9; segura 10–12; estocada 13–16, o pão chega ao fundo do forno no 16; vira a pá de quina 17–19; **varre para a esquerda 20–25**; o disco cai pelo peso e ela o levanta com as pernas 26–38 |
| `yield` | 1–86 | 2,83 | não | 0 | rende-se: inclina a pá e pousa o disco primeiro, com cuidado, no 20 (0,63 s); acompanha o cabo e larga-o no 33; **o cabo bate no chão no 41 (1,33 s, som)** e para no 46; limpa as palmas no avental 46–61; abre as mãos, à altura da cintura, até o 75 |
| `yield-loop` | 1–181 | 6,00 | sim | 0 | rendida, de pé, mãos abertas: respira; a cabeça vira 26° para a direita dela, para onde está o fogo, e volta a olhar para ele; o carimbo balança no peito; a pá fica no chão |

- **Golpe do `attack`:** um só. Janela de dano nos quadros **12 a 15**; o disco vem de quina e cruza a frente dela entre o 13 e o 14, a 1,48 m do chão
  no 13 (de 1,61 no 12 a 1,35 no 14): peito e ombro de um alvo de 1,80 m. Alcance: o centro do disco passa a 1,2–1,4 m à frente do ponto de partida, e a borda chega a 1,56, e o arco cobre de 45° à
  esquerda a 30° à direita dela. Alvo a menos de 1,0 m leva o cabo, não o disco. O disco corre a 20 m/s. Ela não tira os olhos da frente.
- **Golpe do `attack_2`:** giro largo, em pé. Para segurar o aviso, pare no **17 (0,53 s)** ou toque o 12–22 mais devagar: nesse trecho ela ainda desce 1 cm, torce mais 5° e a pá baixa,
  e a pose aguenta parada. Do 22 ao acerto são 0,13 s. Janela de dano nos quadros **24 a 27**; o disco cruza a frente dela no 26, a 1,06 m do chão (1,13 no 24, 1,09 no 27): cintura e
  costela de um alvo de 1,80 m. Alcance: o disco passa a 2,3 m do ponto de partida, contra 1,56 no `attack`, porque ela segura pelo pé do cabo; o arco cobre de 64° à direita a 26° à
  esquerda. Alvo a menos de 1,6 m leva o cabo. O disco corre a 27 a 35 m/s. Os olhos não saem da frente.
  Distingue-se do `attack` no aviso: lá a pá sobe atrás do ombro **esquerdo**; aqui fica deitada do lado **direito** e o corpo está agachado.
- **`work-loop`** é o gesto do forno, sem dano: estocada, varrida e o disco que cai pelo peso até 0,34 m. Começa e acaba no quadro 1 do `idle-loop`: repete sem salto.
- Pegas, em mm do pé do cabo: parada, andar e correr D 500 / E 900; no `attack` D 850 / E 1240; no `attack_2` D 405 / E 105; no `alert` D 330 / E 740; no `work-loop` D 180 e E de 620 a 350.
- Largura com a pá em pé: 0,94 m no andar e 0,88 m no correr (pedido: até 1,1). Parada, com a pá atravessada, 1,8 m.
- Na `death` ela termina de bruços, rosto para a direita dela, com o carimbo no chão entre o rosto e a mão esquerda. Com a pá, 1,5 × 2,5 m
  (o design pedia 2,2 × 1,2). Sem sangue.

## `yield` e `yield-loop`: a rendição
A ferramenta é a pá (`sec_arma`). Som do pouso do disco: 0,63 s, baixo. **Som do baque do cabo: 1,33 s.** De pé, sem ajoelhar; os olhos só saem dele quando ela pousa a pá e limpa as mãos.

- **Entrar**: o `yield` parte de qualquer ponto do `idle-loop` (mistura de 0,15 a 0,20 s) e do fim do `hit` (sem mistura: é a mesma pose). De `walk-loop`, `run-loop` ou `attack`, passe
  primeiro pelo `idle-loop`. Toque-o uma vez só (`LoopOnce`, `clampWhenFinished`).
- **Ficar**: o último quadro do `yield` é o primeiro do `yield-loop`, em todos os ossos. Emende **sem mistura**. O laço tem 6,0 s, fecha sem salto e pode repetir quanto for preciso.
- **A pá no chão**: parada no laço, a 27 cm do pé mais próximo, toda à frente dela, com 1,7 m para a esquerda. Quem passar por ali pisa-a: se incomodar, tire-lhe a colisão.
- **Voltar ao `idle-loop`, se o jogo precisar**: não misture. A mistura traria a pá do chão a voar para as mãos.
  Há três saídas: (1) tocar o `yield` ao contrário, de preferência com a câmera noutro lado; (2) cortar para o `idle-loop` num quadro em que ela não se veja; (3) esconder a ferramenta (escala 0 em `sec_arma`,
  por cima da animação) e deixar no chão uma cópia solta, `props/`, na posição que o osso tem no laço; depois misturar 0,25 s, já de mãos vazias.
- **Se ela morrer rendida**: a `death` começa com a ferramenta na mão, e o mesmo aviso vale.

## Medidas (pior quadro, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão ao cabo (até 3) | Perna através da saia (até 5) | Pá no corpo ou na roupa | Emenda com o parado |
|---|---|---|---|---|---|
| `idle-loop` | 0,0 / 0,0 | 0,4 / 2,2 | 0 / 0 | não | 0,0 |
| `walk-loop` | 0,1 / 1,1 | 0,1 / 0,8 | 0 / 0,8 | não | 0,0 |
| `run-loop` | 0,1 / 0,8 | 0,1 / 0,8 | 5,2 / 6,2 | não | 0,0 |
| `attack` | 0,1 / 1,8 | 0,2 / 2,0 | 8,3 no 13 / 1,8 | não | 0,0 |
| `attack_2` | 0,1 / 1,2 | 0,2 / 1,1 | 2,1 / 2,6 | só na leve, até 14 no 26: a ponta do cabo roça o avental | 0,0 |
| `work-loop` | 0,2 / 1,5 | 0,6 / 1,6 | 5,7 / 9,3 no 16 | não | 0,0 |
| `hit` | 0,0 / 0,1 | 0,1 / 0,7 | 7,1 / 6,4 no 4 | não | 0,0 |
| `alert` | 0,0 / 0,0 | 0,3 / 1,8 | 0 / 1,3 | não | 0,0 |
| `death` | 0,0 / 0,0 | 0,7 / 1,2 até largar | **32** / 9 em trânsito, do 23 ao 29, por baixo da barra | não | 0,0 no começo |
| `yield` | 0,3 / 0,3 | 0,2 / 1,4 até largar | 0 / 0 | não | 0,0 no começo e no fim |
| `yield-loop` | 0,0 / 0,0 | sem pá | 0 / 0 | não | 0,0 (ciclo) |

`idle-loop` conferido inteiro, de 50° à direita a 50° à esquerda, a 8° e a 52° de altura, nas duas versões: nenhuma perna na frente da saia e nenhuma saia na frente do avental.
No `yield`, a pá entra no chão 0,0 / 0,6 e não passa pelo pé; no `yield-loop`, 0. Na `death`, a pá entra no chão 1,0 / 0 e a mão 0. O avental, ajoelhada, amontoa no chão em vez de atravessá-lo; deitada, ficam até 66 / 74 dele abaixo do chão, debaixo dela, sem se ver.

**Pouso no fim da `death`** (`python3 personagens/camponeses/comum/pouso.py maria-afonso [leve]`: mm entre o chão e o ponto mais baixo de cada parte, no `.glb`; negativo é dentro do chão):

| | cabeça | bacia | ombro E / D | cotovelo E / D | mão E / D | pé E / D |
|---|---|---|---|---|---|---|
| cheia | **8** (era 160) | 4 | 38 / 33 | 4 (era 340) / −8 (era 250) | 12 / −3 | 4 / 4 |
| leve | **6** | 4 | 38 / 35 | 6 / −4 | 12 / −4 | 2 / 1 |

Os joelhos ficam debaixo da saia. As pontas do lenço caem ao lado do pescoço e o carimbo fica no chão, com o meio do cordel até 9 / 24 mm dentro dele. As costas ficam a 89: ela está de bruços.

Avesso à vista onde deveria estar a face de fora, na pior de 12 vistas (cm², cheia / leve; `medir` imprime isto em todas as ações):

| | `idle-loop` | `walk-loop` | `run-loop` | `attack` | `attack_2` | `hit` | `alert` | `death` | `work-loop` | `yield` | `yield-loop` |
|---|---|---|---|---|---|---|---|---|---|---|---|
| avental | 1,0 / 1,0 | 0,5 / 2,9 | 0,5 / 4,9 | 0,5 / 7,8 | 18 no 33 / 6,4 | 1,5 / 0,5 | 1,0 / 18 no 11 | 39 / 40, no 21 | 8,8 / 2,9 | 3,4 / 4,4 | 1,5 / 1,5 |
| saia | 4,9 / 14 | 5,4 / 11 | 6,4 / 8,8 | 4,4 / 10 | 6,4 / 12 | 3,4 / 11 | 5,4 / 9,3 | 34 / 34 | 4,9 / 9,3 | 4,9 / 13 | 5,4 / 13 |

Vestido furando o avental (cm², pior de dez vistas, de 50° a 50°, a 10° e a 52°): 0 em `idle-loop`, `walk-loop`, `run-loop`, `attack` e `work-loop`; 2,6 / 0 no `hit`;
4,7 / 0 no `alert`, no canto esquerdo da barra; 36 / 66 na `death`, ao ajoelhar (14–20) e ao deitar (35 e 53–74).

O avesso foi recuado para trás da face de fora, só movendo vértices. A tabela é `acerto_casca.json` e entra no `base`. Os vértices do avesso do avental
foram depois ajustados um a um pela medida (até 5 cm na cheia, 6 na leve; não se vê, fica entre o avental e a saia). Na leve, seis deles também
trocaram de peso, para andar com a dobra debaixo do joelho (`avesso_na_dobra`): o `run-loop` caiu de 20 para 4,9 cm², num quadro só (7).

Braços (`bracos`, limites em `comum/bracos.py`): `idle-loop` todo dentro. Fora do limite, sem se ver de perto como braço torto:
- punho direito de lado, 36° (limite 32), no `walk-loop` e no `run-loop`; punho esquerdo de lado, 52° (limite 45), no `alert`, no `work-loop` e na volta do `attack`;
- antebraço esquerdo girado até 95° (limite 85) no `hit`, no `work-loop` e no 33 do `attack`;
- `death`: com a palma no chão ao lado da cabeça, ombros até −105° (52–74; limite −80); punho direito dobrado até 87° (49–52; limite 75), ao apoiar a mão; antebraço esquerdo 91° no 3; mão direita que gira 32° (47);
- passagem rápida da guarda para a pega nova: até 51° num quadro (limite 30) no 2–4 do `attack` e da `death`, e 42° no 12 do `attack`, que é o golpe.

- `yield-loop`: nenhum. `yield`: nenhum além de 3 mm de braço esticado, ao pousar o disco;
- `attack_2`: antebraço direito girado até 101° (limite 85) na antecipação, do 12 ao 23; punho esquerdo de lado, 51°, na volta (48–53).

Fraco ou simplificado:
- `yield`, 28–36: com ela dobrada, aparece uma nesga do avesso na barra do avental, menos de 5 cm². No começo o antebraço esquerdo roça o peitoral, como no `idle-loop`; no laço, encosta-lhe 7 mm (22 na leve).
- `attack_2`, 24 e 25: o joelho esquerdo levanta a barra do avental e, visto de baixo (15° ou menos), aparece uma nesga do avesso; do 24 ao 40, um vinco de poucos centímetros no canto
  direito da barra. A 52° não se vê.
- `attack_2`, 4 a 5: a mão esquerda larga o cabo depressa (37° num quadro).
- `work-loop`, 24–35: o carimbo, pendurado do peito dobrado, encosta no antebraço esquerdo.
- `work-loop`, 31–33: por baixo da barra levantada do avental aparece uma fresta de até 2 cm, na leve. Por isso ela agacha 12 cm, e não 17.
- `attack`, 8–11: na preparação, o carimbo encosta no antebraço esquerdo.
- `idle-loop`, `alert`, `hit` e a volta do `attack` e do `work-loop`: o antebraço esquerdo roça a lateral do peitoral (2 a 4 cm de contato, sem aparecer de frente nem a 52°). Vem da pega em 900 com o braço quase esticado.
- `death`: ao ajoelhar, a saia corta por instantes o canto esquerdo do avental (14–20) e, no 33–37 da leve, a ponta dele no chão.
- Saia e avental dobram por poucos ossos: caem em panos largos, sem amassado miúdo. Não há osso de olho: o olhar é a cabeça.
- O cordão do carimbo, na leve, passa de 24 a 47 mm à frente do busto, visto de perfil. O osso não resolve: o carimbo já está a 7 mm do peitoral, e o alto do cordão é preso ao peito, não ao osso.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_saia_F1`, `_T1`, `_E1`, `_D1` | `mixamorig:Hips` | metade de cima da saia: frente, trás, esquerda, direita. Abre com as coxas |
| `sec_saia_F2`, `_T2`, `_E2`, `_D2` | o `1` do mesmo lado | do joelho à barra: devolve o prumo e atrasa; ajoelhada, encurta e deita |
| `sec_avental` | `sec_saia_F1` | ponta do avental: abre o que a saia pede por baixo, e balança um pouco mais; na `death`, encurta até 0,45 para amontoar no chão |
| `sec_lenco` | `mixamorig:Head` | as duas pontas do lenço; na `death` caem para a nuca, até encostar nas costas, e a escala em X as junta (0,62) |
| `sec_carimbo` | `mixamorig:Spine2` | carimbo no cordão; na `death` sai de baixo do peito e para no chão |
| `sec_arma` | `mixamorig:RightHand` | a pá: a mão corre no cabo, o cabo gira, e na `death` ela cai sozinha; no `yield` pousa no chão e fica |

A malha da saia tem 0,8 a 1,0 de peso nesses ossos na barra e passa às coxas e ao quadril na altura do colo. Os 52 ossos Mixamo não mudaram.

Se quiser física na engine em vez do balanço gravado (desligue os canais desses ossos na animação):

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_saia_*1` | 1,6 / 0,5 / 0,4 / 0,05 | 0,3 / 0,1 / 0,5 / 0,3 |
| `sec_saia_*2` | 1,0 / 0,4 / 0,6 / 0,06 | 0,2 / 0,1 / 0,3 / 0,2 |
| `sec_avental` | 1,2 / 0,5 / 0,6 / 0,04 | 0,3 / 0,1 / 0,4 / 0,3 |
| `sec_lenco` | 0,9 / 0,4 / 0,6 / 0,02 | 0,2 / 0,1 / 0,4 / 0,3 |
| `sec_carimbo` | 0,4 / 0,3 / 1,0 / 0,03 | 0,15 / 0,05 / 0,1 / 0,2 |

São pontos de partida, sem teste em engine. No Unity com Magica Cloth 2: *BoneCloth* com os quatro `sec_saia_*1` como raízes, coxas e canelas
como *Capsule Collider*, *Gravity* 0,5 e *Damping* 0,4. Deixe a `death`, o `yield` e o `yield-loop` com o movimento gravado.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Não testei os arquivos dentro de Godot, Unity ou three.js;
reabri a cheia e a leve no Blender, e quatro quadros de cada ação batem com o cálculo até 0,02 mm, no `.glb` e no `.fbx`. Exceção, achada na revisão: no `.fbx` relido pelo Blender, a ponta da saia sai do lugar (10 mm no `yield`, 16 no `attack_2`, 57 na `death`). O `.glb` está certo.

Os `sec_saia_*` e o `sec_avental` trazem chaves de **escala e de posição**. Não filtre esses canais na importação, senão a saia sai do lugar.
Todo `sec_*` tem giro, posição e escala gravados nas onze ações, mesmo quando não muda (no `yield` e no `yield-loop` da `_leve.glb` faltam só os que nunca saem da posição de descanso, em ação nenhuma: não há nada a herdar): ao trocar de ação, o pano nunca herda a deformação da anterior.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos.
  Na importação, desligue *Remove Immutable Tracks* (vem ligado): ele apaga os canais parados dos `sec_*`, e o pano volta a herdar a escala da ação anterior.
  `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. As ações aparecem como `maria-afonso.001|attack`; marque *Loop Time* nos cinco `-loop`.
  Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*, e a `death` perde a pá caindo e a saia no chão.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `attack_2`, `hit`, `alert`, `yield` e `death`,
  `setLoop(THREE.LoopOnce)`; em `yield` e `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `attack_2`, `hit`, `alert` e `work-loop` começam e acabam na pose do quadro 1 do `idle-loop`. Ao acabar, emende sem mistura. Para
  cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Andar**: os ciclos ficam no lugar. Mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

**Peso da leve:** `maria-afonso_leve.glb` tem 1,20 MB; em 32 bits teria 1,63. `comum/encolher.py` guarda os giros em 16 bits (padrão do glTF) e, só no `yield` e no `yield-loop`, tira as chaves que a
interpolação refaz a menos de 0,1 mm e os canais que nunca saem do descanso, em nenhuma ação. Conferido em todos os quadros e em três instantes entre eles: nenhum vértice se afasta mais de 0,5 mm da versão em 32 bits
(0,3 nas ações antigas). Malha, pesos e imagens são os mesmos bytes. Os outros três arquivos continuam em 32 bits.

**Ao comparar com o `TRAB`:** as malhas de trabalho têm 2 vértices soltos na cabeça, sem triângulo, que o `.glb` não grava (o `.fbx` grava). Um conferidor que procure o ponto mais próximo acusa ali 1,8 mm constantes; nada disso se vê.

## O que se perde no Mixamo
O `maria-afonso_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, saia e avental vão presos ao quadril e às coxas, lenço à cabeça, carimbo
ao peito e pá à mão: sem balanço, sem a mão correr no cabo e sem a pá cair na morte. Ao andar, correr e bater, a perna pode aparecer através da saia, e a saia através do avental.

## Regerar
Da raiz do repositório, nesta ordem. Os três nomes:
- `TRAB`: pasta de trabalho vazia, fora do git (malhas `.blend` e uma pose `.npz` por ação; cerca de 40 MB);
- `MAPAS`: a pasta com `cheia/` e `leve/` que o `materiais.py pintar` grava, em `$MAT_TRABALHO/final/maria-afonso`;
- `DESTINO`: onde saem os quatro arquivos; a pasta do personagem, ou outra para comparar antes de trocar.

```
bash estudio/setup.sh
export MAT_TRABALHO=/caminho/mat  TRAB=/caminho/trab  TMP_IMG=/caminho/tmp
MAPAS=$MAT_TRABALHO/final/maria-afonso   DESTINO=personagens/maria-afonso
MAT=personagens/camponeses/comum/materiais.py   ANIM=personagens/maria-afonso/animacao.py

# 1. malha e pesos: regrava os cinco arquivos SEM textura e SEM ações; siga até o fim
python3 personagens/maria-afonso/modelo.py
# 2. texturas, também no _mixamo.fbx
for v in cheia leve; do for c in base pintar aplicar; do python3 $MAT $c maria-afonso $v; done; done
# 3. só se a malha mudou: tabela nova do avesso da saia e do avental
rm personagens/maria-afonso/acerto_casca.json      # antes de tudo: com a tabela velha, o `base` para
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM casca $TRAB                               # grava acerto_casca.json (sem o ajuste fino do avesso do avental)
# 4. ações, já com a tabela
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM medir $TRAB
python3 $ANIM exportar $TRAB $MAPAS $DESTINO
# 5. só na leve: giros em 16 bits e chaves ralas nas duas da rendição, para caber em 1,2 MB (o passo 4 volta a gravar tudo)
python3 personagens/camponeses/comum/encolher.py $DESTINO/maria-afonso_leve.glb $DESTINO/maria-afonso_leve.glb yield=.1 yield-loop=.1
# 6. prévias e conferência
python3 $ANIM gifs $DESTINO $TMP_IMG
python3 $ANIM imagens $DESTINO $TMP_IMG
python3 estudio/inspecionar_glb.py personagens/maria-afonso
python3 estudio/inspecionar_glb.py personagens/maria-afonso leve
```
Atalhos:
- só a textura mudou: `pintar` e `aplicar` (com ações no arquivo, `aplicar` troca só as imagens);
- só uma ação mudou: passo 4, com o nome dela no fim de `resolver` e de `medir`, no mesmo `TRAB`; depois o 5 e o 6.
  Se foi o `idle-loop`, resolva todas: as outras saem dele;
- só a malha da leve ou só a da cheia: o passo 3 vale igual, porque a tabela é uma para as duas.

Estes comandos foram executados do começo ao fim no Domingos, que usa o mesmo código. Na Maria rodei os passos 3 a 6, sem refazer `modelo.py` nem as texturas.
As prévias com `_alto` são vistas a 52°; as poses-chave das duas versões estão em `rig_teste.png`.
