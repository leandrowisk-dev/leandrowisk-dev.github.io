# Senhorinha Fagundes, "a Três-Vidas": revisão

## Rodada 1 — 2026-12-25

**Veredito:** CORREÇÕES NECESSÁRIAS

Faltam duas coisas, as duas de animação: no `alert` a vara voa sem mão que a segure, e na `death` as solas dos tamancos furam a saia enquanto ela está de joelhos.
Corpo, lenço, vara, pintura e as outras seis ações estão aprovados. `attack` e `hit` passam com folga.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 16 694 | 1,703 m | 60 | 4 | 2048 | 4 421 KB | nenhum |
| Leve | 4 972 | 1,703 m | 60 | 4 | 512 | 1 103 KB | nenhum |

Uma malha e um material. `.glb` e `.fbx` iguais nas oito ações, nas duas versões, até 0,01 mm (cinco ou mais quadros de cada).

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido, roteiro e âncoras | ✅ | caseira direita como um esteio, vara a prumo, bolsa no V, touca sem chapéu. Sem sangue, sem verde-água |
| Leitura a 42° e a 64 px | ✅ | ao lado de Guiomar, Maria, Dórdia, Soeiro, Sancha, Catarina e Egas, de frente, de lado e de costas: é a única azul, com o triângulo claro inteiro e o ponto branco em cima. Aguenta em cinza |
| Costas, pano e pintura | ✅ | o triângulo cai com peso; lã, linho, couro, madeira e ferro distinguem-se |
| Licenças e caminhos | ✅ | só CC0 e código do estúdio; nenhum caminho de máquina |
| `attack` | ✅ | combate. Armada e parada do 8 ao 17 (0,30 s); a bacia avança 48 cm e baixa 5, o pé investe; ponteira a 1,71 m no 21. De frente a vara encurta, mas o corpo que desce lê-se |
| `hit`, na leve | ✅ | contorno a mudar 39% de frente, 45% de lado, 40% de costas, com o máximo no 5 |
| **`alert`** | ❌ | a pose do 13 lê-se muito bem; o caminho até lá, não (correção 1) |
| `call_group` | ✅ | mão à boca, depois a vara estendida: duas poses claras. A vara passa por fora do lenço |
| Ombro, cotovelo e punho | ✅ | naturais nos quadros vistos de perto das ações de pé. O punho esquerdo do `attack` armado (51° na régua) parece pega de lança; o braço solto na `call_group` e no andar cai como braço |
| Ciclos | ✅ | emendas de 0,00 mm; apoio a 0,87 e 2,00 m/s |
| `death`, peso e pose final | ✅ | ajoelha, tenta levantar-se, cai com a vara; larga-a no 43. Cabeça, mão e pés pousados; tudo parado do 66 |
| **`death`, saia** | ❌ | as solas furam o pano (correção 2) |

**O que olhei.** 42°, perspectiva, 14 m. Cheia: `attack` (15 quadros) de frente e de lado, `death` (15) de frente e de lado, `alert` e `call_group` (6 cada) de dois lados, e os braços de perto em todas menos `idle-loop` e `death`.
Leve: `hit` de três lados, `attack` e `death` de costas, ciclos, `alert` do 4 ao 12 e do 26 ao 34, todos. À escala do jogo (11 mm por ponto): `alert`, `death` e o grupo.
Furos na saia procurados por raios, a 42°, nas duas versões: `death`, `run-loop`, `walk-loop`, `attack` e `hit`, por amostra de quadros.

### Correções obrigatórias
1. **[Animador] `alert`, 7 a 9 e 29 a 31: a vara anda sozinha no ar.** A direita abre junto à barriga enquanto a vara sobe por cima do ombro; a outra mão está na bolsa. Da mão mais próxima à vara vão **30, 31 e 17 cm** (7, 8 e 9) e **18, 26 e 12 cm** (29, 30 e 31), iguais nas duas versões.
   O `animacao.md` já o declara, mas à escala do jogo vê-se: são até 28 pontos de vazio, de lado, na diagonal e de costas, e parece que a vara voa para a mão. É a primeira coisa que este chefe faz diante do jogador.
   → Trocar a pega com a vara sempre segura: a esquerda só vai à bolsa depois de a direita ter a pega nova, ou a direita sobe com a vara e roda nela sem a largar. Na volta, o mesmo.
   Conferir: em todos os quadros, pelo menos uma mão a 3 cm ou menos da vara; a cabeça continua a virar até o 4 e a pose forte no 13, igual à de agora; ombro, cotovelo e punho naturais; começo e fim na pose do `idle-loop`.
2. **[Animador] `death`, 22 a 44, de costas e de lado: as solas dos tamancos atravessam a saia de trás.** São duas manchas cor de madeira, uma por pé, quase sempre de 5 a 45 cm², até 68 no 42, mais o avesso escuro ao lado. No 14 há outra, de 52 cm² na leve e 12 na cheia.
   À escala do jogo são 4 a 8 pontos durante 0,7 s, com ela quase parada de joelhos. O `animacao.md` fala só de uma "dobra escura" e diz que a saia cobre até aos tamancos: não é só o avesso, é o pé a furar o pano.
   → Subir a barra de trás (`sec_saia_T` e `sec_saia_TT`) até as solas ficarem por fora, abaixo dela, ou deitar mais os pés. Tamanco à vista não é defeito; tamanco pelo pano é.
   Conferir, nas duas versões, do 14 ao 46, a 42°, de 90°, 140°, 180° e 220°: nenhuma sola rodeada de saia, e avesso até 10 cm²; a pose final igual à de agora.

