# Caçador Sombrio — Design

Nuno Teixedo, 44 anos, quarta classe jogável de Vilar do Ermo. Aprovado pelo usuário em 2027-01-02: proposta 1, capuz na cabeça, capa B.

**O modelo tem de ficar igual às imagens**, com as correções da seção 2:
- **costas e capa:** `conceitos/capa_b.png`;
- **frente:** `conceitos/proposta_1.png` e `prova_1.jpg`, **sem a capa larga**, que caiu.

As formas estão em `conceitos/capas.py` (`capa_b`, `Marca`), `lua_nova.py` (capuz, gola, máscara, broche, `lingua`), `vestes.py` (o resto), `homem.py` (corpo) e `couros.py` (cores).

Metros; frente = -Y, esquerda dele = +X, sola em z 0, T-pose. **As cotas são contas feitas sobre o código e leituras das imagens, não medidas numa malha** (erro de uns 0,02): medir. Em dúvida sobre forma, manda a imagem; sobre folga e correção, este texto.

**Do código (peças em descanso) para o modelo:** da anca para cima, z + 0,043 (pernas 3,5% mais longas e sola de 0,0125). Nas pernas, z = 0,0905 + (z do código - 0,078) × 1,035. A capa nasce no código já em pose: refazê-la em T-pose, com as cotas da seção 4.

**A ideia:** de frente é um homem armado para correr; de costas é a marca errada que os outros seguem.

## 1. Medidas
| | Valor |
|---|---|
| Corpo, descalço | **1,87** |
| Ficheiro em T-pose, com sola e capuz | **1,90** (`altura_m`) |
| Base do corpo no gerador | 1,835, com pernas × 1,035 e mãos × 1,07 |
| Cinto largo | z 1,103 a 1,183 |
| Barra do gibão | z 0,88 |
| Alto da bota | z 0,54 |
| Barra da capa | z 0,33 |
| Ombros, com a ombreira | x -0,345 a +0,24 |

**Silhueta:** lâmina. Cabeça pequena, ombreira só à direita, cintura à vista dos dois lados da capa, duas abas compridas com as pernas a ver-se no meio.

## 2. Correções às imagens
| O quê | Como fica |
|---|---|
| **Cintura da capa** (usuário) | na imagem tem uns 0,32, quase como em cima. Passa a **0,24** em z 1,14 |
| **Dobras em cima** (usuário) | hoje o alto é liso. Três pregas por lado, da gola até a cintura; ver seção 4 |
| **Axila esquerda** (usuário) | hoje há um rasgão. Gibão, sovaco e manga são **uma malha soldada**, sem beira aberta; igual à direita |
| **Frente da capa** | sai a lapela larga e o volume no ombro esquerdo; fica só a língua chata que já está em `lingua` |
| **Capuz** | folga de 0,012 a 0,020 ao crânio; **0,030 no máximo**, ponta incluída. Largura máxima 0,215 |
| **Botas** (minha) | no código têm uns 0,33, com a sola em cunha. Passam a **0,300**, biqueira redonda, sola de 0,0125 com canto boleado, 0,008 à vista e sem salto |
| **Carcela e gola** (minha) | as beiras roídas do gibão à frente e da gola do capuz ficam limpas |

## 3. Peças, de dentro para fora
Espessura = o que se vê na beira virada. "Rígida" = todos os vértices com o mesmo peso. Apagar a pele e o crânio tapados.

