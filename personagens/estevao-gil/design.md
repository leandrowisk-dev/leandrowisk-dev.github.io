# Estêvão Gil, "o Cepo" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dele. Frente = -Y, esquerda dele = +X, chão em z 0. Alturas do
corpo são **estimadas por proporção**: o Modelador mede o corpo pronto e mantém as folgas. Detalhe para máquina: `design.json`.

## Conceito visual
**"Um cepo de rachar lenha com gente dentro."** Baixo de centro, largo, plantado. O velo claro nos ombros é o calor que lhe sobra;
o machado atravessado na barriga é a tranca da porta. A cunha do pai, no cinto, é a única coisa que ele carrega sem usar.

## 1. Silhueta e leitura
- **Forma base: quadrado sobre um compasso aberto.** Bloco de velo de 600 de ombro a ombro, pescoço quase sumido, pernas
  grossas com 520 entre os pés.
- **Elemento marcante:** bloco creme com **cabeça escura no meio**, vista de cima.
- **Proporção:** 1,74 m, ~7,4 cabeças, humano real. Largo de osso e músculo com barriga firme; nada de barril de desenho.
- **Assimetria:** cabeça do machado sai do lado direito; cunha pende à frente-direita; remendo no joelho esquerdo.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Bloco de velo | 33 × 34 px | 51 × 53 px | nada mais salva a leitura |
| Cabeça escura | 10 px | 16 px | baixar o velo da nuca 15 |
| Cabeça do machado | 11 × 6 px | 17 × 10 px | girar o fio mais para a frente |
| Barra ruiva da túnica | 8 px de altura | 13 px | subir a barra do colete até z 900 |
| Vão entre as pernas | 9 px | 14 px | abrir os pés até 560 |

**Valores** (luminância linear; chão 0,03 a 0,05): velo 0,55; linho 0,46; pele 0,30; ferro 0,28 com fio claro; madeira 0,26; ruivo
0,11; couro e calça 0,07; cabelo 0,04. O maior contraste (15 vezes) é cabelo contra velo: chama o olho para a cabeça.

## 2. Corpo
- 30 anos, forte de trabalho: antebraço grosso, trapézio alto, tronco fundo, barriga cheia. Pescoço curto.
- **Rosto simples:** nariz de dorso alto (o mesmo da irmã), sobrancelha grossa, **barba cheia de 20** e cabelo curto de 25 a 40,
  castanho-ruivo escuro, em mechas de volume, sem fios soltos. Lado esquerdo da sobrancelha mais alto, também como a irmã.
- **Pele** curtida: rosto, nuca e antebraços mais vermelhos que o braço de cima. Pelos do antebraço só na cor. Mãos com calo e nó
  dos dedos avermelhado. Rugosidade 0,55 a 0,65: nunca brilhando.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | **Camisa de linho** | 1,5 / 3 | só aparece na gola (12 acima da túnica, com cordão) e no rolo das mangas | cordão na gola |
| 2 | **Calça de lã** | 2,5 / 3,5; joelho 10 | três rugas largas atrás do joelho e uma sobra que cai sobre a boca da bota; **remendo de 95 × 80 no joelho esquerdo** | amarrada na cintura, escondida |
| 3 | **Botas** | sola 5, corpo 2,5 / 6 | cano de 120, bico redondo, dobra funda no peito do pé; meia sola à vista na borda | tira de couro com 2 voltas e nó por fora |
| 4 | **Túnica ruiva** | 3 / 6 a 10 | barra em z 640, meia coxa; **10 pregas que nascem do cinto**, 18 de fundo na barra; corte de 120 de cada lado; beirada virada de 14 com pesponto | por cima da cabeça; cinto |
| 5 | **Rolo das mangas** | rolo de 45 × 16 | pano da túnica dobrado 3 vezes acima do cotovelo, com 8 de linho aparecendo; 3 rugas apertadas logo acima | o próprio aperto |
| 6 | **Colete de velo** | couro 4 + pelo 25 a 45 / 10 da túnica | ver abaixo | cinto |
| 7 | **Cinto** | 38 × 4 | z 1015, por cima do colete: **aperta o velo de 45 para 14**, que estufa acima e abaixo | fivela de argola Ø 46, de ferro, na frente |
| 8 | **Cunha** | 150 × 55 × 38 | tira de couro de 10 presa no cinto, a 35° para a direita dele | nó no furo da cunha |

### O colete (a peça principal)
- Uma pele inteira dobrada nos ombros, sem manga, **velo para fora**. Altura do ombro (z 1445) até z 880. Larguras: 600 no ombro, 490 no
  peito, 440 no cinto, 510 na barra. Passa 40 da ponta do ombro.
- **Aberto na frente:** vão de 110 no peito, mostrando a túnica ruiva, fechando para 30 no cinto. Beirada do couro virada para fora, 16
  de largura, cor de camurça: é ela que mostra que é **pele com pelo**, e não algodão.
