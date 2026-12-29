# Bruxa do Fogo — Design

Brites Louredo, 52 anos, terceira classe jogável de Vilar do Ermo. Desenho aprovado pelo usuário em 2026-12-28.
**O modelo tem de ficar igual a `conceitos/proposta_3b.png`** (e `prova_3b.jpg`), com as quatro correções da seção 2. As formas estão em `conceitos/proposta_3b.py` (`figura`), `proposta_3.py` (gola, canhões, chapa do cinto), `roupa.py` e `corpo_b.py`.

Metros; frente = -Y, esquerda dela = +X, sola em z 0, T-pose. **As cotas são contas feitas sobre o código, não medidas numa malha** (erro de uns 0,02): medir. Em dúvida sobre forma, manda a imagem; sobre folga e correção, este texto.

**Do código para o modelo:** da anca para cima, z + 0,048 (pernas 3,5% mais longas e sola de 0,020). Nas pernas, z = 0,094 + (z do código - 0,074) × 1,035.

**A ideia:** o ofício queimou-lhe a roupa e não a ela. Cara limpa e à vista, tronco justo, saia que abre, e lume só na mão e nos pés.

## 1. Medidas
| | Valor |
|---|---|
| Corpo, descalça | **1,72** |
| Ficheiro em T-pose, com sola | **1,74** (`altura_m`) |
| Base do corpo no gerador | 1,692, com pernas × 1,035 e mãos × 1,06 |
| Cinto | z 1,054 a 1,154 |
| Joelho | z 0,51 |
| Barra da saia | z 0,49 à frente, 0,37 atrás |
| Pontas da gola | z 1,60; 0,28 entre as duas |

**Silhueta:** ampulheta com gola em pé. Marcas: a gola aberta, a ombreira só à esquerda, a saia em sino e a trança. O fogo reforça, mas o contorno tem de valer sem ele.

## 2. Correções à imagem
| O quê | Como fica |
|---|---|
| **Fechos de cobre** | hoje parecem derretidos. Chapa lisa de contorno direito, chanfro de 0,002 a 0,003, cantos de raio 0,004; batido em planos de 0,008 a 0,015 só no relevo. Os quatro iguais em forma, diferentes no desgaste |
| **Cinto** | hoje é liso como borracha. Grão de couro, vincos deitados, dois furos gastos junto à fivela, beiras claras, zona polida onde a fivela roça |
| **Saia** | 70% carvão, 30% ferrugem. A ferrugem só no alto das pregas e perto do cós; os 0,25 de baixo são carvão |
| **Botas** | hoje 0,32 de comprido e em bico. Passam a **0,275**: calcanhar em y +0,065, ponta em y -0,210. Biqueira redonda, com 0,070 de largura a 0,020 da ponta; planta de 0,098 |

Uma quinta, minha: **a gola baixa atrás** num vale de 0,10 de largura até z 1,53, para a trança sair sem a furar.

## 3. Peças
Espessura = o que se vê na beira virada. "Rígida" = todos os vértices com o mesmo peso.

