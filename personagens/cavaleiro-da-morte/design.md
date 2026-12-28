# Cavaleiro da Morte — Design

Mem Cerdeira, segunda classe jogável de Vilar do Ermo. Desenho escolhido pelo usuário em 2026-12-27.
**O modelo tem de ficar igual a `conceitos/proposta_1b.png` e `conceitos/proposta_1b_detalhes.jpg`.** As formas exatas estão em `conceitos/sem_cavalo_b.py` (`figura_b`), `ferragem.py` e `cavalo.py`. Este texto diz só o que o jogo pede e o que se corrige.

Metros; frente = -Y, esquerda dele = +X, sola em z 0, T-pose. Os números são contas feitas sobre o código e medidas à vista na prancha (erro de uns 3 cm). **Nada foi renderizado para este documento: medir na malha.** Em dúvida sobre forma, mandam a imagem e o código; sobre folga e correção, manda este texto.

**A ideia:** um soldado a pé, pesado, que veste o cavalo morto. Cabeça comprida apontada para a frente, ombros largos, costas de animal.

## 1. Medidas
| | Valor | Nota |
|---|---|---|
| Homem, até ao alto do elmo de dentro | **1,99** | base de 1,90, pernas 7% mais longas, sola de 0,026 |
| Com o crânio (nuca) | **2,16** em T-pose, **cerca de 2,10** parado | |
| Com a crina | **2,20** em T-pose | já com a crista mais baixa (seção 3); é o `altura_m` |
| Crânio | 0,33 de largo, 0,82 de comprido, inclinado 29° | escala 1,32 |
| Órbitas | centro em (±0,123; -0,128; 1,95), vão de 0,084 | |
| Ponta dos dentes | y -0,49, z 1,50 | |
| Ombros | **0,90** (0,47 à esquerda, 0,43 à direita) | alto das ombreiras a z 1,80 |
| Cinto | z 1,21; 0,40 de largo | |
| Joelho | z 0,61 | |
| Manta | 0,58 em cima (z 1,60), duas abas, barra a cerca de 0,40 do chão | |

**Sobre os 2,0 m:** é a altura do homem, não a do crânio. Encolher tudo para caber em 2,0 mudaria a escala ao lado do Venâncio (1,72) que o usuário viu na prancha. Fica como está.

**As coordenadas do código estão 0,09 mais baixas** da cintura para cima: não contam a sola nem o esticar das pernas. Levar o esticar (1,07) e as mãos maiores (1,13) para o esqueleto em descanso.

## 2. O que é fixo e o que troca
**Regra única: cada encaixe mostra sempre uma malha.** Vestido, a peça; vazio, a peça de base (`_t0`), como já faz o Venâncio. Nada fica escondido por baixo de nada: não fura e não gasta triângulos.

| Encaixe | Esta armadura (`_t1`) | Vazio (`_t0`) |
|---|---|---|
| **corpo** (fixo) | crânio, queixada, elmo escuro, camal de malha no pescoço, crina, topete, as três brasas | — |
| `cabeca` | testeira e 3 lâminas da nuca | nada: o corpo já está completo |
| `peito` | peito em quilha, costas, costelas, correias, gorjal, 2 lâminas da nuca, ombreiras, **manta** | cota de malha sobre gibão, com o buraco da brasa roído |
| `bracos` | do meio do braço à ponta dos dedos | manga de malha, luva de couro |
| `pernas` | cinto, saiote, escarcelas, saia de malha, coxas, joelhos, canelas | cinto, malha até meia coxa, calça e perneira de couro |
| `pes` | sapato de lâminas | bota de couro |
| `arma` | depois do conceito aprovado | mãos vazias |

**O crânio é fixo. Recomendo assim, por três razões:**
1. É por ele que se reconhece a classe a 64 px. Se saísse, o jogador perdia o personagem ao trocar de peça.
2. Só há um cavalo morto. Uma armadura nova não traz outro.
3. O encaixe `cabeca` continua a valer: veste o crânio como a barda veste o cavalo. Aqui é discreto, porque o desenho é assim; as próximas podem pôr uma chapa inteira na testa, que é o que a câmera de cima vê melhor.

**A queixada também é fixa:** sem ela a silhueta parece ave. **A manta vai no `peito`:** é a maior mancha das costas, e as próximas armaduras têm de poder mudá-la. Os ossos dela ficam no esqueleto, para qualquer pano.

