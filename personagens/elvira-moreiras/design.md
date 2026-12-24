# Elvira Moreiras, "a Espreita" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dela. Frente = -Y, esquerda dela = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção**: o Modelador mede o corpo pronto e mantém as folgas. Números de tela são
calculados (17 por pixel, a escala do grupo a 64 px); o render confirma. Detalhe para máquina: `design.json`.
**É um tipo repetido, o mais numeroso com o Ajudante:** uma malha, um material, variação só por tom.

## Conceito visual
**"À porta."** Uma mulher de ancas largas que saiu com o que tinha na mão e se esqueceu de tirar a rodilha da cabeça. Pescoço direito, como se o cântaro
ainda lá estivesse. A vassoura faz a linha entre ela e a rua.

## 1. Silhueta e leitura
- **Forma base: pera**, com um anel no alto. Ombros 400, anca 500, barra 640.
- **Elemento marcante:** o anel claro da rodilha, com o fundo escuro. Nenhum outro tem.
- **Proporção:** 1,58 m, ~7,2 cabeças, busto e anca de mulher de 42 anos, tapados por pano grosso.
- **Assimetria:** vassoura do ombro esquerdo ao chão, à direita; ponta do lenço caída para um lado.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Rodilha | anel de 15 × 13 px, buraco de 7 px | 23 × 20 px, buraco de 11 px | escurecer o fundo; nunca aumentar o anel |
| Avental | 33 × 26 px | 51 × 40 px | clarear a crista |
| Barras de tear | duas faixas de 2 e 3 px | 3 e 5 px | alargar a de baixo até 110 |
| Leque da vassoura | 22 × 16 px | 35 × 25 px | clarear as pontas |
| Cabo | 2 px de largo, em diagonal | 3 px | clarear |

**Valores** (luminância linear; chão 0,03 a 0,05): rodilha **0,55**, fundo do anel **0,05**; avental **0,44**; barras 0,38 e 0,11; lenço 0,21; leque 0,17; saia 0,13.

### Os quatro do lote, lado a lado
| | Forma vista de cima | Cor dominante | Linha da arma |
|---|---|---|---|
| **Garcia**, Miliciano, 1,78 m | **bloco claro com cúpula de ferro** e risca vinho em diagonal | linho cru #B7A784 | haste reta de 1,78 m, **a prumo, ao lado direito** |
| **Marinha**, Corredeira, 1,58 m | **seta**: bico à frente, duas pontas atrás, risco claro em diagonal | ferrugem lavada #B5795A | lâmina curta e larga, baixa, 340 |
| **Brás**, Ajudante, 1,68 m | **quadrado atrás de uma cabeça descoberta**, com varas a sair | castanho #8E7253 e couro claro #C2A684 | pau grosso de 1,30 m, **em diagonal à frente**, a duas mãos |
| **Elvira**, Vizinha, 1,58 m | **anel claro** sobre painel claro listado | avental #BDB08F sobre castanho #7B6048 | risco inclinado de 1,50 m com **leque castanho no chão** |

### Por que não se confunde com os outros, nem em cinza
| Quem poderia confundir | O que separa |
|---|---|
| Maria (avental claro, lenço, cabo comprido) | o avental dela sobe ao peito, liso e mais claro, e ela tem 1,76 m; aqui há **anel, peito escuro e barras** |
| Senhorinha (ponto claro na cabeça, saia comprida) | ponto cheio sobre ombros claros; aqui anel com buraco sobre **ombros escuros** |
| Dórdia (linho, saia larga) | sino claro inteiro, sem arma |
| Catarina (baixa, larga, nó no alto) | X mostarda nas costas; nó pequeno, sem buraco |
| Constança (chapéu claro e redondo) | disco cheio de 19 px; saia ruiva |
| Guiomar (larga até o chão) | sino escuro com roda de madeira |

