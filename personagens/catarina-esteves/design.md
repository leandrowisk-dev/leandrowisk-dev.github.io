# Catarina Esteves, "a Rã" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dela. Frente = -Y, esquerda dela = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção** a partir dos modelos prontos: o Modelador mede o corpo pronto e mantém as
folgas. Números de tela são calculados (18 por pixel a 64 px); o render confirma. Detalhe para máquina: `design.json`.

## Conceito visual
**"Uma pedra no meio do rio."** Baixa, larga, de pés chatos, com a barra da saia escura de água que não seca. O manto mostarda faz um X no
peito e outro nas costas: foi a Maria que o atou, porque ela já não sente frio. O rio passa; ela fica.

## 1. Silhueta e leitura
- **Forma base: seixo.** Um bloco baixo e arredondado, quase tão largo (0,80 m, com os cotovelos) quanto alto. Sem pescoço à vista, sem cintura.
- **Elemento marcante:** **X mostarda** nas costas e no peito, sobre vestido cinza-bege, com uma faixa escura embaixo.
- **Proporção:** 1,50 m, ~6,9 cabeças, a mais baixa do grupo. Membro curto e grosso, mão e pé grandes para a altura.
- **Assimetria:** batedor baixo à direita; cordel de nós à esquerda; remendo no joelho direito; pontas do manto e do lenço desiguais.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| X mostarda, de ombro a ombro | 23 × 15 px | 36 × 23 px | estreitar o cruzamento até 115, para abrir os quatro triângulos; nunca mudar a cor |
| Faixa molhada na barra | 35 × 7 px | 55 × 11 px | subir a linha da água 40 |
| Fio claro da saia de baixo | 1 a 2 px | 2 px | mostrar 35 em vez de 25 |
| Pá do batedor | 18 × 7 px | 28 × 11 px | girar a face para cima |
| Cabeça com nó no alto | 10 px, com duas pontas de 3 | 16 px | pontas 15 mais compridas |
| Cordel de nós | não se vê | um fio de 1 px | é detalhe de perto: não engrossar |

**Valores** (luminância linear; chão 0,03 a 0,05): linho 0,43; madeira lavada 0,36; pele 0,31; mostarda 0,28; vestido 0,18; couro 0,12; barra molhada
**0,04**; cabelo 0,03.

**A barra molhada tem o valor do chão.** Para ela não parecer cortada na canela, há três defesas: um fio claro de linho **logo abaixo** da barra; sapatos
médios, não pretos; e o brilho baixo de lã encharcada na crista das dobras (0,08), que pega a luz fria de trás. Teste em cinza, com a barra sobre #2A2D38.

### Por que não se confunde com os oito já desenhados, nem em cinza
| | Catarina | Quem poderia confundir | O que separa |
|---|---|---|---|
| Altura e largura | 52 × 45 px, quase quadrada | Estêvão: quadrado | ele tem pernas abertas e massa **clara** em cima; ela tem saia fechada e massa **escura** embaixo |
| Costas | **X claro sobre médio** | Domingos: Y escuro sobre claro; Pero: lombo liso | valor invertido, e o X tem quatro pontas |
| Barra | escura, com fio claro | Constança: clara; Maria: média, sob avental; Venâncio: escura até o chão | só a dela muda de cor na canela |
| Cabeça | pequena, clara, **nó em cima** | Maria: nó na nuca; Constança e Martim: palha; Pero: touca com fita | duas pontas curtas apontadas para cima |
| Ferramenta | tábua curta e grossa, a duas mãos, à direita | Maria: disco a 2 m; Domingos: dois ferros curtos | uma só, larga, clara, junto ao joelho |
| Lacaio | mancha clara estreita em X | disco claro de junco nos ombros | quente e aberta em quatro; o disco dele é fechado |

## 2. Corpo
- 35 anos, robusta: ombro largo, costas grossas de torcer lençol, antebraço forte, coxa e panturrilha cheias. Busto discreto sob três panos.
- **Rosto simples:** redondo, **boca larga** e nariz curto de ponta para cima; olhos grandes, um pouco afastados. É o que resta da alcunha: nada de caricatura.
  Assimetrias: canto direito da boca mais alto, pálpebra esquerda mais baixa, sobrancelha direita mais reta.
- **O frio que ela não sente:** pele um pouco mais apagada que a da Maria, lábio sem cor. **Mãos e antebraços vermelhos de água gelada**, nó dos dedos
  rachado. Nunca azul nem esverdeado.