**Costuras, iguais em todas as armaduras,** com 0,04 de sobreposição e os mesmos pesos dos dois lados:
pescoço (gorjal por fora do camal) · braço em x ±0,33 a 0,37 · cintura em z 1,19 a 1,23, sob o cinto · tornozelo em z 0,14 a 0,18, sob a canela.

**O que as próximas armaduras têm de respeitar:**
- o buraco da brasa nas costas, de 0,16 × 0,20, com centro em (-0,06; 1,41);
- a zona livre da queixada e do focinho (seção 4);
- ombros até 0,95; chapa da testa até 0,014 de altura, sem tapar órbitas nem dentes;
- só os 12 ossos `sec_*` da seção 6.

## 3. Correções ao desenho
| O quê | Como fica |
|---|---|
| **Órbita** | vão com 0,08 de fundo, paredes #0E0908 até à beira. A brasa ocupa só a parede de trás e de baixo, entre 0,035 e 0,060 de fundo, com 0,045 de largo. Metida ao centro e mais funda, não se vê de frente a 42° |
| **Topete** | hoje são três mechas iguais, como dedos. Passa a 6, de 0,07 a 0,15, tortas e de grossura desigual, caídas entre as órbitas sem as tapar |
| **Crista** | baixa um terço e estreita: hoje ergue-se demais na câmera do jogo |
| **Queixada** | a beira de baixo sobe 0,03 atrás. Pelas contas, hoje entra no gorjal e no alto do peito |
| **Gorjal e decote** | a lâmina de cima aperta 0,012 e segue o `Neck`; o decote desce 0,02 |
| **Crânio** | avança 0,02. Olhos à mesma altura |
| **Ombreiras** | osso próprio, seção 6 |
| **Lã** | castanha, sem vermelho: seção 7. Provar sob luz quente |

## 4. Proporção: as medidas-limite
O capuz do Venâncio foi recusado por ser grande demais. Medi a cabeça deste na prancha: **o crânio passa, a crista não.** Ele afina para baixo, é mais estreito que metade dos ombros e tem peso por baixo que o aguenta. A crista, vista de cima, junta mais 13% à figura; é ela que faz cabeça de brinquedo.

| Vista | Hoje | Limite |
|---|---|---|
| Frente: largura do crânio / ombros | 0,33 / 0,90 = 37% | **38%** |
| Frente: crina para lá do crânio | 0,09, à esquerda | 0,10, e nunca mais de x 0,25 |
| Lado: focinho à frente do eixo | 0,50 | 0,52 |
| Lado: crina atrás do eixo | 0,26 | 0,28 |
| Alto: crina acima da nuca | 0,07 | **0,045** |
| Câmera do jogo, de frente: crânio na altura da figura | 34% | 35% |
| Câmera do jogo, de frente: crista na altura da figura | 13% | **8%** |
| Costas: largura da crina / ombros | cerca de 40% | 40%; a brasa e a ombreira direita sempre à vista |

**A escala 1,32 é teto, nunca se aumenta.** Se faltar folga ou parecer grande, descer até 1,24 com os olhos no mesmo sítio, antes de mexer nos ombros.

### Folga da cabeça
Ângulos a partir da pose parada, somando pescoço (40%) e cabeça (60%):

| Movimento | Limite | O que se mede |
|---|---|---|
| Baixar | **10°** | dentes a 0,04 ou mais da quilha e das pontas das costelas |
| Levantar | 25° | nuca e crina contra as lâminas |
| Virar | **40°** para cada lado; acima de 30°, com a cabeça 8° levantada | focinho a 0,05 ou mais da ombreira |
| Virar mais de 30° e baixar | baixar só 5° | os dois juntos são o pior caso |
| Tombar | 12° | queixada contra o gorjal |

Em descanso: dentes a 0,12 ou mais do peito, queixada a 0,03 ou mais de gorjal e decote. A beira da frente das ombreiras não passa de y -0,24.

## 5. Peças e triângulos
Uma malha e um material opaco por ficheiro. Chapa rígida: todos os vértices com o mesmo peso.

