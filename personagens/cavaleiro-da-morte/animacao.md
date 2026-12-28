# Cavaleiro da Morte: ações

`acoes/cavaleiro_acoes.glb` e `.fbx` têm só o esqueleto (64 ossos) e 20 clipes: 9 de uma mão e 11 de duas mãos. Serve a versão cheia e a leve: os nomes dos ossos são os mesmos. 30 fps, no lugar. Imagens em `animacoes/`: `<ação>_folha.jpg`, `<ação>.gif` (câmera do jogo, 45°), `resumo.jpg`, `espada_grande.jpg` (os três impactos a 0°, 45° e 180°, o parado e o fim da morte), `morte_final.jpg` (o último quadro, de 45°, 0° e 135°) e `duas_maos.jpg` (machado em cima, lança em baixo: parado, impactos e fim da morte, a 0°, 45° e 180°). As folhas e os gifs das ações comuns às duas armas mostram as duas.

| Ação | Quadros | Segundos | Ciclo | Velocidade | Efeito | Cancela a partir de |
|---|---|---|---|---|---|---|
| `idle-loop` | 97 | 3,20 | sim | | | |
| `walk-loop` | 37 | 1,20 | sim | 0,60 m/s | pés no chão: direito 0,00, esquerdo 0,60 | |
| `run-loop` | 25 | 0,80 | sim | 2,40 m/s | pés: direito 0,00, esquerdo 0,40 | |
| `attack_1` | 30 | 0,97 | | | 0,25 | 0,45 |
| `attack_2` | 30 | 0,97 | | | 0,25 | 0,45 |
| `attack_3` | 40 | 1,30 | | | 0,45 | 0,75 |
| `dash` | 25 | 0,80 | | o jogo move a raiz de 0,10 a 0,45 | 0,10 a 0,45 | 0,55 |
| `hit` | 16 | 0,50 | | | 0,00 | 0,25 |
| `death` | 91 | 3,00 | fica no último quadro | | ver abaixo | |
| `idle_2h-loop` | 97 | 3,20 | sim | | | |
| `walk_2h-loop` | 37 | 1,20 | sim | 0,60 m/s | pés como no `walk-loop` | |
| `run_2h-loop` | 25 | 0,80 | sim | 2,40 m/s | pés como no `run-loop` | |
| `attack_1_2h` (machado) | 34 | 1,10 | | | 0,35 | 0,65 |
| `attack_2_2h` (machado) | 34 | 1,10 | | | 0,35 | 0,65 |
| `attack_3_2h` (as duas) | 43 | 1,40 | | | 0,50 | 0,85 |
| `spear_1` (lança, alta) | 28 | 0,90 | | | 0,25 | 0,45 |
| `spear_2` (lança, baixa) | 28 | 0,90 | | | 0,25 | 0,45 |
| `dash_2h` | 25 | 0,80 | | como o `dash` | 0,10 a 0,45 | 0,55 |
| `hit_2h` | 16 | 0,50 | | | 0,00 | 0,25 |
| `death_2h` | 91 | 3,00 | fica no último quadro | | ver abaixo | |

Quadro q = (q - 1) / 30 s. As que não são ciclo saem do quadro 1 do parado da sua postura (`idle-loop` ou `idle_2h-loop`) e voltam a ele, já com a velocidade dele.

