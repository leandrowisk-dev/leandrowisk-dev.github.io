# Catarina Esteves, "a Rã": revisão

## Rodada 1 — 2026-12-24

**Veredito:** CORREÇÕES NECESSÁRIAS

O corpo, os braços, as mãos, a pá e seis das sete ações estão aprovados na cheia. O que impede é a pose final da `death`: a saia molhada fica armada em arco
entre as pernas, com a barra de trás no ar. Na leve há mais uma coisa: o remendo é uma placa solta, que se levanta da saia.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 931 | 1,547 m | 64 | 4 | 2048 | 4 404 KB | nenhum |
| Leve | 4 985 | 1,548 m | 64 | 4 | 512 | 1 089 KB | nenhum |

Uma malha e um material de duas faces. `.glb` e `.fbx` iguais nas sete ações, até 0,02 mm.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e roteiro | ✅ | lavadeira baixa e robusta, de batedor; gente da vila, não soldado |
| Silhueta e leitura a 52° | ✅ | o X mostarda, a saia larga de barra escura e a pá; não se confunde com os outros |
| Costas e perfil | ✅ | o manto cruza e dá o nó nos rins; pontas com peso |
| Materiais | ✅ | lã, linho, madeira, couro e pele distinguem-se; barra molhada mais escura e lisa |
| Ombro, cotovelo, punho e dedos | ✅ | parecem de gente nas sete ações; nenhuma pose impossível |
| `attack` | ✅ | recua, varre de chapa e volta; lê-se de cima. Ombro direito: ver ponto 3 |
| `alert` | ✅ | susto até o 5, pose forte no 13, segura até o 23, 1,17 s; "para aí!", olhar no inimigo, muda bem de cima |
| `hit` | ✅ | recua e apara com a pá |
| `idle-loop`, `walk-loop` | ✅ | emendas de 0,0 mm, pés firmes |
| `run-loop` | ✅ | ver ponto 4 |
| `death`, atuação e apoio | ✅ | dobra, larga a pá, senta, deita, a nuca por último; cabeça a 6 e 5 mm do chão, cotovelos, mão E e pés pousados |
| `death`, saia no fim | ❌ | armada em arco entre as pernas: correção 1 |
| Leve, remendo da saia | ❌ | placa solta: correção 2 |

### Os pontos do Diretor
1. **`death`, 15 a 30.** Passa.
   - **Saia ao sentar:** a 52° acompanha as pernas e não mostra a perna furando. De frente e rente ao chão, a barra sobe num arco rígido no 22 a 25; é passagem.
     Os 150 mm abaixo do chão não se veem.
   - **Cordel reto:** passa. Está a menos de 30° da horizontal do 19 ao 24, seis quadros, enquanto a bacia cai a 2 m/s. Um cordel leve ficaria mesmo para trás; falta-lhe só a curva.
     Do 34 em diante para de lado, com a ponta a 5 cm do chão.
   - **Bico no ombro esquerdo, 15 a 17:** passa. Dois centímetros, em três quadros; a 52° parece prega.
2. **Pose final.**
   - **Argola do cordel (cheia):** sim, fica em pé, uns 25 mm acima da faixa. Vê-se pelo lado direito e por trás da cabeça; a 52°, de frente, confunde-se com a faixa. Não bloqueia: menor 1.
   - **Remendo da leve:** sim, parece uma placa levantada, porque é uma. Fica a 16 a 18 mm da saia em média, e até 36 a 53 numa ponta, do 29 ao 68, com sombra por baixo.
     Bloqueia: correção 2. Na cheia ele acompanha o pano (até 10 mm) e está bem.
3. **`attack`, 10 a 14, ombro direito.** Passa. No 11 e no 12 a beira do manto abre um V escuro de uns 2 cm, na cheia e na leve, no trecho mais rápido do golpe; no 13 e 14 é só beira de pano.
4. **Corrida, coxa contra a barra.** Passa. Perna à frente do pano: de cima, até 3 cm² na cheia e 6 na leve; na câmera do jogo, 0. De frente e baixo, 10 e 12 cm², só no 1 e no 19.
   A do Afonso, que bloqueou, dava 52.