- **Cabelo** castanho-escuro: 15 à mostra na nuca e uma mecha molhada na têmpora esquerda. O resto é volume do lenço.
- Pele com rugosidade 0,58 a 0,66. Ela é a molhada do grupo, mas quem brilha é a lã, não a pele.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | **Meias e saia de baixo** | 2 / 3 | da saia, só a barra: 25 à vista (z 125 a 150) e 80 escondidos | presa por dentro do vestido |
| 2 | **Sapatos largos** | sola 6, corpo 2,5 / 5 | cano 70; bico de **112 de largura**, chato; couro empapado, mais escuro até 30 do chão | tira com nó por fora |
| 3 | **Vestido, corpo** | 3 / 8 | reto; manga larga **cortada** acima do cotovelo, boca de 190 com beirada virada de 12. Cortou-a porque molhava | por cima da cabeça |
| 4 | **Vestido, saia** | 3 / 20 ou mais da perna | ver abaixo | franzido sob a faixa |
| 5 | **Remendo** | 2 | joelho direito, 150 × 120, lã mais escura, ponto em cruz: é onde ajoelha na pedra | costura |
| 6 | **Manto cruzado** | 4 / 4 a 10 | ver abaixo | nó atrás |
| 7 | **Faixa de cintura** | 2 | 45 de largura, linho, duas voltas em z 905 | nó escondido sob o manto |
| 8 | **Cordel de sete nós** | Ø 4 | pende da faixa em x +125 | laçada |
| 9 | **Lenço com nó no alto** | 2 / 5 | ver abaixo | o nó |

### O manto cruzado (a peça principal)
Um pano só, comprido e estreito, dobrado em faixa. **O caminho dele faz os dois X:**
1. o meio do pano assenta nos rins, em z 965;
2. as duas pontas vêm para a frente **por baixo dos braços**, com 110 de largura, centro em z 985: 60 ou mais abaixo da axila;
3. sobem e **cruzam no peito** em z 1085, a esquerda por cima, com 130;
4. passam por cima dos ombros, onde **abrem até 230** e cobrem o ombro como manto;
5. descem e **cruzam nas costas** em z 1090, a direita por cima, com 130;
6. enfiam sob o próprio pano nos rins e **atam ali**, em z 955. Sobram duas pontas de 250 e 200, que caem sobre a saia.

- Duas dobras compridas em cada faixa, que nascem apertadas no cruzamento e morrem no ombro. Vale 14 de fundo. Beirada virada de 12.
- **Nó** de três voltas, 66 × 46 × 36: o mesmo que a Maria dá no lenço dela. Foi ela que o atou.
- No busto o pano faz **ponte**; não marca nem levanta. O cruzamento fica acima da linha do busto.
- Pesos copiados do vestido no ponto em que assenta (`avental.pesos_de`). Sobre o ombro, no máximo 30% de `Arm`: com o braço baixo a faixa não pode abrir vão.
- Nos quatro triângulos entre as faixas o vestido **tem de aparecer**: 90 ou mais no lado menor. Sem eles o X vira colete.

### A saia molhada
- Da faixa (z 905) à barra (z 150): 520 de largura no quadril, 600 no joelho, **640 na barra**, 470 de fundo. Dez pregas, só as que o franzido pede.
- **Linha da água** entre z 340 e 380, ondulada, mais alta atrás. Abaixo dela a lã está encharcada: as dez pregas **juntam-se em sete tubos grossos** que caem a
  prumo, sem voar. Acima, lã seca e fosca. Na passagem, 40 de degradê e um risco claro de água que secou.
- A barra não é reta: 15 mais baixa atrás, onde pesa.

### O lenço
- Vem da nuca para a frente, cobre as orelhas até meio e amarra **no alto da testa**: nó de 58 × 40 × 36 em (0, -92, 1455).
- **Duas pontas curtas e tesas**, 62 e 50, que apontam para cima e para fora a ~40°. De cima parecem dois olhos de rã: brincadeira da vila, não fantasia.
- Três rugas saem do nó para trás e morrem acima da orelha.

### Gola: não repetir a fresta
`cabeca_pano.Gola`, de linho, 14 acima do vestido: fundo de 45, entra até 30, pele escondida recuada 6, pesos da pele. Pescoço curto: deixe 15 ou mais entre a
gola e o lenço na nuca. **Teste:** cabeça a 40° para cada lado e 25° para baixo, em cheia, leve e `_mixamo.fbx`.