- **O pelo desce.** Mechas de 45 a 70 de comprimento, chatas, em fileiras como telha, com ponta torcida; no ombro direito,
  onde ele carrega lenha, o velo está gasto e deitado (15). A mecha curva para baixo, nunca para fora em espinho nem em bolinha.
- Na malha: casca com volume e ~150 mechas só onde fazem contorno (ombro, cava, barra, beirada). O resto é relevo e cor.
- Cor da mecha: raiz #8C7650, meio #D2C2A0, ponta #E2D6BA. Sem essa raiz escura ele vira nuvem de massinha.

### Dobras com motivo
Túnica: franzido sob o cinto e abaixo da barra do colete; duas dobras em V das axilas. Calça: atrás do joelho e no tornozelo.
Colete: a única dobra é a do cinto. Em todo o resto o pano fica calmo.

## 4. Machado de lenha
Comprimento total **840**. Posições ao longo do cabo, a partir do pé.

| Parte | Medida |
|---|---|
| **Cabo** | freixo; oval de 38 × 30, engrossa para 44 × 36 no pé e para 52 × 30 no olho; curva leve de 14; aparece 12 acima da cabeça (entra por cima, sem cunha) |
| **Cabeça** | 205 do talão ao fio; topo quase reto; ~1,8 kg |
| **Talão** | 45 alto × 38 largo × 24, com beirada amassada para fora 2 a 3 (ele bate cunha com ele) |
| **Olho** | parede de 6, altura 62, com duas orelhas que descem 14 sobre o cabo |
| **Lâmina** | altura 62 no pescoço, **118 no fio**; barba de 30 para baixo; fio curvo com flecha de 9 |
| **Espessura** | 38 no olho, 16 no meio, 4 no começo do bisel |
| **Aço** | os 48 da frente são de aço caldeado: **linha de solda torta à vista**; bisel claro de 15; 2 dentes rasos de até 2 |

**Mãos** (centro da palma, a partir do pé): parado, esquerda 110 e direita 610; no golpe, a direita corre de 610 a 230.

**Não vira arma de guerra:** lâmina grossa e baixa, talão pesado, sem espigão, furo ou enfeite. Marca: três talhos de faca no pé do
cabo, iguais aos da cunha.

## 5. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `velo` | #D2C2A0 | dominante: colete | o calor que sobra |
| `ruivo` | #8F4A30 | secundária: túnica; remendo num tom 15% mais claro | o pano dos Gil; igual ao da irmã |
| `castanho` | #5E4936 | calça | terra de encosta |
| `linho` | #C0B394 | gola, rolo da manga | o que está por baixo |
| `couro` | #6A4429 | cinto, tiras, botas; beirada do colete em `couro__camurca` | ofício |
| `madeira` | #A98457 | cabo; a cunha em `madeira__carvalho`, mais escura | lenha |
| `ferro` | #8F9092 | cabeça do machado, fivela | |
| `pele` | #B98A6B | corpo | curtida de sol e vento |
| `cabelo` | #4A2F20 | cabelo, barba, sobrancelha | o mesmo da irmã |
| `olhos` | #5A4632 | olhos | o mesmo da irmã |

| Superfície | Cores pintadas | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|
| Velo | raiz #8C7650, meio #D2C2A0, ponta #E2D6BA | 0,95; especular baixo | 0 | mechas de 6 a 10 de largura; gasto no ombro direito | por código (`pelo`, esticado) |
| Camurça | #A98B62 | 0,85 | 0 | grão fino, borda escurecida pela mão | `fabric_leather_02`, Poly Haven |
| Lã da túnica | crista #9C5438, vale #5C2C1C | 0,96 | 0 | sarja de fio 1,8; desbotada nos ombros; poeira leve nos 60 da barra | `caban`, Poly Haven |
| Lã da calça | #5E4936, vale #382A1E | 0,96 | 0 | trama mais aberta; joelho lustroso (0,80) | `la_grossa`, por código |
| Linho | #C0B394, dobra #8E8267 | 0,92 | 0 | fio irregular | `hessian_230`, Poly Haven |
| Couro | #6A4429, quina #8E6540, vinco #3C2415 | 0,60; quina 0,42 | 0 | vinco na fivela e no peito do pé; bico raspado | `fabric_leather_02` |
| Cabo | #A98457, pega #8C6A42 | 0,78; pega **0,48** | 0 | veio ao longo; liso e escuro onde a mão corre, 80 a 650 | `madeira`, por código |
| Cunha | #7D5B38, cabeça #9C7B50 | 0,70; faces 0,45 | 0 | cabeça esgarçada em fibras; faces polidas de tanto entrar na madeira | `madeira` |
| Ferro do olho | #77787B | 0,48 | **0,92** | martelado raso de ~18; canto escuro | `metal(martelo)`, por código |
| Aço da lâmina | #A3A5A7 | 0,26 | **1,0** | riscos de pedra ao longo do bisel | `metal(riscos)` |
| Bisel e fio | #C6C8CA | **0,16** | **1,0** | risca clara contínua | |

