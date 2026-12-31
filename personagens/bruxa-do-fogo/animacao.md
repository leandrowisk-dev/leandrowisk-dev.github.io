# Bruxa do Fogo: ações

`acoes/bruxa_acoes.glb` e `.fbx` têm só o esqueleto (64 ossos) e 29 clipes: os 8 desta tabela, sem arma, e 21 com arma (secção "Com arma"); as mesmas ações estão dentro de `bruxa-do-fogo` e `bruxa-do-fogo_leve`, `.glb` e `.fbx`. 30 fps, no lugar. Imagens em `animacoes/`: `<ação>_folha.jpg`, `<ação>.gif` (câmera do jogo, 45°) e `folha_geral.jpg`. O fogo das imagens é um substituto simples.

| Ação | Quadros | Segundos | Ciclo | Raiz | Efeito | Cancela a partir de |
|---|---|---|---|---|---|---|
| `idle-loop` | 97 | 3,20 | sim | | | |
| `walk-loop` | 37 | 1,20 | sim | 0,60 m/s | | |
| `run-loop` | 21 | 0,667 | sim | 2,40 m/s | | |
| `attack_1` | 30 | 0,967 | | | 0,25 | 0,45 |
| `cast` (magia forte) | 43 | 1,40 | | | 0,55 | 0,95 |
| `dash` | 25 | 0,80 | | o jogo move-a de 0,09 a 0,44 | 0,09 a 0,44 | 0,55 |
| `hit` | 16 | 0,50 | | | 0,00 | 0,25 |
| `death` | 91 | 3,00 | fica no último quadro | | `apaga` 1,93 | |

Quadro q = (q - 1) / 30 s. As que não são ciclo saem do quadro 1 do `idle-loop` e voltam a ele. O nome `cast` é o do Venâncio.

## Pés e chama
Tempos em segundos; os mesmos números, com as forças, em `acoes/bruxa_efeitos.json`.

| Ação | Pé que pousa (pegada) | Chama da mão direita |
|---|---|---|
| `idle-loop` | | acesa, varia 10% |
| `walk-loop` | direito 0,00 (q1), esquerdo 0,60 (q19) | acesa |
| `run-loop` | direito 0,00 (q1), esquerdo 0,333 (q11) | acesa, 60% |
| `attack_1` | direito 0,21 (q7,4), esquerdo não sai | **sai 0,25** (bola, 12 m/s em frente); volta de 0,63 a 0,88 |
| `cast` | direito, atrás, 0,31 (q10,4); esquerdo, à frente, 0,52 (q16,6) | cresce até 0,37; **sai 0,55** (onda de fogo); volta de 1,07 a 1,32 |
| `dash` | sai o esquerdo 0,09; chega o direito 0,44 (uma pegada em cada) | acesa, 60% |
| `hit` | esquerdo, atrás, 0,11 | cai a 30%, volta aos 0,42 |
| `death` | esquerdo 0,13, direito 0,30 | ver abaixo |

As pegadas do andar, do correr e da investida são obrigatórias; as dos golpes estão na tabela para quem as quiser. `cast`: palma direita assente de 0,55 a 0,82, 0,20 m à direita e 0,50 m à frente da raiz; é o centro da onda.

### `death`
| Segundo | Corpo | Fogo |
|---|---|---|
| 0,00 | pancada; dois passos atrás | a chama encolhe |
| 0,27 | dobra-se sobre a barriga | 18% |
| 0,62 | ergue a mão e fecha-a: reacende | salta a 75% e cai |
| 0,83 | segunda tentativa | só 42% |
| 0,9 a 1,0 | fica a olhá-la minguar | 22% |
| 1,25 e 1,30 | bate o joelho direito, depois o esquerdo | 15% |
| 1,57 | sai do prumo, para a direita dela | |
| **1,93** | **a anca bate no chão: `apaga`** | a mão apaga em 0,3 s |
| 1,9 a 2,2 | o braço direito vai à frente, o tronco rola para as costas | pés apagam de 2,33 a 2,73 (0,4 + 0,4) |
| 2,4 | a cabeça, a última; assenta até aos 2,6 | |
| 2,73 a 3,73 | parada | as brasas do material vão a 0 (0,8 a 1,8 depois do `apaga`), **com o clipe já parado desde os 3,00: é o jogo que continua a contar** |