Entregar os quatro arquivos, os GIFs das duas ações, o `rig_teste.png` e as frases do `animacao.md`. As outras seis ações sem mudança. A leve está em 1 103 KB de 1,2 MB.

### Observações menores (não bloqueiam)
1. **[Animador] `run-loop`, 14 a 16, de costas:** o avesso da saia aparece em duas nesgas junto à barra, 27 cm² na cheia e 19 na leve no pior quadro. Dura 0,1 s, mas repete-se a cada passada. Aproveitar se reabrir a saia.
2. **[Animador] `death`, fim:** a vara só toca no chão pelo pé; o resto fica 12 a 38 mm acima. De cima não se nota.
3. **[Designer] `design.md` e `design.json`:** ainda têm o `attack` com 40 quadros, acerto no 19, a 1,0 m e sem mover os pés; o `hit` com 14 quadros e pés parados; o `alert` com 36; a câmera a 52°. O entregue foi aceite pelo Diretor e está melhor: acertar os textos.
4. **[Modelador] `modelo.md`:** `_leve.glb` com "~440 kB" (são 1 103) e a pintura dada como provisória.
5. **[Diretor] Acerto do `attack`:** a encomenda pedia 0,60 s e saiu 0,67. Já aceite; avisar o Estúdio de Jogos para usar o 21.

Já conhecido e não devolvido: ombros do lenço cheios com os braços em baixo, ponta do lenço rápida no golpe, fresta no V da leve.

**Não verifiquei:** os arquivos dentro de Godot, Unity ou three.js, as misturas entre ações, a física de mola e o `_mixamo.fbx`. Os links das licenças não foram abertos.

### Para fechar a rodada 2
Correções 1 e 2. Vejo o `alert` inteiro e a `death` do 12 ao 50, nas duas versões, e confiro que o resto não mudou.

## Rodada 2 — 2026-12-26

**Veredito:** APROVADO

As duas correções estão resolvidas, nas duas versões, e nada do que estava aprovado se estragou.

### Inspeção do modelo
Sem problemas: 16 694 / 4 972 triângulos, 60 ossos, 4 influências; `.glb` 4 419 / 1 101 KB (teto da leve: 1,2 MB).

- **Contra a versão anterior do git, nos dois `.glb`:** `idle-loop`, `walk-loop`, `attack`, `hit` e `call_group` iguais bit a bit, nos 128 canais de cada. Malha, UV, pesos, ossos e imagens também.
- **`run-loop`:** mudaram só os quatro ossos da saia, do 14 ao 18.
- **`.fbx`:** os dois reimportados, com as oito ações. Todos os vértices e quadros batem com o `.glb`, até 0,007 mm.

### Checklist
| Item | Status | Observação |
|---|---|---|
| `alert`, vara na mão | ✅ | em todos os 38 quadros o eixo da vara fica a 15 mm ou menos da pele da mão, dentro da grossura dela (eram até 31 cm de vazio). Lê-se como uma vara que roda na mão e sobe com o braço |
| `alert`, vara na manga direita | ✅ | no 8 e no 28 encosta ao rolo da manga e, de cinco lados, vê-se por fora. Entre o 28 e o 29, num jogo a 60 quadros, corta a beira do rolo durante meio quadro: não se nota |
| `alert`, braço | ✅ | cotovelo e punho naturais do 3 ao 8 e do 26 ao 36, vistos de perto de três lados: nada partido nem pendurado. Os quadros rápidos (4, 33 e 35) lêem-se como arranque e pouso |
| `alert`, vara do 27 ao 29 | ✅ | roda 46° e 42° por quadro, sempre no mesmo sentido e presa à mão. É um giro rápido, não um salto. O eixo passa a 12 cm ou mais da cabeça: nunca lhe toca |
| `alert`, resto | ✅ | a cabeça vira até o 4, a pose forte continua no 13, começo e fim na pose do `idle-loop` |
| `death`, solas e saia | ✅ | do 14 ao 48 os tamancos ficam por fora da barra, de seis lados. Por raios, do 12 ao 52: uma só nesga de sola, de 4 cm² num quadro da leve, e uma de avesso, de 8 cm². O pano de trás cai cheio sobre os calcanhares, sem salto |
| `death`, fim | ✅ | corpo no mesmo sítio do aprovado; só o pano da frente da saia, por baixo dela, mudou até 18 mm. A vara assenta agora no pé e no meio; o resto, até 24 mm, é a curva dela |
| `run-loop`, 14 a 18 | ✅ | sem avesso à vista, sem dobra nova; o passo da saia segue liso (116 mm no pior quadro ali, eram 115) |

### Correções obrigatórias
Nenhuma.

### Observações menores (não bloqueiam)
1. **[Animador] `death`, 44 em diante:** debaixo do lenço, junto ao cinto, vê-se o forro (até 77 cm² no 50, a 220°). É a boca aberta do lenço, já lá estava e lê-se como sombra. O texto só fala da saia.
2. Continuam para o fim as observações 3 a 5 da rodada 1 (`design.md`, `design.json`, `modelo.md` e o acerto aos 0,67 s).

**O que olhei.** A 42°. `alert`: cheia de perto, 3 a 8 e 26 a 36, de três lados, mais o 8, o 28 e o meio do 28 para o 29, de cinco; leve à escala do jogo, 4 a 12 e 26 a 32, de dois. `death`: sete quadros do 14 ao 48, cheia e leve, mais o fim.
`run-loop`: 12 a 18, de costas, nas duas. Medido em todos os quadros das duas versões. Não testei em motor de jogo nem voltei a ver as cinco ações que não mudaram.