**O que olhei.** Folhas de perto, de 400 px, de frente, a 45° e a 52°, a cada 3 quadros: `attack`, `alert`, `hit` e `death` na cheia; `walk-loop`, `run-loop` e `idle-loop` (1 a 71, a cada 10) na leve.
Closes de saia, ombros, mãos, cordel e pose final; o tamanho do jogo; a régua dos braços; a queda com chão. Nos ciclos da cheia e nas ações da leve vi closes e medi tudo, sem folha completa.

### Correções obrigatórias
1. **[Animador] `death`, do 30 ao 68, cheia e leve: a saia fica armada em arco entre as pernas.** Ela está de costas, com as pernas abertas 70 cm e nada no meio. O pano devia cair ali.
   Hoje é o contrário, na pose que fica:

   | Barra no 68 | Junto às pernas | No meio |
   |---|---:|---:|
   | de trás, altura do chão | 17 a 73 mm | **126 a 158 mm** |
   | da frente, altura do chão | 191 a 193 mm | **217 a 240 mm** |

   A de trás devia estar deitada no chão e paira uns 15 cm; a da frente sobe onde não tem apoio. Vê-se a 25° e também a 52°, com a sombra por baixo, e no `rig_teste.png`.
   É um sino duro, e logo na lã encharcada. O `design.md` pede o oposto: "a saia afunda entre as pernas até o 64".
   → Deitar a parte de trás no chão desde que ela se senta e deixar cair o meio da frente. Se quatro colunas não chegarem para afundar o meio, fechar um pouco as pernas também serve.
   Conferir, do 57 ao 68: barra de trás até 30 mm do chão em toda a largura; barra da frente, no meio, nunca acima da altura que tem sobre as canelas; perna fora do pano 0.
   Olhar de frente a 8°, 25° e 52°. Arquivos: `animacao.py`, `.glb` e `.fbx`.
2. **[Modelador] Leve, remendo da saia, em todas as ações.** A placa não acompanha o pano. No `idle-loop` e no `attack` metade entra na saia; na corrida levanta até 42 mm; na `death`, até 58, e acaba solta.
   Por baixo aparece um segundo remendo, já pintado na textura da saia.
   → Tirar a placa da leve e ficar com o pintado. Experimentei numa cópia, no `idle-loop`, na corrida e na `death`: o pintado está inteiro e no lugar, e o defeito some. Poupa 32 triângulos.
   Conferir: um remendo só, colado à saia, no 1 do `idle-loop`, no 13 da corrida e no 68 da `death`. Arquivos: `modelo.py`, `_leve.glb` e `_leve.fbx`.

### Observações menores (não bloqueiam)
1. **[Animador] Argola do cordel, cheia, `death` do 34 em diante:** em pé sobre a faixa, uns 25 mm. Deitá-la, se for fácil, ao mexer na `death`.
2. **[Animador] Leve, `death` do 40 ao 68:** uma lasca clara de 1 a 2 cm da saia de baixo fura a barra escura, sobre a perna esquerda. Acertar junto com a correção 1.
3. **`run-loop`:** o cordel balança até 51° para a frente e fica acima de 40° por sete quadros, reto e longe da saia. De perfil parece vareta; de cima não se nota.
4. **Cheia, remendo na guarda:** a 52° o canto de cima entra na prega e deixa um risco escuro, como rasgo. Só de perto.
5. **`animacao.md`:** a linha do remendo ("meio engolido do 44 em diante") descreve a cheia; na leve é o contrário. Acertar depois da correção 2.

### Para fechar a rodada 2
A `death` do 26 ao 68, cheia e leve, e o remendo da leve nas sete ações. O resto está aprovado e não precisa voltar, se não mudar.

## Rodada 2 — 2026-12-24

**Veredito:** APROVADO

As duas correções da rodada 1 estão resolvidas na cheia e na leve: a saia encharcada agora cai entre as pernas e pousa no chão, e o remendo da leve não tem mais placa.
Ficam quatro observações menores, só de perto.

