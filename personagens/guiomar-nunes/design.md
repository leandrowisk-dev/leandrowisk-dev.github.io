# Guiomar Nunes, "a Tranca" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dela. Frente = -Y, esquerda dela = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção** a partir dos modelos prontos: o Modelador mede o corpo pronto e mantém as
folgas. Números de tela são calculados (18 por pixel a 64 px); o render confirma. Detalhe para máquina: `design.json`.

## Conceito visual
**"Fechado."** Um sino escuro pousado na soleira, sem pés à vista, com uma roda de madeira encostada ao corpo como porta. O véu claro diz que é viúva; as
mangas enroladas dizem que está a trabalhar. No meio, o molho de chaves das casas que esperam dono.

## 1. Silhueta e leitura
- **Forma base: sino.** Cabeça e ombros estreitos, quadril cheio, saia que abre até o chão e assenta nele. Nenhuma perna, nenhum pé.
- **Elemento marcante:** sino escuro de borda clara, **véu claro** atrás e **disco de madeira** à esquerda.
- **Proporção:** 1,60 m, ~7,1 cabeças. Larga embaixo (0,86 m na barra), redonda e firme no meio.
- **Assimetria:** tampa à esquerda; cutelo baixo à direita; chaves um pouco à direita do meio; véu mais comprido à direita.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Barra da saia, elipse | 48 × 32 px | 75 × 50 px | clarear a poeira da borda, nunca o pano todo |
| Tampa, Ø 480 | 26 × 21 px | 41 × 33 px | virar a face 10° para cima |
| Véu nas costas | 24 × 20 px | 37 × 31 px | alargar até 480 |
| Mangas claras | 2 manchas de ~8 × 6 px | 13 × 9 px | descer o rolo até o cotovelo |
| Lâmina do cutelo | 6 × 4 px, um lampejo | 10 × 6 px | inclinar mais o plano |
| Molho de chaves | 7 × 5 px, pontos | 11 × 8 px | polir mais os olhais |

**Valores** (luminância linear; chão 0,03 a 0,05): linho 0,45; véu 0,34; pele 0,30; poeira da barra 0,19; madeira 0,18; vestido **0,10**, crista 0,16,
fundo 0,03; ferro 0,16; couro 0,06.