| Camada | Peça | Cota e forma | Espessura | Cor | Osso | Cheia | Leve |
|---|---|---|---|---|---|---|---|
| 0 | **Cara e pescoço** | só o que a boca do capuz mostra, mais 0,03; olhos separados, sobrancelhas em malha só na cheia | — | pele, olhos | `Head`, `Neck` | 1500 | 480 |
| 1 | **Calças** | justas, fechadas, da bota à cintura | — | ardosia escura | `Hips`, `UpLeg`, `Leg` | 700 | 300 |
| 1 | **Luvas** | as mãos são a própria luva; três dedeiras reforçadas | — | couro_castanho | `Hand`, dedos | 2400 | 900 |
| 2 | **Botas** | cano justo até z 0,54; dobra clara de z 0,54 a 0,46 aberta do lado de fora; correia de 0,030 no tornozelo, fivela por fora | 0,005; dobra 0,006 | couro_castanho, couro_claro, ferro | `Leg`, `Foot`, `ToeBase` | 1500 | 440 |
| 2 | **Coxotes** | painel na frente da coxa, z 0,62 a 0,97, largura 0,15 | 0,005 | couro_negro | pesos da calça por baixo | 400 | 120 |
| 2 | **Gibão com mangas** | gomos ao alto; gola em pé; abas até z 0,88 com racha de cada lado e uma à frente; carcela de couro de 0,030 | 0,005 | ardosia, couro_castanho | `Spine` a `Spine2`, `Shoulder`, `Arm`, `ForeArm`; abas, ver abaixo | 2200 | 720 |
| 3 | **Peitoral e duas lâminas** | peitoral z 1,225 a 1,529, meia largura 0,186; lâminas por baixo até o cinto | 0,006 | couro_negro | `Spine1`, `Spine2`, sem braço | 900 | 280 |
| 3 | **Fechos do lado direito** | três correias de 0,030, z 1,27, 1,34 e 1,40, fivela de 0,048 | 0,005 | couro_castanho, ferro | `Spine1`, rígidos | 360 | 110 |
| 3 | **Braçal esquerdo** | x 0,52 a 0,75, aberto por dentro; três correias com fivela | 0,006 | couro_negro, couro_castanho, ferro | `LeftForeArm`, rígido | 560 | 180 |
| 3 | **Punho da luva direita** | x -0,67 a -0,77, abre por cima da manga | 0,005 | couro_castanho | `RightForeArm`, rígido | 180 | 70 |
| 4 | **Dois cintos** | largo de 0,080, direito; estreito de 0,045, centro z 1,07, 0,08 mais baixo à direita que à esquerda | 0,006 | couro_castanho | `Hips` | 520 | 170 |
| 4 | **Fivelas dos cintos** | 0,092 no centro; 0,054 em x -0,10 | 0,006 | ferro | `Hips`, rígidas | 360 | 110 |
| 4 | **Tira do cinto** | ponta do estreito: cai de (-0,11; -0,17; 1,04) a z 0,88; largura 0,042 | 0,006 | couro_castanho | `sec_tira` | 120 | 40 |
| 5 | **Capa** | seção 4 | 0,004 | couro_negro, prata por dentro | `Spine2`, `sec_capa_*` | 2300 | 860 |
| 5 | **Marca** | seção 4 | vivo saliente 0,006 | couro_negro, luar | `Spine2`, rígida | 160 | 40 |
| 6 | **Língua e correia** | seção 4 | 0,006 | prata, couro_castanho, ferro | língua: pesos da manga que tem por baixo; correia: pesos do peitoral | 300 | 100 |
| 6 | **Broche** | chapa de sete lados, 0,130 × 0,110, centro (+0,060; 1,451); aro de ferro de 0,015; corte de 0,100 × 0,030 a 38° | 0,013 | ferro, chifre, luar | `Spine2`, rígido | 360 | 120 |
| 7 | **Ombreira direita** | três lâminas, x -0,10 a -0,345, a de cima por fora; correia por baixo do braço | 0,006 | couro_negro, ferro, couro_castanho | 1 e 2 `sec_ombro_D`; 3 `RightArm`; rígidas, menos a ponta da 1 que entra na gola, que segue a clavícula (`RightShoulder`) | 1000 | 340 |
| 8 | **Meia máscara** | do meio do nariz ao queixo, duas metades com nervura ao centro | 0,004 | couro_castanho | `Head` | 320 | 110 |
| 9 | **Capuz e gola** | capuz até z 1,90; ponta curta tombada na nuca; gola deitada por cima da capa, da língua e da ombreira | 0,005 | couro_negro | `Head`, `Neck`, `Spine2`, `sec_capuz` | 1500 | 460 |
| | **Total** | | | | | **17 640** | **5950** |

Tetos: 17 800 e 6000, sem arma. Uma malha, um material opaco, atlas de 2048 (cheia) e 1024 (leve). Mapas: cor, normal, oclusão/aspereza/metal, emissão.

**Abas do gibão**, sem osso próprio: cós 100% `Hips`; na barra da frente, 60% da coxa do seu lado; na de trás, 35%. As rachas não misturam lados.

**É malha:** contorno do capuz e da gola, lâminas, pregas, racha e barra da capa, vivo da marca, aro do broche, molduras das fivelas, dobra da bota, gomos que fazem contorno.
**É textura e relevo:** toda a costura (pontos de 0,009 a cada 0,015, a 0,012 da beira), ramos de teixo lavrados (peitoral, lâmina de cima da ombreira, braçal), grão, vincos, beiras gastas, trama da lã, rebites, rugas da luva, barba curta. Na leve, também os gomos, a nervura da máscara, o vivo da marca e as fivelas pequenas.