Acaba deitada sobre a anca e o ombro direitos, um joelho em cima do outro, a saia sobre as coxas e a barra no chão, rosto para a câmera do jogo, a mão que ardia aberta, à vista. A anca fica 0,40 m à direita da raiz e a cabeça cerca de 0,9 m.

## Com arma
A família de cada arma está em `armas.json`, `conjuntos` (`golpes`, `acoes`). As de ciclo têm os quadros, os passos e a velocidade do ciclo sem arma. Os golpes nascem do quadro 1 do parado da sua família e voltam a ele.

| Ação | Quadros | Segundos | Efeito | Cancela a partir de |
|---|---|---|---|---|
| `idle_`, `walk_`, `run_` com `wand`, `book` ou `2h` e `-loop` | 97, 37, 21 | 3,20; 1,20; 0,667 | | |
| `wand_1`, estocada: arma ao lado da têmpora, a anca e o ombro direitos entram e o braço vai em linha reta | 22 | 0,70 | tiro 0,16 | 0,35, para `wand_2` |
| `wand_2`, revés: arma cruzada diante do peito, corta para fora e trava no alvo | 22 | 0,70 | tiro 0,14 | 0,35, para `wand_1` |
| `orb_1`: fecha as duas mãos à volta do orbe, carrega-o ao lado das costelas direitas e empurra com as duas palmas | 32 | 1,03 | carga 0,13 a 0,23; bola 0,323; explosão 0,43, a 2,5 m; pé esquerdo entra a 0,31 e volta a 0,83 | 0,80 |
| `book_1`: varre as páginas e ergue a palma | 40 | 1,30 | coluna de fogo 0,433, a 2,5 m | 0,80 |
| `staff_1`: volta larga, passo à frente | 46 | 1,50 | bola 0,45 | 0,95 |
| `cast_staff`: ergue o cajado com as duas mãos e crava a ponta no chão | 43 | 1,40 | onda 0,55, no ponto do choque | 0,95 |
| `cast_wand`: varinha ao alto, chicotada para o chão, joelho dobrado | 43 | 1,40 | onda 0,55, onde a varinha aponta | 0,95 |
| `cast_orb`: orbe entre as mãos ao alto, empurrado até um palmo do chão | 43 | 1,40 | onda 0,55, debaixo do orbe | 0,95 |
| `cast_book`: livro aberto na esquerda, a palma direita bate no chão | 43 | 1,40 | onda 0,55, sob a palma | 0,95 |
| `hit_2h`, `dash_2h` | 16, 25 | 0,50; 0,80 | como `hit` e `dash` | |
| `death_2h` | 91 | 3,00 | larga o cajado 0,067; `apaga` 1,93 | |

