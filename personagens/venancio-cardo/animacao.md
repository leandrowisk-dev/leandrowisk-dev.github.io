# Venâncio Cardo — Animação

O Animador acrescenta ao modelo três coisas, sem mudar forma, roupas, props nem texturas:
- 39 ossos secundários (`sec_*`) filhos dos ossos Mixamo, que continuam intactos;
- 10 ações a 30 fps no `.glb` e no `.fbx`;
- um `venancio-cardo_mixamo.fbx` só com os 52 ossos, para enviar ao Mixamo.

O descanso continua em T-pose.

**Arquivos**
- `animacao.py` (este personagem): ossos, pesos, molas e ações. O `modelo.py` o chama
  antes das saídas.
- `estudio/animacao.py` (biblioteca): FK/IK, mola dos `sec_*`, gravação das ações.
  Para conferir o `.glb`: `python3 estudio/animacao.py conferir personagens/venancio-cardo`.
- `animacoes/<ação>.gif` (10, um por ação): feitos do `venancio-cardo.glb` final num renderizador
  web (three.js), com 480 px de altura e até 1,5 MB. A câmera é fixa em 3/4 de frente, com o cajado
  inteiro no quadro e o chão xadrez, que recua a 0,60 e a 2,40 m/s no `walk-loop` e no `run-loop`.
  O `attack.gif` segue pelo `idle-loop` inteiro, para mostrar a volta ao parado.
  `estudio/animacao.py previas` faz a versão antiga, em Cycles; não a rode, porque ela os sobrescreve.

## Ações

Todas as ações estão a 30 fps. Na engine, o tempo de um quadro é (q − 1)/30 s. Nos ciclos, o
último quadro repete o primeiro (o N+1 = 1), e por isso a duração é N/30.

| Ação | Quadros | Duração | Loop | Velocidade (root) | Eventos e notas |
|---|---|---|---|---|---|
| `idle-loop` | 96 | 3,20 s | sim | 0 | respiração (1 por ciclo), peso que passa de um pé ao outro, cabeça atrasada; mão esquerda fechada à frente do ventre, com o terço pendendo por baixo; 22–68: o polegar passa três contas. É a pose de onde toda ação sai e aonde volta |
| `walk-loop` | 36 | 1,20 s | sim | **0,60 m/s** (in-place) | calcanhar E no 30 e D no 12; o cajado planta com o pé E no 30 e sai do chão no 14. O quadro 1 (pé E à frente, cajado plantado) é parecido com a guarda |
| `run-loop` | 20 | 0,67 s | sim | **2,40 m/s** (in-place) | contato D no 8 e E no 18; cajado cruzado diante do corpo, nas duas mãos; não toca o chão |
| `attack` | 36 | 1,20 s | não | 0 (o pé E avança 0,18 m e volta) | martelada em diagonal; carga 1–8; golpe 8–11; **impacto (`hit`) no 11 = 0,33 s**; segura até 17; **cancelável a partir do 19**; ponteira replanta no 28 |
| `cast` | 45 | 1,50 s | não | 0 (o pé E avança 0,10 m e volta) | a mão paira sobre a runa do livro 8–10; carrega diante do peito 14–21; **liberação (`cast`) no 22 = 0,70 s**, com a ponteira batendo no chão; segura até o 30; ponteira parada, mão volta 30–44 |
| `summon` | 90 | 3,00 s | não | 0 | **campainha (`bell`) no 13 = 0,40 s**, um só toque; escuta até 28; **chamado (`summon`) no 39**; puxa no 48 e, com o corpo todo, no 62; segura até 68; volta 68–88 |
| `hit` | 18 | 0,60 s | não | 0 (o pé D recua 0,10 m e volta) | tronco e cabeça para trás no 3–4; dobra sobre o peito no 6–7; guarda no 18 |
| `death` | 100 | 3,33 s | não (segure o fim) | root motion: o quadril termina 0,49 m à frente e 0,10 m à esquerda, de bruços sobre o ombro esquerdo | golpe no peito 1–4; crava o cajado 0,55 m à frente no 11 e se segura até 30, inclinado sobre ele; joelhos cedem 31; **joelhos no chão no 44**; mão esquerda se abre 50–61; cajado começa a cair no 64; **cajado bate no 78** (quique 78–85); **corpo no chão no 83**; pano assenta até ~95 |
| `turn_l` | 30 | 1,00 s | não | root motion: giro de +90° no quadril | pé E 10–15, pé D 15–21, ajuste 21–27 |
| `turn_r` | 30 | 1,00 s | não | root motion: giro de −90° no quadril | pé D 10–15, pé E 15–21, ajuste 21–27 |

Contato dos pés nos ciclos (para *foot IK* ou sons de passo):
- **`walk-loop`:** D apoia de 12 a 35 e E de 30 a 17 (passando a emenda). O cajado apoia de 30 a 14 (passando a emenda).
- **`run-loop`:** D apoia de 8 a 15 e E de 18 a 5 (passando a emenda).

Velocidade e pés:
- No apoio, o ponto do pé no chão recua a velocidade constante, igual à velocidade de jogo. O
  script mede 0,60 m/s no `walk-loop` e 2,40 m/s no `run-loop`, sempre no pé de apoio.
- Para o pé não patinar, a engine move a cápsula exatamente nessa velocidade.
- A ponta do cajado também recua a 0,60 m/s enquanto está plantada.

O glTF não guarda eventos. Os quadros em negrito viram, na engine:
- no Godot, uma *Method Track* no `AnimationPlayer`;
- no Unity, um `AnimationEvent` em *Import → Animation → Events*.

### Emenda com o `idle-loop`
`attack`, `cast`, `summon`, `hit` e `turn_*` começam no quadro 1 do `idle-loop` e terminam nele, em
todos os 91 ossos (`costurar` no `animacao.py`; `turn_*` com o corpo girado de 90°). Os últimos
quadros se fundem com os últimos do `idle-loop`, então a velocidade também chega na dele. Diferença
máxima entre todos os ossos (o `refazer_acoes.py` imprime esta medida como `[emenda]`):

| Ação | Posição | Rotação | Velocidade |
|---|---|---|---|
| `attack` | 0,0 mm | 0,07° | 0,65 mm e 0,35° por quadro |
| `cast` | 0,0 mm | 0,07° | 0,38 mm e 0,20° por quadro |
| `summon` | 0,0 mm | 0,07° | 0,14 mm e 0,14° por quadro |
| `hit` | 0,0 mm | 0,07° | 1,71 mm e 0,60° por quadro |
| `turn_l` | 0,0 mm | 0,07° | 0,80 mm e 0,35° por quadro |
| `turn_r` | 0,0 mm | 0,07° | 1,32 mm e 0,34° por quadro |

Toque o `idle-loop` do começo (`seek(0)`) quando a ação acabar: não precisa de *blend*. Quem
cancelar a ação no meio usa um *blend* de 0,12 a 0,20 s. Para entrar no `walk-loop` ou no
`run-loop`, comece do quadro 1 com um *blend* de 0,15 a 0,20 s.

### O que o roteiro pediu e onde aparece
- **Curvado, pescoço à frente, olhar por baixo da aba:** a guarda de jogo é a curvatura da
  apresentação (Spine 8/8/6, Neck 18), com a cabeça em −26 em vez de −34, para o rosto olhar
  à frente.
- **Andar pesado e arrastado:**
  - passo curto, de 0,36 m;
  - o pé sobe só 3,5 cm e arrasta no fim do balanço;
  - o quadril sobe pouco (±1 cm), mas cai de lado (±4°) e balança ±2,2 cm;
  - os ombros giram contra o quadril e a cabeça compensa;
  - o braço esquerdo quase não balança;
  - o cajado planta a cada passo do pé esquerdo, como apoio.
- **A mão esquerda (viva) chama:**
  - em `summon`, ela vai à pose da apresentação, palma para baixo e em garra, e puxa do chão
    duas vezes;
  - em `cast`, ela busca a força na runa do livro e a solta.
- **Toca a campainha uma vez, nunca duas:** em `summon`, ele ergue o cajado e o bate uma vez no
  chão. O sino balança pela mola.
- **Manias:**
  - no `idle-loop` e no `walk-loop`, a mão esquerda conta o terço à frente do ventre, entre a barra
    da mozeta e o cinto; no `idle-loop` o polegar passa as contas, devagar;
  - o livro balança a cada passo.

## Ações novas, em arquivo separado (`acoes/venancio_acoes.glb`)

As 10 ações acima e os `.glb`/`.fbx` do personagem não mudaram. As novas são 36 (18, mais 3 ciclos de arma curta, as parciais e as 11 do Livro proibido) e
estão num arquivo só de esqueleto (os 92 ossos do `kits/glb/corpo.glb`, sem malha, 7,1 MB) e servem no corpo cheio, no leve e com qualquer kit.