Costura ao meio da capa: fica, em pintura, e para 0,03 antes da marca, por cima e por baixo.

As junções caem sob a gola, os cintos, os punhos e a dobra da bota, para cortar em peças trocáveis. Divisão prevista: `corpo`, `peito` (com capa e capuz), `bracos`, `pernas`, `pes`.

## 4. Capa B
**Duas folhas** com os mesmos pesos, 0,004 afastadas: couro por fora, prata por dentro. A de dentro só existe de z 1,15 para baixo.

| Altura | Largura total |
|---|---|
| ombros, sob a gola (z 1,60) | 0,32 |
| omoplatas (z 1,45) | 0,33 |
| **cintura (z 1,14)** | **0,24** |
| joelho (z 0,55) | 0,30 |
| barra (z 0,33) | 0,33 |

- **Racha** ao meio: nasce em z 1,10, abre de z 0,95 para baixo, 0,10 entre abas na barra, parada. Aresta própria dos dois lados, sem vértices soldados. As abas são iguais; a beira de dentro enrola e mostra a prata.
- **Pregas de cima:** três por lado, a 0,08, 0,11 e 0,145 do meio. Nascem na gola, 0,015 a 0,022 de fundo, e apertam para a cintura. Nenhuma entra na marca nem nos 0,015 à volta.
- **Pregas de baixo:** quatro por aba, desiguais, até 0,035 de fundo.
- **Marca:** seta de **ponta para baixo**, 0,233 × 0,208, ponta em z 1,29, braço comprido à esquerda dele até z 1,50. Vivo de couro de 0,009 à volta; fundo 0,006 mais baixo, a 0,012 ou mais do gibão. Chapa dura: não dobra.

### Como prende à frente
A capa acaba em cima dos ombros, em x ±0,158, **por baixo da gola do capuz**. Dali saem duas pontas, e mais nada passa para a frente:
- **Esquerda, a língua:** prata, chata. Sai da gola em x 0,08 a 0,16 e desce a direito até se meter atrás do broche, com 0,08 de largura no fim. Fica a 0,012 no máximo acima do que tem por baixo, com uma só dobra. Não passa de x +0,165 nem encosta ao braço.
- **Direita, a correia:** castanha, 0,040, com fivela de 0,052. Sobe do broche e mete-se debaixo da ombreira direita, onde prende a beira da capa.

O claro da frente é a língua, mais o forro que se vê entre as pernas. O ombro esquerdo fica só com a manga.

## 5. Esqueleto: 62 ossos
52 Mixamo e **10 `sec_*`**.

| Ossos | Pai | Cabeça em descanso | Máximo, a partir do descanso |
|---|---|---|---|
| `sec_capa_M` (cintura, abas ainda juntas) | `Spine2` | (0; 0,13; 1,26) | fora 30°, dentro 5° (**a rolar, 30°**), lado 6° |
| `sec_capa_E1`, `D1` | `sec_capa_M` | (±0,07; 0,14; 1,10) | fora 60°, lado 15° para fora e 3° para o meio; dentro, regra 2 |
| `sec_capa_E2`, `D2` | `E1`, `D1` | (±0,08; 0,16; 0,84) | fora 60°, dentro 20°, lado 8° |
| `sec_capa_E3`, `D3` | `E2`, `D2` | (±0,08; 0,17; 0,58) | fora 75°, dentro 25°, lado 8° |
| `sec_capuz` (ponta) | `Head` | (0; 0,03; 1,86) | fora 15°, lado 10°, dentro 0° |
| `sec_tira` | `Hips` | (-0,12; -0,16; 1,03) | fora 50°, dentro 0°, lado 15° |
| `sec_ombro_D` | `RightShoulder` | (-0,17; -0,02; 1,54) | segue 40% do ângulo de `RightArm` |

`Fora` = para longe do corpo. De z 1,26 para cima, a capa é 100% `Spine2`, com a marca. Cada aba só mistura com os ossos do seu lado; a racha nunca mistura.