- **Orbe**: parado, andar, correr, `hit`, `dash` e `death` são os de sem arma. Na `orb_1` o centro do orbe é dado quadro a quadro em `orbe.centro` ([segundo, x, y, z], a contar da raiz); o princípio e o fim são a palma mais `flutua`. Ele não viaja: vai da palma para entre as mãos, pára um palmo à frente das duas palmas, onde cospe a bola, e volta à palma direita; nunca fica a mais de 0,9 m do peito. Os aros passam a 2,5 cm ou mais das mãos. No `dash`, `flutua` ao alto mete o orbe na mão, que vai virada para trás: aí, prendê-lo a 0,20 m na direção da palma.
- **Varinha e livro em `hit`, `dash` e `death`**: tocar a ação sem arma com os ossos de `por_cima` na pose do quadro 1 do parado da arma. Varinha: os 15 dos dedos da direita, do quadro 1 de `idle_wand-loop`, do primeiro ao último quadro; a pega de punho fechado vale em todas as ações com ela, e sem isto os dedos atravessam o cabo. Livro: o braço esquerdo inteiro, do `LeftShoulder` aos dedos (só os dedos não chega: a mão esquerda vai à anca e à barriga). Soltar a arma da mão aos 0,13 s da `death`; a queda dela é do jogo.
- **Varinha na mão**: punho fechado, a varinha na diagonal da palma e o polegar deitado ao comprido. A pega está em `varinha_pega.json` (de `estudio/pega_varinha.py`), as poses e os tempos dos golpes em `estudio/varinha.py`, iguais aos do Venâncio.
- **Golpes da varinha**: o braço chega no quadro 4, leva um coice de 4° e fica parado no alvo até ao 9 ou 10. Em cadeia, cada tiro corta o anterior aos 0,35 s, com mistura de 0,07 s; abaixo de 0,30 s a paragem perde-se.
- **Tiros em andamento**: parada, toque-os inteiros (a anca empurra e o calcanhar de trás sobe; a bola do pé fica no sítio, 0,0 mm). A andar e a correr, com uma máscara de `Spine` para cima (com braços e trança). No tiro a varinha aponta a 5° para cima e 0° para os lados, parada; o balanço da anca dela leva-a até 11° para os lados a andar e 12° a correr, com 4 a 8° para baixo: mande a bola para o alvo, não pelo eixo da varinha. Não provado num motor.
- **`death_2h`**: até 0,067 o cajado segue a mão; daí em diante segue `larga.curva` ([segundo, x, y, z, quaternião]), solto do osso. Cai de ponta à frente dela e fica no chão, 2 m à frente. Posição nos eixos deste ficheiro (frente -Y, z para cima); quaternião x, y, z, w já nos eixos do glTF (Y para cima), giro no mundo quando ela olha para +Z.
- **Efeitos novos** em `acoes/bruxa_efeitos.json`: `arma` (força da chama da arma, 1 = a dela em `armas.json`), `tiros` (segundo, `em` de onde sai, `dir`, `vel`, `tamanho`), `coluna`, `orbe`, `larga`, `encadeia`. A chama da mão está a 0 com varinha, orbe e cajado; na `death_2h` volta aos 0,63, quando ela tenta reacendê-la.
- **Efeitos da `orb_1`**: `orbe.brilho` ([segundo, força]: clarão à volta do orbe e emissão dele, cresce na carga até 1,5 no disparo), `tiros` (bola de 0,60 m de diâmetro, 13 m/s) e `explosao` (segundo, `em` o centro, `raio`, `dura`): uma bola de fogo cheia que abre em 0,14 s e se apaga até 0,36 s. No jogo, a explosão dispara quando a bola acerta, no ponto do choque; `t` e `em` da explosão servem para um alvo a 2,5 m. Saíram `aro`, `orbe.solta`, `orbe.impacto`, `orbe.apanha` e `orbe.voltas`.
- **Magia forte**: `cast_staff`, `cast_wand`, `cast_orb` e `cast_book` são o `cast` com a arma na mão: mesmas pernas, mesmos tempos, mesma onda. Imagens: `cast_armas.gif` e `cast_armas_folha.jpg`. Na `cast_orb` o orbe vai por `orbe.centro` e `orbe.brilho`, como na `orb_1`.
- **`onda`** (campo novo, no `cast` e nos quatro `cast_*`; substitui o `aro`): `t` (segundo em que nasce), `em` (centro no chão, x e y a contar da raiz), `raio` (1,6 m no fim), `dura` (0,7 s) e `alto` (0,55 m de chama ao nascer). É uma parede de fogo só, em anel fechado, sem chamas soltas: abre depressa e trava (raio = 0,16 + 1,44 x (1 - (1 - f)^2,4), com f de 0 a 1 em `dura`), baixa a menos de metade enquanto abre e apaga-se no último terço, com brasa rente ao chão por dentro. Receita em `animacoes/previa.js`, função `onda`.