| Ação | Quadros | Duração | Efeito | Sai de | Cancela a partir de | O que se vê |
|---|---|---|---|---|---|---|
| `attack_blade` | 30 | 1,00 s | **0,30 s** (q 10) | cabeça do cajado | 0,50 s (q 16) | risca um nome no ar: recolhe o cajado atravessado no peito e abre de uma vez para a frente e a direita, na horizontal; passo curto do pé D (0,22 m, e volta) |
| `staff_bolt` | 30 | 1,00 s (repete a 1,00) | **0,30 s** (q 10) | cabeça do cajado | 0,50 s (q 16) | estocada curta: o cajado deita e recua com o ombro direito, entra o pé E e o quadril empurra a cabeça dele em linha reta, à altura do peito; coice curto e segura |
| `attack_1` | 27 | 0,90 s | **0,20 s** (q 7) | cabeça do cajado | 0,37 s (q 12, **emenda**) | golpe de cima à direita para baixo à esquerda; entra o pé E, o quadril roda antes dos ombros |
| `attack_2` | 29 | 0,97 s | **0,20 s** (q 7) | cabeça do cajado | 0,37 s (q 12, **emenda**) | revés quase horizontal, da esquerda para a direita; entra o pé D |
| `attack_3` | 36 | 1,20 s | **0,35 s** (entre q 11 e 12) | cabeça do cajado | 0,60 s (q 19) | o mais forte: volta inteira para a direita sobre a bola do pé E, o pé D crava à frente no golpe; a saia abre e chega depois |
| `breath` | 36 | 1,20 s | **0,45 s** (entre q 14 e 15) | boca | 0,80 s (q 25) | enche o peito para trás e curva-se a soprar por cima da palma E, que fica sob o queixo |
| `pit` | 42 | 1,40 s | **0,70 s** (q 22) | ponta de baixo do cajado, no chão | 0,93 s (q 29) | as duas mãos erguem o cajado a prumo e cravam-no à frente, com os joelhos a dobrar; apoia-se nele, com a haste a pender para a frente, e olha para baixo |
| `shroud` | 34 | 1,13 s | **0,40 s** (q 13) | peito | 0,67 s (q 21) | abre o braço E e fecha a manga diante do rosto; recua o pé D, encolhe-se e planta o cajado à frente do ombro direito |
| `harvest` | 42 | 1,40 s | **0,40 s** (q 13) | mão esquerda | 0,93 s (q 29) | estende a mão E baixa, palma para o chão, e puxa devagar até ao peito; nunca fecha o punho |
| `shovel_smash` | 38 | 1,27 s | **0,45 s** (entre q 14 e 15) | lâmina da pá (`arma_t1`) | 0,85 s (repete) | ergue a pá por trás do ombro a duas mãos, segura, e desce-a de chapa com o passo do pé E |
| `snuff` | 32 | 1,07 s | **0,35 s** (entre q 11 e 12) | em volta dele, 3 m | 0,60 s (q 19) | inclina o castiçal (`arma_t2`) para a frente do rosto, varre as velas com a manga E e fica curvado, de braços abertos |
| `ult_tenebrae` | 44 | 1,47 s | **0,60 s** (q 19) | em volta dele | 0,83 s (q 26) | recolhe-se curvado e ergue-se em cruz: cajado levantado do chão de um lado, palma para cima do outro, rosto ao alto |
| `dash` | 26 | 0,87 s | **0,10 s** (q 4); desliza até 0,45 s | corpo | 0,45 s (**emendas**) | cai para a frente baixo e comprido, cajado deitado ao longo do corpo, braço E dobrado à frente com o punho fechado na barra da mozeta ou do manto; trava no pé E |
| `scythe_spin` | 34 | 1,13 s | **0,45 s** (entre q 14 e 15) | lâmina da gadanha (`arma_t3`) | 0,95 s (repete) | abre as pernas, torce-se para a direita e ceifa rente às coxas, da direita para a esquerda, até atrás do lado E |
| `ult_white_night` | 42 | 1,40 s | **0,45 s** (entre q 14 e 15) | em volta dele, 8 m | 0,87 s (q 27) | deita o cajado de través diante de si, nas duas mãos, baixa-o um palmo como quem fecha uma tampa e não se mexe mais |
| `ult_ossuary` | 56 | 1,87 s | **0,90 s** (q 28) | chão à frente dele | 1,10 s (q 34) | entra com o pé D e crava o cajado (0,40 s); desce de pernas abertas, mete a mão E em garra no ar baixo e puxa sem que nada suba (0,60 a 0,80 s); de rompante leva a garra acima da cabeça e fica inclinado para trás, escorado no cajado, a olhar para o alto |
| `burst` | 32 | 1,07 s | **0,45 s** (entre q 14 e 15) | mão esquerda (o estouro é no alvo) | 0,67 s (q 21) | estende a mão E aberta, começa a fechar, e arranca: punho junto do ombro, enquanto a D empurra o cajado; a ponteira não sai do chão |
| `order` | 34 | 1,13 s | **0,35 s** (entre q 11 e 12) | cabeça do cajado | 0,60 s (q 19) | endireita as costas, deita o cajado para a frente de braço estendido e acena com a cabeça; pés parados, a mão E nem larga o terço |

Todas a 30 fps, no lugar (root 0). Começam e terminam no quadro 1 do `idle-loop` em todos os ossos (0,0 mm; 0,07°), menos o começo
do `attack_2` e do `attack_3`, que saem da pose do golpe anterior. Toque o `idle-loop` do começo ao acabar. Cancelando no meio, *blend* de 0,12 a 0,20 s. Use o segundo do efeito, não o quadro.

**Ponto de onde sai o efeito** (metros; vale para as armas dos níveis 0 a 6, com até 4 cm de diferença):

| Ação | Osso e posição local nele (glTF) | No instante do efeito, no espaço do modelo (x, y, z; a frente é +z) |
|---|---|---|
| `attack_blade` | `mixamorig:RightHand` (−0,017; 0,093; 0,815) | (−0,30; 1,25; 1,34); a cabeça vai da esquerda para a direita dele, então a lâmina sai reta para +z |
| `staff_bolt` | o mesmo | (−0,27; 1,34; 1,55); a bola segue reta para +z, na horizontal. Não use o eixo da haste: ela sobe 9° |
| `wand_1` | `mixamorig:RightHand` (−0,061; 0,348; 0,168) | (−0,30; 1,29; 0,97) por cima do parado; a andar e a correr muda com o passo |
| `wand_2` | o mesmo | (−0,36; 1,25; 0,94) por cima do parado; a andar e a correr muda com o passo |
| `burst` | `mixamorig:LeftHand` (0,02; 0,09; 0,02) | (0,46; 1,47; 0,28) |
| `order` | `mixamorig:RightHand` (−0,017; 0,093; 0,815) | (−0,34; 1,60; 1,31) |
| `attack_1` | `mixamorig:RightHand` (−0,017; 0,093; 0,815) | (−0,13; 1,20; 1,41) |
| `attack_2` | o mesmo | (−0,20; 1,18; 1,36) |
| `attack_3` | o mesmo | (−0,34; 1,15; 1,46) |
| `breath` | `mixamorig:Head` (0; 0; 0,13) | (−0,09; 1,29; 0,50); sopre para +z, uns 15° para baixo. A cabeça inclina 23°, então não use o eixo dela |
| `pit` | `mixamorig:RightHand` (−0,03; 0,10; −1,145) | (−0,14; 0; 0,63), igual em todos os níveis |
| `shroud` | `mixamorig:Spine2` (0; 0,05; 0,15) | (−0,10; 1,13; 0,08) |
| `harvest` | `mixamorig:LeftHand` (0,02; 0,09; 0,02) | (0,31; 1,02; 0,88), e a mão chega ao peito em 0,93 s: (0,05; 1,29; 0,42). O fio de calor acaba na mão, siga o osso |
| `shovel_smash` | `mixamorig:RightHand` (−0,045; 0,10; 0,80) | centro da lâmina (−0,25; 1,22; 1,54); ponta a z = 1,70 |
| `snuff` | centro do corpo; as chamas em `mixamorig:RightHand` (−0,09; 0,12; 0,80) | anel a partir de (0; 1,0; 0). A manga passa pelas velas de 0,28 a 0,35 s |
| `dash` | os pés | pegadas em (0,12; 0; 0,39) e (−0,14; 0; −0,10); o corpo ocupa de z = −0,9 (ponta do cajado) a +0,75 |
| `scythe_spin` | `mixamorig:RightHand` (−0,017; 0,093; 0,95) = onde a lâmina prende | (−0,01; 0,76; 1,53) |
| `ult_white_night` | centro do corpo | (0; 0; 0). A barra vai de (−1,12; 1,20; 0,48) a (0,84; 1,20; 0,48) |
| `ult_ossuary` | palma E: `mixamorig:LeftHand` (0,02; 0,09; 0,02). Pé do cajado: `mixamorig:RightHand` (−0,03; 0,10; −1,145) | palma (0,35; 1,28; 0,51), a subir a 9 m/s. Pé do cajado (−0,45; 0; 0,60), cravado de 0,40 a 1,40 s, igual em todos os níveis |
| `ult_tenebrae` | centro do corpo | círculo em volta de (0; 0; 0). Mão E (0,55; 1,65; 0,19), cabeça do cajado (−0,73; 2,35; 0,20) |

**A sequência `attack_1` → `attack_2` → `attack_3`**

| | `attack_1` | `attack_2` | `attack_3` |
|---|---|---|---|
| Sentido da cabeça do cajado | direita dele → esquerda | esquerda → direita | volta inteira, acaba na direita |
| Janela de dano | 0,17 a 0,25 s | 0,15 a 0,24 s | 0,30 a 0,38 s à frente; 0,10 a 0,38 s se ferir em volta |
| Arco varrido (0° = frente, + = esquerda dele) | −118° a +33° (151°) | +40° a −52° (92°) | 360° |
| Arco dentro da janela | −24° a +20° | +19° a −35° | +34° a −36° |
| Alcance: centro da cabeça do cajado / ponta dela (níveis 0 a 6) | 1,42 m / 1,55 a 1,63 m | 1,37 m / 1,52 a 1,58 m | 1,50 m / 1,65 a 1,70 m |
| Altura da cabeça do cajado no efeito | 1,20 m | 1,18 m | 1,15 m |

- **Emendar:** o quadro 1 do seguinte é a pose do anterior no q 12 (0,367 s): 0,0 mm e 0,2° em todos os ossos. Corte aí e entre
  no seguinte pelo começo. Se o jogador aperta antes, guarde o toque e espere o q 12.
- **Se aperta depois do q 12:** até ao q 16 (0,50 s) entre com *blend* de 0,08 s; o corpo está parado na pose, só a barra e a campainha
  diferem (até 18 cm). Depois do q 16 recomece no `attack_1` com 0,12 s.
- **Sem novo toque**, cada um volta sozinho ao `idle-loop` (0,0 mm; 0,07°).
- Alvo a 1,2 m (centro): a cabeça do cajado passa pela metade de trás do corpo dele e a haste pela da frente. Em cheio, 1,35 a 1,50 m.
- O corpo não sai do lugar: entra com o pé e volta. No `attack_3` o giro está nos ossos (Hips), não na raiz.

**O braço esquerdo nos golpes** (`attack_1`, `attack_2`, `attack_3`, `attack_blade`, `scythe_spin`)
- Vai preso ao peito (`segue`), sempre à frente do plano do manto: a manga não sai pela lateral do Manto de Finados nem fura a romeira. Só mudou
  ele (ombro, braço, mão, dedos), o terço e as ombreiras do lado esquerdo; tronco, pernas, braço direito, arma, tempos e acertos são os de antes.
- `attack_1`: a mão fecha-se no peito e puxa para o cinto, contra o golpe. `attack_2`: solta-se, passa em arco por cima do livro e
  espalma-se em baixo, à frente. `attack_3`: recolhida na volta; no golpe o cotovelo abre, com o punho à ilharga. `attack_blade`: avança
  aberta diante do peito, palma para baixo. `scythe_spin`: aponta à frente enquanto arma e recolhe-se ao queixo para o cabo passar por baixo.
- O primeiro quadro do `attack_2` e o do `attack_3` mudaram com o q 12 do golpe anterior, porque são a mesma pose. **Troque as três juntas.**
- Folga da arma ao braço esquerdo, com o castiçal, a Foice e a arma 6: 156 mm no `attack_1` (q 4), 361 no `attack_2`, 362 no `attack_3`,
  283 no `attack_blade`, 77 no `scythe_spin` (q 20; com a Foice, 102).

**A haste e o capuz do Manto de Finados** (`pit` e `shroud`)
- O capuz avança muito à frente do rosto. Nestas duas ações a haste passa por fora dele: nenhum cruzamento, medido a cada meio quadro.

  | Menor folga ao `cabeca_manto_t1` (leve) | Armas 0, 1 e 3 | Castiçal (2) | Arma 6 | Foice |
  |---|---|---|---|---|
  | `shroud` | 41 mm (q 16) | 41 mm (q 16) | 31 mm (q 24) | 42 mm (q 13) |
  | `pit` | 34 mm (q 27) | 32 mm (q 26) | 24 mm (q 5 e meio) | 33 mm (q 26 e meio) |

- `shroud`: a mão e o cajado ficam 10 cm mais à frente e à direita, e a cabeça levanta 5°. `pit`: a ponta crava no mesmo sítio e no mesmo
  instante; a haste entra por fora do capuz (q 4 a 7), bate a 6° do prumo e deita-se até 8° enquanto ele se apoia; a cabeça levanta 6 a 9° e
  a mão E larga a haste um quadro mais cedo (q 32).
- Tronco, pernas e pés são os de antes nas duas; no `shroud` também o braço esquerdo. Ao mexer no braço direito ou na cabeça, volte a medir.

