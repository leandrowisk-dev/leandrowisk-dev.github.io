# Besta do Ossário: animação

Seis ações a 30 fps, iguais no `.glb` e no `.fbx`, na cheia e na leve (41 ossos, sem ossos novos). O tempo do quadro q é (q − 1) / 30 s. Todas ficam no lugar: a `root` não anda.
Nos `.glb`, malha, UV, pesos, ossos e imagens são iguais byte a byte aos de antes. Nos `.fbx`, a malha importada dá diferença zero, as normais 0,0002 no máximo, e as imagens são as mesmas.

| Ação | Quadros | Segundos | Loop | Eventos: quadro (segundos) |
|---|---|---|---|---|
| `spawn` | 1–46 | 1,50 | não | pontas saem da terra 3 (0,07); **punho D crava-se 10 (0,30)**; **punho E 14 (0,43)**; cabeça fora 18 (0,57); olhos acesos 24 (0,77); urro 29–33 (0,93–1,07); pé E 32 (1,03); pé D 35 (1,13); punho D puxado para dentro 39 (1,27); punho E 43 (1,40) |
| `idle-loop` | 1–121 | 4,00 | sim | dois fôlegos; a cabeça procura até ao 60; queixo bate 84 (2,77) |
| `walk-loop` | 1–37 | 1,20 | sim, **1,6 m/s** | pousam: pé E 1 (0,00), **punho E 10 (0,30)**, pé D 19 (0,60), **punho D 28 (0,90)** |
| `stomp-loop` | 1–91 | 3,00 | sim | aviso D 4–16 (0,10–0,50); **acerto D 22 (0,70)**; aviso E 49–61 (1,60–2,00); **acerto E 67 (2,20)** |
| `death` | 1–67 | 2,20 | não, segure o fim | imóvel 1–6; olhos apagam 1–8; **cabeça no chão 20 (0,63)**; peito 28 (0,90); bacia 34 (1,10); última ponta 44 (1,43); parado do 55 (1,80) em diante |
| `hit` | 1–13 | 0,40 | não, **somada** | máximo no 3 (0,07) |

## Emendas
- `spawn` acaba no q 77 do `stomp-loop`: siga dele em **2,533 s**, sem mistura.
- `death` começa no q 32 do `stomp-loop` (**1,033 s**), sem mistura.
- De `idle-loop` ou `walk-loop` para o golpe: entre em 2,533 s com mistura de 0,15 a 0,20 s; o acerto vem 1,17 s depois.
- Os três ciclos fecham com diferença zero.

## Valores para o jogo
- **Dano:** roda de raio 3, centro (0; −1,20), aos 0,70 e 2,20 s. O pó nasce no punho, em (∓0,60; −1,20): direito primeiro.
- **Aviso:** o punho fica entre (1,82; 0,10; 3,38) e (1,78; 0,22; 3,45), do lado do golpe, e treme. Só então cai: do 17 ao 22, 3 m em 5 quadros, a 34 m/s no fim.
- **Espaço:** no aviso ocupa 2,16 m para o lado do punho; ao erguer chega a 2,34 (quadros 1 e 46); a andar, 1,66 para cada lado.
- **Andar:** aceita 0,8 a 1,4 da velocidade (1,3 a 2,2 m/s), mudando a ação na mesma razão.
- **Olhos:** o osso `olhos` encolhe na `death` e cresce no `spawn`. O brilho pintado à volta não encolhe: baixe a emissão a zero nos primeiros 0,27 s da `death` e suba-a entre 0,63 e 0,77 s do `spawn`.
- **Monte da `death`:** 3,35 × 3,25 m, um chifre até 1,21. Só o jogo o afunda.
- **Tremor de câmara:** acertos do golpe; no `spawn`, 10, 14, 32 e 35; na `death`, 20, 28 e 34. No andar, só os punhos, e fraco.

## Uso
- **Godot 4:** `gigante-do-ossario_leve.glb`; o sufixo `-loop` liga o ciclo. `play("spawn")`, depois `play("stomp-loop", 0)` e `seek(2.533, true)`. `hit`: `AnimationNodeAdd2` ou `AnimationNodeOneShot` em modo *Add*.
- **Unity:** `.fbx`, Rig = *Generic*, *Loop Time* nos três `-loop`. `hit` numa camada *Additive*, com o quadro 0 da própria `hit` por referência. Não filtre posições: `death` e `spawn` precisam delas.
- **three.js:** `mixer.clipAction(clip)`; em `spawn` e `death`, `setLoop(THREE.LoopOnce)` e `clampWhenFinished = true`. `hit`: `THREE.AnimationUtils.makeClipAdditive(clip)`.
- **Tocada sozinha, a `hit` mostra a pose de descanso.** Somada, os punhos mexem até 8 mm no `idle-loop`, 11 no `walk-loop` e 25 no `stomp-loop`.
- **Blender:** o importador de FBX cola ossos encostados e a `death` sai errada só ali; desligue *Connected* nos ossos ou use o `.glb`.
- Provado em three.js e no Blender; em Godot e Unity não. Não passa pelo Mixamo.

