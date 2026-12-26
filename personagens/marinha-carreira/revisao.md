# Marinha Carreira, "a Poeira": revisão

## Rodada 1 — 2026-12-26

**Veredito:** CORREÇÕES NECESSÁRIAS

Falta uma ação só, a `death`, e só do 20 em diante: a trança some dentro do chão, o joelho fura a saia e as pontas da capinha ficam no ar. As três ficam no cadáver, à vista enquanto ele lá estiver.
Modelo, pintura, leitura e as outras seis ações estão aprovados. A corrida, que é a principal, passa bem.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 246 | 1,586 m | 63 | 4 | 2048 | 4 465 KB | nenhum |
| Leve | 4 617 | 1,586 m | 63 | 4 | 512 | 905 KB | nenhum |

- **Contra o commit c9bf0c0:** posições, normais, UV, pesos, índices, ossos, material e imagens iguais nos dois `.glb`.
- **`.fbx`:** os dois reimportados, com as sete ações. Todos os quadros batem com o `.glb`, até 0,003 mm.
- **`_mixamo.fbx`:** 52 ossos, nenhum `sec_*`, nenhuma ação.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido, roteiro e âncoras | ✅ | capinha de duas pontas, canudo atravessado, trança, saia sobre calça fechada, faca larga. Adulta, sem caricatura, sem sangue |
| Leitura a 42° e a 64 px | ✅ | em chão claro, escuro e de terra, de quatro lados, ao lado de Sancha, Constança, Catarina e Maria: é a única de cabeça nua, ombros ferrugem e risco claro nas costas. Parada, de frente, é a vista mais fraca, mas não se confunde |
| Corpo, pano e pintura | ✅ | nenhum buraco nem costura de cor à vista; lã, burel, linho, couro, cana e ferro distinguem-se |
| **`run-loop`** | ✅ | lê-se corredora de qualquer lado: seta inclinada, pontas para trás, passada larga. Pés presos ao chão a 3,60 m/s (até 1,6 mm por quadro), emenda sem salto. Faca, trança e pontas por fora do corpo |
| `walk-loop`, `idle-loop` | ✅ | pés presos a 1,29 m/s; emendas de 0,00 e 0,01 mm |
| `attack`, aviso | ✅ | a pose armada está feita no 5 e segura até o 14: 0,40 s antes do golpe. Muda 45 a 62% do contorno, de oito lados. De trás à direita a faca perde-se contra a saia, mas lê-se o corpo agachado e o braço estendido |
| `hit` | ✅ | contorno a mudar 58 a 81% no 4, de oito lados |
| `alert` | ✅ | cabeça salta até o 4, posição de partida no 12: diz "vou correr". Emenda bem na corrida |
| Braços, mãos e faca | ✅ | ombro, cotovelo e punho naturais, de perto e de três lados. A faca não sai da mão (distância constante) até o 12 da `death` e nunca corta corpo nem roupa |
| `death`, corpo | ✅ | cambaleia, larga a faca, ajoelha, aguenta-se e tomba; cabeça, mãos e pés pousados. O canto da bainha dentro do chão (77 mm) não se vê |
| **`death`, trança, saia e pontas** | ❌ | correções 1 a 3 |
| Licenças e caminhos | ✅ | só CC0 e código do estúdio; nenhum caminho de máquina nos arquivos |

**O que olhei.** Leve, a 42°, seis lados, todos os quadros das ações (no `idle-loop`, um em cada três). De perto, nas duas versões, os quadros suspeitos; na cheia, os dois braços em 12 quadros. À escala do jogo (11 mm por ponto): `attack`, `hit`, `alert`, `death` e o grupo.
Medido em todos os quadros das duas versões: peças que se cruzam, pano furado (oito lados), pés, saltos e emendas.

### Correções obrigatórias
Todas na `death`, nas duas versões. Mexem quase só em ossos `sec_*`; o corpo pode ficar como está.