**`shovel_smash`, `snuff` e `ult_tenebrae`**
- **Pá, janela de dano:** 0,42 a 0,48 s. A lâmina desce de 1,56 m para 0,86 m de altura, a 1,4 a 1,6 m dele; a ponta chega a 1,70 m. Apanha
  de frente quem tem o centro a 1,8 m. A face está a 9° do sentido da pancada: bate de chapa.
- **Pá, repetir a cada 0,85 s:** corte aos 0,85 s e recomece no quadro 1 com *blend* de 0,10 s. Visto em movimento, três pancadas
  seguidas a 52°: não salta. A pá já vem a subir e continua a subir, sem parar (a cabeça nunca anda menos de 0,10 m por quadro).
- **Castiçal de sete velas (`arma_t2`, 407 mm):** medido nas 26 ações, não toca em nada. Menor folga ao capuz: 37 mm no `dash` (q 6), 40 mm no
  `run-loop` (q 12), 75 mm no `attack_blade` (q 5) e 130 mm ou mais nas outras. À manga e à mão E: 50 mm no `snuff` (q 6), 153 mm no `run-loop`
  (q 12), 265 mm no `scythe_spin` (q 21), 332 mm ou mais nas outras. À saia: 266 mm no `attack` (q 15), 324 mm ou mais nas outras.
- **`ult_tenebrae`:** para voltar a andar, corte aos 0,83 s com *blend* de 0,20 a 0,25 s. As velas à volta são do jogo.

**`dash`, `scythe_spin` e `ult_white_night`**
- **`dash`, o que o jogo faz:** leva o corpo 5 m para a frente entre 0,10 e 0,45 s (uns 14 m/s). Os pés não dão passos: deslizam em pose,
  um à frente e outro de rasto; a ideia é essa. O pano já foi simulado a sentir o avanço, não some vento.
- **`dash`, o braço esquerdo:** nunca passa para trás, para caber em todas as roupas e dentro da abertura do Manto de Finados. A mão vai presa ao
  peito (`segue`): atrasa-se na queda, aperta-se devagar durante o deslize e, na travagem, o embalo afasta-a do peito (q 15) antes de voltar
  ao terço. Não fura as roupas 0, 1, 1b, 3, 6 nem o manto; entra no livro da cintura (ver as simplificações). O resto do corpo, o pano e a arma são os de antes.
- **`dash`, as emendas, todas aos 0,45 s:** `walk-loop` entrando nos 0,97 s dele, com 0,15 s (o pé E já está à frente, os pés quase não
  escorregam); `run-loop` entrando nos 0,57 s dele, com 0,12 s; `attack_1` do começo, com 0,10 s; `idle-loop`: deixe a ação acabar, ou
  0,20 s. Entrar no `walk-loop` pelo começo faz o pé E escorregar o dobro.
- **`scythe_spin`, arco:** a cabeça da haste vai de −94° a +91° (0° = frente, + = esquerda dele) e a ponta de uma lâmina que siga à frente
  dela chega a +122°: 216° no total. Janela de dano 0,37 a 0,55 s (a ponta da lâmina passa de −25° a +100°).
- **`scythe_spin`, alcance:** 1,55 m na cabeça da haste. Com lâmina de prova de 0,9 m, a ponta chega a 1,59 m se ela sair a 90° da haste,
  1,93 m a 115° e 2,10 m a 130°. **Os 2,6 m não cabem no corpo**: ou o rasto da lâmina os desenha, ou baixe o alcance.
- **`scythe_spin`, altura da lâmina:** 0,75 a 0,93 m no corte à frente (cintura e coxa); no fim, atrás do lado esquerdo, a ponta desce a
  0,28 m. Nunca toca o chão nem o corpo.
- **`scythe_spin`, como montar a lâmina (para os Props):** com ele parado, a lâmina tem de sair da haste para a frente e para a esquerda
  dele, a 55° da frente; no osso `mixamorig:RightHand`, a direção é (−0,98; −0,20; 0) a 90° da haste, ou (−0,89; −0,18; 0,42) a
  115°. Assim corta deitada e com a ponta à frente. Noutro lado, chega de pé ou de costas (`gume` na `NOVAS` muda isto).
- **Lâmina de prova nas outras ações** (0,9 m, nesse lado, a 115°): fica a 30 cm ou mais do corpo em todas as 26 (a mais perto é o `run-loop`,
  307 mm no q 12; no `dash`, 318 mm no q 7). No chão entra em três: `attack` (0,44 m, q 14), `shovel_smash` (0,20 m, q 19) e `death`
  (0,51 m, q 78). Com a gadanha na mão, não use as duas primeiras; na `death`, a lâmina tem de se soltar ou sumir.
- **`scythe_spin`, repetir a cada 0,95 s:** corte aos 0,95 s e recomece com 0,10 s. Ele passa um instante parado na guarda entre as duas.
- **`ult_white_night` vinda do `hit`:** comece-a em qualquer ponto do `hit` com 0,10 s. O primeiro gesto é encolher-se, que é como o `hit` o
  deixa; medido aos 0,03, 0,13 e 0,30 s. Do 0,45 ao 0,85 s nenhum osso do corpo mexe (0,4 mm); só o pano assenta.
- **Silhuetas a 52°:** a `ult_white_night` é a única com uma barra a toda a largura diante do corpo, a `ult_tenebrae` a única em cruz e de
  braços ao alto. Vistas exatamente de perfil, as duas perdem quase tudo: a barra fica apontada à câmara. Aí manda o efeito.

**`ult_ossuary`** (a Besta do Ossário)
- **Tempos:** 0 a 0,30 s ergue o cajado e recua o pé E; **0,40 s** o cajado bate e o pé D assenta (pó, som); 0,60 s a garra prende; 0,63 a 0,83 s o corpo
  puxa, a tremer, e a mão só sobe 5 cm; 0,83 a 1,00 s o rompante; 1,00 a 1,33 s segura, com a cabeça ainda a subir; 1,87 s fim. A palma está em
  (0,22; 0,67; 0,72) aos 0,60 s, (0,22; 0,72; 0,68) aos 0,80 s, (0,35; 1,28; 0,51) aos 0,90 s e (0,39; 1,83; 0,01) aos 1,00 s.
- **A Besta:** comece a `spawn` dela aos 0,90 s, com o centro a 2,5 m dele se ela lhe der as costas e a 3 m se o olhar de frente (os ossos dela vão de −1,6 a +2,2 m do centro). A terra pode rachar já desde os 0,40 s, no pé do cajado.
- **Entrar, sempre pelo começo:** `idle-loop` em qualquer ponto 0,10 s; `run-loop` 0,12 a 0,20 s; `walk-loop` 0,15 s; `hit` (dos 0,20 s dele) 0,10 s;
  `dash` (dos 0,45 s dele) 0,12 s. Em quatro fases da corrida, nem o cajado nem o castiçal cruzam o corpo ou os capuzes durante a mistura (o próprio `run-loop` já toca o capuz do Manto em duas delas, antes de ela começar).
- **Sair:** deixá-la acabar e tocar o `idle-loop` do começo, sem mistura. Cancelada aos 1,10 s: `run-loop` ou `walk-loop` com 0,20 a 0,25 s; `idle-loop` com
  0,20 s; `attack_1` com 0,15 s. Um `hit` entra a qualquer altura com 0,10 s. Para o `walk-loop` e o `idle-loop`, o pé do cajado passa até 65 e 40 mm
  abaixo do chão durante 0,1 s (na `pit` são 150 e 110).
- **Silhueta:** a única em diagonal: mão E em garra no alto, braço D estendido e em baixo, haste deitada 12° para trás com ele. A 42°, de lado (90°), a mão no alto fica
  à frente do capuz e lê-se menos.
- **Folgas**, corpos cheio e leve, roupas `t0`, `t1`, `t3`, `t6`, Do Claustro, Da Cova e Manto, armas 0, 1b, 2, 3, 6 e Foice, a cada meio quadro: a arma não cruza nada;
  menor folga 48 mm ao corpo, 41 à saia Do Claustro, 109 à Da Cova, 30 ao Manto (arma 6, q 3, ainda na pose do parado). A manga E passa a 37 mm do
  capuz do Manto (q 29) e a 111 ou mais dos outros. Pé do cajado: 3 mm abaixo do chão no máximo.

**Usar**
- Godot: importe `venancio_acoes.glb` como *Animation Library* e some a biblioteca ao `AnimationPlayer` do corpo. Use as mesmas
  opções de importação do corpo (se ele tem BoneMap ou *Overwrite Axis*, aqui também). Não testado: não há Godot aqui.
- Num `.glb` só, sem Blender: `python3 acoes_novas.py anexar kits/glb_leve/corpo.glb acoes/venancio_acoes.glb saida.glb`. Casa
  pelos nomes dos ossos; malha, texturas e ações que já existem passam iguais.
- three.js: some `gltfAcoes.animations` às do corpo; os clipes tocam no mesmo `AnimationMixer`.

**Refazer e criar as próximas** (`acoes_novas.py`; o cabeçalho explica os canais):
`python3 acoes_novas.py <cena.blend> [ação ...] --medir`. Pedir uma ação troca só essa no arquivo. O script reusa o
`animacao.py` (IK, pano, molas, emenda) e acrescenta:
- `braco_do_cajado`: escolhe, na ação inteira, o giro da mão em volta da haste e o do cotovelo que menos dobram o punho;
- `braco_do_livro`: limita o punho esquerdo a 28° e gira o antebraço para a manga cair para baixo;
- punho fechado de verdade (`punho`), mão presa ao tronco (`segue`), a mozeta sem tremor de um quadro e o
  fio do terço mais pesado (`TERCO`);
- `medir-kits`: arma e peças de cada nível contra o corpo, na malha dos `.glb`;
- `vem=("attack_1", 12)`: a ação começa na pose e no pano de outra, para encadear; `giro`, `anda` e `haste` (as duas mãos no cajado);
- `desliza` e `vento`: o pano e os pendentes sentem um avanço que a ação não faz (`dash`); `gume`: para onde a lâmina da gadanha se estende;
- `chapa`: a mão gira a haste até a lâmina larga olhar para onde bate; `vao`: a distância entre as duas mãos, que pode deslizar;
- `cabeca=0.6`: alivia o giro da cabeça, que fazia a gola do escapulário furar a mozeta na nuca.

**A cena de que o script precisa** (`cena.blend`, que não vai para o repositório) refaz-se em uns 14 min:
`VENANCIO_GLB=/caminho/rascunho.glb VENANCIO_BLEND=/caminho/cena.blend python3 modelo.py`. O `VENANCIO_GLB` é obrigatório aqui: com
ele nada do personagem é regravado; sem ele o `modelo.py` refaz os `.glb`/`.fbx` aprovados. Provado: a `harvest` gerada da cena nova
é igual à da antiga (0,0 mm) e os arquivos aprovados ficaram com o mesmo md5.