| Peça | Cota e forma | Espessura | Cor | Osso | Cheia | Leve |
|---|---|---|---|---|---|---|
| **Cabeça e pescoço** | rosto do código, olhos separados | — | pele, olhos | `Head`, `Neck`, `Spine2` | 2600 | 900 |
| **Cabelo** | casco puxado para trás, com sulcos; 6 madeixas soltas de fita na cheia, 2 na leve | — | cabelo | `Head` | 1200 | 380 |
| **Trança** | três mechas cruzadas, z 1,57 a 1,08; Ø 0,082 em cima, 0,052 em baixo; atilho e pincel queimado até z 1,01 | — | cabelo, correia | `Head`, `sec_tranca_*` | 1400 | 460 |
| **Antebraços e mãos** | dedos separados; a pele começa 0,03 dentro do canhão | — | pele | `ForeArm`, `Hand`, dedos | 2200 | 860 |
| **Casaco** | justo, sem abas; do pescoço até 0,03 por baixo do cinto | 0,006 | la_ferrugem | `Spine` a `Spine2`, `Shoulder` | 1300 | 440 |
| **Gola alta** | base z 1,446; pontas z 1,60 a fugir para fora; aberta à frente 0,06 em baixo e 0,20 em cima | 0,007 | couro_queimado | `Spine2`, rígida | 500 | 190 |
| **Painel cruzado** | do ombro esquerdo (x +0,16) à anca direita (x -0,11), z 1,118 a 1,516; borda em chapa sobre o casaco | 0,008 | couro_queimado | os pesos do casaco por baixo | 420 | 140 |
| **Quatro fechos** | centros (x; z): (0,084; 1,440), (0,042; 1,348), (-0,012; 1,266), (-0,064; 1,188), a 34°. Chapa 0,055 × 0,044, encaixe 0,032 × 0,034, aro que passa a orla | 0,008 | cobre | cada um rígido, com o peso do seu centro | 960 | 280 |
| **Ombreira esquerda** | duas folhas: x 0,11 a 0,23 e x 0,18 a 0,29; alto a z 1,50; a de cima por fora; dois rebites | 0,008 | couro_queimado | cima `sec_ombro_E`; baixo `LeftArm`; rígidas | 600 | 200 |
| **Cabeça da manga direita** | cinco pregas largas, x -0,13 a -0,24 | 0,007 | la_ferrugem | `RightShoulder`, `RightArm` | 300 | 90 |
| **Mangas** | da cava ao canhão, folga de 0,010 a 0,020, rugas largas | — | la_ferrugem | `Shoulder`, `Arm` | 700 | 240 |
| **Canhões** (punhos arregaçados) | x ±0,31 a ±0,41, Ø 0,13; acabam antes da dobra do cotovelo | 0,009 | la_carvao | `Arm`, rígidos | 500 | 140 |
| **Cinto** | 0,100 de alto, cai 4,5% para a direita dela | 0,008 | correia | `Hips` | 300 | 100 |
| **Fivela** | moldura de 0,112 × 0,100, centro (-0,006; 1,104), fundo 0,006 mais baixo | 0,008 | cobre | `Hips`, rígida | 260 | 80 |
| **Saia** | seção 4 | folha simples, duas faces | la_carvao, la_ferrugem | `Hips`, `sec_saia_*` | 2000 | 700 |
| **Calças** | justas, de z 0,42 até a virilha, fechadas: veem-se pela racha e quando a saia sobe | — | la_carvao | `Hips`, `UpLeg`, `Leg` | 560 | 240 |
| **Botas** | cano até z 0,44 atrás e 0,46 à frente, dobras no tornozelo; três correias de 0,024 em z 0,125, 0,171 e 0,351, com fivela de 0,030 do lado de fora | 0,005 | couro_queimado, correia, cobre | `Leg`, `Foot`, `ToeBase` | 1300 | 440 |
| **Total** | | | | | **17 100** | **5880** |

Tetos: 17 600 e 6000, sem arma. Uma malha, um material opaco, atlas de 2048 (cheia) e 1024 (leve). Mapas: cor, normal, oclusão/aspereza/metal, emissão.

As junções caem sob a gola, os canhões, o cinto e o cano da bota, para se poder cortar em peças trocáveis mais tarde.

**É malha:** o que faz contorno (gola, folhas do ombro, canhões, pregas, recorte da barra e da racha), as três mechas da trança, chapa, encaixe e aro dos fechos, moldura da fivela, correias das botas.
**É textura e relevo:** costura do painel (pontos de 0,015 a cada 0,027, em linho), trama da lã, grão e vincos do couro, marcas do martelo, fendas de brasa, chamuscado, fuligem, rugas, fios de cabelo. Na leve, também os aros dos fechos, os rebites e as fivelas das botas.