- **`attack_1`**: de cima à direita para baixo à esquerda. **`attack_2`**: revés, da esquerda para a direita, à altura do peito. **`attack_3`**: passo com o direito e pancada de cima, com o corpo todo atrás da lâmina: a ponta bate no chão aos 0,53 e é arrancada com as costas.
- **Alcance da ponta da espada, contado da raiz**: 1,8 m à frente no `attack_1`; 1,7 m à frente e 1,8 m ao lado no `attack_2`; 2,1 m no `attack_3`. Com a maça, cerca de 0,5 m menos.
- **Peso**: a anca e os ombros saem primeiro e a mão vem atrasada; acelera em 3 ou 4 quadros; depois a massa puxa o tronco, um pé trava e a recuperação é pelas pernas e pelas costas.
- **`death`**: golpe 0,00; joelho direito 0,70; joelho esquerdo 0,85; endireita-se até 1,43; **a brasa apaga aos 1,60** (é o jogo que a apaga: material de emissão, não é osso); ombro no chão 2,23; parado a partir de 2,60. Tomba para o ombro direito e roda 50° para a esquerda dele, para a face do crânio ficar para cima e para a câmera. A anca acaba 0,5 m à direita da raiz; a cabeça, 1,05 m à direita e 0,25 m à frente.
- Durações: 0,95 s não cabe em quadros inteiros. `attack_1` e `attack_2` têm 0,967 s, com o efeito nos 0,25 s certos.

## Armas
Provado com as armas de `armas.json`: espada ou maça em `mixamorig:RightHand`, escudo em `mixamorig:LeftForeArm`. Os mesmos clipes servem às duas. O escudo fica em guarda, à esquerda e à frente, abaixo do crânio.

| Golpe, no impacto | Fio e sentido do corte (0° = fio, 90° = chapa) | Ponta |
|---|---|---|
| `attack_1` (0,25) | 12° | 40 m/s |
| `attack_2` (0,25) | 12° (antes, 88°) | 22 m/s |
| `attack_3` (0,45) | 7° | 31 m/s |

Sem escudo, o braço esquerdo mantém a guarda.

## Duas mãos: machado e lança
As pernas e a bacia do parado, do andar, do correr, da pancada, da investida e da queda são as de uma mão. A arma manda: os dois braços resolvem-se em cada quadro a partir dela, por isso as palmas ficam na haste.

**Encaixe da lança: já está assim em `armas.json`, não somar outra vez.** Com a pega antiga (mão direita no meio, esquerda à frente) um só parado não servia às duas. A solução mais barata é descer a mão direita 0,55 m na haste e rodar a lâmina; a distância entre as mãos fica igual à do machado (0,49 m) e as ações são as mesmas. As imagens e as contas já usam estes valores; **com o encaixe antigo a mão esquerda fecha-se no sítio errado**.

| `lanca` | Agora | Passa a |
|---|---|---|
| `encaixe.posicao` | -0,048; 0,08; 0 | **-0,048; 0,08; -0,55** |
| `encaixe.rotacao` | 0; 0; 0,34202; 0,939693 | **0; 0; -0,573576; 0,819152** |
| `encaixe.roda_graus` | 40 | **-70** |
| `pega_direita` | 0 | **0,55** |
| `pega_esquerda` | 0,60 | **0,06** |

O machado não muda.

- **`attack_1_2h`**: de cima à direita para baixo à esquerda; o pé direito trava. **`attack_2_2h`**: de cima à esquerda para baixo à direita. Vai em diagonal, e não raso, porque a mão direita não vira o gume único para uma varredura de volta. **`attack_3_2h`**: passo do pé direito, a haste sai de trás da cabeça e cai com o corpo todo.
- **`attack_3_2h` com a lança**: lê-se como golpe de cima com a haste comprida, não como varrimento de lado. Serve de terceiro golpe; se for preciso uma varredura horizontal, é outra ação.
- **`spear_1` e `spear_2`**: passo a fundo de 0,74 m com o pé direito, a mão de trás empurra a haste, recolhe logo. A ponta chega a 1,60 m do chão na alta e a 0,64 m na baixa.
- **`death_2h`**: a mesma queda, no mesmo tempo. As duas mãos na haste até ele se endireitar; a esquerda larga-a entre 1,72 e 2,03, depois de a brasa apagar. A anca acaba a 3 mm da altura da `death`; na pose final só mudam os braços e o ombro direito.

