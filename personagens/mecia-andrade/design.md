# Mécia Andrade — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dela. Frente = -Y, esquerda dela = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção** a partir dos modelos prontos: o Modelador mede o corpo pronto e mantém as
folgas. Números de tela são calculados (17 por pixel, a escala do grupo a 64 px); o render confirma. Detalhe para máquina: `design.json`.

## Conceito visual
**"Uma coluna escura com um risco claro, e duas mãos que não trazem nada."** Todos os outros se conhecem pelo que seguram. Ela conhece-se
por não segurar nada. O pano que lhe atravessa o peito embrulhou metade da vila ao nascer; as colheres são o que sobrou da outra metade.

## 1. Silhueta e leitura
- **Forma base: coluna estreita**, direita, que só abre na barra. Ombros 380, anca 400, barra 600, pés juntos.
- **Elemento marcante:** o risco claro do ombro direito à anca esquerda, com três nós escuros à frente e um atrás.
- **Três claros sobre um escuro:** touca, risco, antebraços com mãos. Nada mais é claro. Se aparecer um quarto, está errado.
- **Proporção:** 1,64 m, ~7,5 cabeças, seca, ossuda, sem busto marcado.
- **Assimetria:** a faixa e as suas duas pontas à esquerda; as colheres à direita; no `alert`, um braço só.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Coluna escura | 35 × 44 px | 55 × 69 px | clarear a crista da lã; nunca alargar |
| Risco da faixa | 23 px de comprido, 6 de largo | 36 × 9 px | alargar até 140 |
| Nós (molhos) | 3 manchas de 9 × 4 px, a 8 px uma da outra | 14 × 6 px | apertar mais a faixa em cada nó, até 60 |
| Antebraço com mão | 20 × 4 px cada | 31 × 6 px | afastar a mão do corpo 20 |
| Touca | 9 × 10 px | 14 × 16 px | descer a borda 5; nunca fazer véu |
| Colheres | 4 × 4 px | 6 × 6 px | só se leem de perto: a mão é que as mostra |
| `alert`, braço aberto | **57 px** de largura, contra 35 | 89 px | abrir mais o braço, até 90% do alcance |

**Valores** (luminância linear; chão 0,03 a 0,05): linho **0,52**; madeira 0,33; pele 0,30; cabelo 0,25; ervas 0,23; vestido **0,11**, crista 0,17,
vale 0,02; couro 0,06. O linho vale cinco vezes o vestido: é daí que vem a leitura. A farinha da Maria (0,64) continua a mais clara.

### De cima, ao lado das outras três
| | Forma | Cor dominante | O que tem de claro | Mãos |
|---|---|---|---|---|
| **Mécia**, 1,64 m | **coluna escura riscada em diagonal** | castanho-avermelhado #80503F | um ponto pequeno, um risco, dois antebraços | **vazias, abertas, à vista** |
| **Dórdia**, 1,60 m | sino claro fechado, com fenda escura | linho #C4B797 | dois terços da figura | vela na esquerda |
| **Senhorinha**, 1,70 m | triângulo claro com ponto branco | palha #CDB27A sobre azul | ombros inteiros | as duas na vara a prumo |
| **Maria**, 1,76 m | porta branca do peito ao joelho | farinha #DCD0B4 | a frente toda | pá de 2 m atravessada |

Teste que decide: em cinza e desfocado, **ombros escuros e um risco**. Dórdia e Senhorinha têm os ombros claros; Maria tem o meio claro.

### Por que não se confunde com os outros, nem em cinza
| Quem poderia confundir | O que separa |
|---|---|
| Marinha (risco claro em diagonal) | o dela é um canudo rígido sobre capinha clara e pernas a correr; aqui é pano largo com nós, saia até o chão e pés parados |
| Garcia (risca em diagonal) | risca escura sobre bloco claro: valor trocado |
| Catarina (faixas cruzadas nas costas) | X mostarda, figura baixa e larga; aqui um risco só |
| Elvira (claro na cabeça sobre ombros escuros) | anel grande com buraco e avental claro listado; aqui touca lisa de 160 e nenhum avental |
| Constança (ruivo) | chapéu, cintura marcada, barra clara; o ruivo é mais vivo |
| Guiomar (saia escura até o chão) | sino largo com roda; aqui coluna estreita |