### Inspeção do modelo
Cheia: 17 931 triângulos, 1,547 m. Leve: 4 949 triângulos, 1,548 m. Nenhum problema no inspetor. `.glb` e `.fbx` iguais nas sete ações, até 0,02 mm.
Cabeça a 6 e 5 mm do chão, cotovelo, mão esquerda e pés pousados; a mão direita fica sobre o ventre.

### O que mudou desde o commit `690eb98`
| | Resultado |
|---|---|
| Ossos de `idle-loop`, `walk-loop`, `run-loop`, `attack`, `hit`, `alert` | idênticos (0,000 mm), nos quatro arquivos |
| Malha nessas seis ações | só o remendo e seus pontos (até 9 mm, na cheia) e o linho de baixo da barra (até 27 mm, por dentro da saia) |
| `death` | saia e cordel mudam a partir do 17; pernas, do 27; o antebraço esquerdo, até 4 mm, do 34. Tronco, cabeça e braço direito iguais |

### Correções da rodada 1
| Item | Status | Observação |
|---|---|---|
| 1. Saia armada em arco, `death` 30–68 | ✅ | A barra de trás pousa no 34 e fica no chão em toda a largura: no 68, de 6 a 34 mm (o 34 é um ponto só; eram 126 a 158 no meio). A da frente cai em V: no meio, 88 a 128 mm do chão; sobre as canelas, 138 a 194. Visto a 8°, 25° e 52° |
| 1. Perna fora do pano, 57–68 | ✅ | Nenhuma perna fura a saia, na cheia nem na leve |
| 2. Placa do remendo da leve | ✅ | Não existe mais. Resta um remendo só, pintado, colado à saia nas sete ações |
| Menor 1: argola do cordel | ✅ | Deitada na faixa. A mudança não deixou o cordel no ar |
| Menor 2: lasca clara na barra da leve, 40–68 | ✅ | Sumiu. Ver a observação 1 |
| Menor 4: remendo da cheia engolido pela prega | ✅ | Fica por cima da lã, 5 mm em média, até 13 nas bordas. O risco parecido com rasgo sumiu nas sete ações |
| Menor 5: texto do remendo no `animacao.md` | ✅ | Corrigido |

### Os pontos do Diretor
1. **`death`, 24 a 29, perna por baixo da saia.** Passa. Fica entre o corpo e o chão: com o chão no lugar não se vê, nem de frente a 10°, nem a 52°.
2. **`death`, 24 a 26, mão direita.** Passa. Só a base da mão afunda na lã, quando a coxa sobe; os dedos ficam todos à vista e lê-se como mão apoiada na coxa.
3. **`death`, 26 a 68, movimento.** As pernas esticam devagar até o 55, com o calcanhar arrastando no máximo 1,5 cm por quadro, e param. Nada treme depois.
   Joelhos a 159° e 150°: pose de gente.

**O que olhei.** `death` do 20 ao 68, de perto, de frente, a 45° e a 52°: a cada 3 quadros na cheia, a cada 4 na leve. Pose final por oito lados nas duas versões, a queda com chão e o tamanho do
jogo. Closes de mão, barra e cordel, e do remendo da cheia nas sete ações. As outras seis ações não revi quadro a quadro: os ossos não mudaram.

### Observações menores (não bloqueiam)
1. **[Animador] Leve, `death` 34 a 40:** a canela direita fura a lã num risco claro de 1 cm, junto à linha da água. Só de perto.
2. **[Animador] `death` 30 a 33:** de frente e rente ao chão, a barra de trás ainda está no ar enquanto ela se deita. É passagem, quatro quadros; a 52° não se nota.
3. **[Animador] Linho da barra de trás, por dentro:** pontas escuras de 1 cm, na leve mais que na cheia. Só se vê olhando para dentro da saia.
4. **[Animador] Remendo da cheia:** de lado, na `death`, a borda de cima fica um pouco afastada da saia e faz sombra. Lê-se como remendo mal cosido.