| No impacto | Gume e sentido do corte (0° = gume) | Velocidade | Alcance à frente, da raiz |
|---|---|---|---|
| `attack_1_2h` | 19° | 21 m/s | 1,56 m no impacto, 1,7 m no máximo (1,1 m ao lado) |
| `attack_2_2h` | 28° | 18 m/s | 1,65 m (1,3 m ao lado) |
| `attack_3_2h`, machado | 3° | 24 m/s | 1,9 m |
| `attack_3_2h`, lança | | 48 m/s na ponta, um instante antes | 2,09 m no impacto, 2,2 m no máximo |
| `spear_1`, `spear_2` | ponta | 12 e 9 m/s | 2,2 e 2,1 m |

## Ossos soltos
Já vêm gravados com atraso: `sec_ombro_E1/E2`, `sec_ombro_D1/D2` (seguem 35% e 80% do braço; no fim da `death` a esquerda segue 70% e 80%, para se deitar), `sec_manta_1` com `_E1`, `_E2`, `_D1`, `_D2`, `sec_crina_1` e `_2` (acompanha a manta) e `sec_topete`. O jogo não precisa de física. Se a quiser só na manta e na crina, tocar os clipes sem as faixas desses ossos (as ombreiras ficam sempre gravadas):

| Cadeia | Godot `SpringBoneSimulator3D`: rigidez, arrasto, gravidade, raio | Unity (Dynamic Bone): elasticidade, rigidez, amortecimento |
|---|---|---|
| manta | 0,8; 0,5; 1,0; 0,10 | 0,03; 0,05; 0,25 |
| crina | 1,8; 0,6; 0,6; 0,05 | 0,08; 0,20; 0,35 |
| topete | 3,5; 0,5; 0,2; 0,03 | 0,15; 0,50; 0,30 |

Cápsulas: coxas 0,135, canelas 0,085, anca 0,20, braços 0,085. São pontos de partida; não foram provados nos motores.

## Usar
- **Godot**: importar o .glb das ações como biblioteca de animações (`AnimationLibrary`) e pô-la no `AnimationPlayer` do modelo. O sufixo `-loop` liga o ciclo.
- **Unity**: `acoes/cavaleiro_acoes.fbx`, ou o .fbx vestido depois de `juntar`: um clipe por ação, 30 fps; ligar *Loop Time* nos seis `-loop`. Relido no Blender, dá as mesmas poses do .glb; não foi provado no Unity. Humanoid só move os 52 ossos Mixamo; para os `sec_*`, usar Generic ou uma máscara que os inclua.
- **three.js**: `new AnimationMixer(modelo).clipAction(clipe)`, com os clipes do ficheiro das ações. `attack_*`, `spear_*`, `dash*` e `hit*` com `LoopOnce`; `death` e `death_2h` também com `clampWhenFinished`.
- **Mixamo**: descarta os 12 `sec_*`.

```
python3 personagens/cavaleiro-da-morte/animar.py exportar             # refaz acoes/cavaleiro_acoes.glb e .fbx
python3 personagens/cavaleiro-da-morte/animar.py medir --pesado       # chão, pés, punhos, espada, malha contra malha
python3 personagens/cavaleiro-da-morte/animar.py juntar               # mete as ações nos .glb e .fbx, cheio e leve (repetir troca as antigas)
```
`juntar` tem de correr depois de cada nova exportação da pintura. Código: `animar.py` (ações de uma mão), `duas_maos.py` (as de duas), `mexer.py` (motor), `balanco.py` (soltos), `medir.py` (contas), `para_fbx.py` (o .fbx), `animacoes/previa.js` (imagens).

