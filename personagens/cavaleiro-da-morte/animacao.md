# Cavaleiro da Morte: ações (postura de uma mão)

`acoes/cavaleiro_acoes.glb` tem só o esqueleto (64 ossos) e 9 clipes. Serve a versão cheia e a leve: os nomes dos ossos são os mesmos. 30 fps, no lugar. Imagens em `animacoes/`: `<ação>_folha.jpg`, `<ação>.gif` (câmera do jogo, 45°) e `resumo.jpg`.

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

Quadro q = (q - 1) / 30 s. As que não são ciclo saem do quadro 1 do `idle-loop` e voltam a ele, já com a velocidade dele.

- **`attack_1`**: de cima à direita para baixo à esquerda. **`attack_2`**: revés, da esquerda para a direita, à altura do peito. **`attack_3`**: passo com o direito e pancada de cima, com o ombro e o corpo todo atrás da lâmina.
- **Alcance da ponta da espada, contado da raiz**: 1,6 m no `attack_1`; 1,4 m à frente e 1,7 m ao lado no `attack_2`; 1,9 m no `attack_3`.
- **`death`**: golpe 0,00; joelho direito 0,70; joelho esquerdo 0,85; endireita-se até 1,43; **a brasa apaga aos 1,60** (é o jogo que a apaga: material de emissão, não é osso); ombro no chão 2,23; parado a partir de 2,60. O corpo acaba 0,4 m à direita da raiz.
- Durações: 0,95 s não cabe em quadros inteiros. `attack_1` e `attack_2` têm 0,967 s, com o efeito nos 0,25 s certos.

## Espada das prévias
É um boneco com as medidas do desenho (1,12 m), só para ver e medir. **Não está em nenhum .glb.** Encaixe usado, para as armas a sério: filha de `mixamorig:RightHand`, em (-0,048; 0,080; 0), cabo ao longo de +Z (para o polegar) e o **fio virado para os nós dos dedos (+Y da mão)**. Com o fio noutra direção, os golpes batem de chapa.

## Ossos soltos
Já vêm gravados com atraso: `sec_ombro_E1/E2`, `sec_ombro_D1/D2` (seguem 35% e 80% do braço), `sec_manta_1` com `_E1`, `_E2`, `_D1`, `_D2`, `sec_crina_1` e `_2` (acompanha a manta) e `sec_topete`. O jogo não precisa de física. Se a quiser só na manta e na crina, tocar os clipes sem as faixas desses ossos (as ombreiras ficam sempre gravadas):

| Cadeia | Godot `SpringBoneSimulator3D`: rigidez, arrasto, gravidade, raio | Unity (Dynamic Bone): elasticidade, rigidez, amortecimento |
|---|---|---|
| manta | 0,8; 0,5; 1,0; 0,10 | 0,03; 0,05; 0,25 |
| crina | 1,8; 0,6; 0,6; 0,05 | 0,08; 0,20; 0,35 |
| topete | 3,5; 0,5; 0,2; 0,03 | 0,15; 0,50; 0,30 |

Cápsulas: coxas 0,135, canelas 0,085, anca 0,20, braços 0,085. São pontos de partida; não foram provados nos motores.

## Usar
- **Godot**: importar o .glb das ações como biblioteca de animações (`AnimationLibrary`) e pô-la no `AnimationPlayer` do modelo. O sufixo `-loop` liga o ciclo.
- **Unity**: precisa de .fbx com as ações, que ainda não existe. Humanoid só move os 52 ossos Mixamo; para os `sec_*`, usar Generic ou uma máscara que os inclua.
- **three.js**: `new AnimationMixer(modelo).clipAction(clipe)`, com os clipes do ficheiro das ações. `attack_*`, `dash` e `hit` com `LoopOnce`; `death` também com `clampWhenFinished`.
- **Mixamo**: descarta os 12 `sec_*`.

```
python3 personagens/cavaleiro-da-morte/animar.py exportar             # refaz acoes/cavaleiro_acoes.glb
python3 personagens/cavaleiro-da-morte/animar.py medir --pesado       # chão, pés, punhos, espada, malha contra malha
python3 personagens/cavaleiro-da-morte/animar.py juntar               # mete as ações no .glb cheio e no leve (repetir troca as antigas)
```
`juntar` tem de correr depois de cada nova exportação da pintura. Código: `animar.py` (ações), `mexer.py` (motor), `balanco.py` (soltos), `medir.py` (contas), `animacoes/previa.js` (imagens).

## Medido
- Ciclos fecham a 0,00° em todos os ossos. Início e fim das outras: 0,04° do parado, no máximo.
- Pés: nunca abaixo do chão. Deslize no apoio: correr 0,9 mm por quadro; andar 1,0 mm, com 4,5 mm num quadro por passo, quando a sola assenta.
- Punho direito, em todas: dobra de -19° a 43°, desvio de -24° a 44°.
- Espada: 13 cm ou mais do corpo nos três golpes, 10 cm na queda.

## Limites
- As pontas da crina atravessam a ombreira esquerda nos três golpes (mais no `attack_3`) e, de leve, ao correr. A manta toca o braço esquerdo no fim do `attack_2`. A 14 m não se nota.
- `dash`: o pé direito desliza 3 cm no quadro em que empurra o chão, e o esquerdo 0,6 cm ao travar.
- `death`, deitado: por baixo do corpo, o antebraço direito e a coxa entram um no outro, e as coxas também se tocam. A anca fica 5 cm acima do chão. A aba da ombreira esquerda fica de pé: é chapa rija. Na queda (2,1 a 2,2 s) a barra da manta entra 2,5 cm no chão.
- De trás, a espada fica fina no parado e some atrás do corpo no fim do `attack_3`.

## Falta
Postura de duas mãos (`_2h`), lança, escudo (`block-loop`, `block_hit`), `order`, `raise`, `stomp`, `bolt`, `drink`, o .fbx com as ações, e afinar as pegas com as armas aprovadas.
