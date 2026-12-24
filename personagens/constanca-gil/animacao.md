# Constança Gil: animação

Oito ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (62 ossos). Descanso em T-pose; só os `sec_saia_*2` usam escala, em `walk-loop`, `run-loop`, `attack`, `alert`, `work-loop` e `death`.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–101 | 3,33 | sim | 0 | balança 8 mm em quatro tempos; a esquerda abre e fecha; a cabeça vai de um lado ao outro |
| `walk-loop` | 1–31 | 1,00 | sim | **0,90 m/s** | pé D apoia no 1, pé E no 16 |
| `run-loop` | 1–21 | 0,67 | sim | **2,45 m/s** | pé D apoia no 1, pé E no 11; a esquerda na altura da saia |
| `attack` | 1–38 | 1,23 | não | 0 (pé E avança 35 cm e volta) | a foice sobe atrás do ombro direito 1–8, tronco aberto, a esquerda se estende para o inimigo; investe com o pé esquerdo e **corta em diagonal 9–15**, do ombro direito dela para baixo e para a esquerda; **acerta no 12 (0,37 s)**; freia e segura 16–19, com a esquerda aberta protegendo o rosto; recua o pé e volta à guarda; cancelável do 23 |
| `hit` | 1–15 | 0,47 | não | 0 (pé D recua 8,5 cm e volta) | mão no rosto no 4; corpo todo girado no 6; a saia chega ~3 quadros depois |
| `alert` | 1–34 | 1,10 | não | 0 (pé D recua 18 cm e volta) | avistou-o: susto 1–5, a cabeça vai de uma vez para a frente e o corpo para trás; a foice sobe e a mão esquerda se estende 5–11; **pose forte no 12 (0,37 s)**: braço esquerdo esticado, apontando o inimigo, foice erguida atrás do ombro direito; segura até o 22; volta à guarda. Os olhos não saem da frente |
| `death` | 1–65 | 2,13 | não, segure o fim | 0 | larga a foice 3–5, ela bate no chão no 16, tomba e para no 22; joelho D no 14, joelho E no 20; mão E no chão no 32; senta 32–38; deita 40–52; a mão E escorrega para fora e o braço D cai para trás, os dois no chão no 56; a saia murcha, freia do 57 em diante e para no 65 |
| `work-loop` | 1–36 | 1,17 | sim | 0 (pé E avança 35 cm e volta) | a foice abre para fora e para trás 1–7, na altura do rosto, peso no pé D; o pé E investe 5–9; arco de fora para dentro 9–12; a esquerda **agarra 10–12**; corta 13–14; puxa até o quadril 15–17 com giro de bacia; segura até o 23 |

- **Golpe do `attack`:** um só. Janela de dano nos quadros **11 a 13**. A lâmina vem de trás do ombro direito, a 1,78 m do chão no 9; passa a 1,50 m no 11, entra na
  frente dela a 1,32–1,22 m no 12 e sai a 1,0 m no 13: do ombro ao peito de um homem de 1,80 m. A ponta fica de 1,0 a 1,2 m à frente do ponto de partida e corre a 12 a
  16 m/s. A lâmina nunca passa a menos de 273 mm da mão esquerda. A foice vai na linha do antebraço: do 7 ao 13 o punho direito dobra até 15° para o dorso e 42° de lado.
- **Do alerta à luta**: do quadro 12 do `alert` (0,37 s) emende direto em `run-loop` ou `attack`, com mistura de 0,12 a 0,15 s.
- **`work-loop`** é a ceifa, sem dano: a esquerda agarra a 0,70 m à frente dela, 0,96 m do chão, e puxa até 0,52 m; a foice corta em 13–14, a 0,86 m do chão, e nunca
  passa a menos de 178 mm da mão esquerda. Começa e acaba no quadro 1 do `idle-loop`: repete sem salto.
- Na `death`, corpo de 1,67 × 1,21 m com os braços abertos; com a foice caída ao lado, 1,79 × 1,21 m. O chapéu fica atado. Sem sangue.