## Medido
- Ciclos fecham a 0,00° em todos os ossos. Início e fim das outras: 0,04° do parado, no máximo.
- Pés: nunca abaixo do chão. Deslize no apoio: correr 0,9 mm por quadro; andar 1,0 mm, com 4,5 mm num quadro por passo, quando a sola assenta; até 7 mm num quadro ao pousar o passo de travagem dos golpes.
- Punho direito, em todas: dobra de -34° a 45°, desvio de -20° a 43°.
- Espada e maça sem tocar no corpo em nenhum quadro das nove. Menor folga da espada: parado 33 mm, andar 24, correr 73, `attack_1` 14 (coxa esquerda, ao travar), `attack_2` 26, `attack_3` 13 (coxa direita, ao arrancar a ponta), `dash` 39, `hit` 39, `death` 29. A maça tem mais.
- Escudo sem tocar no corpo nem na arma em todas menos a `death`: 28 mm ou mais do corpo (`attack_1`), 8 cm ou mais da espada.
- `dash`: pé direito desliza 2 mm ao empurrar o chão; o esquerdo, 3 mm.
- `death`, último quadro: anca a 6 mm do chão; coxa, ombro, mão direita, cabeça, mão esquerda e pés encostados; espada a 3 mm e escudo a 4 mm; manta e crina nunca abaixo do chão. O antebraço direito não toca nas pernas.
- Duas mãos: palmas a 0 mm da haste em todas, menos na `death_2h` (7,7 mm no pior quadro, ao cair de joelhos). Punho direito: dobra de -40° a 45°, desvio de -29° a 41°. Punho esquerdo: dobra de -21° a 32°, desvio até 42°. Cotovelo nunca menos de 22° de dobra, fora da `death_2h`.
- Duas mãos: fecho a 0,00°; início e fim a 0,08° do `idle_2h-loop`, no máximo. O machado e a lança não tocam no corpo, na manta, na crina nem no chão em nenhum quadro, na versão cheia e na leve. Menor folga: parado 35 mm, andar 23, correr 44, `attack_1_2h` 3 (o cabo passa rente à coxa esquerda), `attack_2_2h` 31, `attack_3_2h` 11 e 12, `spear_*` 33, `dash_2h` 37, `hit_2h` 33, `death_2h` 22 e 32.

## Limites
- Duas mãos: a mão ou o antebraço raspam no corpo num ou noutro quadro rápido (até 22 faces): o queixo ao armar o `attack_2_2h` e o `attack_3_2h`, a coxa esquerda ao travar e ao recolher.
- `death_2h`: a cabeça da arma pousa no chão e a mão caída segura a haste a 19 cm do chão; por isso o cabo fica inclinado 8°, por cima da perna, com a ponta de trás a 25 cm (machado) e 34 cm (lança). A arma está presa à mão e não pode assentar toda. De joelhos (1,33 a 1,67) o braço esquerdo quase estica, a 9° de dobra, e o antebraço roça a couraça; caído, a crina e a manta pousam nesse braço.
- De frente, a 0°, a lança aponta para a câmera nas estocadas e encurta. De costas, o corpo tapa-a na `spear_1` e na `spear_2`.
- Nos golpes a crina já não sobe acima da crista. Uns fios da raiz ainda roçam a ombreira e o braço esquerdos (até 4 faces). De joelhos, na `death`, a manta atravessa os pés e as canelas, por trás.
- `death`, queda (2,0 a 2,2 s): o pé direito arrasta até 10 cm por quadro, porque o corpo roda; a manta e o escudo cruzam-se no ar (0,3 s) e a beira do escudo entra até 12 mm no chão ao bater.
- `death`, deitado: o escudo fica atrás das costas, inclinado sobre o antebraço, com a manta por cima. As pontas da manta ficam 5 a 10 cm acima do chão. A manta atravessa um pouco o braço e a anca, e a crina a ombreira esquerda, por trás. **Com a maça, a cabeça dela afunda 3 cm no chão**: a pose é a da espada.
- De trás, a espada fica fina no parado e some atrás do corpo no fim do `attack_3`.

## Falta
Bloqueio (`block-loop`, `block_hit`), `order`, `raise`, `stomp`, `bolt`, `drink`.