**Para a capa não entrar nas pernas** (gravado nas ações; mola no jogo só por cima e dentro dos máximos):
1. **Correr:** cada aba segue a perna do seu lado. O ângulo do osso 1 para trás é o maior de dois: 85% do recuo da coxa, ou a linha da anca ao calcanhar mais 5°. É o calcanhar que sobe atrás que fura a capa, não a coxa. A ponta não passa de y +0,65.
2. **Agachar:** as coxas vão para a frente e a aba só as segue até 10° antes da coxa menos avançada. O que chega ao chão dobra para trás em `2` e `3` e pousa; nunca fica abaixo de z 0,01.
3. **Rolar:** as abas colam às nádegas e à barriga das pernas, a 0,01 a 0,03, no máximo 20° de lado. Abrem outra vez só com os dois pés no chão, em 0,2 s.
4. Folga de descanso da capa: 0,012 ao gibão e aos cintos, 0,03 às pernas.

**Cabeça:** somando pescoço e cabeça, virar 50°, baixar 20°, levantar 25°, tombar 15°. O capuz roda com a cabeça, e o alto da gola com ele; a aba da gola fica com o tronco e, onde pousa na ombreira, com a clavícula direita. Duas dobras moles à volta do pescoço dão pano para olhar para cima. Os olhos ficam sempre destapados, de frente.

## 6. Cores
| Chave | Hex | Uso | Aspereza; metal |
|---|---|---|---|
| `couro_negro` | #353033 | **dominante**: capa, capuz, peitoral, ombreira, braçal, coxotes | 0,48–0,82; 0 |
| `ardosia` | #605E64 | secundária: gibão e mangas; calças em #3B393E | 0,95; 0 |
| `couro_castanho` | #553E33 | cintos, correias, botas, luvas, máscara | 0,52–0,82; 0 |
| `couro_claro` | #7E7061 | dobra da bota, costura, cordão da beira | 0,90; 0 |
| `prata` | #A4A1AB | forro da capa e língua | 0,95; 0 |
| `ferro` | #6C6A6E | fivelas, aro do broche, rebites; quina #B3B0B2, fundo #3A3436 | 0,42–0,70; 0,90 |
| `chifre` | #A08A6C | placa do broche; claro #CFC0A4, fundo #7D664E | 0,50; 0 |
| `pele` | #A67B67 | cara | 0,60; 0 |
| `olhos` | #543A26 | íris castanha, sem emissão | 0,20; 0 |
| `luar` | #CBC7DB | **acento**: emissão na marca e no broche | 0,80; 0 |