## 2. Corpo
42 anos, cheia de ancas, braços rijos de bater linho, costas direitas, **pescoço firme**. Rosto redondo, olhos atentos, um mais apertado que o outro, boca de quem vai falar. Cabelo castanho já grisalho, 14 à vista na testa.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | Sapatos | 2,5 / 4 | couro, z 85; só o bico se vê | tira |
| 2 | Camisa | 1,5 / 14 na manga | linho; manga em rolo abaixo do cotovelo; antebraço nu | cordão |
| 3 | **Saia com corpo** | 3 / 8 | sem manga, laço à frente, decote alto; saia até **z 110**: 500 na anca, 640 na barra, 560 de fundo; roda de 2,2 m; doze pregas | laço |
| 4 | **Avental** | 2 / 6 | ver abaixo | fita atada atrás |
| 5 | Lenço da cabeça | 2 / 4 | justo na testa, cobre as orelhas, atado na nuca; ponta até z 1230 | nó |
| 6 | **Rodilha** | — | ver abaixo | pousada |

### Rodilha (o que se vê primeiro)
Pano de linho torcido em anel: **Ø 250 por fora, buraco de 122, rolo de 64**. Assenta no alto do lenço, de z 1558 a z 1622. Cinco voltas de torção à vista, uma ponta metida por baixo, 30 de fora.
**O fundo do anel é um disco escuro, preso à rodilha e não ao lenço.** Assim o anel lê-se com qualquer cor de lenço, e continua a ler-se quando cai ao chão. Vai em `sec_rodilha`: não escorrega nos ciclos; atrasa 1 quadro nos golpes.

### Avental largo
- Linho pesado, da cintura (z 955) a **z 250**. **460 na cintura, 560 na barra:** tapa a frente toda da saia e deixa 40 de castanho de cada lado.
- **Barras de tear**, na horizontal: a de baixo com **90**, de z 300 a z 390 (castanho 22, palha 30, castanho 10, palha 28); a de cima com **60**, de z 560 a z 620 (castanho 10, palha 40, castanho 10). O resto é linho liso.
- **Caimento:** cinco pregas que nascem na fita e abrem; vinco de dobrado em quatro, marcado. Pano com peso, cai a direito. Mancha de mão molhada junto à anca direita.
- Fita de 20, com laço atrás e duas pontas de 180, presas à saia. Aperta 6, com franzido de 25.

### Gola: não repetir a fresta
`cabeca_pano.Gola`, na cor da camisa: fundo de 45, entra até 30, pele escondida recuada 6.
**Teste:** cabeça a 40° para cada lado e 25° para baixo, em cheia e leve. A ponta do lenço não entra nas costas.

## 4. A vassoura de giesta
~1,0 kg (calculado). `s` = distância a partir da ponta do cabo.
| Parte | Medida |
|---|---|
| **Total** | **1500** |
| Cabo | Ø 30, s 0 a 1060, pau descascado, com uma curva leve de 12 |
| Atado | s 980 a 1060: três voltas de vime de 14 |
| **Molho** | s 1060 a 1500: abre de 90 a **380 de largo**, 120 de grosso; catorze tufos, pontas desiguais ±50, três tortos para fora |

O molho é **rígido**, sem osso. Pousado no chão, a beira de baixo é direita, gasta mais de um lado.
**Mãos:** parada, esquerda **190** e direita **470**. Andar e correr, direita **700**, esquerda livre. `attack`: esquerda **120**, direita **560**. `alert`: direita **620**.
`sec_arma`: origem na palma direita parada (s 470), +Z para o molho.