## Medidas (pior quadro de todos, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão ao cabo (até 3) | Perna fora da saia (até 5) | Mão ou punho no vestido e na saia presa (até 5) | Foice no corpo ou na roupa | Emenda com o parado |
|---|---|---|---|---|---|---|
| `idle-loop` | 0,0 / 0,0 | 0,1 / 0,2 | 0 / 0 | 0 / 0 | não | 0,0 |
| `walk-loop` | 0,1 / 0,2 | 0,1 / 0,2 | 2,3 / 0,2 | 0 / 0 | não | 0,0 |
| `run-loop` | 0,1 / 0,2 | 0,1 / 0,3 | 3,8 / 1,7 | 0 / 0 | não | 0,0 |
| `attack` | 1,9 / 1,9 | 0,1 / 0,3 | 2,8 / 2,1 | 0 / 0 | não | 0,0 |
| `hit` | 0,0 / 0,0 | 0,2 / 0,2 | 0 / 0 | 0 / 0 | não | 0,0 |
| `alert` | 0,0 / 0,1 | 0,1 / 0,2 | 0 / 3,2 | 0 / 0 | não | 0,0 |
| `death` | ver abaixo | 0,1 / 0,2 até largar | ver abaixo | 0 / 0 | não | 0,0 no começo |
| `work-loop` | 0,1 / 0,4 | 0,1 / 0,4 | 2,4 / 3,8 | 0 / 0 | não | 0,0 |

`death`, apoios: o que recebe peso escorrega, enquanto recebe, no máximo 0,0 (pés), 4,2 (joelho D, 15–29), 12,3 (joelho E, 21–39, quando já rola de lado)
e 4,1 (mão E, 32–40). Chão, no pior quadro: o corpo entra 3,6 (58); a foice 0,9 (20); o pano 8,3 / 8,8 (57); em repouso, o pano entra até 4.

**Pouso no fim da `death`** (`python3 personagens/camponeses/comum/pouso.py constanca-gil [leve]`: mm entre o chão e o ponto mais baixo de cada parte, no `.glb`):

| | cabeça | costas | bacia | ombro E / D | cotovelo E / D | mão E / D | joelho E / D | pé E / D |
|---|---|---|---|---|---|---|---|---|
| cheia | **2** | 17 | 10 | 19 / 104 | 2 / 18 | 4 / 4 | 4 / 129 | 3 / 4 |
| leve | **5** | 26 | 1 | 23 / 116 | 5 / 24 | 6 / 4 | 2 / 131 | 4 / 4 |

Ela cai sobre o lado esquerdo, três quartos de costas: o ombro direito fica alto pelo peito aberto, e o joelho direito descansa sobre a perna esquerda. A aba de trás do chapéu,
atado e rígido, deita no chão e serve de travesseiro; a cabeça, sem o chapéu, fica a 31 mm. A foice assenta no cabo e na lâmina.

**Pano da `death`:** depois da simulação, `SAIA_CAI` (em `animacao.py`) ajusta os ossos da saia em volta de seis poses: 15, 19, 25, 42, 46 e do 57 ao fim. É o que cobre os joelhos,
fecha os furos de trás e leva a barra ao chão na frente dela. `lenco_deita` mantém a ponta do lenço deitada nas costas quando ela se curva.

Fraco ou simplificado:
- `death`, avesso da saia à vista, onde o material tem uma face só. Em oito vistas em volta, o pior lado: a 52° chega a 28 cm² na cheia (49) e 36 na leve (59 em diante);
  a 25° do chão, 42 (49) e 53 (49). Conta sempre 5 a 10 cm² de dedais, lenço e aba. O que sobra é a sombra debaixo da barra, vista do lado dos pés, não um furo no pano. Os `.glb`
  saem com material de duas faces, que o cobre; no `.fbx`, ligue duas faces na engine.
- `death`, do 47 ao 52, vista do lado direito e baixo: ao tombar, a barra passa por cima da canela esquerda e ela aparece por baixo. No fim, da canela para baixo as pernas ficam de fora.
- `run-loop`: a esquerda acompanha a saia de mão fechada, perto do pano, mas não o prende: o pano não franze na mão.
- A saia de baixo cruza a saia presa, na leve, até 24 mm na `death`, 26 no `work-loop`, 19 no `attack` e 22 no `run-loop`. São duas camadas de pano: não aparece perna.
- A saia é dobrada só por oito ossos: cai e assenta como pano pesado, sem as dobras miúdas de uma simulação de malha.
- `attack`: a lâmina é fina e, vista de cima, fica de fio no 12 e no 13; o corte se lê pelo braço, pelo passo e pela foice já do outro lado, do 14 em diante. O chapéu cobre
  parte do rosto a 52°.
- `alert`: visto de frente, o braço que aponta vem direto para a câmera e fica encurtado; a 45° e a 52° lê-se inteiro.
- Não há osso de olho: o olhar é a cabeça.

## Braços dentro do alcance humano
`python3 personagens/constanca-gil/animacao.py bracos TRAB` mede cada quadro no referencial do peito (`camponeses/comum/bracos.py`: limites de ombro, cotovelo e punho, e junta que
salta mais de 30° num quadro). O que passa:

| Ação | Quadros fora |
|---|---|
| `idle-loop`, `walk-loop`, `attack`, `hit`, `alert` | nenhum |
| `run-loop` | ombro D girado até 102° (limite 90) com a foice colada à coxa; punho D 49° de lado (limite 45) no 10–12 |
| `death` | cotovelo E muda de passo 31° no 30 (limite 30) |
| `work-loop` | ombro E girado e cruzando o peito ao agarrar (11–12); punho D 54° de lado (9–12); trancos do 7 ao 14. Gesto do ofício, não refeito |

## O que mudou em relação ao design
- `attack` é golpe de combate; a ceifa, sem dano, ficou no `work-loop`.
- `alert` segue o pedido de 24/12: aponta o inimigo; saíram a palma que pede silêncio e o cabo batendo na coxa.
- `death` fica mais larga que os 0,8 m do design (1,21) porque os braços caem abertos.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_saia_F1`, `_T1`, `_E1`, `_D1` | `mixamorig:Hips` | metade de cima da saia (frente, trás, esquerda, direita): pêndulo com atraso; abre quando a perna pede |
| `sec_saia_F2`, `_T2`, `_E2`, `_D2` | o `1` do mesmo lado | do joelho à barra: atrasa mais que o de cima; também encolhe e estica |
| `sec_lenco` | `mixamorig:Neck` | ponta do lenço nas costas |
| `sec_arma` | `mixamorig:RightHand` | foice: parada na mão, solta na `death` |

Em `walk-loop`, `run-loop`, `attack`, `alert`, `work-loop` e `death`, a saia é simulada (`comum/saia.py`) direto nesses oito ossos, com inércia, peso, contato com as
pernas e chão. Eles giram, se deslocam até 146 mm, e os `2` usam escala de 0,37 a 1,39.

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida, não testados numa engine. Desligue em
`attack`, `alert`, `work-loop`, `hit` e `death` (a queda do pano já vem simulada), e nunca ponha mola em `sec_arma`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_saia_*1` | 1,6 / 0,5 / 0,4 / 0,05 | 0,3 / 0,1 / 0,5 / 0,3 |
| `sec_saia_*2` | 1,0 / 0,4 / 0,6 / 0,06 | 0,2 / 0,1 / 0,3 / 0,2 |
| `sec_lenco` | 0,9 / 0,4 / 0,6 / 0,02 | 0,2 / 0,1 / 0,4 / 0,3 |

No Unity com Magica Cloth 2: *BoneCloth* com os quatro `sec_saia_*1` como raízes, coxas e canelas como *Capsule Collider*, *Gravity* 0,5 e *Damping* 0,4.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Não testei os arquivos dentro de Godot, Unity ou three.js;
reabri a cheia e a leve no Blender, e onze quadros das oito ações batem com o cálculo até 0,01 mm, no `.glb` e no `.fbx`,
fora os vértices da gola e do avesso, que a exportação acerta para fechar frestas (até 20 mm, iguais em todas as poses).

Em `walk-loop`, `run-loop`, `attack`, `alert`, `work-loop` e `death`, os `sec_saia_*` trazem chaves de **escala e de posição**. Não filtre esses canais na importação,
senão a saia sai do lugar e as pernas aparecem.
Todo `sec_*` tem giro, posição e escala gravados nas oito ações, mesmo quando não muda: ao trocar de ação, o pano nunca herda a deformação da anterior.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos.
  Na importação, desligue *Remove Immutable Tracks* (vem ligado): ele apaga os canais parados dos `sec_*`, e o pano volta a herdar a escala da ação anterior.
  `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. As ações aparecem como `constanca-gil.001|attack`; marque *Loop Time* nos quatro `-loop`.
  Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*, e a `death` perde a foice caindo e a saia no chão.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert` e `death`,
  `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Blender**: o importador de FBX liga `sec_saia_E2` e `sec_saia_D2` ao osso-pai (*Connected*) e ignora a posição deles: desligue
  *Connected* nos dois, ou use o `.glb`.
- **Emendas**: `attack`, `hit`, `alert` e `work-loop` começam e acabam na pose do quadro 1 do `idle-loop`. Ao acabar, emende sem mistura. Para
  cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Andar**: os ciclos ficam no lugar. Mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

## O que se perde no Mixamo
O `constanca-gil_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, saia, lenço e foice vão presos ao osso-pai:
sem balanço de pano, sem foice caindo na morte. As oito ações daqui não passam pelo Mixamo.

## Regerar
`python3 personagens/constanca-gil/animacao.py base|resolver|medir|bracos|exportar|gifs|imagens` (uso no topo do arquivo). As prévias estão em
`animacoes/` (as com `_alto` são vistas a 52°) e as poses-chave das duas versões em `rig_teste.png`.