**Variantes do couro negro:** a capa puxa um fio ao violeta (#3F3B43, fundo #131115, crista gasta #77727A); o capuz é mais quente e fosco (#37312F); o peitoral é o mais escuro (#2A2629, beira gasta #94806C).

O couro some em chão escuro. São **obrigatórios**: beira gasta clara de 0,006 a 0,014 em toda a peça de couro, cristas da capa mais claras, lã ardósia entre dois couros, forro de prata.

## 7. Luz
Duas zonas no mapa de emissão: **marca** (1,0) e **broche** (0,5). Mais um reflexo violeta #5D4E7E pintado na capa, a 0,05 à volta da marca (0,12, a esbater). Nada mais: olhos, forro e costuras não acendem.

| | Acesa | Apagada (cor de base) |
|---|---|---|
| Miolo | #F5F3FA | #A29DA8 |
| Corpo | #CBC7DB | #77717F |
| Passagem | #9F90BC | #5A5068 |
| Parede | #5D4E7E | #3E3552 |

Corte limpo, com a parede violeta sempre à vista. Sem névoa, chama ou raio; nunca azul-água nem verde-água. Apagada, a marca ainda se lê como corte no couro.

O material é um só, por isso a marca e o broche mudam juntos:

| Estado | Multiplicador |
|---|---|
| Parado e a andar | 0,7 |
| Golpe | sobe a 1,3 em 0,1 s, volta em 0,4 s |
| Ferido | treme entre 0,3 e 0,8 durante 0,3 s |
| Morte | de 0,7 a 0 em 1,0 s, a contar de a anca tocar no chão |

## 8. Armas: só espaço reservado
Cada arma tem desenho próprio mais tarde. **Nenhum coldre, aljava ou arma entra neste modelo.** Cada conjunto traz o seu suporte, preso a `Hips`, e só se vê o da arma em uso.

**Zona proibida:** nada preso às costas entre x ±0,20, de z 1,15 para cima. É a marca.

| Arma | Mãos | Espaço na anca |
|---|---|---|
| **Arco** | arco na esquerda, a direita puxa; nunca vai às costas | **direita:** aljava chata de 0,45 × 0,10 × 0,05, boca em (-0,27; 0,04; 1,06), 20° para trás; penas até z 1,22 |
| **Adagas duplas** | uma em cada | **as duas:** bainhas de 0,30 × 0,05 × 0,03, boca em (±0,245; 0,02; 1,05) |
| **Besta de mão** | direita; a esquerda carrega | **direita:** coldre de 0,30 × 0,16 × 0,07, boca em (-0,25; 0,02; 1,04); **esquerda:** bolsa de virotes de 0,10 × 0,12 × 0,04, boca em (+0,25; 0,02; 1,04) |
| **Armadilhas** | a direita arma, a esquerda firma | **esquerda:** duas fechadas, Ø 0,18, juntas 0,06 de grosso, centro (0,26; 0,05; 0,98) |

O suporte fica por fora do cinto e ao lado da capa, a 0,02 ou mais da beira dela e a 0,03 do braço caído. A tira do cinto cai à frente dele.

As bocas ficaram 0,02 a 0,04 mais para fora do que na primeira versão, para a capa passar por dentro.

## 9. Critérios de aceite
1. **Ficheiro:** uma malha, um material opaco, 62 ossos com estes nomes, até 4 influências; altura 1,90 ± 0,02; cheia até 17 800 triângulos, leve até 6000. Sem arma no GLB.
2. **Capuz:** folga ao crânio de 0,030 no máximo, ponta incluída; largura até 0,215.
3. **Capa:** cintura de 0,24 ± 0,01; cintos e gibão à vista dos dois lados; três pregas por lado no alto.
4. **Frente:** nada da capa à frente além da língua e da correia; ombro esquerdo só com a manga.
5. **Axilas:** nenhuma beira aberta, com os braços a 0°, 90° e 140°.
6. **Capa em movimento:** correr (coxa 60° à frente e 35° atrás, joelho dobrado a 110°), agachar e rolar: atravessar 0,005 no máximo; a marca não se deforma.
7. **Ombreira** com o braço direito a 0°, 90° e 140°, e a puxar o arco: não entra na gola, na capa nem na cara mais de 0,003.
8. **Mãos** fechadas num cilindro de Ø 0,030 sem atravessar mais de 0,003.
9. **Emissão:** só na marca, no reflexo e no broche. Com o multiplicador a 0, nada brilha.
10. **Leitura:** a 64 px, em preto, veem-se cabeça pequena, cintura, duas abas e pernas separadas. Não se confunde com o Venâncio.

**Não incluir:** capa larga da proposta 1, lapela, capuz comprido ou descido, aljava, arma, correias em X, bolsinhas, dentes ou ossos, sangue, letra ou runa, verde-água, olhos acesos.

## 10. Provas a entregar
1. **Lado a lado** com `capa_b.png` (costas e três quartos) e `proposta_1.png` (frente), mesma pose e câmera.
2. **Quatro vistas** em T-pose e em `pose_1`, cheia e leve.
3. **Closes:** capuz e máscara de frente e de perfil; alto da capa com as pregas; cintura; broche com língua e correia; axila esquerda com o braço a 0°, 90° e 140°.
4. **Capa a mexer:** dois quadros da corrida (calcanhar no mais alto, de cada lado), agachado, três quadros do rolar, com a folga mínima em mm.
5. **Câmera do jogo** a 42°, costas e frente, em chão escuro, marca acesa e apagada.
6. **Em cinza**, para ver se cada peça se separa da vizinha.
7. **Contorno a 64 px**, ao lado do Venâncio, do Cavaleiro e da Bruxa.
8. **Armas:** caixas do tamanho da seção 8 na anca, de costas e a correr.
9. **Números:** triângulos por peça, ossos, altura, folgas dos critérios 2, 3, 6 e 7, e a lista de pontos fracos.

## 11. Âncoras do roteiro
| Âncora | Solução |
|---|---|
| Luar em cortes limpos, visto de costas e de cima | marca na capa, corte no broche |
| Marca virada, a apontar para trás | seta de ponta para baixo: vista de cima, aponta para quem o segue |
| Couro quase negro, lã ardósia, teixo | capa e couros, gibão; o teixo só nos ramos lavrados |
| Roupa justa, cintura e pernas, botas até o joelho | capa estreita, racha alta, cano justo |
| Ferro gasto e chifre em peças grandes | fivelas e broche |
| Aljava só com o arco | seção 8 |
| Mãos livres, luvas de arqueiro | três dedeiras na direita e na esquerda |
| Duas pontas desiguais, capa do ombro esquerdo | **saiu na escolha da capa B**: abas iguais, ombros livres |