Medido, na versão leve: ciclos fecham a 0,00° e as outras a 0,05°; pés como nas ações de origem, 5,4 mm num quadro da `staff_1`, ao levantar. Mão esquerda na haste a 0,0 mm, 3,5 mm no pior quadro do `walk_2h-loop`. Chama do cajado nunca a menos de 0,60 m da cara. Punho até 33° com a varinha, 28° com o cajado, 30° no `dash_2h`. O cajado não toca no corpo; passa a 4 mm da saia no `hit_2h`.

Limites:
- Orbe e livro: a mão direita de palma para cima dobra 41° no parado, como na ação sem arma, e até 50° no correr; a esquerda, sob o livro, até 33° no correr.
- `orb_1`: as duas mãos dobram 56° para trás no empurrão, com as palmas para a frente. A mão esquerda sai depressa da anca (85° do braço num quadro, aos 0,07 s) e a coxa esquerda passa pela abertura da saia, até 50 mm, ao dar o passo. As fivelas estão coladas ao corpo, não têm osso solto: atrasam-se a trança, a saia e a ombreira.
- `cast_*`: herdam do `cast` a coxa a passar pela frente da saia, até 79 mm; pés como nele. Na `cast_wand` a varinha pára a 14° do centro da onda. Na `cast_orb` os aros chegam a 6 mm das mãos num quadro, na volta (1,00 s). Na `cast_staff` o cajado passa a 12 mm da saia. Na `cast_book` o punho direito dobra 67° com a palma no chão. No jogo, a onda nasce da ação e fica no sítio: não segue a raiz.
- A beira do livro encosta ao pulso em todas as ações: vem do encaixe.
- `dash` com livro: ele entra no joelho direito de 0,13 a 0,40. Esconder ou fechar o livro nesse tempo.
- `staff_1` e `dash_2h`: a coxa passa pela frente da saia até 61 e 73 mm, como no `dash`.
- `death_2h`: herda os limites da `death`.
- Correr com o livro: a ponta da chama das páginas chega a 14 cm da cara, se não for deitada pelo vento.

## Ossos soltos
Gravados com atraso; o jogo não precisa de física. Quatro panos da saia, filhos de `Hips`: `sec_saia_FD1` com `_FD2`, `_FE1/2`, `_TD1/2`, `_TE1/2`. Trança, filha de `Head`: `sec_tranca_1` a `_3`. Ombreira: `sec_ombro_E`, 40% do braço. Limites: os do `design.md`, secção 5, com duas exceções pedidas pela gravidade: no `cast`, de 0,5 a 1,0, a trança cai para o lado direito do pescoço (50° e 20° de lado, 30° para dentro); deitada, na `death`, os panos do lado de baixo fecham-se até 28° de lado, apertados pelo peso dela. Para física só na trança, tocar os clipes sem as faixas `sec_tranca_*` (a saia precisa da gravada, por causa das coxas):

| Cadeia | Godot `SpringBoneSimulator3D`: rigidez, arrasto, gravidade, raio | Unity (Dynamic Bone): elasticidade, rigidez, amortecimento |
|---|---|---|
| trança | 1,6; 0,5; 0,8; 0,03 | 0,08; 0,20; 0,30 |
| saia (se for preciso) | 1,0; 0,5; 1,0; 0,06 | 0,05; 0,10; 0,25 |

Cápsulas: coxa 0,116 a 0,078, canela 0,088 a 0,066, costas 0,14. São pontos de partida, não provados nos motores.