| Peça | Forma | Cor | Osso | Cheia | Leve |
|---|---|---|---|---|---|
| **corpo** | | | | **5 000** | **1 700** |
| Crânio | aro da órbita saltado, arco da bochecha com vão atrás, nariz aberto, dentes compridos | osso | `Head` | 2 000 | 700 |
| Queixada e goela | duas placas com quina; escuro por dentro | ferro | `Head` | 400 | 120 |
| Elmo e camal | elmo preto e liso; malha até à clavícula | ferro, malha | `Head`, `Neck`, `Spine2` | 260 | 100 |
| Crina | da nuca às espáduas, em mechas de fita grossa; cai para a esquerda | crina | `Head`, `Neck`, `Spine2`, `sec_crina_*` | 1 500 | 420 |
| Crista e topete | | crina | `Head`, `sec_topete` | 500 | 220 |
| Três brasas e cova das costas | carvão rachado | brasa | `Head`; `Spine2` | 340 | 140 |
| **cabeca** | testeira de 0,028; 3 lâminas da nuca | ferro, ferro_pardo | `Head`, `Head`, `Neck` | **700** | **240** |
| **peito** | | | | **5 400** | **1 920** |
| Peito, costas e barriga | quilha que avança na boca do estômago; sem músculos | ferro | `Spine2`, `Spine1` | 900 | 300 |
| Costelas (5 pares) | lâminas de 0,042 × 0,014, do alto das costas até garra junto ao esterno; **a terceira da direita está partida**; 0,10 de quilha nua ao meio | osso | `Spine2` | 1 700 | 600 |
| Correias das costelas (2) | tira de 0,022; grampos em malha só na cheia | couro | `Spine2` | 300 | 40 |
| Gorjal e 2 lâminas da nuca | | ferro_pardo, ferro | `Spine2`, `Neck` | 260 | 96 |
| Ombreira esquerda | garupa de cavalo: chapa grande com linha do dorso, e uma aba | ferro | `sec_ombro_E1`, `E2` | 560 | 200 |
| Ombreira direita | casco: quatro lâminas com bico | ferro, ferro_pardo | `sec_ombro_D1`, `D2`, duas em cada | 640 | 240 |
| Malha das axilas | até x 0,37 | malha | `Spine2`, `Shoulder`, `Arm` | 240 | 120 |
| Manta | folha simples, duas faces; rasgões e buraco **recortados na malha** | manta | `Spine2`, `sec_manta_*` | 800 | 324 |
| **bracos** | | | | **2 900** | **900** |
| Braço (2 lâminas) | | ferro | `Arm` | 400 | 100 |
| Cotovelo: copa e asa | asa em leque, para fora | ferro_pardo, ferro | `Arm` e `ForeArm` a 50% | 520 | 120 |
| Antebraço e canhão em sino | duas correias | ferro, couro | `ForeArm`; canhão em `Hand` | 500 | 140 |
| Mãos | luva com chapa no dorso; dedos separados | couro, ferro | `Hand`, dedos | 1 480 | 540 |
| **pernas** | | | | **2 900** | **900** |
| Cinto e fivela | | couro | `Hips` | 160 | 56 |
| Saiote (3 lâminas) | bico à frente | ferro | `Hips` | 400 | 144 |
| Escarcelas (2 por lado) | duas lâminas cada, bico comprido | ferro_pardo, ferro | `UpLeg` 55%, `Hips` 45% | 480 | 128 |
| Saia de malha | só atrás e dos lados | malha | `Hips`, `UpLeg` | 300 | 88 |
| Coxas (3 lâminas) | abertas atrás, com malha | ferro | `UpLeg` | 560 | 220 |
| Joelhos: copa e asa | copa em quilha | ferro_pardo, ferro | `UpLeg` e `Leg` a 50% | 480 | 120 |
| Canelas | quina à frente, escudo em bico, tornozelo fino | ferro | `Leg` | 520 | 144 |
| **pes** | cinco lâminas em espinha, ponta afilada, calcanhar justo | ferro | `Foot`, `ToeBase` | **1 000** | **300** |
| **Total vestido** | | | | **17 900** | **5 960** |
| Arma, com escudo se houver | reserva | | mão | 1 500 à parte | 800 |
| **Total com arma** | | | | 19 400 | **6 760** |

Tetos: 18 000 (cheia, sem arma) e 7 000 (leve, com arma).
Peças de base, na leve: `peito_t0` 500, `bracos_t0` 700, `pernas_t0` 500, `pes_t0` 200. Na cheia, o triplo.

**É malha:** aro da órbita e fundo, vão do arco da bochecha, vãos entre costelas, beira de cada lâmina que faz contorno, asas de joelho e cotovelo, rasgões da manta, pontas das mechas.
**É pintura e relevo:** argolas da malha, rebites, grampos e fivelas (na leve), rachas do osso, sulcos dos dentes, mossas, geada, fios da crina, pesponto, fiapos, ferrugem.