## 5. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `avental` | #BDB08F | **dominante, clara**: avental; barras em `avental__palha` e `avental__castanho` | o padrão da casa |
| `saia` | #7B6048 | **dominante de corpo**: saia com corpo | |
| `linho` | #CFC3A4 | **acento**: rodilha, camisa, gola | |
| `lenco` | #A8705A | lenço; fundo do anel em `lenco__fundo` | |
| `giesta` | #8C6F42 | molho da vassoura | |
| `madeira` | #A08258 | cabo | |
| `couro` | #5A4030 | sapatos | |
| `pele` | #BE9078 | corpo | |
| `cabelo` | #7A6A5A | testa, sobrancelha | |
| `olhos` | #5A4B3A | olhos | |

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Linho do avental | #BDB08F | #CEC2A3 | #80745A | 0,87 | 0 | fio de 1,6, com nós; vinco de dobra; mancha úmida #A2946F, 0,70 | `linho`, com `hessian_230` |
| Barras | palha #C4A469, castanho #7A5A3A | +12% | -40% | 0,90 | 0 | a mesma trama; borda serrilhada de fio | máscara das listas da Dórdia |
| Lã da saia | #7B6048 | #92755A | #443427 | 0,94 | 0 | sarja de 1,6; pó #A08F72 nos 70 da barra | `pano`, com `caban`; `poeira` |
| Linho da rodilha e da camisa | #CFC3A4 | #DDD3B8 | #857A5E | 0,90 | 0 | torção funda; fundo da volta escuro na cor; alto do anel achatado e sujo #B3A583 | `linho` |
| Fundo do anel | #4A3A2E | — | — | 0,95 | 0 | sem luz | cor lisa |
| Lã fina do lenço | #A8705A | #BC866E | #6A4335 | 0,90 | 0 | fio de 1,0; dobra na testa | `pano` |
| Giesta | #8C6F42 | #B4965F nas pontas | #4A381F | 0,80 | 0 | haste fina ao comprido; tufo separado por sombra funda; **castanho seco, nunca verde** | `madeira`, fio fino, parâmetros novos |
| Cabo | #A08258 | #BB9D70 | #69512F | 0,56; pega 0,38 | 0 | veio; polido de anos | `madeira` |
| Couro | #5A4030 | #7C5B45 | #33231A | 0,60 | 0 | grão de 0,6 | `couro` |
| Pele | #BE9078 | #CFA48D | #92644F | 0,60 | 0 | ruga no canto do olho; mãos vermelhas da água | `pele_base`, `rosto`, `mao` |
| Cabelo | #7A6A5A | #978776 | #4A3F34 | 0,68 | 0 | risca ao meio | `cabelo` |

## 6. O que varia de uma para outra
**Só tom:** multiplica a cor, em valor linear, dentro do retângulo daquela peça no atlas. **Nenhuma peça liga ou desliga**; a malha é uma só.
| Retângulo | Tons (R; G; B) | Resultado |
|---|---|---|
| `tom_saia` | castanho (1; 1; 1) · ferrugem (1,32; 0,78; 0,79) · cinza de lã (0,80; 1,26; 2,05) | #7B6048 · #8C5540 · #6F6B66 |
| `tom_lenco` | ferrugem (1; 1; 1) · cru (1,41; 2,92; 3,03) · palha (1,38; 2,39; 1,64) | #A8705A · #C4B797 · #C2A772 |
| `tom_riscas` | palha e castanho (1; 1; 1) · ferrugem (1,05; 0,62; 0,55) · cinza (0,60; 0,87; 2,03) | barra clara #C4A469 · #C8844F · #9C9A92 |
| `tom_cabelo` | a embranquecer (1; 1; 1) · castanho escuro (0,35; 0,27; 0,22) · grisalho (1,66; 2,05; 2,57) | #7A6A5A · #4A3829 · #9A948C |

**As barras do avental são duas tiras próprias na malha e no atlas**, juntas num retângulo só: assim o jogo tinge as riscas sem tocar no linho. O fundo do anel fica **fora** do retângulo do lenço.
**Regras:** saia e lenço nunca ambos ferrugem. **Vizinhas do mesmo grupo podem ter riscas iguais:** é o padrão da casa. Duas iguais em tudo nunca lado a lado. Escala no jogo de **0,97 a 1,03**, com a velocidade do passo pela mesma escala; início em
quadro sorteado; giro de cabeça de até ±12° só nos ciclos.
**Conta:** 8 pares de saia e lenço × 3 riscas × 3 cabelos = **72 figuras**.
**Não varia:** rodilha, avental, vassoura.

## 7. Pose parada: a linha da porta
Pés afastados 240, peso um pouco atrás, pescoço a prumo, cabeça 5° virada para a direita: olha de lado. O molho pousado no chão, à frente e à direita; o cabo sobe em diagonal até o ombro esquerdo.
| Ponto | Posição | Conta |
|---|---|---|
| Ombros | (±165, 0, 1260) | estimado |
| Ponta do cabo | (160, -170, 1361) | por fora da cara, que está a x ±75 |
| Direção, do cabo ao molho | (-0,387; -0,227; -0,894) | |
| Fim do molho | (-420, -510, 20) | |
| Palma esquerda (s 190) | (86, -213, 1191) | a 237 do ombro |
| Palma direita (s 470) | (-22, -277, 941) | a 446: 84% do alcance de 533 |