Prévias: `animacoes/<ação>.gif` (45°) e `<ação>_alto.gif` (52°), feitas com `acoes/previa.js`; no fim entra o começo do `idle-loop`. `ult_ossuary_manto*.gif` é com o Manto de Finados e
`ult_ossuary_folha.png` mostra 12 quadros a 42°, de frente, a 45°, de lado e de costas, nas duas roupas. `attack_123.gif` e
`attack_123_alto.gif` mostram a sequência encadeada nos quadros de emenda (`seq=attack_1:12,attack_2:12,attack_3:37`).
`shovel_smash_repete*.gif` e `scythe_spin_repete*.gif`: três golpes seguidos com a mistura do jogo (`mistura=0.10`). O `scythe_spin` está com o `arma_t3` atual, ainda sem lâmina.

**Medido em todos os quadros**

| | `attack_blade` | `burst` | `order` |
|---|---|---|---|
| Punho direito: lado / flexão / torção | 37° / 44° / 52° | 15° / 12° / 29° | 27° / 50° / 43° |
| Punho esquerdo: lado / flexão | 28° / 18° | 25° / 27° | 26° / 8° |
| Cotovelo mais alto que o ombro | nunca | nunca | nunca |
| Cajado até o tronco (menor folga) | 101 mm | 171 mm | 214 mm |
| Arma dos níveis 0 a 6 contra corpo e peças (menor folga) | 25 mm | 67 mm | 46 mm |
| Ponta da arma no chão | encosta | até 2 mm abaixo (q 3) | encosta |
| Perna na saia, cajado na saia, mão no pano | nada | nada | nada |

| | `attack_1` | `attack_2` | `attack_3` | `breath` | `pit` | `shroud` | `harvest` |
|---|---|---|---|---|---|---|---|
| Punho direito: lado / flexão / torção | 48° / 49° / 46° | 35° / 54° / 72° | 29° / 52° / 72° | 15° / 20° / 36° | 36° / 24° / 30° | 30° / 22° / 26° | 12° / 14° / 32° |
| Punho esquerdo: lado / flexão | 24° / 14° | 24° / 20° | 27° / 21° | 28° / 14° | 24° / 25° | 24° / 21° | 28° / 28° |
| Cotovelo mais alto que o ombro | 1 mm (q 6) | nunca | nunca | nunca | nunca | nunca | nunca |
| Cajado até o tronco (menor folga) | 130 mm | 73 mm | 74 mm | 182 mm | 141 mm | 194 mm | 171 mm |
| Arma dos níveis 0 a 6 contra corpo e peças | 37 mm | 41 mm | 32 mm | 45 mm | 12 mm | 21 mm | 10 mm |
| Perna para fora da saia | nada | 2 mm (1 vértice) | 3 mm (1) | nada | 2 mm (1) | 3 mm (1) | nada |
| Cajado na saia, mão no pano | nada | nada | nada | nada | nada | nada | nada |

| | `shovel_smash` | `snuff` | `ult_tenebrae` |
|---|---|---|---|
| Punho direito: lado / flexão / torção | 55° / 58° / 60° | 19° / 22° / 29° | 30° / 48° / 41° |
| Punho esquerdo: lado / flexão | 24° / 28° | 28° / 21° | 26° / 18° |
| Cotovelo mais alto que o ombro | nunca | o esquerdo, 96 mm: a mão está à altura do rosto | o esquerdo, 95 mm: o braço está erguido |
| Cajado até o tronco (menor folga) | 161 mm | 181 mm | 128 mm |
| Arma dos níveis 0 a 6 contra corpo e peças | 27 mm | 13 mm | 18 mm |
| Perna para fora da saia | 4 mm (3 vértices) | nada | nada |

| | `dash` | `scythe_spin` | `ult_white_night` |
|---|---|---|---|
| Punho direito: lado / flexão / torção | 34° / 14° / 20° | 56° / 58° / 36° | 26° / 33° / 45° |
| Punho esquerdo: lado / flexão | 28° / 12° | 24° / 21° | 26° / 27° |
| Cotovelo mais alto que o ombro | nunca | nunca | nunca |
| Cajado até o tronco (menor folga) | 169 mm | 133 mm | 173 mm |
| Arma dos níveis 0 a 6 contra corpo e peças | 25 mm | 16 mm | 27 mm |
| Perna para fora da saia | nada | 4 mm (5 vértices) | nada |

| | `ult_ossuary` |
|---|---|
| Punho direito: lado / flexão / torção | 22° / 20° / 27° |
| Punho esquerdo: lado / flexão | 26° / 28° |
| Cotovelo mais alto que o ombro | o esquerdo, 169 mm (q 31): o braço está erguido, com o cotovelo a 130 a 150° |
| Cajado até o tronco (menor folga) | 227 mm |
| Arma contra corpo e peças | 30 mm |
| Perna para fora da saia | nada |

**Simplificações**
- `ult_ossuary`: com o Manto de Finados, a manga esquerda afunda na romeira por cima do cotovelo ao baixar o braço, até 116 mm no corpo leve (q 46) e 24 no cheio, como
  na `ult_tenebrae` (110 mm); fica por dentro. Com o braço no alto, a ombreira esquerda mergulha na mozeta, também como na `ult_tenebrae`. A palma vira dentro da
  manga (96° no pulso, coberto). O fio do terço balança reto (q 16 a 18 e 48 a 51).
- `ult_white_night`: a palma esquerda vira para baixo com a boca da manga pendurada; o giro (119°) fica no pulso, coberto. No q 10 e meio a
  boca da manga roça a haste que sobe.
- `dash`: com o corpo dobrado, a beira de baixo da manga esquerda entra 3 a 4 cm entre o ventre e a coxa (q 3 a 14). Fica tapada pela própria
  manga e pelo livro. A mesma manga entra no livro da cintura, até 41 mm (q 3 a 13). A borla do terço mergulha na saia só na ponta (q 11 a 13).
- `scythe_spin`: com o tronco dobrado, a manga esquerda recolhida afunda até 37 mm no hábito, entre o braço e o ventre (q 16, 17, 24 e 25); não
  aparece. O braço esquerdo faz contrapeso, não segura a haste:
  com 1,14 m de cabo atrás da mão, as duas mãos obrigariam o cabo a atravessar o corpo.
- `burst`: a palma vira para cima dentro da manga. O giro (119°) fica todo no pulso, coberto pela manga e pelo terço.
- Mozeta: nos gestos largos a camada de baixo aparece em riscos de milímetros na nuca e atrás do ombro direito (até 2 cm² no
  `attack_2`, q 12). O `attack`, o `burst` e o `attack_blade` aprovados têm o mesmo; vem dos pesos da gola do escapulário e do ombro do
  hábito. Aliviar mais só no modelo (esconder o que fica debaixo da mozeta).
- `breath`: a palma vira para cima dentro da manga (128° no pulso, coberto pela manga). No `breath` (q 8 a 12) e no `pit` (q 13 a 18) a dobra
  da axila encosta 2 a 3 cm no escapulário, debaixo do braço; não se vê.
- `shovel_smash`: o braço esquerdo cruza o peito, e o alto da manga entra até 5 cm no escapulário, debaixo da mozeta; não se vê.
- `ult_tenebrae`: a palma vira para cima dentro da manga (122° no pulso, coberto).
- `shroud`: fecha a manga, não um manto inteiro (ele não tem capa). A proteção à volta é do jogo.
- O terço é um osso só: no gesto rápido o fio balança reto, até 50° do prumo.
- `attack_blade`: a manga esquerda encosta 4 mm no hábito no q 6 (não aparece).
- `attack_3`: na volta, a manga esquerda afunda até 24 mm no escapulário, do lado de dentro (q 6 a 10; não aparece).
- `attack_1`: no q 13 a manga esquerda roça o canto do livro da cintura (só no corpo cheio). No resto deste e nos outros quatro não lhe toca.
- As peças dos kits tocam a roupa nos gestos largos, como já fazem no `attack` e no `cast`.

### `staff_bolt`: folgas e diferença para a `attack_blade`

A `attack_blade` varre na horizontal, da esquerda para a direita, e entra com o pé D; a `staff_bolt` vai em linha reta para a frente e entra com o
pé E. Vista a 42° de lado, em diagonal e de trás, a haste cruza o corpo numa e aponta em frente na outra, também a 64 px. De frente é mais parecido:
a cabeça do cajado desce no ecrã do lado direito dele nas duas.

| Arma e kit | Cabeça da arma ao capuz e às peças de cabeça | Cabeça da arma às ombreiras | Haste às ombreiras | Menor folga de toda a arma a tudo |
|---|---|---|---|---|
| 0 | 291 mm | 330 mm | 154 mm | 29 mm |
| 1 | 278 | 336 | 155 | 32 |
| 1b (Vara de Cinza) | 284 | 355 | 166 | 20 |
| 2 | 226 | 285 | 143 | 29 |
| 3 | 278 | 339 | 135 | 30 |
| 4 | 231 | 312 | 138 | 29 |
| 5 | 229 | 296 | 153 | 29 |
| 6 | 229 | 270 | 115 | 18 |

Medido no corpo leve, a cada meio quadro; nada se atravessa. A menor folga é da haste ao que pende do cinto, a sair (q 3) e a voltar (q 23).
Punho direito 45° / 55° / 60° (lado / flexão / torção); cotovelos sempre abaixo do ombro; pés parados do q 9 ao 17. A cancelar aos 0,50 s para andar,
correr, repetir ou `attack_blade`, o maior passo por quadro é de 190 mm nos pés e 175 nas mãos.

**O que fica:** do q 13 ao 17 abre-se um risco curto na mozeta, atrás da axila direita, como em outros gestos largos; não se vê a 42° de longe.
A inclinação do tronco esconde o rosto no golpe. As ombreiras do kit 3 entram mais na roupa do que na `attack_blade`, sem se notar.

Prévias: `staff_bolt.gif`, e `staff_bolt_e_blade.gif` com as duas alternadas e a mistura do jogo (0,10 s); cada uma com a `_alto`.

### Arma curta: `idle_light-loop`, `walk_light-loop`, `run_light-loop`

Parado, andar e correr com espada curta, faca ou maça na mão direita. Substituem os três ciclos do cajado enquanto a arma for curta;
servem no corpo cheio, no leve e com os kits.

| Ação | Quadros | Duração | Velocidade | O que se vê |
|---|---|---|---|---|
| `idle_light-loop` | 96 | 3,20 s | 0 | peso nas pernas, não num cajado; varinha à direita e à frente, a subir uns 30°; cotovelo direito em baixo, dobrado a 90°, e mão um palmo abaixo do ombro; esquerda junto ao corpo, manga a cair ao longo da anca |
| `walk_light-loop` | 36 | 1,20 s | 0,60 m/s | tronco direito, ombro da arma travado; é o braço esquerdo que balança |
| `run_light-loop` | 20 | 0,67 s | 2,40 m/s | inclinado, arma à frente do ombro, os dois braços a bombear curto |

- São ciclos: não têm efeito nem cancelamento. Entram e saem em qualquer ponto, com *blend* de 0,15 s.
- Pés, joelhos e quadril são os do `walk-loop` e do `run-loop` (0,0 mm de diferença no ciclo inteiro). Dá para trocar de arma a andar,
  mantendo o segundo do ciclo.
- **Encaixe da arma:** osso `mixamorig:RightHand`, meio do punho em (−0,032; 0,104; 0,010), arma ao longo de (−0,098; 0,835; 0,542): rodada 57° na palma,
  do polegar para os dedos, e 6° para dentro dela. A Varinha já vem assim no `.glb`; outra arma curta tem de vir igual.