1. **[Animador] 38 em diante: a trança entra no chão e some.** No 37 vê-se ao lado da cabeça, com o fio claro. No 40, na leve, já só há pontinhos; no 56 sumiu e ela fica de cabelo curto. Na leve estão 118 dos 166 pontos debaixo do chão, até 33 mm; na cheia, 573 de 1 281, até 19 mm: fica meia trança.
   O `animacao.md` diz "não se vê". Na leve vê-se, de 0°, 45° e 90°.
   → Pousar a trança em cima do chão com `sec_tranca_1` e `2`.
   Conferir: do 37 ao 56, nenhum ponto dela mais de 5 mm abaixo do chão; o fio claro à vista de 0°, 45° e 90° na leve.
2. **[Animador] 37 em diante: o joelho esquerdo fura a saia.** É uma cunha cinza da calça no meio do pano, ao lado da ponta esquerda. Chega a **112 cm² na leve e 166 na cheia** (de 135°; de 90°, 103 e 129; de frente, 63 e 79) e não sai mais. Não está declarada.
   Com a saia castanha disfarça-se; com a ferrugem escura, que o jogo sorteia, vê-se bem de frente.
   → Levantar a saia ali com `sec_saia_FE` e `sec_saia_F`, ou baixar um pouco esse joelho.
   Conferir: do 33 ao 56, de oito lados, calça à frente do pano até 10 cm² por mancha.
3. **[Animador] 22 em diante: pontas da capinha e trança sem peso.**
   - **No fim:** a ponta direita fica 21 cm acima do chão, sem nada por baixo; a esquerda, 6 a 8 cm acima da saia no ponto mais perto. São dois espetos no ar, com a sombra ao lado (45°, 90°, 135° e 225°). O design pede pano a menos de 30 mm do apoio.
   - **De gatas, 22 a 33:** as pontas ficam estendidas para trás, a 50 cm ou mais do apoio, e a trança espetada para cima. É a parte quase parada da ação.
   → No 22 a 33, deixá-las cair para as costas, a saia ou os lados. No fim, pousá-las: a direita no chão, a esquerda sobre a saia.
   Conferir: do 45 ao 56, o nó de cada ponta a 30 mm ou menos do que tem por baixo; do 26 ao 32, a ponta da trança abaixo do topo do canudo e as pontas da capinha encostadas ou a descer. Sem as fazer entrar na saia nem no canudo.

Entregar os quatro arquivos, os dois GIFs da `death`, `quadros_42.png`, `rig_teste.png` e as frases do `animacao.md`. As outras seis ações sem mudança.

### Observações menores (não bloqueiam)
1. **[Animador] `idle-loop`, 13 a 28 e 40 a 60, de lado:** a frente da saia abre em leque de um lado só e faz um bico para a frente. É lento e pequeno no jogo.
2. **[Animador] `run-loop`, 4 a 6 e 12 a 14, de lado:** a frente da saia enche como balão por cima da coxa. Já declarado; a correr não incomoda.
3. **[Animador] `alert`, 12 a 21:** a ponta da trança fica esticada para trás, sem apoio.
4. **[Animador] `attack`, 17, cheia, de 90°:** uma nesga da manga direita passa pela capinha, uns 9 cm², um quadro.
5. **[Materiais] Tom cinza da capinha:** as pontas ficam em #86928E, um cinza esverdeado (matiz 160°, saturação 0,08). Longe do verde-água do Venâncio, mas convém baixar um pouco o verde e o azul do tom.
6. **[Materiais] Leve:** no tamanho do jogo há pontos escuros soltos, de um pixel, na beira da capinha e na saia. Parece sangria curta entre ilhas do atlas; não confirmei a causa.
7. **[Designer] `design.md` e `design.json`:** ainda têm o `attack` com 34 quadros e acerto no 13, a faca para trás na corrida, a câmera a 52° e o repouso até 350 mm. Acertar pelo Log e pelo entregue.
8. **[Materiais] `materiais.md`:** diz que ainda não há ações e que o `rig_teste.png` tem pintura provisória; já não é assim.
9. **[Modelador] `modelo.md`:** as cores do atlas ainda constam como provisórias, e as duas dúvidas finais já foram respondidas pelo Diretor.