**Não simplificar na leve:** órbita funda · perfil do focinho com o recorte do nariz · as dez costelas soltas umas das outras, com a partida · ombros diferentes um do outro · polegar solto · duas abas na manta · ponta desigual da crina.

## 6. Esqueleto: 64 ossos
52 Mixamo e 12 `sec_*`. **Não sobra nenhum:** armadura nova usa estes.

| Ossos | Pai | O que levam |
|---|---|---|
| `sec_ombro_E1` > `E2`; `sec_ombro_D1` > `D2` | `Left/RightShoulder` | ombreiras |
| `sec_manta_1` > `sec_manta_E1` > `E2`, e `D1` > `D2` | `Spine2` | manta |
| `sec_crina_1` > `sec_crina_2` | `Neck` | queda da crina |
| `sec_topete` | `Head` | topete |

**Ombreiras**
- No desenho o braço está caído. **Na T-pose as placas têm de estar já levantadas:** as de cima 23°, as de baixo 52°. Modelar como na imagem e girar para o descanso, senão o braço atravessa-as.
- Seguem o braço em todos os eixos: a de cima 35% do ângulo, a de baixo 80%, contados no mundo. A dobradiça da de cima fica junto ao pescoço, (±0,15; -0,01; 1,69); a da de baixo, na sobreposição das placas.
- Podem deslizar até 0,04 para fora e para cima. Vai tudo gravado nas ações; o jogo não calcula nada.

**Manta:** primeira fila 100% `Spine2`. De z 1,50 a 1,10, `sec_manta_1`; daí para baixo as duas abas soltas, com dois ossos cada. O buraco fica todo na parte de cima, com peso igual à volta, para não fugir da brasa.

**Crina:** a raiz é presa ao crânio, ao pescoço e às costas; mexe-se só o terço de fora. A crista é rígida. Tudo o que é `sec_*` vai gravado e pode levar mola no jogo por cima.

### Folgas para animar
| Pose de prova | O que não pode acontecer | Saída |
|---|---|---|
| **Agachar** (anca 90°, joelho 110°) | escarcela na barriga, asa do joelho na escarcela, manta no chão | escarcela segue 55% da coxa; a manta tem 0,40 de sobra |
| **Braço ao alto** | ombreira na bochecha ou na crina | braço até **140°** (0° = caído), com a clavícula a subir 20°; o resto ganha-se arqueando o tronco 15° e dobrando os cotovelos |
| **Golpe a duas mãos** | haste no focinho, antebraço nas costelas | a haste cruza o peito **abaixo de z 1,35** ou à frente de y -0,62; mãos a 0,10 ou mais das costelas |
| **Corrida** | focinho no peito, manta entre as pernas | tronco inclina 10° e a cabeça levanta 8°; a manta só abre para trás |
| **Queda** | focinho enterrado no chão | cai de joelhos e tomba sobre o ombro direito; o crânio pousa de lado. Nunca de bruços |

## 7. Cores e materiais
| Chave | Hex | Uso | Aspereza; metal |
|---|---|---|---|
| `ferro` | #565B61 | **dominante**; fundo #2B2D31, quina gasta #8F9498 | 0,40–0,62; 0,65 |
| `ferro_pardo` | #625C57 | uma lâmina em cada três; fundo #322E2C, quina #99938B | 0,44–0,66; 0,60 |
| `osso` | #D3C7AC | **contraste**; claro #EAE4D2, cova #3A2C1F, racha #1E150E, dente #EDE3C4 | 0,55–0,72; 0 |
| `manta` | #3D3129 | claro #5A4A3D, vale #17110D, avesso #1C1612, pesponto #C9BC9C | 0,95; 0 |
| `crina` | #1D1A1F | fio claro #2C272C, ponta com geada | 0,55; 0 |
| `malha` | #4A4C50 | vão entre argolas #070708 | 0,50; 0,50 |
| `couro` | #33261D | quina #5E4836 | 0,70; 0 |
| `geada` | #BCC9D2 | alto das ombreiras, barra da manta, pontas da crina, juntas | 0,85; 0 |
| `brasa` | #E03018 | núcleo #D3240F, crosta #4A0705 | emissão |