- **Dedos:** são os da Varinha (punho de Ø 22 mm, seguro nos dedos). A Varinha é a única arma que usa estes ciclos; uma espada curta ou maça de cabo grosso
  precisa de dedos próprios por cima. A `drink` não mexe na mão direita; os ciclos do Livro têm as duas mãos deles.
- **Quanto se vê:** a varinha tem 24 cm fora da mão. Na câmera do jogo veem-se pelo menos 9 a 12 cm de frente, 16 ou mais de lado e 22 ou mais
  de costas. O pior lado é virado 45° com a direita para a câmera (315°): 4 a 6 cm, porque aponta para quem vê.

Medido com a Varinha, no corpo cheio e no leve, com os kits 0 a 6 e a linha Do Claustro (1b).
Ela fica a mais de 160 mm do corpo e das peças de cabeça e peito, e a 31 mm ou mais do antebraço e das braçadeiras, nos três ciclos.

| | `idle_light-loop` | `walk_light-loop` | `run_light-loop` |
|---|---|---|---|
| Menor folga da manga esquerda à saia | mais de 45 mm | 24 mm | 32 mm |
| Menor folga do terço à saia e ao livro | mais de 45 mm | mais de 45 mm | 15 mm |
| Punho direito, dobra | 22° | 22° | 22° |
| Desvio entre arma e antebraço | 12° | 12° | 12° |
| Emenda do ciclo | 0,0 mm | 0,0 mm | 0,0 mm |
| Maior passo por quadro: pés / mãos / barra | 0 / 1 / 2 mm | 52 / 12 / 47 mm | 80 / 45 / 194 mm |

Em *blends* de 0,15 s entre estes, os do cajado e o `attack_1`, o maior passo por quadro é de 143 mm nos pés e 198 mm nas mãos
(o pior caso das mãos é sair do `attack_1`).

**Defeitos que ficam**
- Só a Varinha foi medida; outra arma curta tem de ser medida de novo.
- `run_light-loop`: a perna roça a saia por dentro 2 a 4 mm em três quadros e a barra
  desce 4 mm abaixo do chão num quadro. O tinteiro toca a perna por baixo do pano a andar e a correr, como
  no `walk-loop` e no `run-loop`.
- Não há `hit`, `turn_*`, `dash` nem `death` de arma curta: os atuais começam na guarda do cajado e, na `death`, a mão fica erguida como se
  ainda segurasse uma haste.
- Não testado em engine; só em three.js.

Prévias: `animacoes/<ação>.gif` (45°) e `<ação>_alto.gif` (câmera do jogo, 42°), com a Varinha.
O chão dos GIFs não anda, por isso os pés parecem recuar: é o ciclo no lugar.

### Varinha: `wand_1` e `wand_2` (parciais, por cima de outra ação)

| Ação | Quadros | Duração | Efeito | Cancela e repete a partir de | Por cima de | O que se vê |
|---|---|---|---|---|---|---|
| `wand_1` | 21 | 0,70 s | **0,12 s** | 0,35 s | `idle_light-loop`, `walk_light-loop`, `run_light-loop` | seco e direto, de cima para baixo: a mão recolhe curto, o pulso arma a ponta para cima, o braço vai em frente e o pulso estala no fim com a ponta no alvo |
| `wand_2` | 22,5 | 0,75 s | **0,12 s** | 0,35 s | os mesmos | de revés, da esquerda dele para a direita: a mão cruza diante do peito, palma para baixo e ponta para a esquerda; abre, estala no alvo e acaba um pouco para fora |

O efeito cai entre dois quadros: use o segundo. A última chave da `wand_2` está em 0,75 s exatos, meio quadro depois da anterior.
Começam e acabam no quadro 1 do `idle_light-loop` (0,0 mm). Alternadas, 1-2-1-2; repetir a mesma também serve.

**Máscara: `Spine` e tudo o que pende dele** (igual nas duas)
- Entram: `Spine`, `Spine1`, `Spine2`, `Neck`, `Head`, `LeftShoulder`, `LeftArm`, `LeftForeArm`, `LeftHand`, `RightShoulder`, `RightArm`,
  `RightForeArm`, `RightHand`, os dedos das duas mãos, `sec_capa_*`, `sec_ombro_*`, `sec_rosario_1`, `sec_campainha_1`, `sec_matraca_1`.
- Ficam no ciclo: `Hips`, as duas pernas e pés, `sec_barra_*`, `sec_corrente_*`, `sec_livro` e tudo o mais que pende de `Hips`.
- *Blend* de 0,08 s a entrar e entre um tiro e o outro, e 0,10 s a sair (dentro da duração). No Godot: `AnimationNodeOneShot` com o filtro nestes ossos.
- O arquivo traz as pernas imóveis no parado: sem máscara, só serve parado.

**De onde sai o tiro.** Da ponta: leia o ponto do osso no instante do efeito, porque com o passo ele anda até 21 cm para os lados e desce até 24 cm.
Mande a bola para o alvo, na horizontal. No efeito a varinha aponta em frente: até 9° para os lados e, para cima, 4 a 14° na `wand_1` e −1 a 9° na `wand_2`.

**O braço.** Medido por cima do parado; a andar e a correr os ângulos são os mesmos e a mão desce até mais 8 cm em relação ao ombro.

| | Dobra do cotovelo | Desvio entre varinha e antebraço | Dobra do punho | Mão abaixo do ombro |
|---|---|---|---|---|
| Guarda | 92° | 12° | 22° | 145 mm |
| `wand_1`, armada (0,07 s) | 105° | 38° | 5°, para o polegar | 127 mm |
| `wand_1`, tiro (0,12 s) | 37° | 11° | 23° | 109 mm |
| `wand_1`, braço esticado (0,20 s) | 24° | 8° | 27° | 102 mm |
| `wand_1`, volta (0,35 s) | 45° | 12° | 22° | 130 mm |
| `wand_2`, armada (0,07 s) | 87° | 38° | 5°, para o polegar | 159 mm |
| `wand_2`, tiro (0,12 s) | 37° | 14° | 21° | 117 mm |
| `wand_2`, braço esticado (0,20 s) | 25° | 11° | 24° | 105 mm |
| `wand_2`, volta (0,35 s) | 41° | 12° | 22° | 129 mm |

O punho dobra só no plano da palma, no máximo 28° (`wand_1`, q 5); o estalo são 33° em dois quadros. A clavícula fica até 12° do descanso e o tronco roda até 14° sobre a bacia,
parado. O cotovelo aponta para baixo e fica sempre abaixo do ombro. A mão esquerda só sobe 5 cm, devagar, para a manga não tocar na saia a correr.
`NA_PALMA`, `PARA_DENTRO`, `PEGA` e `DESVIO` no `acoes_novas.py` são os do `kits/varinha.py`; `solta` diz quanto o pulso arma.

**Mão na varinha.** Pega nos dedos: polegar deitado e indicador quase esticado ao comprido dela, médio a apoiar, anular e mindinho à volta do punho.
Indicador e médio tocam-na, anular e polegar ficam a 1 mm, o mindinho a 3. O fim do punho passa a 28 mm ou mais do antebraço. Estes dedos só existem nos `*_light-loop`,
na `wand_1` e na `wand_2`. Em `hit`, `turn_*`, `dash` e `death` a mão ainda fecha como no cajado.
**Com a Varinha na mão, toque sempre por cima os ossos `mixamorig:RightHand{Index,Middle,Ring,Pinky,Thumb}1..3` do `idle_light-loop`** (são constantes: basta o quadro 1).

**Folgas.** Medidas quadro a quadro com a Varinha, por cima dos três ciclos (4 fases do passo; 2 no parado) e com os kits 0 a 6 e 1b. Nada se atravessa. Menor folga em mm:

| Ciclo | Antebraço direito a corpo e peças | Manga esquerda à saia | Terço à saia | Varinha a tudo |
|---|---|---|---|---|
| `idle_light-loop` | mais de 30 | mais de 30 | mais de 30 | mais de 30 |
| `walk_light-loop` | 24, à saia (`wand_2`) | 22 (`wand_2`), 26 (`wand_1`) | mais de 30 | mais de 30 |
| `run_light-loop` | mais de 30 | 14 (`wand_2`), 16 (`wand_1`) | 27 | mais de 30 |

Na cadeia 1-2-1 a cada 0,35 s também nada se atravessa; o mais justo, a correr, é a manga esquerda à saia (11 mm) e o terço (15 mm).

**Vista a 135° e a 180°.** A 135° o capuz tapa a mão e o braço no instante do tiro; só a ponta da varinha aparece por cima dele, e na `wand_2` vê-se melhor a armação.
A 180° veem-se o antebraço e a varinha ao lado do capuz.

**O que fica**
- **Mozeta:** com o braço no ar, o canto direito dela ainda sobe 45 a 59 mm em relação à guarda (56 a 69 com o gesto anterior). O resto é do peso da malha: esse canto
  segue o braço a 79%, e nem `sec_capa_*` nem `sec_ombro_*` lhe pegam.
- **`death` com a Varinha:** a ponta pousa no chão (0 mm) do q 87 ao fim, sem entrar nele, mas a varinha não fica deitada: sobe 21° até à mão, que nesta `death` fica
  7 cm no ar, como se ainda segurasse o cajado. Para a deitar é preciso uma `death` de arma curta.
- **De frente**, a varinha aponta para a câmera e quase não se vê no tiro: o que se lê é o braço a descer (`wand_1`) ou a abrir de lado (`wand_2`), e o rasto.
- A mão anda até 246 mm num quadro, a correr: é o preço de atirar em 0,12 s. O rasto do efeito ajuda.

Prévias: `wand_1.gif` e `wand_2.gif` (por cima do `walk_light-loop`), `wand_1_e_2.gif` (1-2-1-2 a 0,35 s, parado), cada uma com a `_alto`. Folha das duas, a 45° e na câmera do jogo: `wand_1_e_2_folha.jpg`. A mão de perto: `varinha_mao.jpg`.

### Beber: `drink` e `drink_run` (parciais, por cima de outra ação)

| Ação | Quadros | Duração | Efeito | Cancela a partir de | Por cima de |
|---|---|---|---|---|---|
| `drink` | 18 | 0,60 s | **0,25 s** | 0,40 s | `idle-loop`, `walk-loop`, `idle_light-loop`, `walk_light-loop`, `run_light-loop` |
| `drink_run` | 18 | 0,60 s | **0,25 s** | 0,40 s | só `run-loop` |

A esquerda sai do cinto com o frasco, sobe à frente do peito, vira-o na boca com a cabeça para trás e o cotovelo aberto (0,25 a 0,40 s) e volta.

**Máscara** (só estes ossos vêm da ação; tudo o resto, incluindo `Hips`, pernas, `Spine`, `Spine1`, `Spine2`, `sec_barra_*` e `sec_capa_*`, fica no ciclo)
- `drink`: `LeftShoulder`, `LeftArm`, `LeftForeArm`, `LeftHand` e os dedos dela, `Neck`, `Head`, `sec_ombro_E1`, `sec_ombro_E2`, `sec_rosario_1`.
- `drink_run`: os mesmos e mais `RightShoulder`, `RightArm`, `RightForeArm`, `RightHand` e os dedos dela, `sec_ombro_D1`, `sec_ombro_D2`,
  `sec_campainha_1`, `sec_matraca_1`.
