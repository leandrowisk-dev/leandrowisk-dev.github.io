# Gralha — Design

- **Quer:** o que os outros deixam: grão, lixo, bicho morto. Vem quando há barulho e fica depois dele.
- **Teme:** o que se mexe depressa. Levanta-se o bando inteiro ao mesmo tempo.
- **Avisa:** cala-se, estica o pescoço e abre as asas. Se a terra está tomada, **não levanta voo**: fica a olhar.

Medidas em milímetros. Frente = -Y, esquerda dela = +X. **Sem ossos:** duas formas no mesmo arquivo, `pousada` e `voando`. O jogo faz o movimento e desenha o bando de uma vez.
Números de tela são calculados (17 por pixel); nada foi renderizado. É a gralha-preta, não um corvo.

## 1. Silhueta e leitura
| Forma, câmera a 52° | A 64 px por pessoa | O que se lê |
|---|---|---|
| `pousada` | 26 × 9 px | gota escura com bico curto e cauda a direito |
| `voando` | **54 px de asa**, 26 de comprimento | cruz larga, **com dedos na ponta da asa** e cauda em leque quase reto |

**Preto em chão escuro some.** Por isso o preto é azulado e **a luz vem pintada:** faixa clara no alto da asa e no dorso, com 0,12 de luminância contra 0,03 a 0,05 do chão. O corpo fica a 0,03.
**Não é corvo:** bico curto e pouco curvo, sem barba na garganta, cauda de ponta reta e não em cunha, asa larga.

## 2. Medidas
| Parte | Valor |
|---|---|
| Comprimento, bico à cauda | **450** |
| Envergadura | **920** |
| Asa, do ombro à ponta | 415 × 165 no meio |
| Dedos da asa | **5**, de 70 a 95, separados na malha |
| Cauda | 165; larga 60 fechada, 150 aberta |
| Bico | **52 × 20**, grosso na base |
| Cabeça | 62 de largo |
| Corpo | 110 de largo, 115 de fundo |
| Perna à vista | 55 |
| Altura pousada | 290 |

## 3. As duas formas
**Origem de `pousada`:** entre os pés, no chão. **Origem de `voando`:** o centro do corpo, em z 0; a altura do voo é do jogo.
Corpo em anéis, com o centro (y, z), a largura e a altura de cada um:

| Anel | `pousada`, 6 lados | `voando`, 5 lados |
|---|---|---|
| Raiz da cauda | (110, 125), 55 × 45 | (85, 0), 50 × 32 |
| Traseira | (50, 150), 95 × 95 | (30, 0), 90 × 70 |
| Peito | (-35, 185), 110 × 115 | (-50, 0), 108 × 92 |
| Pescoço | (-85, 235), 70 × 74 | (-115, 8), 66 × 62 |
| Cabeça | (-118, 262), 62 × 60 | (-155, 12), 60 × 54 |
| Ponta do bico | (-185, 250) | (-225, 6) |
| Ponta da cauda | (265, 70), larga 60 | (225, -5), larga 150 |

- **`pousada`:** corpo 25° em pé; asa fechada em relevo baixo, com a ponta a acabar 15 antes da cauda. Duas pernas de 8 triângulos, com os dedos. Bico na horizontal.
- **`voando`:** asa aberta a direito, 6° para cima. Contorno da asa esquerda (x, y): ombro (45, -60), pulso (190, -105), dedos 1 a 5 com a ponta em (392, -80), (430, -40), (460, 5), (448, 50), (415, 88), entradas entre eles a 80 para dentro, volta em (230, 95) e (50, 75).
  Uma folha só, de duas faces. Pernas recolhidas.

## 4. A marca na cor do vértice
Canal **alfa**: **0 parado, 1 mexe.** Vermelho, verde e azul a 1, para nunca tingir; o material é opaco e ignora o alfa.
| Forma | Onde | Valor |
|---|---|---|
| `voando` | corpo, cabeça, cauda | 0 |
| | asa, no ombro (x 45) | 0 |
| | asa, no pulso (x 190) | 0,35 |
| | asa, nas pontas | 1 |
| `pousada` | tudo menos o pescoço | 0 |
| | pescoço | 0,4 |
| | cabeça e bico | 1: o jogo pode fazê-la bicar |

**Como mexer** (sugestão): `voando`, subir e descer a ponta de -180 a +260, quatro batidas por segundo, com o lado a acompanhar; a cada três ou quatro, um segundo a planar. `pousada`, a cabeça desce 120 e avança 60, duas bicadas e pausa.
A cor do vértice é **marca, não tinta**: o material não a pode multiplicar.

## 5. Cor e superfície
| Chave | Hex | Uso |
|---|---|---|
| `preto` | #2B2D35 | corpo, por baixo da asa |
| `brilho` | #596070 | alto da asa, dorso, nuca, em faixas de pena |
| `bico` | #1C1B1E | bico, perna |
| `olhos` | #0E0D0F | um ponto, com luz de 1 px |

Um pedaço de **64 × 64** no canto da textura de 128 dos miúdos. Só cor; sem relevo. Rugosidade 0,45 para todo o miúdo ou, se o jogo aceitar um só valor, 0,7 e o brilho pintado. Quinas da asa e das penas pintadas em três fiadas. Sem verde e sem violeta: o brilho é **azul-cinza**.
**Na terra tomada** o jogo troca a cor; o risco verde-água **não**: é só dos que ele levantou.

## 6. Triângulos
| Forma | Corpo | Bico | Cauda | Asas | Pernas | Total |
|---|---|---|---|---|---|---|
| `pousada` | 60 | 8 | 8 | 44 | 16 | **136** de 150 |
| `voando` | 40 | 6 | 14 | 88 | 0 | **148** de 150 |

O limite de 150 é **por forma**, porque só uma aparece de cada vez; o arquivo soma 284.
- **`voando`:** a folga está na asa. Cada dedo ganha duas arestas (borda redonda e entrada em curva) e a asa tem três fiadas da
  frente para trás, para dobrar no pulso sem quina.
- **`pousada`:** a asa fechada é uma peça baixa de cada lado, 8 acima do corpo, com a ponta solta; o pé ganha três dedos.
Arquivo até 0,05 MB: sem normais de textura, posições e UV só.

## 7. Notas para o Modelador
**Essencial, nesta ordem:** cruz larga com dedos; bico curto; cauda reta; faixa clara no alto da asa.
**Não incluir:** barba de corvo, bico comprido, olho vermelho, pernas em `voando`, penas soltas, transparência.
**Uma gralha é barata; dez iguais notam-se:** o jogo deve sortear escala de 0,92 a 1,06, direção e o momento da batida.