### Uma pessoa escura contra um chão escuro
O tabaco previsto no grupo (#59453A) tem 0,07: some. O que resolve, por ordem de peso:
1. **Base #6C5445** (0,10), com **crista #866955** (0,16) nos ombros, no alto das pregas e no quadril. O fundo da prega continua escuro: é aí que ela é escura.
2. **Borda de poeira:** saia que arrasta apanha pó. Faixa de 70 na barra, #8C7560 (0,19), mais forte na aresta. Desenha a elipse inteira contra o chão.
3. **Quatro manchas claras que a cercam:** véu, duas mangas, tampa. Nenhuma encosta na outra.
4. Lã com rugosidade 0,93: a luz fria de trás pega na crista das pregas, sem brilho.

Teste em cinza, 64 px, sobre #2A2D38: a elipse da barra tem de fechar em volta.

### Por que não se confunde com os oito já desenhados, nem em cinza
| | Guiomar | Quem poderia confundir | O que separa |
|---|---|---|---|
| **Venâncio** | sino **curto e largo** (1,60 × 0,86), marrom quente, borda clara | saia e manto pretos até o chão, 1,72 × 0,74, frio | cabeça **clara** e corpo escuro × capuz e capa claros sobre saia preta; roda × cajado mais alto que ele; nenhuma luz própria |
| Constança e Maria | saia até o **chão**, escura, lisa na frente | barras a z 230 e 170, claras ou médias | sem pé, sem avental, sem saia de baixo |
| Catarina | mais alta, fechada, tudo escuro embaixo | X mostarda, pés à vista, barra em duas cores | sino × seixo |
| Domingos | escuro com braço claro | avental só na frente, calça, pernas | ele tem duas pernas e barriga à frente; ela é cônica |
| Maria (disco) | roda **colada ao corpo**, com tábuas à vista | disco claro na ponta de 2 m de cabo | distância do corpo |
| Lacaio | cabeça **clara**, disco **ao lado** | disco de junco **sobre** os ombros | posição do disco |

## 2. Corpo
- 55 anos, cheia: quadril largo, barriga firme, braço grosso e mole em cima, antebraço forte de encher caneca. Ombro mais estreito que o quadril. Postura direita.
- **Rosto simples:** cheio, bochecha que começa a cair, queixo erguido com papada, **boca fina e reta**, olho pequeno de quem conta. Nariz carnudo e reto, sem o
  dorso alto dos Gil. Assimetrias: sobrancelha direita mais alta (avaliando), pálpebra esquerda mais pesada, canto esquerdo da boca mais baixo.
- **Cabelo** grisalho: 18 à mostra na testa e nas têmporas, repartido ao meio. O resto está sob o véu.
- **Pele** de quem vive dentro de casa: menos sol que as outras. Mancha de idade na mão. Rugosidade 0,58 a 0,66.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | **Meias e sapatos** | 2 / 3; sola 5 | sapato fechado, cano 70. Só aparecem na corrida (a ponta) e na `death` | tira |
| 2 | **Camisa clara** | 1,5 / 14 na manga | gola fechada; manga até **60 acima do punho**, com três rugas; punho dobrado de 25 | cordão |
| 3 | **Vestido, corpo** | 3,5 / 7 | reto e cheio, sem marcar o busto; costura no ombro; um franzido curto acima do cinto | por cima da cabeça |
| 4 | **Rolos da manga** | rolo de 55 × 18 | a manga **do vestido**, escura, três voltas, acima do cotovelo. Ao contrário da Maria: ali o rolo é claro sobre pele, aqui é escuro sobre linho | o próprio aperto |
| 5 | **Vestido, saia** | 3,5 / 25 ou mais da perna | a peça principal; ver abaixo | franzido sob o cinto |
| 6 | **Cinto** | 30 × 3,5 | couro, em z 985, aperta 8; passador de couro onde pende a argola | nó atrás, sob o véu |
| 7 | **Argola com nove chaves** | Ø 90 | ver seção 5 | no cinto, em x -50 |
| 8 | **Véu de viúva** | 2 / 5 a 12 | ver abaixo | **duas voltas do próprio pano** na nuca, sem alfinete |

### A saia-sino (a peça principal)
- Do cinto (z 985) ao chão. **Largura:** quadril 540, joelho 720, **barra 860**; fundo na barra 740. Roda de ~2,6 m.
- **Barra em z 12 na frente e 10 atrás**, com beirada virada de 20: pesada, cai a prumo. Em pé, ela **não dobra no chão**: só pousa.
- **Quatorze pregas** largas, desiguais, que nascem no cinto e abrem. Fundo de 45 na barra, 12 no cinto. As da frente mais rasas, para a tampa ter onde encostar.
- **Avesso** #3E2F26 e parede na barra: o golpe e a morte mostram o lado de dentro.
- **Poeira** na borda: 70, em dente irregular, mais alta atrás. Nenhuma lama, nenhum rasgão, nenhum remendo: a roupa boa dela é o luto.

### O véu preso para trás
- Meio círculo de lã fina, cor de cinza quente. Borda dobrada na testa, reta, 30 acima da sobrancelha.
- As duas pontas da frente passam **por trás das orelhas** e enrolam-se uma na outra na nuca (rolo de 90 × 34). **Pescoço, orelhas e queixo livres.**
- Dali o pano abre e cai pelas costas até **z 1060**, 440 de largura, com cinco pregas; ponta direita 30 mais comprida.
- **Não vira hábito de freira nem capuz:** nada cobre o queixo, nada escurece o rosto, a testa mostra cabelo.

### Gola: não repetir a fresta
`cabeca_pano.Gola`, de linho, 16 acima do vestido: fundo de 45, entra até 30, pele escondida recuada 6, pesos da pele. A papada dobra sobre a gola: deixe 12
entre as duas com o queixo erguido. **Teste:** cabeça a 40° para cada lado e 25° para baixo, em cheia, leve e `_mixamo.fbx`.

## 4. Cutelo e tampa
### Cutelo
~0,6 kg (calculado). `s` = distância a partir do fim do cabo.
| Parte | Medida |
|---|---|
| **Total** | 340 |
| **Cabo** | s 0 a 130; duas talas de madeira, secção 32 × 24, três rebites Ø 6; fim um pouco mais largo |
| **Pescoço** | s 130 a 140 |
| **Lâmina** | s 140 a 340; **200 × 90**; costas de 4,5, fio de 1; nariz quadrado com canto de raio 10; barriga do fio com 5 de curva |
| **Furo** | Ø 12, no canto alto da ponta: de pendurar |
| **Fio claro** | faixa de 9, polida, com a borda ondulada de tanto afiar |

Corpo **batido**: marcas rasas de martelo de 14, 0,5 de fundo, mais escuras junto às costas. **Mão** direita em s 65. **Eixos:** +Z para a ponta, **fio em -Y local**.
Não vira espada curta nem machadinha: quadrado, de cozinha.

### Tampa de barril
~3,2 kg (calculado), castanho.
| Parte | Medida |
|---|---|
| **Disco** | Ø **480** × 25; cinco tábuas de largura desigual (70 a 115), frestas de 1,5 |
| **Borda** | chanfro de 40 nos dois lados, até **8**: é a beirada que entrava no sulco das aduelas |
| **Batoque** | furo de Ø 30 a 60 da borda, tapado com rolha de pau, 8 saliente: é o que diz "barril" |
| **Travessas** | duas, por dentro, 380 × 36 × 48, a 200 uma da outra, com cavilhas |
| **Pega** | barra Ø 28 entre as travessas, no centro, a **38** livres da tábua: cabem os nós dos dedos |
| **Uso** | três talhos novos na face, riscos de giz do fiado em quatro grupos, uma tábua mais clara, trocada |

**Osso próprio, `sec_tampa`:** origem na palma esquerda, +Z ao longo da pega, **face de fora em -Y local**, a 77 da palma. Sem mancha de vinho: vista de cima lê-se
como sangue. Sem aro, sem umbo, sem tinta: não é escudo.

## 5. Argola com as chaves
Argola de ferro Ø 90, vergalhão de 6. **Nove chaves**, de 150, 135, 120, 110, 100, 92, 80, 70 e 62. Três modelos em três tamanhos: olhal redondo, em losango e em rim;
palhetão com um, dois ou três cortes; haste Ø 7 a 10. Pendem em leque de 120 de largura e ~190 de altura. Quatro têm um **fio de linho** atado ao olhal, cada um com nó
diferente: é assim que sabe qual é qual. Olhais lustrosos, hastes escuras, ferrugem só no fundo.

## 6. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `tabaco` | #6C5445 | dominante: vestido, rolos | luto que trabalha |
| `veu` | #A89C88 | véu | viúva |
| `linho` | #BFB296 | camisa, fios das chaves | |
| `madeira` | #9C6B3F | tampa; cabo do cutelo em `madeira__cabo` | a porta |
| `ferro` | #6F7074 | cutelo; chaves em `ferro__chave` | as casas que esperam |
| `couro` | #5A3C28 | cinto, sapatos | |
| `pele` | #B58C74 | corpo | |
| `cabelo` | #7E766C | cabelo, sobrancelha | |
| `olhos` | #4A3F35 | olhos | |

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Lã tabaco | #6C5445 | #866955 | #3B2C24 | 0,93 | 0 | burel pisoado, fio de 1,6 quase fechado; mais liso na barriga e no quadril (0,86), onde encosta a tampa; avesso #3E2F26 | `pano`, com `caban` |
| Poeira da barra | #8C7560 | #A08A74 | — | 0,97 | 0 | dente irregular de 40 a 70; entra na trama, some no fundo da prega | `poeira` |
| Véu | #A89C88 | #BDB19C | #6E6454 | 0,90 | 0 | lã fina, fio de 0,9; dobra marcada no meio; borda da testa mais lisa | `linho`, fio menor |
| Linho | #BFB296 | #CFC3A8 | #8A7F66 | 0,91 | 0 | fio de 1,2; punho úmido #A89B80 | `linho`, com `hessian_230` |
| Madeira da tampa | #9C6B3F | #B58457 | #5F3E22 | 0,80; centro 0,62 | 0 | veio ao comprido de cada tábua, tom muda ±6% entre elas; fresta #3A2616; talho novo #C49A6A; giz #B9B2A2 | `madeira`, por tábua |
| Interior da tampa | #7E5531 | #946A42 | #4A3019 | 0,84; pega **0,42** | 0 | mais escuro, manchado de anos de barril | `madeira` |
| Cabo do cutelo | #6E4B30 | #8A6342 | #432C1B | 0,50 | 0 | engordurado da mão; rebite em ferro | `madeira` |
| Ferro batido | #6F7074 | #8B8C90 | #47484C | 0,46 | 0,92 | martelado de 14 × 0,5; escurece para as costas | `metal(martelo)` |
| Fio | #C2C4C7 | — | — | **0,18** | 1,0 | riscos finos, cruzados ao fio | `metal(riscos)` |
| Ferro das chaves | #5C5C5F | #8F9092 | #3B3A3B | 0,52; olhal **0,28** | 0,90 | forjado liso; ferrugem #6B4A36 no fundo, 0,85, metal 0 | `aco` |
| Couro | #5A3C28 | #7C5839 | #332115 | 0,56; quina 0,40 | 0 | marca funda onde pesa a argola | `couro`, com `fabric_leather_02` |
| Pele | #B58C74 | #C69E87 | #936250 | 0,62 | 0 | rugas de testa, boca e pescoço; mancha #98705A; mão #AC7862 | `pele_base`, `mao`, `rosto` |
| Cabelo | #7E766C | #A39B90 | #4A443D | 0,70 | 0 | risca ao meio, um fio em três escuro | `cabelo` |

- **O contraste dela é pano fosco contra ferro que reflete.** O cutelo e as chaves são os únicos brilhos; a tampa, a única madeira grande do grupo.
- Lã escura e lisa vira plástico no render. O que a salva é o fundo da prega na cor e o fio visível a 30%.

## 7. Pose parada
Direita, de frente, **queixo erguido 6°**. Pés a 240, escondidos; joelhos a 4°. **A tampa encostada ao lado esquerdo do corpo**, face para a frente-esquerda e um pouco
para cima, com a borda de baixo rente à saia. O cutelo baixo, à direita, afastado da saia, lâmina para a frente com o plano a 30° e o fio para baixo e para
fora. Cotovelo direito aberto. Entre a tampa e o cutelo, as chaves à vista.

| Ponto | Posição | Conta |
|---|---|---|
| Ombros | (±168, 0, 1276) | estimado |
| Palma esquerda (pega) | (215, -300, 955) | a ~442 do ombro: 81% do alcance de 545 |
| Centro da face da tampa | (253, -358, 987) | normal (0,50; -0,76; 0,42) |
| Borda da tampa | alto (198, -274, 1205), baixo (308, -442, 769) | 40 ou mais do corpo |
| Palma direita (s 65) | (-265, -235, 935) | a ~425 do ombro: 78% |
| Ponta do cutelo (s 340) | (-196, -482, 1034) | direção (0,25; -0,90; 0,36) |

Ocupa **0,88 m** de lado (tampa e cotovelo) e 0,86 de fundo.

## 8. Ações
30 quadros por segundo. Largura em `walk-loop` e `run-loop`: ~0,90 m (teto 1,1).
| Ação | Quadros | Corpo | Tampa e cutelo |
|---|---|---|---|
| `idle-loop` | 108 | quase imóvel: respira fundo, a saia mexe 6 na barra; no ~50 os olhos, e só depois a cabeça, vão para a direita e voltam | a tampa sobe 8 com a respiração; o cutelo gira 10° no punho, uma vez |
| `walk-loop` | 26 | desliza: passo de **300**, cabeça nivelada, quadril baixo | como parada; as chaves batem a cada passo |
| `run-loop` | 16 | passo miúdo e depressa, de **500**; tronco 8° à frente; ponta do sapato aparece | tampa colada ao peito, 60 mais alta; cutelo para baixo, longe da saia |
| `attack` | 54 | ver abaixo | |
| `hit` | 18 | **defesa:** em 3 quadros a tampa sobe e fecha até a boca, com os olhos por cima da borda; o tranco vem no 5, ela afunda 30 nos joelhos e recua 40 sem dar passo; a saia dá a volta; baixa a tampa e o queixo volta a subir | borda de cima em z 1420; o cutelo fica atrás |
| `alert` | 78 | ouviu bater: a cabeça vira para a direita (1–12) e espera. Encosta o cutelo à coxa; dois dedos correm o molho, chave a chave (20–44), e param numa. **Não abre:** o queixo sobe e a tampa bate de volta no corpo (56) | a tampa afasta 60 e fecha |
| `death` | 80 | ver abaixo | |

### `attack`: empurra com a porta, corta por cima dela

> **O que vale agora:** `attack` e `alert` são de combate e foram refeitos. Tempos e quadros finais em `animacao.md`; os abaixo são o plano inicial.
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–8 | peso no pé de trás, tronco abre 25° para a direita; a tampa recolhe ao peito; o cutelo sobe por fora até atrás do ombro | esquerda (120, -230, 1030); direita **(-400, 300, 1400)**; ponta (-496, 424, 1625) |
| 9–10 | segura | |
| 11–13 | passo de 240 com o pé esquerdo, sob a saia; **empurra com a tampa e o corpo todo**. Choque no **13** | esquerda (80, -800, 1090); face da tampa a **~0,88 m**, de chapa |
| 14–17 | a tampa desce e abre para a esquerda, deitando a face para cima: a porta entreabre | esquerda (225, -470, 850); borda de cima em z ~1075 |
| 18–20 | o tronco gira 45° para a esquerda e o cutelo vem **de trás, em arco largo, por cima da borda**. Acerto no **20**, à altura do pescoço | direita (-60, -780, 1190); ponta **(64, -1023, 1157)**, 80 acima da tampa |
| 21–25 | a lâmina segue e sai pela esquerda, sempre acima da tampa | direita (120, -640, 1160); ponta (381, -722, 1146) |
| 26–54 | **volta para a soleira:** recolhe o pé, o cutelo passa baixo pela frente até a direita, e a tampa fecha contra o corpo por último (46), com um tranco pequeno; 8 quadros quase parados | volta ao lugar de partida |

Empurrão, sem dano, de 12 a 14; dano de 19 a 21. Cancelável do 40. A ponta do cutelo anda **~2,3 m** em arco horizontal alto; a varrida da Maria é baixa, com um disco
na ponta, e não tem o choque antes. Os pés acabam onde começaram: ela não avança.

### `death`: fecha a porta por cima do chão
| Quadros | O que acontece |
|---|---|
| 1–8 | o golpe bate na tampa e empurra-a meio palmo; a tampa desce |
| 9–20 | dobra os joelhos sem se curvar, a prumo: direito no 17, esquerdo no 20. A saia abre em roda no chão, Ø ~950, e assenta até o 26 |
| 12–26 | baixa o cutelo como quem o pousa na mesa: a ponta toca no 22, desliza, para no 26, à direita, a 300 dela |
| 21–34 | põe a tampa **de pé no chão** à sua frente (24), as duas mãos na borda, o queixo erguido: a porta ainda está fechada |
| 35–40 | segura |
| 41–53 | o pé da tampa escorrega; ela cai de chapa para a frente (50) e Guiomar vai com ela, devagar: antebraços, peito no 53 |
| 54–60 | a face esquerda deita no antebraço, **sobre a tampa**, como quem adormece à mesa; o véu escorrega para a esquerda e cobre o ombro |
| 52–68 | a anca desce; as pernas estendem para trás, uma de cada vez, por dentro da saia; as chaves abrem em leque à direita (64) |
| 69–80 | a saia murcha sobre as pernas até o 71, com as solas à vista; **tudo parado** do 73 em diante |

**Repouso:** deitada de frente, cabeça e peito sobre a roda de madeira, que aparece à volta dela como uma mesa. Ponto mais alto, as costas, em z **até 430** (estimado).
A 52°: disco claro, véu claro em cima, sino escuro comprido atrás com a borda de poeira, duas solas. A Maria também cai de frente, mas esticada no chão com a pá ao
lado; esta é a única **sobre** alguma coisa. Sem sangue. Ocupa 1,85 × 1,0 m; com o cutelo, até 1,85 × 1,3.

**A tampa tem de se ler a 52°** (condição do Diretor): madeira à vista em pelo menos um terço do disco, com 90 ou mais de borda livre do lado da frente e do lado direito da
cabeça. A cabeça pousa 60 atrás do centro; o véu cai só para a esquerda; os antebraços ficam para dentro da borda. Se no render o disco não aparecer, avance a tampa mais 60.

## 9. Ossos extras e encaixes
**Doze** além dos 52, o teto:
- `sec_arma` (mão direita); `sec_tampa` (**mão esquerda**: solta-se dela no fim da `death` e abre no `attack` sem torcer o punho); `sec_veu` (filho de `Neck`, a
  queda; o alto é 100% `Head`); `sec_chaves` (filho de `Hips`, na argola, só para fora);
- **saia, uma coluna por perna, na frente e atrás:** `sec_saia_FE1`, `FD1`, `TE1`, `TD1` (pivô em z 760) e `FE2`, `FD2`, `TE2`, `TD2` (z 440, filhos dos primeiros).
  Mesma função de pesos da Catarina; mistura de 180 no meio da frente e das costas, 200 dos lados.

**Como ela anda e corre sem a perna furar o pano:**
| | Andar | Correr |
|---|---|---|
| Passo | **300**: a ponta do pé chega a 330 do eixo; a barra está a 370. Não toca | **500**: a ponta chega a 430 e empurra 60 da barra: `FE2` e `FD2` abrem 8° a 10° |
| Coxa à frente | até 12° | até 22° |
| Joelho atrás | até 25° | até 40°, senão o calcanhar ergue a barra |
| Pé | sobe até 30, rente ao chão | até 50 |
| Barra | atrasa 3 quadros; **fica entre z 5 e 25** | entre z 10 e 90 na frente; atrás arrasta |
| Quadril | sobe e desce 8 | 15 |

- **Anime as pernas primeiro para dentro desses limites**, depois calcule a saia com `comum/saia.py` (`ciclo`, duas voltas ou mais). Se um joelho furar, encurte o passo, não
  alargue o pano. Meta: perna fora **0** nos ciclos, barra no chão até 5.
- **Para o jogo: velocidade própria, 0,7 m/s a andar e 1,9 m/s a correr** (aprovada pelo Diretor). É de propósito: ela não persegue ninguém. Não a mova à velocidade
  dos outros: os pés deslizam e a perna fura o pano.
- Os pontos da barra em pé estão a menos de 15 do chão, onde o `saia.py` já liga o atrito: em `idle`, `walk` e `run`, baixe `atrito` para ~15, senão a barra cola e
  dá saltos.

**Como o pano deita na `death`:**
- **Joelhos (9 a 26):** 440 de saia ficam a mais. Não encurte tudo por escala: os `1` abrem para fora 25° a 35° e os `2` deitam quase na horizontal, em roda. Escala só até 0,6.
- **Deitada (52 a 71):** as da frente ficam presas por baixo, até 10 dentro do chão; as de trás cobrem as pernas e **murcham** entre elas. A barra para na altura do
  tornozelo e deixa ver as solas. Dos lados, o pano que sobra faz uma aba de 100 a 150 no chão: é o que mantém o sino reconhecível deitado.
- Barra sem movimento do 71 em diante. Perna fora 0 em repouso e até 25 em trânsito; pano no chão até 10.

**Encaixes para troca:** cabeça (véu), peito, braços, pernas, pés, arma (cutelo) e, a mais, **mão esquerda** (tampa). Ver `design.json`.

## 10. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` | Novo |
|---|---|---|
| Corpo, cabeça, mãos | `corpo.Corpo`, `cabeca`, `olhos`, `mao_antebraco` | alvos e rosto; pescoço, orelha e papada à vista |
| Vestido, corpo e mangas | `roupa.casca_pano`, `manga`, `rolo_manga` | cheio; rolo escuro sobre linho |
| Camisa: gola e mangas | `cabeca_pano.Gola`, `roupa.manga` | manga com três rugas até perto do punho |
| **Saia-sino** | `roupa.Saia`, `malha_saia`, `beirada_virada` | até o chão, 14 pregas |
| Pesos da saia por perna | os da Catarina | — |
| Pano nas ações | `saia.Saia` | atrito menor nos ciclos; joelhos com a saia em roda |
| **Véu** | `cabeca_pano.justo` para a cabeça; `panos.queda` para as costas, feita para o lenço da Constança | rolo na nuca com as duas pontas |
| Cinto | `roupa.cinto` | passador da argola |
| **Cutelo** | `estudio/props_base.py`; ferro batido e fio do martelo do Domingos | peça nova |
| **Tampa** | `estudio/props_base.py` | peça nova; tábuas, batoque, pega |
| **Chaves** | — | peça nova: três modelos em três tamanhos |
| Pintura | `pano`, `linho`, `poeira`, `aco`, `madeira`, `couro`, `cabelo` | riscos de giz |
| Forro, atlas, exportação | `avesso`, `atlas`, `montar`, `gerar` | — |

Não servem aqui: avental, lenço de nó, saia de baixo, remendo, corda.

## 11. Onde cada detalhe é feito
Só está no design o que alguém vai fazer. Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Pregas da saia, véu com cinco pregas e rolo, rolos da manga, disco com chanfro, travessas e pega | malha | malha simples; 10 pregas; 3 pregas no véu |
| Nove chaves na argola | malha, olhal furado | cinco chaves, com olhal furado só nas três maiores |
| Lâmina com nariz quadrado, furo, rebites | malha; rebites em relevo | malha; furo na cor |
| Frestas das tábuas, batoque, talhos | malha rasa e relevo | relevo e cor |
| Giz, fios das chaves, poeira, martelado, rugas do rosto | cor, relevo e rugosidade; fios em malha | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Redonda e firme, queixo erguido, tampa junto ao corpo | sino de 0,86 m, queixo a 6°, roda encostada à esquerda | baralho de formas: só ela não tem pés |
| Vestido escuro até o chão, véu preso para trás, mangas arregaçadas | tabaco com borda de poeira; véu com o pescoço livre; rolo escuro sobre linho | luto em burel; véu de viúva |
| Argola de chaves | nove, em três modelos, quatro com fio | chaves de ferro do séc. XIV, 69 a 145 |
| Empurra, bate por cima da borda, volta para a soleira | choque no 13, corte no 20 por cima da tampa, pés de volta ao lugar | broquel seguro no punho |

## Orçamento
Cheia: **17 600** de 18 000. Leve: **4 660** de 5 000. Por peça no `design.json`. O que sobrar vai para as pregas da barra.

## Notas para o Modelador
**Essencial, nesta ordem:** sino até o chão com borda clara; véu claro com pescoço livre; tampa que se lê como tampa (tábuas, chanfro, batoque); mangas claras; molho de
chaves; cutelo quadrado com fio.
**Pode simplificar:** pernas, meias e sapatos (só `death` e ponta na corrida), nó do cinto, talas do cabo na leve.
**Não incluir:** avental, touca de freira, pano no queixo, preto puro, cruz, terço, corda, barra rasgada, bolsa, aro de ferro na tampa, vinho, sangue, osso.
**Corpo:** as prontas saíram magras. Quero barriga e quadril cheios **antes** de vestir: quadril de 480 ou mais. Se faltar, some `measure-hips-circ` e `measure-waist-circ`.
**T-pose:** a tampa fica em pé na mão esquerda, face para a frente, de z ~1035 a ~1515: não muda a altura. O cutelo fica deitado ao longo de Y.

## Histórico de correções
- 2026-12-23 — Aprovado pelo Diretor. Velocidade própria anotada para o jogo; leitura da tampa sob a cabeça na `death` medida e obrigatória.