- A coluna fica de fora de propósito: com ela, a mão direita andaria e o cajado escorregava no chão a cada passo.
- *Blend* de 0,08 s a entrar e 0,10 s a sair (dentro dos 0,60 s). No Godot: `AnimationNodeOneShot` com o filtro ligado nestes ossos.

**A mão direita**
- **Cajado e Foice, parado e a andar; armas curtas, sempre:** não muda nada. A esquerda já vai livre nestes ciclos.
- **Cajado e Foice a correr:** o `run-loop` leva a haste atravessada à frente do peito, nas duas mãos, por onde o frasco passa. A `drink_run`
  baixa a cabeça da arma para a frente, como uma lança, só com a direita, e volta a cruzá-la. O braço direito cai do ombro, com o cotovelo
  em baixo, dobrado a 100°, e a mão à frente (do q 5 ao 14 desce 0,86 ou mais; 1 = a prumo). A `drink` por cima do `run-loop` **atravessa** a arma.
- Durante um golpe a duas mãos não se bebe: a esquerda largaria a haste.

**O frasco.** Osso `mixamorig:LeftHand`. Meio do bojo em (0,066; 0,085; 0); fundo do vidro em (0,066; 0,085; −0,048); a boca aponta para +Z do osso
(um frasco modelado de pé em +Y gira +90° em X). **Vê-se de 0,06 a 0,51 s.** Sem rolha. No efeito, parado, o bojo está em (−0,03; 1,59; 0,37), no espaço do modelo.
Feito para a forma A do conceito (bojo de 96 mm). A forma B, mais fina, pede outro fecho dos dedos e o meio em x ≈ 0,046.

Provado em 12 fases do ciclo com a malha do braço, e em 4 com armas e peças (cajados 0, 3 e 6, Vara de Cinza, Foice, Varinha; kits 0 a 6 e 1b).
Só o fio do terço se atravessa, num quadro da `drink_run` (abaixo); menor folga em mm:

| Mão e manga à saia, cinto e livro | Frasco ao capuz | Mão e frasco às peças de cabeça | Frasco às peças do peito | Arma à saia, no `drink_run` |
|---|---|---|---|---|
| 3 (`run_light-loop`), 3 a 39 nos outros | 36 | 25 | 78 | mais de 120 |

**O que fica**
- `drink_run`: no q 2 de uma das 4 fases do passo (0,5) o fio do terço entra na saia. Vem do braço esquerdo, igual ao da `drink`.
- `run_light-loop`: num quadro de uma das fases a barra da manga passa a 3 mm da saia ou do livro.
- A mão chega a andar 253 mm num quadro, a correr. É o preço de pôr o frasco na boca em 0,25 s.
- De costas vê-se a manga subir e uma nesga do frasco por cima do capuz; o rosto só se vê de frente e de lado.
- O arquivo traz o resto do corpo imóvel no parado (ou no `run-loop`): sozinha, sem máscara, serve só para ver.

Prévias: `drink.gif` (parado, cajado), `drink_a_andar.gif` (`walk_light-loop`, Varinha), `drink_run.gif` (Foice), cada uma com a `_alto`. O frasco é de prova.

### Livro proibido: o conjunto `*_book` (11 ações)

O Grimório (`arma_grimorio_t1`) vai aberto na mão **esquerda**, com a palma por baixo da lombada; a direita vai vazia e faz os gestos. Com ele na mão usa-se este
conjunto e mais nenhum: as outras ações fecham ou viram a mão esquerda e o livro atravessa o corpo.

| Ação | Quadros | Duração | Efeito | Cancela a partir de | O que se vê |
|---|---|---|---|---|---|
| `idle_book-loop` | 96 | 3,20 s | não | sempre | o livro desce devagar com a expiração e, uma vez por volta (2,0 s), ele ajeita-o com um puxão curto; a direita paira aberta junto da página |
| `walk_book-loop` | 36 | 1,20 s, 0,60 m/s | não | sempre | o livro cai um pouco a cada passo; a direita balança solta |
| `run_book-loop` | 20 | 0,67 s, 2,40 m/s | não | sempre | o livro à frente do ombro esquerdo, fora do capuz do Manto; a direita bombeia curto |
| `dash_book` | 26 | 0,87 s | **0,10 s**; desliza até 0,45 s | 0,45 s | o corpo da `dash`; o livro sobe à frente do rosto como uma bandeja e a direita vai de rasto, aberta |
| `hit_book` | 18 | 0,60 s | não | como a `hit` | o golpe atira o livro para cima, o tronco dobra e a direita vem proteger a página |
| `death_book` | 100 | 3,33 s | não (segure o fim) | nunca | a direita agarra o peito; de joelhos, o livro ainda na mão; ao tombar, o antebraço vira e o livro cai **de páginas para o chão**, com a mão em cima e o fio do terço deitado na capa |
| `book_page` | 27 | 0,90 s | **0,35 s** (entre q 11 e 12) | 0,60 s (q 19, **repete**) | golpe fraco: a direita passa rente à página e aponta em frente, à altura do ombro e um pouco para o lado direito dele; quase só o braço |
| `book_command` | 33 | 1,10 s | **0,35 s** (entre q 11 e 12) | 0,60 s (q 19) | ordem: a direita abre-se toda para o lado e varre para a frente, à altura do ombro; o livro sobe 20 cm |
| `book_cast` | 33 | 1,10 s | **0,45 s** (entre q 14 e 15) | 0,70 s (q 22) | a direita sobe da página, para no alto de 0,24 a 0,34 s e empurra para a frente e para baixo, com o peso do tronco |
| `drink_book` | 18 | 0,60 s | **0,25 s** | 0,40 s | bebe com a **direita**; por cima de `idle_book-loop` e `walk_book-loop` |
| `drink_run_book` | 18 | 0,60 s | **0,25 s** | 0,40 s | o mesmo, por cima de `run_book-loop` |

Corpo, pernas, tempos e velocidades são os de `idle_light-loop`, `walk_light-loop`, `run_light-loop`, `dash`, `hit` e `death` (0,0 mm nos ciclos; nas outras só difere
a emenda de um a sete quadros nas pontas, porque estas saem do `idle_book-loop`).

**Trocar de conjunto ao equipar o livro**

| Jogo pede | Sem o livro | Com o livro |
|---|---|---|
| parado, andar, correr | `idle-loop` / `idle_light-loop`, e os outros dois | `idle_book-loop`, `walk_book-loop`, `run_book-loop` |
| desviar, dano, morrer | `dash`, `hit`, `death` | `dash_book`, `hit_book`, `death_book` |
| ataque fraco | conforme a arma | `book_page` |
| dar ordens | `order` | `book_command` |
| qualquer magia | `burst`, `harvest`, `cast`… | `book_cast` |
| beber | `drink`, `drink_run` | `drink_book`, `drink_run_book` |

- Trocar a andar ou a correr: mantenha o segundo do ciclo, os pés são os mesmos. *Blend* de 0,15 s e mostre o livro no meio dele, com o clarão.
- Os três ciclos misturam-se entre si como os `*_light-loop`: 0,15 s.
- `turn_l` e `turn_r` não têm versão com o livro: rode o personagem com o `idle_book-loop` ou o `walk_book-loop`.

**Emendas.** `book_*`, `hit_book`, `dash_book` e `drink_book` começam e acabam no quadro 1 do `idle_book-loop` (0,0 mm; 0,06°); a `death_book` só começa.
A `drink_run_book` começa e acaba no quadro 1 do `run_book-loop`.
- `book_page` repetida: corte aos 0,60 s e recomece com 0,10 s. Provado com quatro seguidas: a mão anda no máximo 190 mm num quadro, menos do que na `book_command`
  sozinha (240 mm), e a esquerda 31 mm.
- `book_command` e `book_cast` entram em qualquer ponto da `book_page` com 0,10 s (provado aos 0,10, 0,20, 0,30, 0,40, 0,50, 0,60 e 0,75 s).
  Só entrando entre 0,07 e 0,13 s a mão passa rente demais: toca a página 2 mm (`book_command`) e 9 mm (`book_cast`) num instante.
- Canceladas aos 0,60 ou 0,70 s, seguem com 0,10 s para `book_page`, `walk_book-loop`, `run_book-loop`, `hit_book` ou `dash_book`.

**A andar e a correr.** As `book_*` servem inteiras (parado) ou como parciais por cima de `walk_book-loop` e `run_book-loop`, com a **mesma máscara da Varinha**: `Spine` e
tudo o que pende dele. O livro e as mãos ficam livres do corpo em 4 fases do passo. A correr, a barra da manga esquerda mergulha na saia
em alguns quadros (`book_cast` e `book_page`), e nas pontas da ação a manga direita roça-a até 20 mm, também a andar.

**Máscara de `drink_book` e `drink_run_book`:** `RightShoulder`, `RightArm`, `RightForeArm`, `RightHand` e os dedos dela, `Neck`, `Head`, `sec_ombro_D1`, `sec_ombro_D2`,
`sec_campainha_1`, `sec_matraca_1`. *Blend* de 0,08 s a entrar e 0,10 s a sair.

**O frasco na direita.** Osso `mixamorig:RightHand`, meio do bojo em **(−0,066; 0,085; 0)**, a boca para +Z do osso: um frasco modelado de pé em +Y gira **+90° em X**, como na
esquerda. Vê-se de 0,06 a 0,51 s.

**Ponto de onde sai o efeito** (metros; a frente é +z)

| Ação | Osso e posição local nele (glTF) | No instante do efeito, no espaço do modelo |
|---|---|---|
| `book_page` | `mixamorig:RightHand` (−0,04; 0,17; 0), a ponta dos dedos | (−0,26; 1,55; 0,76); mande a bola para +z. O braço aponta 14° para a direita dele e um pouco para cima: a direção é a do alvo, não a do braço |
| `book_command` | o mesmo | (−0,26; 1,31; 0,85); a mão vem da direita dele (0,24 s) e acaba em frente (0,40 s) |
| `book_cast` | o mesmo | (−0,16; 1,23; 0,90); as páginas podem acender logo aos 0,10 s, quando a mão lhes passa por cima |
| luz das páginas, em todas | `mixamorig:LeftHand` (0,094; 0,212; 0,004) | (0,45; 1,19; 0,48) na `book_page`; siga o osso |

**`death_book`, o livro no chão.** Bate aos **2,65 s** (q 80) e quica 1 cm. Não é preciso escondê-lo nem largá-lo: fica deitado, com o ponto mais baixo a 1 mm do chão. Se
o jogo o quiser soltar aí, ponha-o no centro (0,76; 0,10; 0,94), com as páginas para −y e a cabeça da lombada para (0,71; 0; 0,71). A luz das páginas fica virada para o chão:
apague-a entre 2,4 e 2,65 s.

**Medido em todos os quadros**, corpo leve, kits `0`, `t1`, `t3`, `t6`, `t1b`, `cova_t1` e `manto_t1`