Ocupa 0,94 m de lado e 510 à frente. O leque fica de frente para o inimigo.

## 8. Ações
30 quadros por segundo; tempo do quadro q = (q - 1) / 30.
| Ação | Quadros | Segundos | Corpo | Vassoura |
|---|---|---|---|---|
| `idle-loop` | 80 | 2,63 | mãos que não param: duas varridelas curtas de 60, no 14 e no 26; no 48 a cabeça espreita 30° para a esquerda, sem o pescoço dobrar | molho no chão |
| `walk-loop` | 27 | 0,87 | passo de 480, depressa, a direito; **a cabeça não sobe nem desce mais que 10** | na direita, molho no alto atrás do ombro: palma (-330, -80, 880) em s 700 |
| `run-loop` | 19 | 0,60 | passo de 680, tronco 10°; a esquerda apanha o avental | na direita, molho para cima e para trás: palma (-300, -60, 900), ponta do cabo a (-260, -540, 260) |
| `attack` | 42 | 1,37 | ver abaixo | |
| `hit` | 14 | 0,43 | encolhe os ombros, vira a cara para a esquerda, recua um pé 120 e volta | sobe à frente da cara |
| `alert` | 34 | 1,10 | ver abaixo | |
| `death` | 66 | 2,17 | ver abaixo | |

Velocidade no jogo (calculada pelo passo): **1,11 m/s** a andar, **2,27 m/s** a correr. Em ciclo, nada passa de 600 à frente. Para fugir, o jogo usa o `run-loop`.

### `attack`: a giesta na cara (acerto a 0,45 s, entre o 14 e o 15)
| Quadros | O que acontece | Onde (centro do molho, s 1250) |
|---|---|---|
| 1–8 | o molho sai do chão e sobe à direita; o tronco roda 40° para a direita | (-850, -420, 1250) no 8 |
| 9–10 | segura: aviso curto | |
| 11–18 | passo de 140 com o pé direito; varre **da direita para a esquerda**, à altura do peito e da cara | |
| **14–15** | **passa pela frente: (0, -1000, 1360)**; as pontas chegam a y -1235 | direita (172, -351, 1198); esquerda (282, 62, 1094); ponta do cabo (312, 175, 1066) |
| 19–22 | acaba à esquerda | (700, -560, 1250) |
| 23–42 | recolhe o pé e dá **dois passos curtos no lugar**, a recuar o tronco; molho no chão no 38 | |

O leque vai de chapa, com a largura a prumo: ocupa 380 de altura. O cabo passa a ~80 da cintura, à esquerda. Dano do 12 ao 17; cancelável do 23.

### `alert`: avisa a rua (pose forte no 13 = 0,40 s)
1–5: a cabeça vira de uma vez; a rodilha salta 15 e assenta. 5–13: **ergue a vassoura a prumo, molho no alto, e leva a mão esquerda aberta ao canto da boca**, a gritar. No 13: direita (-380, -200, 1400) em s 620, fim do molho a z 2276, ponta do cabo a z 783;
esquerda (70, -150, 1395). Segura até o 23, com duas sacudidelas no molho. De cima, o leque salta do chão para cima da cabeça.
Dórdia ergue uma vela, com a palma para a frente; aqui é um leque de 380 e a mão está na boca.

### `death`: bate duas vezes
| Quadros | O que acontece |
|---|---|
| 1–6 | o golpe apanha-a já a virar-se para fugir |
| 7–20 | roda 40° para a esquerda; joelho esquerdo no chão no 20; a vassoura cai à direita no 24 |
| 21–37 | anca esquerda no 26, ombro no 33, cabeça no 37, braço esquerdo estendido para lá da cabeça |
| **22–50** | **a rodilha salta da cabeça no 22, bate no chão no 31, rola 350 até o 44 e tomba de chapa no 50**, ao lado dela |
| 38–54 | a saia e o avental assentam em leque atrás dos joelhos dobrados |
| 44 e 52 | **a mão esquerda, fechada, bate duas vezes no chão.** E para |
| 58–66 | tudo parado |