## Usar
- **Godot**: importar o .glb das ações como `AnimationLibrary` e pô-la no `AnimationPlayer` do modelo. O sufixo `-loop` liga o ciclo.
- **Unity**: um clipe por ação, 30 fps; ligar *Loop Time* nos `-loop`. Humanoid só move os 52 ossos Mixamo; para os `sec_*`, Generic ou uma máscara que os inclua. Relido no Blender; não provado no Unity.
- **three.js**: `new AnimationMixer(modelo).clipAction(clipe)`; as que não são ciclo com `LoopOnce`, e a `death` também com `clampWhenFinished`.
- **Mixamo**: descarta os 12 `sec_*`.

```
python3 personagens/bruxa-do-fogo/animar.py exportar            # refaz acoes/
python3 personagens/bruxa-do-fogo/animar.py medir --pesado      # chão, pés, punhos, malha contra malha (--cheia para a outra)
python3 personagens/bruxa-do-fogo/animar.py juntar              # mete as ações nos .glb e .fbx, cheio e leve
python3 personagens/bruxa-do-fogo/animar_armas.py exportar [ação ...]   # as com arma; as outras ficam como estão
```
As de arma nascem dos ciclos de `animar.py`: mudando um deles, exportar primeiro esse e depois as de arma. `juntar` corre depois de cada nova exportação da pintura. Código: `animar.py` (ações), `mexer.py` (motor), `solto.py` (saia, trança, ombreira), `deitada.json` (pose final, com a dobra da saia), `animar_armas.py` e `armas_mao.py` (com arma), `medir_acoes.py`, `para_fbx.py`, `animacoes/previa.js`.

## Medido
- Ciclos fecham a 0,00°; início e fim das outras a 0,05° do parado, no máximo.
- Pé de apoio: andar e correr deslizam 0,1 mm por quadro. Nos golpes, só no quadro em que a sola assenta ou levanta: `attack_1` 7,5 mm, `cast` 9,1, `dash` 3,6, `hit` 4,1.
- Corpo no chão: 0 mm nas oito, menos `cast`, em que a coxa direita entra 3 mm. Mão, cabeça, ombro, coxa e pés encostados no fim da `death`.
- Pano na perna: parado, andar e `hit` limpos; correr 11 mm em 2 quadros.
- Gola: a ombreira esquerda roça-a 4,6 mm em 4 quadros do `cast`, com os braços no alto. Trança: no `cast` roça as costas até 6 mm; na `death`, deitada, fica debaixo delas.
- Punho direito: dobra de -25° a 50°; -70° no `cast`, com a palma no chão. Cabeça dentro dos limites do design.

## Limites
- **Saia, com a coxa muito dobrada** (`cast` de 0,50 a 1,00, `dash` de 0,10 a 0,50, `attack_1` aos 0,10): a coxa passa pela frente do pano junto à virilha e à racha, até 79, 75 e 49 mm, em 6 a 16 vértices. Lê-se como a perna a sair pela racha; o cós e a primeira fiada vão com a bacia e nenhum osso da saia os tira dali. No `cast` a barra entra até 33 mm no chão num quadro.
- **`death`, saia**: deitada entra no máximo 10 mm no chão. Durante a queda, de 1,83 a 2,00, a ponta do pano de trás direito entra até 20 cm, tapada por ela, e a coxa roça o pano até 45 mm. A barra de cima fica armada à altura do joelho esquerdo: de frente e rasante vê-se por baixo dela. A trança, por baixo das costas, entra nelas até 86 mm; não se vê.
- **`death`, queda**: as pernas arrastam até 9 cm por quadro, porque o corpo roda.
- Em pé e de cabeça baixa, na `death`, o cabelo tapa parte do rosto à câmera do jogo; vê-se bem a partir dos 1,9 s.
- `cast`: o punho dobra 70° com a palma no chão.
- Na versão cheia as contas são iguais, com pequenas diferenças: correr 20 mm de pano na coxa em 7 quadros, `attack_1` 59 mm, andar 1,5 mm de sola no chão num quadro.