## 4. Batedor de roupa
Uma tábua só, de amieiro, gasta e clareada de água. ~0,9 kg (calculado). `s` = distância a partir do pé do cabo.
| Parte | Medida |
|---|---|
| **Total** | 600 |
| **Cabo** | s 0 a 270; Ø 34 na pega, 38 no pé, que é arredondado |
| **Ombro** | s 240 a 285: abre do cabo para a pá em curva, sem degrau |
| **Pá** | s 270 a 600; 118 junto ao cabo, **130** na ponta; 30 no meio, 20 na borda; cantos de raio 25 |
| **Face de bater** | lisa, 3 abaulada; polida no centro |
| **Costas da pá** | nervura baixa de 40 × 6, que continua o cabo |
| **Uso** | veio levantado, uma racha de 80 na ponta, quatro mossas na borda, cabo escuro de mão |

**Mãos** (centro da palma): esquerda no pé do cabo, **s 70**; direita junto à pá, **s 195**. É a direita que leva `sec_arma`. As mãos não correm no cabo.
**Eixos:** origem na palma direita, +Z para a pá, **face de bater em -Y local**. **Não vira remo nem espada:** curto, grosso, sem ponta, sem fio.

## 5. Cordel de sete nós
Fio de linho de Ø 4 e **380** de comprido, com sete nós de tamanho diferente (Ø, de cima para baixo): 11, 16, 9, 20, 13, 10, 18; espaços desiguais, de 32 a 58. O
de 20 é o mais gasto e mais escuro: é o que ela mais aperta. Ponta desfiada em três fios. Fica por fora da saia, à esquerda, longe do batedor.

## 6. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `mostarda` | #B5873C | acento e marca: manto | o cuidado da Maria |
| `aveia` | #8A7256 | dominante: vestido | |
| `molhada` | #453930 | barra encharcada | o rio que ela já não sente |
| `linho` | #BBAE92 | lenço, gola, faixa, cordel, saia de baixo | o que ela lava |
| `madeira` | #B3A083 | batedor | madeira lavada |
| `couro` | #80593A | sapatos | |
| `pele` | #B98E76 | corpo | |
| `cabelo` | #3E2C20 | cabelo, sobrancelha | |
| `olhos` | #5C5138 | olhos | |

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Lã do manto | #B5873C | #C99C52 | #73511F | 0,96 | 0 | sarja grossa de 2,4, feltrada; borda com pelo curto; desbotada nos ombros; avesso #5F431B | `pano`, com `caban`, fio maior |
| Lã do vestido | #8A7256 | #A18869 | #544431 | 0,95 | 0 | trama aberta de 2; respingos secos, mais claros, na barriga; avesso #41352A | `la_aberta` |
| **Lã encharcada** | #453930 | #5E4C3E | #2B221C | **0,50**; crista **0,38** | 0 | o mesmo fio, achatado e colado; relevo 40% mais fraco; brilho largo, nunca espelho | `la_aberta`, máscara **nova** |
| Risco de água seca | #9C8769 | — | — | 0,97 | 0 | linha de 6 a 10, falhada, no topo da barra | na mesma máscara |
| Remendo | #6F5B45 | #857058 | #42362A | 0,95 | 0 | joelho puído, ponto cru | `la_aberta`, `cruz` |
| Linho | #BBAE92 | #CCC0A6 | #877C63 | 0,91 | 0 | fio de 1,2; lenço úmido na testa #A39678, 0,75 | `linho`, com `hessian_230` |
| Cordel | #BBAE92 | #CFC4A9 | #80745B | 0,88; nó de 20: 0,62 | 0 | torcido de duas pernas; nó gasto #8D7D60 | `linho` |
| Madeira lavada | #B3A083 | #C8B798 | #7C6B52 | 0,82; centro da face **0,55** | 0 | veio **levantado** 0,8, acinzentado; mossas; cabo #927A5A, 0,42 | `madeira`, parâmetros novos |
| Couro empapado | #80593A | #9C7450 | #4B321F | 0,58; faixa molhada **0,36** | 0 | incha na costura; faixa de baixo #553A26 | `couro`, com `fabric_leather_02` |
| Pele | #B98E76 | #C99F88 | #97664F | 0,60 | 0 | mão e antebraço #B4735C; nó dos dedos #A85F4C, rachado; lábio #A8796A | `pele_base`, `mao`, `rosto` |
| Cabelo | #3E2C20 | #5C4433 | #211610 | 0,68; mecha molhada 0,40 | 0 | fio ao longo da mecha | `cabelo` |