**Não verifiquei:** os arquivos dentro de Godot ou Unity, as misturas entre ações, a física de mola, os GIFs entregues e os links das licenças. As imagens em Cycles que vi são as entregues; as minhas são de three.js, com luz mais fria que a do jogo.

### Para fechar a rodada 2
Vejo a `death` do 18 ao 56 nas duas versões, também com a saia ferrugem escura, e confiro que o resto não mudou.

## Rodada 2 — 2026-12-26

**Veredito:** APROVADO

As três correções da `death` estão resolvidas nas duas versões, e nada do que estava aprovado mudou.

### Inspeção do modelo
Inspetor sem problemas na cheia: 17 246 triângulos, 1,586 m.

Comparação dos quatro arquivos com os do commit f942b3d:

- **`.glb`, cheia e leve:** malha, normais, UV, pesos, ossos, material e imagens iguais; as outras seis ações iguais bit a bit.
- **`.fbx`, cheia e leve:** vértices, UV, pesos, imagens e as curvas das outras seis ações iguais. Os quadros batem com o `.glb` até 0,003 mm.
- **`death`:** mudaram só sete ossos de pano e trança (`sec_tranca_1/2`, os quatro `sec_ponta_*` e `sec_saia_FE`), do 21 em diante. O corpo é o mesmo.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Correção 1, trança no chão | ✅ | do 37 ao 56 nenhum ponto abaixo do chão, nas duas versões. Fica pousada ao lado da cabeça, com o fio claro à vista de 0°, 45° e 90° na leve |
| Correção 2, joelho na saia | ✅ | mancha de calça de oito lados: até 5 cm² na cheia e 9 na leve, só do 32 ao 35 (eram 166 e 112, até o fim). Do 36 em diante, zero nos quadros medidos. Com a ferrugem escura não aparece |
| Correção 3, no fim | ✅ | a esquerda assenta na saia e a direita toca o chão: 9 e 3 mm na cheia, 10 e 1 na leve. Já não há espetos no ar |
| Correção 3, de gatas | ✅ | a ponta da trança passa abaixo do topo do canudo no 26 e continua a descer. As pontas da capinha também descem até encostar |
| Trança contra o resto | ✅ | do 18 ao 56 não atravessa cabeça, manga, mão, capinha, saia nem canudo (três quartos de baixo; a raiz não foi medida) |
| Movimento | ✅ | nada salta: trança e pontas caem com atraso, assentam no 45 e param |

### Os pontos fracos declarados
| Ponto | Nota-se no jogo? |
|---|---|
| Trança e pontas no ar, 21 a 25 | Vê-se, mas lê-se como o embalo da queda: dura cinco quadros e já vem a descer. Aceito |
| Bico na dobra da ponta esquerda, 28 a 37 | Só de perto, na cheia, a 45° e 90°. No tamanho do jogo parece a dobra do pano na cintura |
| Meio da ponta direita, 6 a 9 cm acima do chão | Não. Desce da cintura até o chão e parece pano estendido |
| Calça à vista, 33 a 35 | Não: poucos pixels, durante três quadros |

### Correções obrigatórias
Nenhuma.

### Observações menores (não bloqueiam)
1. **[Animador] `death`, fim:** a ponta esquerda roça a saia onde pousa. Não se vê a 42°.
2. As nove menores da rodada 1 não foram reavaliadas e continuam em aberto.

**O que olhei.** `death` do 18 ao 56, todos os quadros, seis lados a 42°, nas duas versões. De perto, na cheia, os quadros 28, 33, 37 e 56, de cinco lados. No tamanho do jogo, com a saia ferrugem escura e o chão de terra, seis quadros da leve.

**Não verifiquei:** o mesmo da rodada 1 (Godot e Unity, misturas entre ações, física de mola, os GIFs entregues). A ferrugem escura só foi vista na leve.
