# Bruxa do Fogo: ações

`acoes/bruxa_acoes.glb` e `.fbx` têm só o esqueleto (64 ossos) e 8 clipes; as mesmas ações estão dentro de `bruxa-do-fogo` e `bruxa-do-fogo_leve`, `.glb` e `.fbx`. 30 fps, no lugar, sem arma. Imagens em `animacoes/`: `<ação>_folha.jpg`, `<ação>.gif` (câmera do jogo, 45°) e `folha_geral.jpg`. O fogo das imagens é um substituto simples.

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
| `cast` | direito, atrás, 0,31 (q10,4); esquerdo, à frente, 0,52 (q16,6) | cresce até 0,37; **sai 0,55** (aro de fogo); volta de 1,07 a 1,32 |
| `dash` | sai o esquerdo 0,09; chega o direito 0,44 (uma pegada em cada) | acesa, 60% |
| `hit` | esquerdo, atrás, 0,11 | cai a 30%, volta aos 0,42 |
| `death` | esquerdo 0,13, direito 0,30 | ver abaixo |

As pegadas do andar, do correr e da investida são obrigatórias; as dos golpes estão na tabela para quem as quiser. `cast`: palma direita assente de 0,55 a 0,82, 0,20 m à direita e 0,50 m à frente da raiz; é o centro do aro.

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

## Ossos soltos
Gravados com atraso; o jogo não precisa de física. Quatro panos da saia, filhos de `Hips`: `sec_saia_FD1` com `_FD2`, `_FE1/2`, `_TD1/2`, `_TE1/2`. Trança, filha de `Head`: `sec_tranca_1` a `_3`. Ombreira: `sec_ombro_E`, 40% do braço. Limites: os do `design.md`, secção 5, com duas exceções pedidas pela gravidade: no `cast`, de 0,5 a 1,0, a trança cai para o lado direito do pescoço (50° e 20° de lado, 30° para dentro); deitada, na `death`, os panos do lado de baixo fecham-se até 28° de lado, apertados pelo peso dela. Para física só na trança, tocar os clipes sem as faixas `sec_tranca_*` (a saia precisa da gravada, por causa das coxas):

| Cadeia | Godot `SpringBoneSimulator3D`: rigidez, arrasto, gravidade, raio | Unity (Dynamic Bone): elasticidade, rigidez, amortecimento |
|---|---|---|
| trança | 1,6; 0,5; 0,8; 0,03 | 0,08; 0,20; 0,30 |
| saia (se for preciso) | 1,0; 0,5; 1,0; 0,06 | 0,05; 0,10; 0,25 |

Cápsulas: coxa 0,116 a 0,078, canela 0,088 a 0,066, costas 0,14. São pontos de partida, não provados nos motores.

## Usar
- **Godot**: importar o .glb das ações como `AnimationLibrary` e pô-la no `AnimationPlayer` do modelo. O sufixo `-loop` liga o ciclo.
- **Unity**: um clipe por ação, 30 fps; ligar *Loop Time* nos três `-loop`. Humanoid só move os 52 ossos Mixamo; para os `sec_*`, Generic ou uma máscara que os inclua. Relido no Blender; não provado no Unity.
- **three.js**: `new AnimationMixer(modelo).clipAction(clipe)`; as que não são ciclo com `LoopOnce`, e a `death` também com `clampWhenFinished`.
- **Mixamo**: descarta os 12 `sec_*`.

```
python3 personagens/bruxa-do-fogo/animar.py exportar            # refaz acoes/
python3 personagens/bruxa-do-fogo/animar.py medir --pesado      # chão, pés, punhos, malha contra malha (--cheia para a outra)
python3 personagens/bruxa-do-fogo/animar.py juntar              # mete as ações nos .glb e .fbx, cheio e leve
```
`juntar` corre depois de cada nova exportação da pintura. Código: `animar.py` (ações), `mexer.py` (motor), `solto.py` (saia, trança, ombreira), `deitada.json` (pose final, com a dobra da saia), `medir_acoes.py`, `para_fbx.py`, `animacoes/previa.js`.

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