## 4. Saia
- Cós em z 1,062, escondido pelo cinto. Sino de cerca de 0,58 de largura na barra; dez pregas desiguais.
- **Uma racha**, 23° à direita do meio da frente: abre em z 0,86 e tem 0,14 de largura na barra, parada. Aresta própria dos dois lados, sem vértices soldados.
- Dois rasgões curtos na barra (à esquerda e atrás à direita), até 0,20 de altura. São recorte na malha, sem transparência.
- Avesso em carvão. Densidade: na leve, 28 colunas por 10 filas, com uma coluna a mais em cada lado da racha.

## 5. Esqueleto: 64 ossos
52 Mixamo e **12 `sec_*`**. A chama não usa ossos.

| Ossos | Pai | Cabeça em descanso | Máximo, a partir do descanso |
|---|---|---|---|
| `sec_saia_FD1` > `FD2` (da racha até o lado direito) | `Hips` | (-0,16; -0,09; 0,98), (-0,20; -0,12; 0,70) | 1: 65° para fora, 5° para dentro, 12° de lado; 2: ±35° |
| `sec_saia_FE1` > `FE2` (da racha até o lado esquerdo) | `Hips` | (0,11; -0,14; 0,98), (0,14; -0,19; 0,70) | igual |
| `sec_saia_TE1` > `TE2`, `TD1` > `TD2` (trás) | `Hips` | (±0,12; 0,12; 0,98), (±0,16; 0,18; 0,70) | 1: 45° para fora, 5° para dentro, 12° de lado; 2: ±30° |
| `sec_tranca_1` > `2` > `3` | `Head` | (0; 0,06; 1,56), (0; 0,13; 1,42), (0; 0,13; 1,24) | 20°, 25° e 35°; nunca para dentro das costas |
| `sec_ombro_E` | `LeftShoulder` | (0,13; -0,03; 1,40) | segue 40% do ângulo de `LeftArm` |

- **Cós e fila de cima:** 100% `Hips`, como o cinto. Os ossos 1 mandam de z 0,98 a 0,70, os 2 daí para baixo. Mistura só entre vizinhos.
- **A racha não mistura:** de um lado só `FD`, do outro só `FE`. É isso que a abre na passada.
- `FD1` e `FE1` seguem 85% da coxa do seu lado quando ela sobe; `TE1` e `TD1`, 85% quando ela recua. Tudo gravado nas ações; mola no jogo só por cima e dentro dos máximos.
- **Ombreira:** no desenho o braço está caído. Em T-pose a folha de cima já nasce levantada (40% do ângulo) e a de baixo acompanha o braço.
- Raiz da trança: 100% `Head`; passa por fora da gola.

### Cabeça e gola
A gola é rígida e a cabeça roda dentro dela. **Limites, somando pescoço e cabeça:** virar 30°, baixar 10° (também com a viragem no máximo), levantar 20°, tombar 10°. Para olhar mais longe, vira o tronco.
Folga da gola à pele e ao cabelo: 0,015 ou mais em descanso, 0,005 ou mais no limite. De frente e a 42°, olhos, nariz e boca ficam sempre destapados. Se faltar folga, abrir a gola para fora; não baixar as pontas mais de 0,02.

## 6. Cores
| Chave | Hex | Uso | Aspereza; metal |
|---|---|---|---|
| `la_carvao` | #38322F | **dominante**: saia, canhões, calças | 0,95; 0 |
| `la_ferrugem` | #7C3820 | secundária: casaco, mangas, pregas da saia | 0,95; 0 |
| `couro_queimado` | #2A201B | gola, painel, ombreira, botas; quina #6A4C36 | 0,42–0,66; 0 |
| `correia` | #4A3224 | cinto, correias, atilho; quina #86664A | 0,42–0,66; 0 |
| `cobre` | #A65A34 | fechos, fivelas, rebites; fundo #4B3026, quina #CC8256 | 0,38–0,55; 0,90 |
| `linho` | #A89880 | só a costura | 0,90; 0 |
| `pele` | #B4815F | rosto, pescoço, braços | 0,60; 0 |
| `olhos` | #A5672C | íris âmbar, sem emissão | 0,20; 0 |
| `cabelo` | #A39E98 | fio claro #D8D4CC, fundo #47413D, ponta queimada #1C1512 | 0,55; 0 |
| `brasa` | #FF8A26 | **acento**: emissão; borda #B82406 | 0,80; 0 |