| | Cotovelo esq. (dobra) | Punho esq. | Cotovelo dir. | Punho dir. | Livro mais baixo |
|---|---|---|---|---|---|
| `idle_book-loop` | 56 a 65° | 28° | 77 a 79° | 9° | 0,96 m |
| `walk_book-loop` | 53 a 69° | 28° | 62 a 78° | 13° | 0,80 m |
| `run_book-loop` | 49 a 70° | 28° | 80 a 96° | 14° | 0,76 m |
| `dash_book` | 57 a 70° | 28° | 26 a 79° | 14° | 0,70 m |
| `hit_book` | 57 a 67° | 31° | 48 a 92° | 16° | 0,79 m |
| `death_book` | 27 a 111° | 44° | 20 a 101° | 30° | 1 mm |
| `book_page` | 57 a 67° | 28° | 20 a 79° | 16° | 0,97 m |
| `book_command` | 57 a 81° | 28° | 18 a 79° | 20° | 0,98 m |
| `book_cast` | 57 a 73° | 30° | 15 a 79° | 46° | 0,79 m |
| `drink_book`, `drink_run_book` | os do ciclo | 28° | 78 a 112° | 44° | os do ciclo |

O antebraço esquerdo vai virado para cima quase até ao fim do que um braço dá (92 a 99° nos ciclos, até 111° na `dash_book` e 121° na `death_book`); a manga tapa-o.
O cotovelo esquerdo nunca passa do ombro fora da `death_book`.

**O que fica**
- **Manto de Finados:** a manga esquerda e a romeira ocupam o mesmo lugar por cima do cotovelo (20 mm, em todas; nos `*_light-loop` também). Na `book_command` a romeira
  morde o braço direito aberto, 28 mm (q 6 a 11). Na `death_book` a aba do capuz roça o livro 6 mm (q 48 e 49) e a manga afunda até 42 mm quando ele se dobra no chão.
- **Manga esquerda na saia:** na `dash_book` até 11 mm (62 mm nas tiras do `cova_t1`), porque a saia sobe com a perna; na `death_book`, ao dobrar-se (q 4 a 12), por dentro da prega.
  Na `dash` e na `death` antigas é igual ou pior.
- **Kit `t3`:** na queda da `death_book` (q 78 a 84) a manga esquerda afunda na peça do peito.
- **Beber:** com o Manto e a `cova_t1` o nó dos dedos encosta no forro do capuz (até 18 mm e 12 mm) e o vidro no rebordo, como na `drink`. Do lado de fora não se vê.
- **A corrente e as fitas do livro são rígidas.** Na `death_book`, com o livro virado, a corrente da lombada fica 10 cm espetada para cima. A 14 m é um risco; para a deitar é
  preciso um osso, ou escondê-la a partir dos 2,4 s.
- **Kit `cova_t1`:** a luva esquerda cruza a tira e a capa do livro em todas as ações. Não se vê a 42°.
- Na `book_page` a ponta dos dedos afasta-se do repouso, no ecrã a 42°, 27 a 57 cm nos seis lados (0,35 s); a 315° são 24 cm. De frente é onde o braço mais encurta.
  De costas, o capuz tapa parte do livro.
- Não testado em engine; só em three.js.

Código: `acoes_livro.py`, que o `acoes_novas.py` chama. Para refazer (uns 3 min):
`python3 acoes_novas.py <cena.blend> idle_book-loop walk_book-loop run_book-loop dash_book hit_book death_book book_page book_command book_cast drink_book drink_run_book`.
As outras 24 ações do arquivo ficam iguais, byte a byte.

Prévias: `animacoes/<ação>.gif` (45°) e `<ação>_alto.gif` (câmera do jogo, 42°), com o livro; `book_page_repete*.gif` são três seguidas, com a mistura do jogo.

## Ossos secundários (39)

São 91 ossos no total: 52 Mixamo, 35 `sec_*` do `animacao.py` e 4 `sec_ombro_*` das ombreiras (`armadura.py`). Cada cadeia é reta, sem galho, e começa num osso Mixamo. Todos os `sec_*` deformam
(`use_deform`), e por isso o FBX os mantém.

| Cadeia | Ossos | Pai | Comprimento | Pesos |
|---|---|---|---|---|
| Barra do hábito (8 colunas × 3) | `sec_barra_{F,FE,E,TE,T,TD,D,FD}1..3` | `mixamorig:Hips` | 0,36 + 0,26 + 0,28 m, de z 0,96 até a barra (z 0,06) | Abaixo de z 0,86, só `sec_barra`: 2 colunas vizinhas pelo ângulo em volta do quadril × 2 ossos vizinhos da coluna (rampa de ±7 cm nas juntas 0,60 e 0,34), até 4 influências. De 0,98 a 0,86, rampa suave a partir dos `pesos_saia` do Modelador (Hips e coxa). Valem para a saia, as pontas da estola com os ossos e as pontas do cinto, que já seguiam a saia. |
| Costas da mozeta (2 × 2) | `sec_capa_{TE,TD}1..2` | `mixamorig:Spine2` | 0,13 + 0,15 m, da linha do ombro (z 1,38) até a borda (lida da malha, muda com a mozeta) | Só as costas (y > 0,02, \|x\| < 0,26), em rampa a partir de z 1,36. Os lados e a frente ficam com os pesos do Modelador (braço a 20%). |
| Livro na corrente | `sec_corrente_1` → `sec_corrente_2` → `sec_livro` → `sec_fita_1` | `mixamorig:Hips` (cinto, lado E) | 0,13 / 0,10 / 0,16 / 0,205 m | **Rígidos:** elos 1–5 a 100% em `corrente_1`, elos 6–9 em `corrente_2`, o toco de 2 elos e o livro inteiro em `sec_livro`, e a fita vermelha em `sec_fita_1` (dobra só nos 4 cm de cima). A cabeça de cada osso fica num ponto de giro: cinto, ponto mais baixo do arco e argola do livro. |
| Campainha | `sec_campainha_1` | `mixamorig:RightHand` | 0,147 m, da argola à boca | Sino, elos e badalo a 100% (rígido). O arame sob o queixo fica na mão. |
| Crânio do peregrino | `sec_cranio_1` | `mixamorig:Hips` | 0,19 m, do nó ao centro do crânio | Crânio e arreio a 100%. O cordão dobra perto do nó (rampa de 0,5 a 4,5 cm). O nó fica em Hips. |
| Rosário (fio) | `sec_rosario_1` | `mixamorig:LeftHand` | 0,31 m, até a falange final | As contas penduradas ficam rígidas, com uma rampa de 3,5 cm na saída do punho. As voltas do punho ficam na mão. O osso também tem *location*: com a mão fechada, o fio passa por dentro dela; quando ela abre (`attack`, `cast`, `hit`, `death`), escorre de volta para o punho. |

**Repartição:** 24 de barra, 4 de mozeta (só as costas: as laterais seguem o braço) e 1 por
pendente. A ponta do capuz saiu do modelo e levou `sec_capuz_1..2`.

Conferência:
- Os pesos têm até 4 influências, normalizadas, e 0 vértices sem peso.
- `inspecionar_glb.py` dá `"problemas": []`.

## Como a animação foi feita (e por que dá para refazer)

Não há restrições nem proxies no arquivo final. Tudo vai gravado em chaves.
- **Corpo:** poses-chave por ação, em tabelas no `animacao.py` (`Roteiro.chave`). Elas são
  interpoladas por Hermite com tangentes *auto-clamped*: zero nos extremos e nos holds, sem
  overshoot que não foi pedido.
- **Pés:** IK analítico de 2 ossos, com o giro no calcanhar ou na bola do pé, para o ponto de
  apoio ficar parado.
- **Mãos:** IK com o mesmo método. Metade da torção do punho passa para o antebraço, contra o
  "embrulho de bala".
- **Cajado:** é tratado como corpo rígido, com ponta, pega e eixo. A mão direita é calculada a
  partir dele:
  - nada dele fica abaixo do chão, com qualquer cabeça de arma: `cajado_cabeca` lê a malha e
    ergue a haste até o ponto mais baixo pousar;
  - no `attack`, ele sobe pelo lado direito e desce em diagonal; a folga mínima medida é de 125 mm
    entre a haste e o tronco e de 170 mm entre a cabeça do cajado e o capuz;
  - na `death`, a ponteira planta fora da roda que a saia abre de joelhos (T = −0,50; −0,78) e, quando
    ele tomba, escorrega por fora da barra.
- **`sec_*`:** a mola em Python (`estudio/animacao.py`, `simular_molas`) roda sobre o movimento
  já resolvido, com 4 subpassos por quadro. Ela faz:
  - o atraso e a continuidade do movimento, e o pêndulo do livro, do sino e do crânio;
  - a colisão com cápsulas nas pernas (livro e crânio) e com o plano das costas (mozeta, que não
    sobe mais de 13° do descanso: não vira para cima);
  - o vento de frente nos ciclos in-place.

  Nos ciclos, a mola roda 3 voltas e grava a última. Os 6 quadros finais convergem para o
  primeiro, e a emenda não salta. Fora dos ciclos, ela assenta 45 quadros antes do quadro 1.
- **Gravação:** uma chave por quadro (Bézier). O exportador amostra quadro a quadro de qualquer
  jeito.

### A barra do hábito (pano por posição)
Em todas as ações, a barra não usa a mola por coluna, e sim o `PanoSaia` do `animacao.py`:
- as 24 juntas da saia têm comprimento fixo, limite de dobra e distância máxima às vizinhas;
- a colisão é feita com a **pele** já deformada da saia, contra as pernas (que ficam sempre do
  avesso do pano), o chão e o cajado: com a haste em pé, a saia cede e encosta nela por dentro
  (`_encosta`); com a haste caída, o pano pousa por cima (`cajado_no_pano`);
- `_amaciar` tira os estalos sem perder o contato: suaviza as juntas no mundo e reprojeta cada
  quadro no chão;
- nos ciclos ele roda várias voltas e a emenda é suavizada junto;
- em pé, o alvo é o cone do descanso, que já é a lã assentada pelo peso (`EM_PE`: gravidade 0, 60% a
  prumo). O pano só abre onde a perna empurra;
- o empurrão da perna some acima da coxa (`coxa=(z sem empurrão, z com empurrão inteiro)`). Perto do
  cós a alavanca é de poucos centímetros, e 1 cm de contato abriria a coluna inteira: a saia inflava;
- com o quadril no chão (`death`), o pano só desce a partir do cós;
- `livro_na_saia` faz o livro acompanhar o pano a que está preso, quase a prumo quando ele está em pé.

Os ajustes por ação estão em `PANO_ACAO`; o padrão, em `PANO_PADRAO`.

Na `death`, o quadril de joelhos sai dos joelhos (`flex`), e o corpo pousa pelo ponto mais baixo do tronco.

### Refazer só as ações
`python3 refazer_acoes.py <cena.blend> <saida.glb> [ação ...] [--medir]`, sem rodar o `modelo.py`
inteiro. `--medir` diz, quadro a quadro, quanto da perna aparece em 16 câmeras, o que passa do chão
e a folga entre o cajado e o tronco.

A régua da mão (`medir_mao`, chave `mao_e_no_pano` do `--medir`) testa em todos os quadros os vértices
da mão esquerda inteira, do terço e da manga contra mozeta, escapulário, túnica, saia, cinto,
correias e livro: `fundo_mm` é o pior quadro (0 = nunca entra), `entra` lista os quadros e `folga_mm`
é a menor distância. A mão e o terço dão 0 mm em todas as ações.