- **Ferrugem** #3B2013 só onde as peças se tocam. Não é cor de pano nem de sangue: nunca escorre.
- **Manta:** o vermelho do desenho vinha da lã (#251713). O tom novo é mais claro de propósito, porque o antigo, sem o vermelho, sumia no chão. A geada da barra desenha-lhe o fim.
- **Brasa em três sítios e mais nenhum:** órbitas, sob os dentes, costas. Força 1,6 / 1,0 / 1,4. Sem laranja, sem chama, sem halo. Pulsa devagar, 4 s; na `death` apaga-se. Está toda no material do `corpo`, o único com mapa de emissão.
- **Brilho derramado:** pintado na cor, não na emissão: #5A1A12 na face de dentro das costelas e na beira do buraco, a sumir em 0,06.
- **Contraste** (luminância calculada): osso 0,58; ferro 0,10; manta 0,03 a 0,07; chão 0,01 a 0,04. O ferro não se destaca do chão sozinho: **quina gasta e geada no alto dos ombros são obrigatórias**, cerca de 15% da área de cima.
- Costelas: escurecer o ferro por trás delas, para cada uma ler solta e não como barriga.

**Atlas repartido:** um quadrado de 2048 (cheia) ou 1024 (leve), cortado em imagens por peça, para cada ficheiro levar a sua.

| | corpo | peito | bracos | pernas | arma | cabeca | pes |
|---|---|---|---|---|---|---|---|
| Leve | 512 × 512 | 512 × 512 | 512 × 256 | 512 × 256 | 512 × 256 | 256 × 256 | 256 × 256 |
| Cheia | o dobro de cada lado | | | | | | |

Braços, pernas e pés partilham o espaço dos dois lados. Crânio, ombreiras e costelas não. No `corpo`, metade para o crânio e um quarto para a crina. Mapas: cor, normal, oclusão/aspereza/metal; emissão só no `corpo`.

## 8. Pegas das armas
Sem desenhar armas. Os pontos são de papel: acertar com a luva fechada.

| | Osso | Ponto local (glTF) | Regra |
|---|---|---|---|
| **Mão direita**, todas | `mixamorig:RightHand`, 100% | (-0,048; 0,080; 0) | origem da arma no meio da pega; haste ao longo de +Z, para o lado do polegar; cabo Ø 0,040 |
| **Mão esquerda**, duas mãos | nenhum: a arma é da direita | (0,048; 0,080; 0) em `mixamorig:LeftHand` | a mão vai ter à haste nas ações, a 0,30 a 0,70 da direita; o cabo tem de ser liso nesse troço |
| **Escudo** | `mixamorig:LeftForeArm`, 100% | face de fora, a 60% do cotovelo ao punho, a 0,07 do eixo | mão fechada na correia, punho dobra até 10°; borda a 0,04 ou mais da ombreira |

Folga da arma às peças: 0,03 ou mais. O canhão da manopla abre em sino: guarda e pomo ficam a 0,07 ou mais do meio da pega.

## 9. Ações que a classe vai pedir
30 fps, no lugar, saem do quadro 1 do parado da arma e voltam a ele. Duas posturas de corpo: **uma mão** (Espada e escudo, Maça) e **duas mãos**, `_2h` (Machado, Lança). As pernas são as mesmas; muda da cintura para cima.

| Ação | Segundos | Efeito | Para quem | O que se vê |
|---|---|---|---|---|
| `idle-loop`, `idle_2h-loop` | 3,20 | | | peso na perna direita, peito aberto, arma baixa |
| `walk-loop`, `walk_2h-loop` | 1,20 | | | passo igual e pesado, 0,60 m/s como o Venâncio |
| `run-loop`, `run_2h-loop` | 0,80 | | | 2,40 m/s; passada longa, nunca leve |
| `attack_1`, `attack_2` | 0,95 | 0,25 | uma mão | cima para baixo; revés |
| `attack_3` | 1,30 | 0,45 | uma mão | passo e pancada do ombro |
| `attack_1_2h`, `attack_2_2h` | 1,10 | 0,35 | Machado | dois cortes largos |
| `attack_3_2h` | 1,40 | 0,50 | Machado, Lança | de cima, com o corpo todo; na Lança, varrida |
| `spear_1`, `spear_2` | 0,90 | 0,25 | Lança | estocada alta; estocada baixa |
| `block-loop`, `block_hit` | 1,60; 0,30 | 0,08 a erguer | Escudo | escudo à frente do focinho |
| `dash` | 0,80 | 0,10 a 0,45 | todos | não rola: investida de ombro esquerdo, baixa |
| `hit` | 0,50 | | todos | recua meio passo, a cabeça mal mexe |
| `death` | 3,00 | brasa apaga aos 1,6 | todos | joelhos, tenta ficar em forma, tomba para a direita |
| `order` | 1,00 | 0,35 | todos | aponta com a mão esquerda, sem olhar para trás |
| `raise` | 1,30 | 0,60 | todos | bate o pé; o chão devolve o soldado |
| `stomp` | 1,10 | 0,45 | todos | crava a arma; sai osso ou geada |
| `bolt` | 1,30 | 0,55 | todos | ergue a arma, recebe o raio e não cai |
| `drink` | 0,60 | 0,25 | parcial, braço esquerdo | vira o frasco por baixo dos dentes, na brasa |

As supremas ficam para quando o livro da classe as fechar. Fazer primeiro: parado, andar, correr, `attack_1` a `3`, `dash`, `hit`, `death`, em uma mão.

## 10. Leitura no jogo
Câmera a 42°, campo de 32°, a 14 m: cerca de 90 px por metro em 720p. Prova dura: figura inteira em 64 px.

| Lê-se, por ordem | Em 720p | Em 64 px |
|---|---|---|
| 1. Crânio claro e comprido, com dois buracos escuros | 30 px de largo; órbita 7, brasa 3 | 10 px; 2 a 3; 1 |
| 2. Ombros largos com geada | 80 px | 24 px |
| 3. Costelas claras no peito | 3 a 4 px cada | risco claro e escuro |
| 4. De costas: crina, manta e ponto de brasa | brasa 12 px | 3 px |

**Seis ângulos.** Frente e diagonais: crânio e costelas. Lado: focinho e crina. Costas: crina preta, manta e brasa; o focinho não se vê, por isso o arco da bochecha tem de aparecer dos dois lados da crina.
**Se falhar:** clarear o osso, não aumentá-lo; subir a quina gasta do ferro, não a brasa.

## 11. Âncoras do roteiro
| Âncora | Solução |
|---|---|
| Elmo fechado, brasa vermelho-escura | elmo escuro que nunca mostra a cara, por trás do crânio; brasa nas órbitas e sob os dentes |
| Ferro de homens diferentes | dois tons de ferro, ombros desiguais, chapas sobrepostas |
| Pendão com o emblema cortado | a manta de guerra, com o buraco por onde se vê a brasa |
| Osso do cavalo | crânio, costelas, ombro em garupa |
| Geada nas juntas e na barra | cor `geada` |
| Postura plantada, arma baixa | peso na perna direita, peito aberto |

## 12. Ordem de trabalho
1. **Esqueleto e formas em cinzento:** corpo, `peito` e ombreiras em T-pose, com as correções da seção 3.
2. **Provar antes de pintar:** as cinco poses da seção 6 e os limites da cabeça. Medir as folgas, e a proporção da seção 4 na câmera do jogo.
3. **Parar e mostrar ao Diretor** o cinzento, na câmera da `proposta_1b.png` e a 42°, frente, lado e costas.
4. Resto das peças `_t1`; costuras; peças `_t0`, a partir do forro, das luvas e do calçado do código.
5. Cheia: reduzir e passar o relevo das formas do conceito, em descanso e sem pose.
6. Leve: crânio, costelas, mãos e crina **refeitos à mão**, não reduzidos.
7. Pintura, atlas, e o ficheiro vestido, com tudo junto numa malha, para o inspetor e para o Mixamo.
8. **Conferir:** ao lado da imagem; em 64 px; em preto chapado; cada encaixe vazio, um de cada vez, e todos vazios; manta sob luz quente.

**Entregas:** `cavaleiro-da-morte.glb` e `_leve.glb` (vestidos, uma malha); `pecas/` e `pecas_leve/` com `corpo`, `<encaixe>_t1` e `<encaixe>_t0`.

**Não incluir:** verde-água, capuz, crânio humano, cruz, brasão, sangue, chama laranja, pele à vista, luz nas juntas, arma no modelo.

## 13. Dúvidas para o Diretor
1. **Maça:** tratei-a como arma de uma mão, com a esquerda livre. Confirmar antes das ações.
2. **Ombro esquerdo e escudo:** a garupa é a ombreira maior e fica do lado do escudo. O conceito da Espada e escudo tem de ser desenhado com ela.
3. **Crista mais baixa e lã menos vermelha** são as duas diferenças que o usuário pode notar face à imagem que escolheu.