**Fuligem** #1F1B1A pintada: do cotovelo à ponta dos dedos, a esbater em 0,10, e à volta dos olhos, esfumada. Aspereza 0,95.
O carvão some em chão escuro: beira gasta da gola e da ombreira, cabelo claro e ferrugem do peito fazem o contraste e são obrigatórios.

## 7. Luz no corpo
Só três zonas no mapa de emissão, sempre em fendas ou beiras, nunca em mancha:

| Zona | Onde | Força no mapa |
|---|---|---|
| **Mão direita** | fendas nos dedos e no dorso, a sumir no punho; a esquerda não tem | 0,8 |
| **Botas** | rede de fendas de 0,003 a 0,006; fortes na sola e na biqueira, zero acima de z 0,35 | 1,0 |
| **Saia** | beira da racha e da barra, faixa até 0,020, em troços; no máximo um quarto do comprimento da orla | 0,9 |

Multiplicador do material: 1,6; pulsa ±10% em 3 s. **Nenhuma chama na saia**, em nenhuma ação: leria como mulher a arder.

**Morte:** os lumes apagam-se um a um, contados a partir de `apaga` (o instante em que a anca toca no chão):

| Tempo | O que acontece |
|---|---|
| 0,0 s | chama da mão, em 0,3 s |
| 0,4 s | fogo dos pés, em 0,4 s; já não larga pegadas |
| 0,8 a 1,8 s | multiplicador do material de 1,6 a 0: mão, botas e saia juntas, porque o material é um só |

As pegadas já no chão acabam o seu tempo.

## 8. Fogo: efeitos à parte, fora do GLB
Cores das chamas: borda #C93406, corpo #FF861C, miolo #FFB238, pontas claras #FFE08C. Luz #FF9A3C.

| | Chama da mão | Fogo dos pés | Pegada |
|---|---|---|---|
| **Encaixe** | `RightHand`, ponto local (-0,045; 0,095; 0): 0,045 acima da palma | `LeftFoot` e `RightFoot`; em T-pose (±0,18; 0,03; 0,03), no calcanhar | nenhum: fica no chão, onde a sola pousou |
| **Tamanho** | 0,13 × 0,45 de alto; fiapos até 0,60 | pé pousado 0,15 de alto e 0,25 para trás; a empurrar 0,27 e 0,40 | marca 0,275 × 0,098, com orla de fuligem de 0,04; chama 0,20 |
| **Direção** | sobe a prumo no mundo, não roda com a mão | varre para trás do movimento | deitada para trás |
| **Duração** | contínua; acende em 0,25 s, apaga em 0,25 s | contínua; parada, baixa a 0,08 | **2,4 s**: a chama desce de 0,20 a 0 até 1,6 s; depois só brasa #A82206, que some |
| **Luz** | uma, alcance 1,5 | uma para os dois pés, alcance 0,8 | nenhuma |

- **Pegada:** larga-se no quadro em que o pé pousa, uma por passo, virada com o pé e assente no declive. Máximo 8 ao mesmo tempo; a mais velha sai. Parada, não larga. Na investida, uma ao sair e outra ao chegar.
- **Só estética:** sem dano, sem colisão, sem pegar fogo a nada. O fogo de golpe tem de se distinguir: 0,40 de alto ou mais e aro no chão.
- A chama da mão fica a 0,25 ou mais da cara e a 0,15 ou mais da manga.

## 9. Armas e mãos
**As mãos são proposta minha:** nem `classes.md` nem `propostas.md` as dizem. A lista das armas vem do pedido. Nenhuma se modela antes do conceito.

