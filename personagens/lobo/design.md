# Lobo ibérico — Design

- **Quer:** o que ficou para trás: um lacaio solto, um borrego, um osso. Nunca vai ao meio do grupo.
- **Teme:** ficar sozinho, o fogo e o cão de guarda. Se a matilha perde metade, some no mato.
- **Avisa:** dá a volta de cabeça baixa, a olhar; depois **encolhe-se todo e fica quieto**. É aí que salta.

Medidas em milímetros. Frente = -Y, esquerda dele = +X, chão em z 0. Esqueleto **canino**, sem nenhuma mudança: [`../animais/esqueletos.md`](../animais/esqueletos.md). Leia as regras de anatomia de lá primeiro.
Números de tela são calculados (17 por pixel, a 64 px por pessoa); nada foi renderizado. É um bicho da serra, não um monstro.

## 1. Silhueta e leitura
**"A linha baixa."** Uma régua comprida e estreita, com a cabeça mais baixa que o ombro e a cauda a direito. O cão é um bloco; o lobo é um risco.

| Parte, câmera a 52° | A 64 px | Se não aparecer |
|---|---|---|
| Corpo, do nariz à garupa | 65 px de lado, 51 de frente; 11 de largo | — |
| Risca escura do dorso | 5 px de largo, do pescoço à cauda | escurecer a sela, não o flanco |
| Máscara clara | 7 × 5 px | subir o claro até a orelha |
| Cauda | 20 × 5 px, ponta escura | engrossar o meio até 100 |
| **Encolhido, antes do bote** | **de 65 para 52 px**; duas pontas de escápula acima do dorso | recuar mais a bacia, nunca encurtar o tempo |

**Valores** (luminância linear; chão 0,03 a 0,05): máscara 0,53; perna 0,27; flanco **0,21**; dorso 0,12; marcas 0,03.
**Não confundir:** cão de guarda (vez e meia mais largo, claro, orelha caída, cauda enrolada); javali (cunha sem pescoço, escuro); lobo de osso (marfim, junco e risco aceso).

## 2. Corpo
| Medida | Valor | De onde |
|---|---|---|
| Cernelha, na pele | **700**; com a crina, 735 | encomenda; as fontes dão 600 a 800 |
| Ponta do ombro à nádega | 750: pouco mais comprido que alto | calculado |
| Fundo do peito | 315, até z 385; quilha estreita, à altura do cotovelo | |
| Largura do peito / da barriga | 190 / 150: **magro**; barriga recolhida até z 440 | |
| Cabeça | 262 de comprimento, 135 de largo nas faces; focinho **metade** da cabeça | |
| Pescoço | 210 de fundo com o pelo, sai para a frente | |
| Cauda | 380 mais 45 de pelo, até z 240, logo acima do jarrete | espécie: 350 a 560 |
| Mão / pé | 95 × 75 / 85 × 65: a da frente é maior | |

- **Pernas compridas e juntas:** as mãos a 110 uma da outra, quase numa linha. Cotovelos para dentro, dedos 5° para fora.
- **Cabeça:** testa quase a direito com o focinho (degrau baixo, 12), olhos oblíquos e âmbar, orelha curta, grossa e em pé, de ponta redonda.
- Escápulas à vista por baixo do pelo; costelas insinuadas só na pintura. **Magro, não faminto.** Sem cicatriz, sem ferida.

## 3. Pelo
- **Volume na malha:** crina do pescoço à cernelha (+35), bochechas (+30 de cada lado), garganta (+30), nádega (+20), cauda em fuso (90 no meio).
- **Catorze pontas de malha,** opacas, para trás: 4 na crina, 2 em cada bochecha, 2 na garganta, 1 atrás de cada cotovelo, 2 no fim da cauda. 25 a 60 de comprimento.
- O resto é pintura e relevo.

| Chave | Hex | Uso |
|---|---|---|
| `flanco` | #8F7A5E | **dominante**: lado, pescoço, coxa |
| `dorso` | #6B5D4B | sela, crina, alto da cauda; pontas de pelo #3A332A |
| `claro` | #CBBFA6 | bochecha, **beiço de cima**, garganta, barriga, dentro da perna |
| `fulvo` | #A58A68 | perna, atrás da orelha; focinho mais ruço #8A5F43 |
| `escuro` | #2E2822 | **risca à frente de cada braço**, ponta e risca da cauda, contorno do olho, nariz, unha |
| `boca` | #7A4A45 | língua e gengiva |
| `dente` | #CFC3A8 | caninos e dois blocos de dentes |
| `olhos` | #B58A3A | olhos |

**As três marcas do lobo ibérico,** que têm de se ver de perto: beiço branco, risca escura nos braços, cauda marcada.
**Superfícies:** pelo com mechas de 30 a 60 no dorso e 12 a 20 na perna e na cara, rugosidade 0,85, raiz escura **na cor**; nariz 0,35; olho 0,12; dente 0,40; almofadas 0,80. Metal 0. Fonte: `texturas.pelo`, com direção pintada à mão.