A régua da haste (`medir_haste`, chave `haste` do `--medir`) mede, em todos os quadros:
- `haste_saia_mm`: quanto a haste entra na saia;
- `cruza`: quantos pares de triângulos da haste e da saia se cortam;
- `giro_graus`: quanto o eixo do cajado gira de um quadro ao outro. `acima` lista os que passam de 1,5°,
  que só podem ser gesto de propósito: o golpe do `attack`, o cajado carregado no `run-loop` e, na
  `death`, a hora de cravar (3 a 8) e a queda (64 a 82).

A haste dá 0 mm dentro da saia nas 10 ações. No `summon` 39 e 40 o pano encosta nela (até 3 mm) e no `hit`
8 e 9 ele raspa.

Medições do script:
- os pés de apoio não escorregam: a velocidade da bola do pé no chão é constante, 0,60 m/s;
- o IK das pernas pede no máximo 99,5% do comprimento delas;
- o cajado não passa abaixo do chão;
- fora da `death`, a perna não atravessa a saia em nenhum quadro medido.

## Física de mola na engine

A mola soma por cima das curvas gravadas, que já trazem o balanço. Os valores abaixo são o
ponto de partida, tirados dos parâmetros da mola em Python. Não foram testados numa engine,
porque não há Godot nem Unity aqui.

### Godot 4.4+ (`SpringBoneSimulator3D`)
1. Ponha um nó `SpringBoneSimulator3D` filho do `Skeleton3D`. O importador troca `:` por `_`:
   `mixamorig_Hips`.
2. Crie uma entrada (*Setting*) por cadeia, com:
   - *Root Bone* = osso 1 e *End Bone* = último osso;
   - *Extend End Bone* ligado, *End Bone Direction* = +Y e *End Bone Length* = o comprimento
     da tabela.
3. Na *Stiffness Damping Curve*, deixe a rigidez alta na raiz e baixa na ponta.

| Cadeia (root → end) | Stiffness | Drag | Gravity | Raio | Colide com |
|---|---|---|---|---|---|
| `sec_barra_X1` → `sec_barra_X3` (8 entradas) | 1,6 (curva 1,0 → 0,6) | 0,5 | 0,3 | 0,03 | cápsulas das coxas e canelas |
| `sec_capa_TE1` → `TE2`, `sec_capa_TD1` → `TD2` | 1,2 | 0,5 | 0,4 | 0,02 | plano das costas (Spine2) |
| `sec_corrente_1` → `sec_fita_1` | 0,4 (curva 0,6 → 0,2) | 0,25 | 1,0 | 0,02 (`sec_livro`: 0,07) | cápsulas da coxa e da canela E |
| `sec_campainha_1` | 0,3 | 0,1 | 1,0 | 0,05 | — |
| `sec_cranio_1` | 0,4 | 0,25 | 1,0 | 0,06 | cápsula da coxa D |
| `sec_rosario_1` | 0,3 | 0,2 | 1,0 | 0,02 | cápsulas das coxas (deixe a *location* do osso com o `AnimationPlayer`) |

Colisores (filhos do `SpringBoneSimulator3D`):

| Tipo | Osso | Raio | Altura | Para quem |
|---|---|---|---|---|
| `SpringBoneCollisionCapsule3D` | `mixamorig_LeftUpLeg` e `mixamorig_RightUpLeg` | 0,10 m | 0,41 m | barra, livro e crânio |
| `SpringBoneCollisionCapsule3D` | `mixamorig_LeftLeg` e `mixamorig_RightLeg` | 0,075 m | 0,44 m | barra e livro |
| `SpringBoneCollisionCapsule3D` | `mixamorig_LeftFoot` e `mixamorig_RightFoot` | 0,06 m | 0,15 m | barra |
| `SpringBoneCollisionPlane3D` | `mixamorig_Spine2`, 1,2 cm para dentro das costas | — | — | mozeta |

Cuidados na importação:
- Na aba *Retarget* (BoneMap `SkeletonProfileHumanoid`), **desligue** *Remove Tracks →
  Unmapped Bones*, senão as trilhas `sec_` somem.
- Se ligar *Rest Fixer → Overwrite Axis*, confira o balanço da barra. Os `sec_` ficam fora do
  perfil, e a correção de eixo dos pais pode girá-los.
- Não escale o esqueleto: a mola do Godot quebra.
- Os ciclos já entram em loop sozinhos, pelo sufixo `-loop`.
- Root motion:
  - `death` e `turn_*` carregam o deslocamento no `mixamorig_Hips`;
  - no `AnimationTree`, ponha *Root Motion Track* = `Skeleton3D:mixamorig_Hips` e mova o
    `CharacterBody3D` com `get_root_motion_position()`/`rotation`;
  - `walk-loop` e `run-loop` são in-place: mova a cápsula a 0,60 e a 2,40 m/s.

### Unity
- **Avatar:** *Rig → Humanoid*, *Create From This Model*. Os 52 ossos Mixamo mapeiam sozinhos e
  os `sec_` ficam fora do Avatar.
- **Para os clipes tocarem os `sec_`:** em *Animation → Mask*, escolha *Create From This Model*
  e marque os transforms `sec_*`. Sem isso, eles ficam rígidos no pai.
- **Loop:** em cada clipe `*-loop`, marque *Loop Time*. Os clipes chegam como
  `venancio-cardo|<ação>`; renomeie se quiser.
- **Magica Cloth 2:** um componente *BoneCloth* com as raízes:
  - `sec_barra_*1`, com *Gravity* 0,3, *Damping* 0,5, *Spring/Stiffness* 0,6 e *Collider*
    ligado;
  - `sec_capa_*1`, com os mesmos valores;
  - e um segundo *BoneCloth* mais solto (*Gravity* 1, *Damping* 0,2) para `sec_corrente_1`,
    `sec_campainha_1`, `sec_cranio_1` e `sec_rosario_1`.

  Ponha *MagicaCapsuleCollider* nas coxas e canelas, com os raios da tabela do Godot (1 unidade
  = 1 m). É preciso ter Burst, Collections e Mathematics instalados.
- **Dynamic Bone (alternativa):** um componente por raiz, com *Damping* 0,2, *Elasticity* 0,1,
  *Stiffness* 0,3 (barra 0,5) e *Inert* 0,3 (no livro, 0). Ponha *DynamicBoneCollider* nas
  pernas (*Direction* Y, *Height* = comprimento do osso).
- **Root motion:** marque *Apply Root Motion* no Animator para `death` e `turn_*`, com a raiz em
  *Root Node = mixamorig:Hips*. Para `walk-loop` e `run-loop`, mova o `CharacterController`
  por script.
- **Eventos:** adicione-os nos quadros da tabela.

### Web (three.js)
```js
const gltf = await new GLTFLoader().loadAsync('venancio-cardo.glb');
scene.add(gltf.scene);
const mixer = new THREE.AnimationMixer(gltf.scene);
const clip = (n) => THREE.AnimationClip.findByName(gltf.animations, n);
const idle = mixer.clipAction(clip('idle-loop')).play();          // LoopRepeat é o padrão
const morte = mixer.clipAction(clip('death'));
morte.setLoop(THREE.LoopOnce, 1); morte.clampWhenFinished = true;  // segura o fim
// troca suave: idle.crossFadeTo(mixer.clipAction(clip('walk-loop')).play(), 0.25, false);
// in-place: no walk, avance gltf.scene 0,60 m/s; no run, 2,40 m/s
function tick(dt) { mixer.update(dt); }
```
Na web não há mola. O balanço gravado nas curvas já aparece. Os eventos ficam por tempo:
`(q - 1) / 30` segundos.

### Godot (tocar)
```gdscript
@onready var anim: AnimationPlayer = $venancio_cardo/AnimationPlayer
func _ready(): anim.play("idle-loop")
func atacar(): 
    anim.play("attack", 0.08)     # o impacto é o quadro 11 = 0,333 s; cancelável no 19 = 0,60 s
    anim.queue("idle-loop")       # emenda exata, sem blend
```

## Mixamo

Envie o **`venancio-cardo_mixamo.fbx`**, não o `.fbx` completo. Ele tem só os 52 ossos Mixamo,
e os pesos dos `sec_` voltaram para os pais de antes:
- a barra volta aos `pesos_saia`;
- a mozeta volta aos pesos do Modelador;
- livro, corrente e crânio voltam a Hips;
- a campainha volta a RightHand e o rosário a LeftHand.

Com os ossos extras, o Mixamo recusa o esqueleto ("Unable to map existing skeleton") ou os
descarta. O que o Mixamo **perde**:
- os 39 `sec_*`: barra, mozeta, corrente e livro, fita, campainha, crânio e rosário. As
  animações baixadas de lá trazem só os 52 ossos;
- as 10 ações deste arquivo. O Mixamo não guarda as animações enviadas.

Para usar uma animação do Mixamo com o balanço, toque-a no rig completo (`.glb`/`.fbx`): os
`sec_` não têm trilha nela e ficam por conta da mola da engine. A informação de que o Mixamo
recusa ossos extras vem de relatos de fórum (guia, seção 2); falta confirmar com um upload.

## Simplificações
- **Uma chave por quadro:** o IK e a mola são calculados quadro a quadro. As poses-chave
  "espaçadas" estão nas tabelas do `animacao.py`, não nas curvas do Blender.
- **Cajado preso à mão:** ele é rígido em RightHand e não tem osso próprio. Na `death` os dedos
  afrouxam e a mão cai junto, pousada sobre a haste. Para o cajado rolar longe da mão seria
  preciso um osso novo.
- **Mozeta:** só as costas balançam (ver acima).
- **Barra:** entre as colunas, o pano é interpolado.
- **Objetos de um osso só:** sino, badalo, crânio, fita e fio do rosário são rígidos. O badalo
  não bate dentro do sino.
- **Colisões e quadris:** não há colisão entre a mão e o livro (no `cast` ela para antes da
  capa). Também não há *twist bones*.
- **Dano e movimento:** o `hit` é só frontal. Não há variações (hit_back, hit_left).
- **Root motion nos golpes:** é zero. O pé avança e volta, para a engine não precisar de root
  motion nos ataques.

## Defeitos conhecidos
- **Manga esquerda sob o escapulário**, em poucos quadros: `cast` 17 a 20 (até 70 mm), `hit` 2 a 4
  (34 mm), `death` 51 a 56 (38 mm), `turn_l` 9 a 19 (17 mm) e `turn_r` 10 (3 mm).
- **`death`, no chão:** a corrente entra até 48 mm (76 a 80) e a manga esquerda, até 24 mm. As pernas
  encostam no pano por baixo, sem aparecer.
- **`walk-loop` e `run-loop`:** o tinteiro toca a perna por baixo do pano.
- **`walk-loop`, perto do 19:** a última lâmina da ombreira esquerda afunda na mozeta.

## Dúvidas para o Diretor
1. **Curvas do Mixamo:** ao tocar uma ação de lá, a emenda com o `idle-loop` precisa de *blend*.
2. **`death`:** o cajado fica sob a mão, por decisão do Diretor (a arma é trocável e se prende em
   `RightHand`).
3. **Velocidades:** andar a 0,60 m/s (lento, de propósito) e correr a 2,40 m/s. O design de
   jogo quer outros números?
4. **Tamanho:** `.glb` 19,3 MB, `.fbx` 25,4 MB e `_mixamo.fbx` 17,3 MB. Se o `.fbx` pesar, dá para usar
   `bake_anim_simplify_factor` 0,5–1,0.