| Arma | Mão | Chama da mão |
|---|---|---|
| Mangual em chamas | direita; esquerda livre | apagada |
| Tocha | direita; esquerda livre | apagada: o lume passa para a tocha |
| Bastão de brasas | as duas, manda a direita | apagada |
| Frascos explosivos | **esquerda**, segura e atira | acesa: a direita acende o pavio |
| Sem arma | — | acesa |

**Regra:** arma em `RightHand` apaga a chama; as fendas da mão continuam acesas.

| Pega | Osso | Ponto local (glTF) | Espaço livre |
|---|---|---|---|
| Direita | `RightHand` | (-0,042; 0,072; 0), haste em +Z | cabo Ø 0,034; 0,10 de cabo liso; guarda e pomo a 0,06 do meio |
| Esquerda | `LeftHand` | (0,042; 0,072; 0) | o mesmo no bastão, a 0,30 a 0,50 da direita; frasco até Ø 0,08 |

Pontos de papel, tirados do Cavaleiro à escala da mão dela: acertar com a mão fechada. Arma a 0,03 ou mais da roupa; lume da arma a 0,25 ou mais da cara e 0,15 da saia.

## 10. Critérios de aceite
1. **Ficheiro:** uma malha, um material opaco, 64 ossos com estes nomes, até 4 influências; altura 1,74 ± 0,02; cheia até 17 600 triângulos, leve até 6000. Sem chama nem arma no GLB.
2. **Botas:** 0,275 ± 0,005 de comprido; a 0,020 da ponta, 0,065 ou mais de largura.
3. **Fechos:** quatro, separados; aresta nítida num close de 0,30 de largura; nenhum contorno ondulado.
4. **Saia:** na cor sem luz, 65 a 75% da área é carvão. Racha aberta de z 0,86 à barra.
5. **Passada:** andar e correr, com coxa até 60° à frente e 30° atrás: perna fora do pano pela racha, atravessar 0,005 no máximo. Barra a 0,05 ou mais do chão.
6. **Gola:** nos quatro limites da cabeça, e virar 30° com baixar 10°, folga de 0,005 ou mais; rosto destapado de frente e a 42°.
7. **Braço esquerdo** a 0°, 90° e 140°: ombreira não entra na gola, na cara nem no peito mais de 0,003.
8. **Trança:** fora da gola e das costas nos máximos da seção 5.
9. **Emissão:** só nas três zonas. Com o multiplicador a 0, nada brilha.
10. **Mão direita fechada** num cilindro de Ø 0,034 sem atravessar mais de 0,003; com arma, a chama some.
11. **Leitura:** a 64 px, em preto e sem fogo, veem-se cintura, sino da saia, pernas separadas e gola ou trança. Ao lado de `proposta_3b.png`, as únicas diferenças são as da seção 2.

**Não incluir:** cauda de brasa, chapéu, capuz, avental, verde-água, cruz ou outro símbolo, sangue, chama na roupa ou no cabelo, decote ou perna nua.

## 11. Âncoras do roteiro
| Âncora | Solução |
|---|---|
| Fogo visto de todos os lados | mão, pés e pegadas |
| Cobre batido | fechos e fivelas |
| Lã chamuscada e couro | casaco ferrugem, saia carvão, painel queimado |
| Pano de defumar no pescoço | **saiu na imagem aprovada**; a gola alta toma o lugar |
| Trança grisalha de ponta queimada | ao meio das costas |

## 12. Ordem e dúvidas
Forma em cinzento → critérios 2, 3, 5, 6 e 7 em pose → **parar e mostrar ao Diretor** → pintura → leve, com rosto, mãos e trança refeitos à mão.

Para o Diretor confirmar: (1) as mãos das armas, sobretudo os frascos na esquerda; (2) se esta classe também troca de armadura por peças, como o Cavaleiro: aqui está uma malha única, como pedido.