## 2. Corpo
- 50 anos, seca: clavícula, tendão do pescoço, punho e nó dos dedos à vista. Força de quem puxa e segura, não de quem carrega.
- **Rosto simples:** oval comprido, maçã alta, nariz reto e fino com um alto pequeno, boca direita e fechada, olheira funda, duas rugas ao alto entre as
  sobrancelhas. Olhar parado. Assimetrias: sobrancelha esquerda mais alta, canto direito da boca mais baixo.
- **Mãos: a parte mais cuidada do corpo**, porque são a âncora e a câmera pode vir perto. Compridas, limpas, unha curta, veia e tendão em relevo,
  ponta do polegar e do indicador amarelada das ervas (#A8803F, só cor). Nenhuma marca de esfriamento.
- **Cabelo** grisalho: 28 à vista na testa e nas têmporas, risca ao meio, e um carrapicho de Ø 60 na nuca, por baixo da touca.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | **Sapatos** | sola 6, corpo 2,5 / 4 | couro, cano até z 85, bico redondo, sola gasta de estrada | tira com nó |
| 2 | **Camisa** | 1,5 / 3 | linho; só se vê um debrum de 10 na gola | cordão, escondido |
| 3 | **Vestido, corpo** | 3 / 7 | lã, reto, gola até a base do pescoço; duas rugas de tração da axila para a faixa | por cima da cabeça |
| 4 | **Mangas arregaçadas** | rolo de 46 × 16 | justas; **enroladas três voltas, logo acima do cotovelo**; do cotovelo à mão, pele | o próprio aperto; três rugas acima |
| 5 | **Vestido, saia** | 3 / 20 ou mais da perna | de z 990 a z 100; 400 na anca, 600 na barra, 540 de fundo; roda de 2,0 m; **oito pregas** que nascem no cinto | franzido sob o cinto |
| 6 | **Cinto** | 26 × 3 | z 990, aperta 5; nó simples do lado esquerdo, debaixo da faixa | nó |
| 7 | **Colheres** | — | à frente, à direita; seção 4 | laçada no cinto |
| 8 | **Faixa com os molhos** | pano de 2, dobrado: 4 / 4 | ver abaixo | nó na anca esquerda |
| 9 | **Touca** | 2 / 3 | ver abaixo | dois atilhos na nuca |

Rolo e vestido são da mesma cor, de propósito: o rolo escuro corta o braço e a pele começa de repente.
**Joelhos do vestido puídos**, duas manchas de 120 em z 440, um tom mais claras (#94614E): ajoelha-se muito. Só cor.

### A faixa (a peça principal)
- Linho cru macio de muita lavagem, tira de **240 × 2400**, dobrada ao comprido: **120 à vista**.
- **Percurso:** alto do ombro **direito** (-100, 0, 1360), frente do peito, anca **esquerda** (185, -20, 940), e volta pelas costas.
- **Vai aberta e chata no ombro, e cada molho estrangula-a de 120 para 75.** Do nó saem 4 rugas curtas para cada lado. É isto que faz "nós" e não "cinta".
- **Nó chato** de 80 × 60 × 40 na anca esquerda, com **duas pontas**: 360, que acaba em bico com fita, e 300, reta. Caem sobre a saia até z 580.
- Beirada virada de 8 com pesponto. Marca de dobra ao meio. Uma nódoa antiga, clara, sem vermelho.
- Fica 4 acima do vestido e copia os pesos dele. No ombro, só `Spine2` e até 25% de `RightShoulder`, para não esticar quando o braço mexe.

### Os quatro molhos
Atravessados na faixa, 80 a 95 de vão entre eles. 160 de comprido, 60 de largo, 40 de grosso, atados ao meio com cordel de linho de três voltas. Sobram 20 de cada lado da faixa.
| Molho | Centro | Erva | Aspecto |
|---|---|---|---|
| M1, peito | (-75, -110, 1250) | hipericão | haste castanha, flor amarelo-velho #B7984F |
| M2, meio | (25, -135, 1135) | alecrim | folha estreita e densa, o mais escuro, #756E45 |
| M3, cintura | (115, -120, 1030) | marcela | haste clara, cabecinhas palha #B7984F |
| M4, **costas** | (10, 125, 1190) | carqueja | talo achatado, ocre #8E8450 |

- **Não pode parecer cartucheira:** quatro contornos diferentes, pontas desiguais (±20), uns tortos 10 a 15°, todos moles. Nada cilíndrico nem repetido.
- **Erva seca:** ocre e castanho. Nenhum verde vivo, nenhum azulado, nenhum roxo.
- Cada molho vai rígido, com os pesos de um ponto só da faixa. M4 é o que se vê quando ela desce a estrada.

### Touca
- Linho cru, pequena, justa: cobre o alto e trás da cabeça, da linha do cabelo à nuca. 160 de largo, 190 de fundo. **Deixa as orelhas, o pescoço e 28 de cabelo à
  vista.** Costura ao meio, franzido curto atrás, dois atilhos de 5 × 70 na nuca.
- Nada desce para os ombros, nada passa por baixo do queixo: não é véu, nem freira, nem ama.

### Gola: não repetir a fresta
`cabeca_pano.Gola` na lã, com debrum de linho de 10: fundo de 45, entra até 30, pele escondida recuada 6. O pescoço está nu e a cabeça vira no momento
mais visto dela. **Teste:** cabeça a 40° para cada lado e 25° para baixo, em cheia, leve e `_mixamo.fbx`, também de perto.

## 4. As duas colheres
| Parte | Medida |
|---|---|
| **Cada uma** | **130** de comprido; cabo Ø 8 com ponta em botão de 11; concha de 44 × 34 × 10 |
| **Como estão** | iguais, lado a lado, **conchas para baixo**, atadas uma à outra no cabo com cinco voltas de cordel de linho |
| **Onde** | laçada de 18 no cinto, em x -75; da ponta do cabo, z 990, ao fundo da concha, z 860; 18 à frente da saia, para os dedos entrarem por trás |
| **Uso** | uma tem marca de dentinhos na borda (três mossas de 1); o cabo das duas polido onde a mão vai |

Buxo claro. **Conchas sempre à vista:** é o que diz colher e não faca. Com a mão fechada nos cabos, **sobram 45 de concha por baixo do punho**.
`sec_colheres`: origem na laçada (-75, -150, 990), +Z para cima. Pendura; segue a mão só no `refuse`.

## 5. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `castanha` | #80503F | **dominante**: vestido, rolos; joelhos em `castanha__puido` | casca de castanha: terra e outono |
| `linho` | #CBBE9E | **acento**: faixa, touca; debrum em `linho__camisa`; cordéis em `linho__cordel` | o primeiro pano de cada um |
| `erva` | #8E8450 | molhos; flor em `erva__flor`, alecrim em `erva__escura` | ofício |
| `madeira` | #B9966A | colheres | as filhas |
| `couro` | #5A4030 | cinto, sapatos | |
| `pele` | #B98A72 | corpo | |
| `cabelo` | #8F8880 | cabelo, sobrancelha | |
| `olhos` | #4E4334 | olhos | |

O castanho dela é mais apagado que o ruivo dos Gil (#8F4A30) e mais vermelho que o tabaco da Guiomar (#6C5445). Nenhum verde-água, violeta nem brilho.

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Lã do vestido | #80503F | #9A6652 | #3F241C | 0,94 | 0 | sarja de 1,4; joelho puído #94614E, 0,88; pó #A08A74 nos 60 da barra | `pano`, com `caban`; `poeira` |
| Linho da faixa e da touca | #CBBE9E | #DACFB4 | #857A5C | 0,90 | 0 | fio de 1,2 com nós; amassado fino de muita lavagem; vale das rugas na cor; nódoa #B9A980 | `linho`, com `hessian_230` |
| Erva seca | #8E8450 | #A89C66 | #4B442A | 0,88 | 0 | haste ao comprido, sombra funda entre hastes | fio fino da giesta da Elvira |
| Flor seca | #B7984F | #CBB070 | #6E5830 | 0,90 | 0 | grão de 3 | igual, com grão |
| Buxo das colheres | #B9966A | #D0B088 | #7A5F3E | 0,46; cabo 0,34 | 0 | veio finíssimo, facetas leves de canivete; três mossas numa borda | `madeira` |
| Couro | #5A4030 | #7C5B45 | #33231A | 0,60 | 0 | grão de 0,6; sola raspada | `couro`, com `fabric_leather_02` |
| Pele | #B98A72 | #CDA28B | #8C5F4A | 0,60 | 0 | veia, tendão, nó do dedo no normal; ruga curta | `pele_base`, `rosto`, `mao` |
| Cabelo | #8F8880 | #ABA59C | #5C564F | 0,68 | 0 | fio penteado, risca | `cabelo` |

## 6. Pose parada: mãos vazias
Pés juntos (110 entre eixos), pontas abertas 6°. Joelhos dobrados 14° e corpo inclinado 8° à frente, **em linha reta da anca à nuca, sem corcunda**: é a pessoa cansada que se mantém
direita, e guarda a altura que ela ganha no fim. Queixo 8° para baixo: olha as mãos de quem está à frente. Braços soltos, um pouco à frente do corpo, **palmas viradas 40° para a frente, dedos abertos**.
| Ponto | Posição | Conta |
|---|---|---|
| Ombros | (±165, -60, 1300) | com a inclinação |
| Palmas | (±240, -170, 850) | a 469 do ombro: 85% do alcance de 554 |
| Topo da cabeça | z **1620** | 20 abaixo da altura ereta |
| Colheres | (-75, -150, 860 a 990) | mão direita a 186 delas |

Entre a mão e a saia ficam 30 ou mais de vão visível.

## 7. Ações
30 quadros por segundo; tempo do quadro q = (q - 1) / 30. Tudo no lugar.
| Ação | Quadros | Segundos | Corpo |
|---|---|---|---|
| `idle-loop` | 91 | 3,00 | duas respirações: ombro sobe 5. Do 28 ao 40 a cabeça roda 12° para a esquerda, do 54 ao 70 para a direita, sempre baixa: olha mãos. As dela quase não mexem |
| `walk-loop` | 34 | 1,10 | passo de 440, sem pressa; tronco direito, olhar no nível, cabeça sobe e desce até 10; mãos abertas, balanço de 80 à frente e atrás; pontas da faixa atrasam 3 quadros |
| `alert` | 36 | 1,17 | ver abaixo |
| `refuse` | 76 | 2,50 | ver abaixo |

Velocidade no jogo (calculada pelo passo): **0,80 m/s**. Em ciclo, nada passa de 350 à frente. Primeiro quadro = último.

### `alert`: põe-se à frente (cabeça no 5 = 0,13 s; pose forte no 13 = 0,40 s)
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–5 | **a cabeça sobe de 8° para baixo até 4° para cima**, de uma vez e sem salto. Os ombros não sobem: não é susto | topo z 1626 no 5 |
| 5–13 | os joelhos esticam, as costas endireitam-se; **o braço esquerdo abre para o lado e um pouco para trás**, palma para a frente, dedos abertos: tapa quem está atrás dela | palma esquerda (590, 60, 1090), a 485 do ombro: 87%; topo z 1636 |
| 5–13 | a direita fica embaixo, aberta, à vista | palma direita (-260, -150, 850) |
| 13–24 | segura, quieta. Só a respiração | |
| 24–36 | o braço baixa devagar, sem pressa de baixar | volta ao quadro 1 do `idle-loop` |

Os pés não saem do lugar: um passo à frente obrigaria a recuar depois, e ela não recua. Quem a põe à frente dos outros é o jogo, pela posição.
Dórdia abre os dois braços, simétrica e clara; Mécia abre **um**, e o corpo é escuro.

### `refuse`: o não
**Voz: o "Não" começa no quadro 48 = 1,57 s**, quando a cabeça chega ao primeiro lado. A vogal cai no meio da volta, no 54 = 1,77 s.
| Quadros | Segundos | Mão direita | Cabeça e corpo | Topo |
|---|---|---|---|---|
| 1–4 | 0,00–0,10 | parada | os olhos descem primeiro | 1620 |
| 4–15 | 0,10–0,47 | vai às colheres pelo caminho mais curto, dedos a fechar; **toca no 15** | a cabeça desce 4° atrás da mão, e não mais | 1618 |
| 15–19 | 0,47–0,60 | **fecha-se nos dois cabos**: quatro dedos por trás, polegar por cima | | 1618 |
| 19–32 | 0,60–1,03 | parada | **a pausa. É aqui que quase diz sim:** o ar sai, os ombros caem 8, os olhos fecham do 26 ao 31 | **1612** no 32 |
| 32–41 | 1,03–1,33 | **aperta mais**, no 36: puxa as colheres 15 para cima | abre os olhos e levanta o rosto até o nível: olha para ele | 1620 |
| 41–48 | 1,33–1,57 | apertada | **o não:** a cabeça roda **24° para a esquerda** | 1626 |
| 48–60 | 1,57–1,97 | larga no 60 | passa pelo meio no 54 e vai a **24° para a direita**. Lenta: 48° em 0,40 s | 1632 |
| 60–67 | 1,97–2,20 | dedos abertos no 64 (2,10 s) | volta ao meio, queixo 3° para cima. **Uma vez só** | 1636 |
| 64–73 | 2,10–2,40 | volta aberta, palma 40° para a frente | joelhos e costas acabam de esticar | **1638** |
| 73–76 | 2,40–2,50 | assenta | parada, a olhar para ele | **1638** |

**Alvos:**
| Quadro | Palma direita | Conta |
|---|---|---|
| 1 | (-240, -170, 850) | pose parada |
| 10 | (-165, -200, 885) | arco por fora da saia |
| **15 e 19** | **(-75, -185, 935)** | a 396 do ombro: 71%. Cotovelo para fora e para trás |
| **36 a 58** | **(-75, -180, 950)** | punho fechado, conchas 45 à vista por baixo |
| 64 | (-120, -195, 920) | mão aberta |
| 73 a 76 | (-240, -150, 845) | a 494: 89% |

- **Um dedo mais alta:** 18 entre o primeiro e o último quadro. Vem dos joelhos (14° para 2°) e da inclinação (8° para 0°). Nunca de escala nem de pontas dos pés. Não passa de z 1640.
- **Pés:** os dois presos do 1 ao 76, com deslize de até 2.
- **Mão esquerda:** aberta o tempo todo. Só na pausa os dedos fecham 15° e voltam a abrir com o não.
- **Colheres ao largar:** baloiçam uma vez, ±10°, e estão paradas no 76. As conchas tocam-se: no 62 (2,03 s) pode soar um toque de pau, se o jogo quiser.
- **Rosto:** sem choro e sem sorriso. A boca só abre na palavra, se o jogo a mexer.
- **Depois:** segura o último quadro, ou passa ao `walk-loop` em 0,20 s. Para o `idle-loop`, 0,40 s, para não se ver a altura descer.
- "Pois. Isso ainda é meu." cabe antes, sobre a mão nas colheres. Só o "Não" é marcado.

## 8. Ossos extras e encaixes
**Oito** além dos 52, **60 ao todo**: `sec_colheres` (`Hips`), `sec_faixa` (`Hips`, as duas pontas) e a saia: `sec_saia_FE`, `FD`, `F`, `T` e, saindo dos do meio, `FF` e `TT`.
- `comum/saia.py`: `cima` = FE, FD, F, T; `baixo` = FF, TT. Igual à Elvira.
- A mão e as colheres: do 15 ao 60, `sec_colheres` segue `RightHand`; entra e sai em 2 quadros. A laçada tem folga para os 15.
- **Metas:** perna fora da saia 0; barra no chão 0; pontas da faixa nunca dentro da saia; dedos dentro do cabo até 1; faixa e gola sem fresta nas quatro ações.

**Encaixes para troca:** cabeça (touca), peito (faixa), quadril (colheres), braços, pernas, pés. **Nenhum encaixe de mão:** não segura nada. Ver `design.json`.

## 9. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` | Novo |
|---|---|---|
| Corpo, cabeça, mãos | `corpo.Corpo` da Dórdia como partida, mais alta; `cabeca`, `mao_antebraco`; `mechas.plantar`, `sobrancelhas` | mão com mais malha nos dedos |
| Vestido, rolos, saia, sapatos, gola | `roupa.casca_pano`, `manga`, `rolo_manga`, `Saia`, `malha_saia`, `calcado`, `cinto`; `saia_perna.pesos`; `cabeca_pano.Gola` | — |
| Touca | `cabeca_pano.justo` | franzido atrás, atilhos |
| **Faixa** | `avental.assentar` para pousar; `roupa.beirada_virada` | tira que estreita em cada molho, nó e pontas |
| **Molhos** | os tufos da vassoura da Elvira | quatro formas |
| **Colheres** | `estudio/props_base.py` | sim |

## 10. Onde cada detalhe é feito
Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Faixa com estrangulamento, nó, duas pontas, rolos, touca, carrapicho | malha | malha simples |
| Molhos | malha: feixe com pontas soltas | volume denteado, contornos diferentes |
| Colheres | malha, com concha funda | malha; concha pouco funda |
| Dedos | separados, 3 falanges | separados, 5 lados |
| Pesponto, voltas de cordel, veia, tendão, vinco, mossas | relevo e cor | cor |
| Joelho puído, nódoa, pó, unha amarelada | cor | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Mãos vazias e à vista, mangas arregaçadas, pés juntos | antebraço nu contra vestido escuro, palmas a 40°, 110 entre os pés; nenhum encaixe de mão | braço livre de quem trabalha com o corpo dos outros |
| Faixa a tiracolo com quatro molhos | 120 à vista, estrangulada a 75 em cada molho; três à frente, um atrás | faixa comprida de enfaixar, com uma ponta em bico |
| Touca pequena, sem véu | 160 × 190, orelhas e cabelo de fora | touca de trabalho |
| Duas colheres iguais no cinto | conchas para baixo, atadas uma à outra; a mão fecha-se nos cabos | colher de pau, objeto de todos os dias |
| Um dedo mais alta | 18, dos joelhos e das costas | |
| Olha primeiro as mãos das pessoas | queixo baixo no `idle-loop`; só levanta para ele | |

## Orçamento
| | Malha única, nada a ligar |
|---|---|
| Cheia | **17 500** de 18 000. Mais malha onde a câmera vai: rosto e mãos |
| Leve | **4 400** de 5 000 |

## Notas para o Modelador
**Essencial, nesta ordem:** coluna escura; risco claro com nós; mãos vazias e soltas do corpo; touca pequena; colheres com concha à vista.
**Costas acabadas como a frente:** acaba a cena de costas, a descer a estrada.
**Pode simplificar:** pernas, dentro dos sapatos, vestido sob a faixa, cabelo sob a touca.
**Não incluir:** véu, avental, xale, bolsa, faca, tesoura, foice, cajado, livro, terço, cruz, sangue, bebê, ervas na mão, verde vivo.
**T-pose:** corpo a prumo, joelhos direitos, 1640. As colheres penduradas a prumo; as pontas da faixa sobre a saia.