**Metal:** testar em estúdio com painéis claros e vãos escuros; num ambiente liso ele vira chapa cinza.

## 6. Pose parada
Pés a 520, pontas 20° para fora; joelhos a 12°; tronco 6° à frente; queixo baixo, olhar de baixo da sobrancelha.
**Machado atravessado na frente da barriga**, como tranca: pé do cabo em (+255, -300, 880), subindo para a direita dele a 24°; olho da
cabeça em (-474, -336, 1199), fio para a frente e um pouco para baixo. Palmas em (+154, -305, 924) e (-303, -327, 1124).
Cotovelos fora do tronco. Folga do cabo ao velo: 45; dos dedos ao velo: 10 ou mais.

## 7. Ações
30 quadros por segundo. Gente comum: pesa, hesita, respira.
| Ação | Quadros | Corpo |
|---|---|---|
| `idle-loop` | 100 | respira pela barriga; passa o peso de um pé para o outro; no meio, reajusta a mão direita no cabo |
| `walk-loop` | 34 | passo pesado e aberto, pés que não se cruzam; machado baixo, atravessado; ombros balançam contra o quadril |
| `run-loop` | 22 | corre mal: tronco à frente, passo curto e batido, velo sacudindo 2 quadros atrás |
| `attack` | 42 | 1-7 leva o machado para o alto, atrás do ombro direito; 7-9 segura; 10-15 investe com o pé esquerdo e desce reto; acerta no 12-13, do peito à barriga de um homem de 1,80 m, a 1,25-1,35 m; freia na altura da cintura e segura 16-20; volta à guarda 24-37. Não prende nem solta com o pé: isso é só do work-loop |
| `hit` | 16 | não recua: gira o ombro, bufa, um pé meio passo atrás; olha a mão no cabo, como quem confere se ainda segura |
| `death` | 64 | crava o machado no 9 e se apoia; joelhos no chão no 25; as mãos largam o cabo; tomba de bruços 40-50; o machado cai à esquerda e para no 56; pano parado no 58. Sem sangue |
| `alert` | 37 | susto até o 5: cabeça e ombros sobem; os pés abrem; pose forte no 13-14 (0,42 s): machado atravessado no peito, queixo para a frente, olhos no inimigo; segura até o 24; volta à guarda |

## 8. Ossos extras e encaixes
Seis ossos além dos 52: `sec_arma` (a mão direita corre no cabo), `sec_cunha` (pêndulo), e quatro da barra da túnica, `sec_tunica_F/T/E/D`,
para a coxa não furar o pano no passo aberto. O velo segue Spine2, Spine1 e Hips, sem osso próprio.

**Encaixes para troca:** cabeça (cabelo e barba ficam), peito (colete), braços (antebraço nu, do rolo ao punho), pernas (calça abaixo da
barra), pés (botas), arma. Cortes e o que sobra por baixo: `encaixes`, no `design.json`. O corpo é guardado inteiro na versão de trabalho.

## 9. Parentesco com a Constança
1. **O mesmo pano ruivo**, do mesmo corte: nele meio escondido pelo velo, nela a peça maior. Ninguém mais na vila usa essa cor.
2. **O mesmo nariz e a mesma sobrancelha** esquerda mais alta; mesmo cabelo, olhos e queixo com covinha leve.
3. **Os mesmos três talhos de faca:** na cunha, no pé do cabo do machado, no cabo da foice e em cada dedal que ele fez.
4. **O mesmo ponto de remendo**, em cruz, de linha de linho crua.

Os itens 1, 3 e 4 são solução visual minha: não estão no roteiro.

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Quase quadrado, pés abertos | bloco de 600, pescoço curto, pés a 520 | bloco claro com cabeça escura |
| Colete de pele, mangas arregaçadas | velo para fora, aberto; rolo de 45 acima do cotovelo; cabeça nua | pele de pastor ibérica |
| Cunha do pai | carvalho de 150, esgarçada e polida, no cinto | cunha de cabeça esmagada |
| Um golpe só, que prende | cabeça grossa em cunha, talão, ataque com 20 quadros presos | machado de rachar, não de guerra |

## Orçamento
Cheia: **16 860** de 18 000. Leve: **4 300** de 5 000. Por peça no `design.json`. O que sobrar vai para as mechas do contorno.

## Notas para o Modelador
**Essencial, nesta ordem:** bloco de velo com beirada de camurça; cabeça escura limpa sobre ele; cabeça do machado em dois metais; rolo das
mangas e antebraço grosso; barra ruiva com pregas; cunha.
**Pode simplificar:** dedos na leve, amarra da bota, fivela, camisa (só o que aparece).
**Não incluir:** capuz, chapéu, luva, armadura, sangue, lama, velo em bolinhas, cinto largo de chapa.
**Corpo:** se com os valores dados ele sair gordo de rosto, baixe `weight` até 0,62 e segure a largura nos alvos de ombro e tronco.
