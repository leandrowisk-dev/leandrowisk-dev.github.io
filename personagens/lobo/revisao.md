# Lobo ibérico: revisão

## Rodada 1 — 2026-12-26

**Veredito:** APROVADO

Lê-se lobo de todos os lados à escala do jogo, as sete ações assentam no chão e nenhuma perna parte, torce ou vira ao contrário.
Não há correção obrigatória. O ponto mais fraco é o aviso do `attack` visto de frente: chega para passar, mas o jogo deve reforçá-lo (observação 1).

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` com ações | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 4 930 | 0,841 m | 30 | 4 | 1024 | 766 KB | nenhum |
| Leve | 2 734 (teto 2 900) | 0,841 m | 30 | 4 | 512 | 438 KB (teto 1,2 MB) | nenhum |

- Uma malha e um material opaco. Os pesos somam 1 em todos os vértices.
- **Contra o commit c8028f2, nos dois `.glb`:** malha, normais, UV, pesos, ossos, material e as três imagens iguais bit a bit.
- **`.fbx` reimportados:** sete ações, com os quadros certos. A malha bate com a do `.glb` até 0,03 mm (leve em todos os quadros, cheia de três em três).
- **Malha fechada:** as únicas bordas abertas são as bases de peças enterradas (olhos, orelhas, dentes, dedos, pontas de pelo).

### Checklist
| Item | Status | Observação |
|---|---|---|
| Leitura a 42°, 11 mm por ponto | ok | focinho comprido, máscara clara, dorso negro em V, cauda grossa e a direito: não é cão, raposa, coiote nem hiena. Em chão claro, escuro e terroso |
| Leitura de frente | ok | são 21 pontos de largo; a máscara segura a leitura. No chão escuro o dorso apaga-se, a cara não |
| Leitura a 64 px por pessoa | ok | de lado e na diagonal, lobo. De frente e de costas é uma risca com ponta clara: lê-se bicho comprido, e a espécie só pela máscara |
| Costas, pelo e pintura | ok | sem buracos; ver observação 4 para o braço direito |
| Trote (`walk-loop`) | ok | diagonais certas, pé quase na marca da mão, dorso parado, escápula a deslizar. Convence |
| Galope (`run-loop`) | ok | rotatório, com os dois voos; o lombo dobra e estica. Convence; ver observação 3 |
| Juntas | ok | joelho, jarrete e cotovelo nunca passam da linha reta em nenhum quadro. O carpo passa até 9°, dentro do limite |
| Patas no chão | ok | em apoio, 0 a 2 mm de deslize a 2,4 e 6,5 m/s, fora a ponta dos dedos a rolar no último quadro. Na cheia, até 6,5 mm abaixo do chão: menos de um ponto. Na `death`, até 15 mm enquanto rola, já declarado: não se vê |
| Ciclos e emendas | ok | 0,00 mm. `attack`, `hit` e `alert` começam e acabam no quadro 1 do `idle-loop`; `death` começa nele |
| `idle-loop` | ok | a cabeça roda devagar para os dois lados; vê-se de frente e não agita |
| `attack`, aviso | ok | armado e quieto do 4 ao 11 (0,27 s). De lado e na diagonal muda 63 a 70% do contorno. De frente, 22%: observação 1 |
| `attack`, bote | ok | nariz a 1,00 m à frente e 0,94 m de altura no 15; sobe, estica e cai nas mãos com peso. A direção lê-se de todos os lados |
| `attack`, cauda do 2 para o 3 | ok | a ponta anda 30 cm num quadro. Vista em quartos de quadro, abre em arco e ajuda o aviso: é uma chicotada, não um salto |
| `hit` | ok | é a ação que melhor se nota: 65 a 129% do contorno no 4 e no 5 |
| `alert` | ok | de frente e na diagonal a garganta clara acende: lê-se uivo e chamada. De costas vê-se o focinho a subir por cima da nuca |
| `death` | ok | as mãos cedem, o peito desliza, cai para a esquerda, a cabeça pousa. Tudo parado do 38 ao 50 |
| `death`, patas de cima | ok | ficam a 64 e 71 mm do chão. A 42°, de oito lados, não se vê: lêem-se pousadas atrás das outras |
| Cruzamentos | menor | só no galope, 11 e 12 (observação 3). Juba, bochechas, orelhas e cauda não furam nada nos quadros vistos de perto |
| Sangue, caminhos, licenças | ok | sem sangue; nenhum caminho de máquina nos quatro ficheiros nem no código. Só código do estúdio, CC0 |

### Correções obrigatórias
Nenhuma.

### Observações menores (não bloqueiam)
1. **[Estúdio de Jogos] Aviso do `attack` visto de frente.** O corpo passa de 90 para 118 pontos de alto, porque a cauda estica, e a cara clareia. Mas o contorno é quase o do galope (21% de diferença para o quadro 9). Quem vê o lobo correr a direito para si só tem a paragem como sinal.
   Juntar o rosnar desde o 3 e, se em jogo parecer curto, segurar o quadro 8 mais 0,10 a 0,15 s. O dano é no 15 (0,47 s), não no 13 do `design.json`.
2. **[Estúdio de Jogos] Morto visto do lado da barriga** (270° e 225°): as pernas para a câmera lembram um lobo a trotar. É da pose deitada, não erro. Apagar a barra de vida logo e escurecer ou desvanecer o corpo.
3. **[Animador] `run-loop`, 11 e 12:** a malha das mãos cruza-se uma com a outra e, no 12, a mão esquerda corta o pé esquerdo. É debaixo do corpo e dura 0,07 s: só se vê muito de perto.
   O `animacao.md` diz que "nenhum par se cruza": foi medido com cilindros, corrigir a frase. Se reabrir o galope, afastar as mãos uns 15 mm.
4. **[Materiais] Braço direito, de perto:** a pintura espelhada do esquerdo não casa com o flanco. Fica um retalho escuro de borda reta junto ao cotovelo e uma faixa escura que atravessa o ombro. À escala do jogo não se vê; tapar se o lobo for mostrado de perto.
5. **[Modelador] Coxa de trás esticada** (`attack` 14 a 17, `run-loop` 5 a 7): recorte ondulado atrás da coxa. Já declarado no `modelo.md`; um ou dois pontos no jogo.
6. **[Designer] `design.md` e `design.json`** ainda têm 52°, `attack` de 37 quadros com acerto no 13, `hit` de 10 e `death` de 44.
7. **Textos:** o `modelo.md` dá o peso sem ações (249 e 577 KB; agora 438 e 766). O `animacao.md` fala em 22 cm para a cauda, mas a ponta do pelo anda 30. O `licencas.md` não menciona as animações (`animacao.py`, código do estúdio).

### O que olhei
- **Todos os quadros:** as sete ações de lado, na leve; a 45°, na cheia (o `idle-loop` de três em três, e todo de frente a 42°). A 42°, `attack`, `alert` e `death` de frente e de mais um lado ou dois; `walk-loop`, `run-loop` e `hit` de três.
- **De perto:** pernas do galope dos dois lados (cheia) e do trote (leve); a `death` do lado da barriga, do 9 ao 38; cabeça, garupa e ombro nas poses fortes.
- **À escala do jogo:** seis poses, quatro lados, três chãos, a 11 mm por ponto e a cerca de 22 (64 px por pessoa).
- **Medido em todos os quadros das duas versões:** patas, emendas, saltos e cruzamentos de malha. As juntas, na cheia.

### Não verifiquei
- Godot, Unity, a mistura entre ações, a mola opcional da cauda e o terreno inclinado.
- A matilha inteira em movimento, ou ao lado do cão de guarda e da raposa: não os comparei com modelos.
- As cores com a luz do jogo: vi em three.js, com a luz da prévia, e nas imagens do Modelador.
- Os links de `referencias.md`, e o lobo contra fotografias: a comparação é com o que sei do animal.