## O que balança
Vai tudo gravado, com atraso: argola → `sec_corrente_1` → `sec_corrente_2` (pesos pendurados uns nos outros; o queixo e o chão empurram-nos para a frente), `sec_corda_1/2`, `sec_mortalha_1/E/D`, crista e omoplatas. O jogo não precisa de física. Se quiser mola por cima, só nos três ciclos (valores de partida, não testados):

| Ossos | Godot `SpringBoneSimulator3D`: rigidez / arrasto / gravidade | Unity Dynamic Bone: damping / elasticity / stiffness |
|---|---|---|
| corrente, cordas | 1,0 / 0,5 / 1,0 | 0,2 / 0,05 / 0,3 |
| mortalha | 2,5 / 0,7 / 0,3 | 0,4 / 0,1 / 0,7 |

## Medidas (leve, pior quadro)
| | Apoio escorrega, em mm (limite 10) | Apoio paira | Entra no chão |
|---|---|---|---|
| `idle-loop` | 0 | 0 | 0 |
| `walk-loop` | punhos 0,9; pés 2,0 | 0 | 0 |
| `stomp-loop` | punhos 0; pés 2,8 | 0 | 0 |
| `spawn`, depois de cada pouso | punhos 5,5; pés 0 | 0 | 0 |

- **Juntas:** no andar o cotovelo dobra 81° a 111° e o pulso faz até 55° com o antebraço; no golpe, até 70°, ao erguer. No chão, a cinemática chega sempre ao apoio.
- **Folgas:** chifre e omoplata 5 mm no aviso esquerdo, 12 no `spawn`, 18 no `idle-loop`. Chifre e braço ou punho: nunca a menos de 50 nas ações, depois de a cabeça sair da terra. Na `death` os chifres só tocam nos braços do 16 em diante, já com tudo solto.
- **Queixo:** a argola fica a 23 mm ou mais no golpe e no `idle-loop`, 43 no `walk-loop`. No `spawn` só cruza os dentes enquanto a cabeça está na terra.
- **Toca:** no `walk-loop`, coxa e canela roçam as costelas 3 mm.

## Diferenças para o design
- **Aviso mais empinado:** peito 27° para cima (eram 11), bacia em (1,41; 0,83), cotovelo alto e punho fechado, à frente do ombro. Com o braço em ângulo recto e a mão aberta parecia um aceno. O punho fica uns 10 cm mais para dentro, 10 a 22 mais atrás e até 10 mais alto do que a pose de prova.
- **Os dois golpes não são espelho:** o esquerdo torce mais o ombro, abre mais a boca e carrega uma segunda vez no 73. Os tempos são iguais.
- **`spawn`:** os punhos cravam-se a ±1,66, por fora dos chifres, e são puxados para dentro no fim. 
- **`death`:** a gravidade é de 14 m/s², para caberem os tempos pedidos. A cabeça solta-se no 6, não no 8. O último osso assenta no 55, não no 50; do 47 em diante são só 8 cm por quadro, ou menos.

## Fraco ou simplificado
- `spawn`, 25 a 33: coxas e canelas cruzam as costelas até 4 cm, por baixo do corpo.
- `death`: os ossos em queda não se desviam uns dos outros, só do chão. As pontas das costelas do monte ficam enterradas, como na pose aprovada.

## Regerar
```
python3 personagens/gigante-do-ossario/animacao.py exportar              # 30 s: as ações dentro dos quatro ficheiros
python3 personagens/gigante-do-ossario/animacao.py medir [ação ...]
python3 personagens/gigante-do-ossario/animacao.py folgas stomp-loop
python3 personagens/gigante-do-ossario/animacao.py conferir PASTA        # contra uma cópia sem ações
```
**Ordem:** `modelo.py` (apaga as ações e chama `materiais.py`), depois `animacao.py exportar`. Só a pintura: `materiais.py`, que mantém as ações. `animacao.py` tem as ações, `mexer.py` o motor, `postura.py` o esqueleto. As folhas e os GIF saem de `animacoes/previa.js` (opções no topo).