**Repouso:** sobre o lado esquerdo, joelhos a 80°, braço estendido, punho fechado; o anel claro no chão, em (250, -650, 0). Ponto mais alto, a anca direita, z até 400. Martim cai para o mesmo lado, mas encolhido e estreito; Soeiro, tapado pela capa.
Sem sangue. Ocupa 1,6 × 0,95 m, fora a vassoura.
**Volumes rígidos ao deitar:** nenhum: o anel sai da cabeça. O laço do avental fica atrás, no ar.

## 9. Ossos extras e encaixes
**Oito** além dos 52, 60 ao todo: `sec_arma`; `sec_rodilha` (`Head`); saia: `sec_saia_FE`, `FD`, `F`, `T` e, saindo dos do meio, `FF` e `TT` até a barra.
- O avental copia os pesos da saia por baixo e fica a 6 dela: nunca se separam. `comum/saia.py`: `cima` = FE, FD, F, T; `baixo` = FF, TT. É a mesma coluna do meio da Senhorinha.
- A ponta do lenço segue `Head` e `Spine2`, meio a meio, sem osso.
- **Metas:** perna fora 0 nos ciclos e em repouso, até 25 em trânsito; barra dentro do chão até 10; pano sem corpo por baixo até 30 do chão; avental nunca dentro da saia.

**Encaixes para troca:** cabeça (rodilha, lenço), quadril (avental), braços, pernas, pés, arma. Ver `design.json`.

## 10. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` | Novo |
|---|---|---|
| Corpo, cabeça, mãos | `corpo.Corpo` da Catarina como partida, mais alta e menos larga; `cabeca`, `mao_antebraco`; `mechas.plantar`, `sobrancelhas` | — |
| Saia com corpo, camisa, sapatos, gola | `roupa.casca_pano`, `manga`, `rolo_manga`, `Saia`, `malha_saia`, `calcado`; `saia_perna.pesos`; `cabeca_pano.Gola` | — |
| Lenço | `panos.lenco`; o da Maria, com uma ponta | — |
| Avental | `avental.folha`, `assentar`, `fita_pano`; listas da Dórdia | barras em tira própria |
| **Rodilha** | `roupa.rolo_manga`, `tubo` | anel torcido com fundo |
| **Vassoura** | `estudio/props_base.py`; `mechas.plantar` para os tufos | molho em leque |

## 11. Onde cada detalhe é feito
Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Anel com torção, fundo escuro, pregas do avental, tufos do molho, rolo da manga | malha | malha simples; molho num só volume denteado, com oito pontas |
| Barras de tear | tira própria na malha, cor na textura | igual |
| Laço, vime do atado, vinco de dobra, mancha, pó | relevo e cor | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Rodilha em anel, por cima do lenço | Ø 250 com buraco de 122 e fundo escuro próprio; cai e rola na `death` | pano enrolado entre a cabeça e a carga |
| Vassoura de giesta, cabo comprido, molho largo e desgrenhado | 1500; leque de 380 com tufos desiguais | vassoura de ramos atados a um pau |
| Avental largo com riscas de tear | 560 de largo, duas barras, tingíveis | — |
| Ralha e recua dois passos | `attack` do 23 ao 42 | |
| Bate às portas; a casa onde ouviu bater | `death`: o punho bate duas vezes no chão | |
| Pescoço de quem leva peso à cabeça | cabeça estável no `walk-loop` | |

## Orçamento
| | Malha única, nada a ligar |
|---|---|
| Cheia | **12 850** de 18 000 |
| Leve | **3 400** de 5 000 |

## Notas para o Modelador
**Essencial, nesta ordem:** anel com buraco escuro; avental claro com as duas barras; leque da vassoura; ombros escuros; ancas largas.
**Pode simplificar:** saia debaixo do avental, pernas, dentro dos sapatos, cabelo sob o lenço.
**Não incluir:** cântaro, avental de peito, xadrez, renda, decote, cinto com chaves, véu, verde na giesta, vassoura de palha moderna.
**T-pose:** a vassoura fica deitada ao longo de Y, à altura da mão. A rodilha soma 42 à altura: 2,7%, dentro dos 5%.