- **Sem metal.** O material que só ela tem é a **lã encharcada**. Se o escuro parecer tinta, falta o contraste de brilho com a lã seca, não mais preto.
- A mostarda não pode ir para o amarelo da palha (#CBA75C, 0,41) nem para a côdea da Maria. A luz quente do render empurra ~3° para o vermelho: no render,
  matiz de 34 a 40.
- A barra saiu do #3A2F28 previsto no grupo para **#453930**, por causa do chão.

## 7. Pose parada
Pés chatos a 460, pontas 25° para fora, joelhos a 14°, peso no meio. Tronco 10° à frente e 12° virado para a direita; queixo nivelado, olhando por cima do
ombro esquerdo para a frente. **Batedor baixo, junto à anca direita, já do lado de onde vai sair.** Cotovelo direito para fora e para trás; o esquerdo, solto à
frente da barriga. Não é guarda de luta: é quem levantou os olhos da pedra.

| Ponto | Posição | Conta |
|---|---|---|
| Ombros, na pose | direito (-168, -19, 1180), esquerdo (168, -91, 1180) | calculado |
| Palma esquerda (s 70) | (-70, -250, 900) | a ~400 do ombro; alcance estimado de 510 |
| Palma direita (s 195) | (-148, -333, 848) | a ~457 do ombro: 90% do alcance |
| Pé do cabo (s 0) | (-27, -204, 929) | 15 ou mais do vestido |
| Centro da pá (s 435) | (-296, -491, 747) | |
| Ponta da pá (s 600) | (-399, -600, 677) | |

Ocupa **0,80 m** de lado e 0,75 de fundo. Se a direita não alcançar, aproxime as duas mãos 30 do corpo e baixe a barriga do vestido, não estique o cotovelo.

## 8. Ações
30 quadros por segundo. Largura em `walk-loop` e `run-loop`: ~0,85 m (teto 1,1).
| Ação | Quadros | Corpo | O batedor |
|---|---|---|---|
| `idle-loop` | 96 | balança de um pé ao outro, 14 para cada lado, como quem está em corrente; no ~55 olha para baixo, para o cordel, e volta | a pá sobe e desce 15, dois quadros atrás |
| `walk-loop` | 28 | bamboleio curto, pés chatos, pontas para fora; passo de **340**; a barra pesada bate e volta | mesma pega, 20 mais alta |
| `run-loop` | 18 | corre baixa, passo de **620**, cotovelos abertos; a esquerda larga o cabo e balança | só na direita: palma (-290, -150, 800), pá para a frente e para baixo |
| `attack` | 40 | ver [animacao.md](animacao.md) | |
| `hit` | 18 | os pés não saem do lugar: o tronco vai para trás e volta, como pedra que leva água; as pontas do manto chegam 3 quadros depois | sobe de chapa e apara, face para fora |
| `alert` | 36 | susto até o 5; **pose forte no 13**: palma esquerda aberta para o inimigo e a pá erguida acima do ombro direito; segura até o 23; volta | a esquerda larga o cabo |
| `death` | 68 | ver [animacao.md](animacao.md) | |

### `attack`: bate roupa na pedra, duas vezes
> Primeira ideia, trocada em 2026-12-24 por um golpe só, de combate, e uma queda nova. Vale o que está no [animacao.md](animacao.md).
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–9 | torce o corpo 40° para a direita, peso no pé direito; a pá recua, baixa, atrás da anca | esquerda (-190, -60, 880); direita (-284, 15, 845); ponta (-588, 258, 732) |
| 10–11 | segura | |
| 12–14 | passo de 300 com o pé esquerdo, joelhos a 40°; destorce e **varre por baixo**, da direita para a esquerda. Primeiro acerto no **14**, na altura do joelho | esquerda (-70, -520, 700); direita (-101, -632, 655); centro da pá (-161, -848, 569) |
| 15–18 | a pá passa e sai pela esquerda, subindo | esquerda (60, -470, 760); ponta (510, -735, 840) |
| 19–23 | **o pano sai da água:** o batedor sobe pela esquerda e passa por cima, sem parar; o corpo estica | esquerda (90, -470, 1290); direita (134, -414, 1392); ponta **(275, -231, 1725)** no 22, a 50 ou mais da cabeça |
| 24–26 | **bate de chapa**, para baixo: o tronco dobra 35° da anca, os braços vão juntos. Segundo acerto no **26**, com a face deitada | esquerda (-20, -545, 725); direita (-26, -666, 695); centro da pá (-38, -899, 637) |
| 27–30 | salta 50 e pousa: um tranco nos ombros, a barra molhada chega e bate nas canelas | |
| 31–56 | arrasta a pá de volta para a direita, baixa; recolhe o pé; destorce até a parada, desacelerando nos 8 últimos | volta ao lugar de partida |

Dano de 13 a 15 e de 25 a 27. Cancelável do 44. A ponta da pá anda ~2,3 m na varrida e ~1,8 m na volta por cima: um **laço inteiro**, visto a 52°.
O golpe de cima do Estêvão é uma linha; o dela é um círculo que acaba em estalo. A pá nunca passa na frente do rosto.

### `death`: boia
> Primeira ideia, trocada em 2026-12-24 por um golpe só, de combate, e uma queda nova. Vale o que está no [animacao.md](animacao.md).
| Quadros | O que acontece |
|---|---|
| 1–7 | leva o golpe nas pernas, onde ela costuma bater; os braços abrem para se equilibrar |
| 5–15 | o batedor escapa para a **direita** e cai de chapa no 15: um estalo só, como na pedra. Quica 40, para no 21 |
| 8–23 | dois passos curtos para trás, com os braços abertos, como em pedra com limo |
| 24–33 | o pé esquerdo escorrega para a frente: senta (30) e as costas descem (33–36), sem bater de seco |
| 37–38 | a cabeça pousa e rola 20° para a esquerda; a barra molhada bate no chão 2 quadros depois |
| 38–48 | os braços abrem para os lados, palma para cima, a direita mais alta; o cordel deita no chão, esticado, com os nós à vista junto da mão esquerda |
| 46–60 | a respiração sai; os joelhos caem para fora e as pernas alongam, abertas |
| 61–74 | a saia afunda entre as pernas até o 64; **tudo parado** do 66 em diante |

**Repouso:** de costas, braços e pernas abertos, como quem boia. Ponto mais alto, o peito, em z **até 330** (estimado). A 52° é uma estrela larga com o **X
mostarda no meio**, virado para cima: é a única do grupo que acaba aberta. Domingos também acaba de costas, mas estreito, de pernas juntas e coberto de couro
escuro. Sem sangue. Ocupa 1,55 × 1,35 m; com o batedor, até 1,55 × 1,7.

## 9. Ossos extras e encaixes
**Doze** além dos 52, o teto:
- `sec_arma` (mão direita); `sec_lenco` (filho de `Head`, as duas pontas curtas, até 12°); `sec_manto` (filho de `Hips`, as duas pontas do nó);
  `sec_cordel` (filho de `Hips`, na faixa: rígido em pé, abre só para fora; na morte, animado);
- **saia, uma coluna por perna, na frente e atrás:** `sec_saia_FE1`, `FD1`, `TE1`, `TD1` (pivô em z 700) e `FE2`, `FD2`, `TE2`, `TD2` (z 420, filhos dos primeiros).

**Por que uma coluna por perna, na frente e atrás, e não frente/lados/trás como na Constança e na Maria:** ali um painel da frente serve às duas coxas, e foi assim que o
Estêvão furou o pano. Com os pés a 460 e a morte de pernas abertas, cada perna precisa da sua frente e do seu fundo.
- `comum/saia.py` serve como está: `cima` = os quatro com 1, `baixo` = os quatro com 2. Ele tira o número e lê E ou D no fim do nome. Os de baixo aceitam
  giro, posição e **escala** (0,3 a 1,3).
- A função de pesos é **nova**: `cabeca_pano.pesos_saia` conhece F/E/D/T. Peça uma irmã por quadrante, com mistura de 140 no meio da frente e das costas e 160 dos
  lados. A Guiomar usa a mesma.

**Como anda e corre sem a perna furar:**
| | Andar | Correr |
|---|---|---|
| Passo | 340: a canela avança 170, e o pano da barra está a 235 | 620: a canela empurra o pano ~130; `FE` e `FD` abrem 15° a 20° |
| Coxa à frente | até 20° | até 38° |
| Joelho atrás | até 35° | até 60°, senão o calcanhar levanta a barra |
| Barra | atrasa 3 quadros, balança uma vez, para | atrasa 2 quadros, nunca acima de z 300 |

A barra encharcada é pesada: no `saia.py`, use `ar` menor (~0,93) e dobre a massa abaixo de z 380, se der. Meta: perna fora do pano **0** nos ciclos.

**Na `death`:** as duas da frente deitam cada uma sobre a sua perna e o meio afunda até o chão; as de trás ficam presas por baixo, até 10 dentro do chão. A
barra não sobe acima do meio da canela. Limites: perna fora 0 em repouso, até 25 em trânsito.

**Encaixes para troca:** cabeça (lenço), peito (manto), braços, pernas, pés, arma. Ver `design.json`.

## 10. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` | Novo |
|---|---|---|
| Corpo, cabeça, mãos | `corpo.Corpo`, `cabeca`, `olhos`, `mao_antebraco` | alvos e rosto; antebraço nu até o cotovelo |
| Vestido, corpo e manga | `roupa.casca_pano`, `manga`, `costurar`, `beirada_virada` | manga cortada, boca larga |
| Vestido, saia | `roupa.Saia`, `malha_saia` | pregas que se juntam em tubos na parte molhada |
| **Pesos da saia por perna** | `cabeca_pano.pesos_saia` como modelo | função nova; serve à Guiomar |
| Pano nas ações | `saia.Saia` | configuração de quatro colunas |
| **Manto cruzado** | `avental.Anel`, `assentar`, `folha`, `pesos_de` | peça nova: o caminho em X, frente e costas |
| Nó e pontas do manto | `avental.no_pano`, `fita_pano`, `queda_de_ponta` | — |
| **Lenço** | `panos.lenco` ou `cabeca_pano.justo` | abertura para a frente; nó no alto, pontas tesas |
| Faixa e cordel | `avental.assentar`, `correia` | os sete nós |
| Gola, sapatos, remendo | `cabeca_pano.Gola`, `roupa.calcado`, `remendo` | bico de 112 |
| **Batedor** | `estudio/props_base.py`; mesmo osso e eixos dos outros | peça nova |
| Pintura | `la_aberta`, `pano`, `linho`, `couro`, `madeira`, `mao` | **máscara de molhado**; serve de base para qualquer chuva |
| Forro, atlas, exportação | `avesso`, `atlas`, `montar`, `gerar` | — |

Não servem aqui: avental, touca, rolo de manga, cinto de couro.

## 11. Onde cada detalhe é feito
Só está no design o que alguém vai fazer. Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Caminho e dobras do manto, nó e pontas, pregas da saia, nó do lenço com as duas pontas, pá do batedor | malha | malha simples; uma dobra por faixa |
| Sete nós do cordel, boca da manga, remendo, nervura e mossas da pá | malha | cordel com 4 lados e nós em malha; o resto em relevo |
| Linha da água, risco seco, beiradas, pontos, racha | cor, rugosidade e relevo | cor e rugosidade |
| Mãos rachadas, lábio pálido, respingos | cor | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Baixa, larga, pés chatos | seixo de 1,50 m, bico de 112, pés a 460 | baralho de formas: só ela é quase quadrada com saia |
| Barra molhada; manto cruzado e atado atrás | lã encharcada até z 380; X na frente e nas costas, nó da Maria | trabalho na água; pano cruzado e atado de quem trabalha |
| Cordel de sete nós | sete tamanhos, um mais gasto; ela o aperta no `alert` | nós ligados à memória na Idade Média |
| Entra por baixo, bate duas vezes, torcendo | varrida no joelho e chapada de cima, num laço só | bater a roupa na pedra do rio |

## Orçamento
Cheia: **17 660** de 18 000. Leve: **4 640** de 5 000. Por peça no `design.json`. O que sobrar vai para as dobras do manto.

## Notas para o Modelador
**Essencial, nesta ordem:** corpo largo e curto de verdade; X com quatro triângulos de vestido à vista, na frente e atrás; barra encharcada com fio claro por
baixo; nó no alto; batedor claro e grosso.
**Pode simplificar:** meias (só aparecem na morte), faixa sob o manto, costas da pá na leve.
**Não incluir:** avental, camisa à mostra, cesto de roupa, sabão, gotas ou poça soltas, chapéu, decote, saia arregaçada, brilho na pele, verde.
**Corpo:** as prontas saíram magras. Confira a largura **antes** de vestir: ombro a ombro 420 ou mais, com carne. Se faltar, some `torso-scale-horiz` e `dorsi`.
**T-pose:** o batedor fica deitado ao longo de Y, na altura da mão: não muda a altura medida. Com o nó e a sola, a malha única mede ~1,55 m (tolerância até 1,575).
