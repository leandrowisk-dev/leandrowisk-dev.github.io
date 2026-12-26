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

| Parte, câmera a 42° | A 64 px | A 100 px | Se não aparecer |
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
30 quadros por segundo; tempo do quadro q = (q - 1) / 30. Câmera do jogo a 42°. Números das ações entregues; eventos, medidas e o que mudou face ao desenho em `animacao.md`.
| Ação | Quadros | Segundos | Corpo | Vassoura |
|---|---|---|---|---|
| `idle-loop` | 80 | 2,63 | alerta, não varre: a cabeça espreita 34° para a esquerda do 14 ao 27 e 16° para a direita do 33 ao 47 | molho no chão; levanta-se 4 cm e bate a prumo no 52 a 54 |
| `walk-loop` | 25 | 0,80 | passo depressa, a direito; a cabeça quase não sobe nem desce; a esquerda balança | na direita, molho no alto atrás do ombro: palma em s 700 |
| `run-loop` | 19 | 0,60 | tronco inclinado, a esquerda a bombear de punho fechado | na direita, molho para cima e para trás |
| `attack` | 46 | 1,50 | ver abaixo | |
| `hit` | 15 | 0,47 | a cabeça e o peito vão para trás e para a esquerda; o pé direito recua 165 e volta | não a larga: sobe à frente do corpo |
| `alert` | 37 | 1,20 | ver abaixo | |
| `death` | 66 | 2,17 | ver abaixo | |

Velocidade no jogo (calculada pelo passo): **1,11 m/s** a andar, **2,27 m/s** a correr. Em ciclo, nada passa de 600 à frente. Para fugir, o jogo usa o `run-loop`.

### `attack`: a giesta na cara (acerto no 20 = 0,63 s)
| Quadros | O que acontece |
|---|---|
| 1–7 | o molho sai do chão e sobe à direita; a mão esquerda troca de pega na ponta do cabo; o pé direito recua 185 |
| **8–16** | **armada, a carregar (0,23 a 0,50 s)**: molho no alto, atrás do ombro direito; a bacia baixa e recua, o tronco torce |
| 17–19 | a bacia arranca, o pé direito entra um passo; a esquerda larga a ponta e abre para o lado, abaixo do ombro, como contrapeso |
| **20** | **a giesta passa pela frente, à altura do peito e da cara** |
| 21–25 | acaba à esquerda dela |
| 26–46 | puxa a vassoura para a frente do corpo, recua em dois passos e volta à parada |

Dano do 19 ao 21; cancelável até o 16 e do 30 em diante.

### `alert`: avisa a rua (pose forte no 13 = 0,40 s)
1–4: a cabeça vira de uma vez; a rodilha salta 15 e assenta. 3–9: a direita troca de pega. 9–13: **ergue a vassoura a prumo, molho no alto, e leva a mão esquerda aberta ao canto da boca**, a gritar. Segura até o 23, com duas sacudidelas no molho (16 e 20). 24–37: volta.
De cima, o leque salta do chão para cima da cabeça. Dórdia ergue uma vela, com a palma para a frente; aqui é um leque de 380 e a mão está na boca.

### `death`: bate duas vezes
| Quadros | O que acontece |
|---|---|
| 1–9 | a pancada dobra-a e roda-a para a esquerda; larga a vassoura (esquerda 2 a 6, direita 5 a 9) |
| 10–20 | joelho esquerdo no chão no 17, direito no 20; a vassoura cai à frente e à direita, no chão no 19 |
| 19–37 | tomba para a esquerda; braço esquerdo estendido para lá da cabeça |
| **21–50** | **a rodilha salta da cabeça no 21, bate no chão no 31, rola até o 43 e tomba de chapa no 50**, à frente dela |
| 24–38 | a saia assenta à volta das pernas dobradas |
| 44 e 52 | **a mão esquerda, fechada, bate duas vezes no chão.** E para |
| 53–66 | tudo parado |

**Repouso:** sobre o lado esquerdo, joelhos dobrados, braço estendido, punho fechado; o anel claro no chão, em (233, -1041, 0). Martim cai para o mesmo lado, mas encolhido e estreito; Soeiro, tapado pela capa.
Sem sangue.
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