## 4. Pose parada
Peso à frente, uma mão 60 adiantada. **A cabeça desce abaixo da linha do dorso:** nariz a z ~470. Orelhas para a frente, cauda a cair. Giros em X: `pescoco_1` +22, `pescoco_2` +16, `cabeca` -12.

## 5. Ações
30 quadros por segundo; tempo do quadro q = (q - 1) / 30.
| Ação | Quadros | Segundos | O que faz |
|---|---|---|---|
| `idle-loop` | 90 | 2,97 | respira pelo flanco; no 30 uma orelha roda para trás; no 55 cheira, focinho 20 acima; a escápula sobe e desce 5 |
| `walk-loop` | 17 | 0,53 | **trote de viagem**, cabeça baixa, dorso parado; o pé cai na marca da mão |
| `run-loop` | 13 | 0,40 | **galope rotatório**, com dois voos; o lombo dobra +18° e -16°; cauda a direito |
| `attack` | 37 | 1,20 | ver abaixo |
| `hit` | 10 | 0,30 | a garupa foge para o lado, cabeça vira ao golpe, orelhas coladas; volta |
| `alert` | 46 | 1,50 | **uivo**, ver abaixo |
| `death` | 44 | 1,43 | ver abaixo |

| | Passada | Velocidade | Ordem e apoio |
|---|---|---|---|
| `walk-loop` | 1,28 m | **2,4 m/s** (8,6 km/h; medidos em lobos: 8,7) | mão E e pé D pousam no 1; mão D e pé E no 9; 7 quadros de apoio, 1 no ar |
| `run-loop` | 2,60 m | **6,5 m/s** | pé D 1, pé E 2, voo esticado 5–7, mão E 7, mão D 8, voo encolhido 11–13; 3 quadros de apoio |

O jogo pode tocar o galope de 0,7 a 1,1 (4,5 a 7,1 m/s) sem o pé patinar. O **passo** da família (1,15 m/s) está pronto para um lobo à espreita, se o jogo o pedir.

### `attack`: o bote (acerto no 13 = 0,40 s)
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–4 | bacia 120 para trás e 110 para baixo; peito desce; **as escápulas sobem 35 acima do dorso**; cabeça recolhe; orelhas coladas; a cauda estica a direito | |
| **5–9** | **imóvel e curto:** 0,17 s. É o aviso: a régua encolheu e a máscara desapareceu | nariz (0, -620, 470) |
| 10–12 | as pernas de trás empurram; as mãos saem do chão; boca abre 30° | bacia avança 300 |
| **13** | **a boca fecha: (0, -980, 920)**, no braço ou no peito | anca (y -40, z 500); mãos dobradas a z ~650 |
| 14–18 | aguenta; dois sacões de cabeça de 15° | |
| 19–22 | solta e cai nas mãos | mãos no chão no 21 |
| 23–37 | recua de lado, sem virar as costas, até o lugar | |

Dano do 12 ao 14; cancelável do 24. Contra um lacaio encolhido (1,55 m) apanha a borda do junco.

### `alert`: uivo
1–5: a cabeça vira de uma vez para a frente. 6–13: pernas firmes, pescoço sobe, focinho 60° para cima, orelhas para trás; **pose forte no 13**, nariz a z ~1000. Som do 11 ao 36; a garganta clara fica à vista. 37–46: desce.
Giros em X no 13: `pescoco_1` -34, `pescoco_2` -24, `cabeca` -18, `queixo` +12. De cima, o focinho encurta e a frente fica clara.

### `death`
1–8 as mãos cedem; 9–18 o peito toca no chão e desliza 120; 19–27 a garupa cai para a esquerda; 28–36 a cabeça pousa, a cauda assenta; do 38 ao 44 parado.
**Repouso:** sobre o lado esquerdo, pernas meio dobradas, boca quase fechada, cabeça virada para o chão (os olhos não fecham; assim não se veem). Alto até z 230. Ocupa 1,3 × 0,8 m. Sem sangue.

## 6. Orçamento
Leve **2 472** de 2 500 (tabela no `design.json`), 1 malha, 1 material, atlas 512, 30 ossos. A **cheia** (até 6 000, atlas 1024) é só de trabalho: dela sai o relevo do pelo.
**Variação sem malha nova:** escala 0,94 a 1,04; multiplicar a cor toda por 0,88 a 1,10; quadro inicial sorteado; cabeça ±10° em `idle-loop` e `walk-loop`.

## 7. Notas para o Modelador
**Essencial, nesta ordem:** jarrete e cotovelo no lugar; corpo estreito; cabeça baixa; dorso escuro sobre flanco pardo; máscara clara.
**Pode simplificar:** dedos (um bloco com três sulcos pintados), dentro da boca, dentes (4 caninos e 2 blocos).
**Laços de malha:** três no cotovelo, no joelho e no jarrete; quatro no ombro e na virilha; dois no carpo.
**Não incluir:** corcunda, dentes à mostra parado, olhos acesos, pelo em picos, garras compridas, baba, cicatriz, azul ou verde.
