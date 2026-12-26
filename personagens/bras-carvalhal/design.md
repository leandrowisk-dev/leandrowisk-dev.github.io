# Brás Carvalhal, "o Lasca" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dele. Frente = -Y, esquerda dele = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção**: o Modelador mede o corpo pronto e mantém as folgas. Números de tela são
calculados (17 por pixel, a escala do grupo a 64 px); o render confirma. Detalhe para máquina: `design.json`.
**É um tipo repetido, o mais numeroso com a Vizinha:** malha barata, sem metal, variação por tom e por peça que o jogo liga e desliga.

## Conceito visual
**"O mestre às costas."** Um homem magro, de cabeça descoberta, com o cesto de outro homem atrás dele, mais largo que as costas. Tudo o que traz é grande demais:
o cesto, o avental, a correia que dá duas voltas.

## 1. Silhueta e leitura
- **Forma base: quadrado atrás de um fio.** Cesto de 340 × 270, corpo de 420, pernas finas.
- **Elemento marcante:** a boca quadrada e escura do cesto atrás da cabeça, com varas claras a sair.
- **Proporção:** 1,68 m, ~7,4 cabeças, mãos grandes. Lê como homem feito: maxilar marcado, ombro de adulto, pescoço com maçã.
- **Assimetria:** pau em diagonal da anca direita ao ombro esquerdo; nó da correia à esquerda; varas a tombar para a direita.

| Parte, câmera a 42° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Cesto | 20 × 13 px a boca; 20 × 17 px a parede, de costas | 31 × 20 px | clarear o aro |
| Varas | 5 riscas de 2 px | 3 px cada | reduzir para 4 e engrossar |
| Cabeça descoberta | 10 × 12 px | 16 × 19 px | — |
| Avental | 25 × 17 px | 39 × 27 px | clarear a crista |
| Pau | ~58 × 3 px em diagonal | 90 × 4 px | clarear |

**Valores** (luminância linear; chão 0,03 a 0,05): camisa 0,49; avental **0,40**; pau e varas 0,31; cesto 0,23, **boca 0,03**; túnica 0,18; calça 0,11; cabelo 0,10.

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
| Soeiro (couro claro, vara) | o couro dele está no ombro; tem disco escuro na cabeça; a vara é 1 m mais comprida e encosta no ombro |
| Estêvão (cabeça nua) | bloco creme largo e barba cheia; aqui o volume está **atrás**, não nos ombros |
| Domingos (avental de couro) | o dele é escuro, de peito, até a canela; este é claro, da cintura à meia coxa |
| Martim (magro, galho) | disco de palha na cabeça |
| Garcia (homem com haste) | ferro na cabeça, haste a prumo |
| Lacaio com laje | disco cinza e risco aceso; o cesto é quente e quadrado |

## 2. Corpo
23 anos, magro, ossos à vista no punho e no pescoço, mãos grandes com cola e serradura. Rosto comprido, maçã do rosto marcada, orelha um pouco saída, sobrancelha que sobe de um lado. Cabelo castanho, curto, em madeixas sem pente.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | Sapatos | 2,5 / 4 | couro, z 90, bico gasto | tira |
| 2 | Calça de lã | 2,5 / 5 | quase justa, com dobra no joelho e no tornozelo; 1 remendo no joelho direito | — |
| 3 | Camisa | — | só a gola e um dedo de punho, à vista | — |
| 4 | **Túnica curta** | 3 / 10 | manga até o punho; barra em **z 620**; 400 na anca, 460 na barra; roda de 1,5 m; oito pregas que nascem na correia | pela cabeça |
| 5 | **Avental** | 2,5 / 4 | ver abaixo | correia, duas voltas |
| 6 | **Cesto** | — | ver abaixo | duas correias |

### Avental do mestre
Couro claro, da cintura (z 1000) a **z 590**, **460 de largo**: dá quase meia volta nele, e os cantos passam das ancas. Cortado para um homem gordo.
- **Caimento:** couro que já foi molhado: três canudos largos de cima a baixo e os cantos virados 20 para fora. Não ondula como pano.
- **Riscos de medir:** linhas a carvão, dois arcos de compasso, traços a espaços iguais, uns por cima dos outros. **Sem letra e sem número.** Mancha escura de mão à direita. Debrum escuro de 14 em volta: é ele que
  separa o avental da túnica palha.
- **Correia** de 26, **duas voltas**, em z 1000 e z 968, com nó à esquerda e ponta de 90. Aperta a túnica 8, com franzido de 25.

### Cesto (a peça principal)
- Tiras de castanho entrançadas. **Boca de 340 × 270, base de 290 × 230, 460 de altura**, de z 900 a z 1360. A parede da frente começa em y +140, com 15 até as costas. ~6 kg com a carga (estimado).
- Seis tiras verticais por lado, de 34; nove fiadas na horizontal, de 40. Aro de 26, dobrado e atado com vime. Quinas arredondadas de 40: o quadrado lê-se, mas não é uma caixa.
- **Fundo falso** escuro, 70 abaixo do aro: não se modela o interior.
- **Correias** de 32, dos ombros às axilas, por cima da túnica: afundam o pano 6 e fazem três dobras no peito. A esquerda tem um nó de remendo.
- **Prumo:** o peso puxa-o para trás; ele inclina-se 8° para o equilibrar. O cesto vai em `sec_cesto`: ao parar, chega 2 quadros depois e desce 8.

### Gola: não repetir a fresta
`cabeca_pano.Gola`, na cor da camisa: fundo de 45, entra até 30, pele escondida recuada 6.
**Teste:** cabeça a 40° para cada lado e 25° para baixo; para trás, só até 10°, por causa das varas.

## 4. O pau de carvalho
Reto, lavrado à enxó. ~1,7 kg (calculado). `s` = distância a partir da ponta lisa.
| Parte | Medida |
|---|---|
| **Total** | **1300**, até o peito dele |
| Diâmetro | **46**; oitavado de leve: vê-se que foi lavrado, não apanhado |
| **Encaixe** | s 1140 a 1300: cabeça quadrada de **62 × 62**, com **rasgo aberto de 24 × 70** na ponta |
| Pegas | s 250 e s 640, lisas |

**Mãos:** parada, andar, correr e `attack`: direita **250**, esquerda **640**. Nunca trocam de sítio. `sec_arma`: origem na palma direita (s 250), +Z para o encaixe.

## 5. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `tunica` | #8E7253 | **dominante de corpo**: túnica | |
| `avental` | #C2A684 | **secundária, clara**: avental | era do mestre |
| `cesto` | #A37B4E | **dominante de costas**: cesto | o peso |
| `carvalho` | #B0956E | pau, varas, cabos, tábuas | a roda por fechar |
| `calca` | #5F5648 | calça, remendo | |
| `couro` | #5A4030 | correias, sapatos | |
| `linho` | #C4B99C | gola, punho, corda | |
| `pele` | #C0916F | corpo | |
| `cabelo` | #6E5138 | cabelo, barba | |
| `olhos` | #4B4034 | olhos | |

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Lã da túnica | #8E7253 | #A58867 | #514030 | 0,94 | 0 | sarja de 1,8; ombro lustrado pela correia; serradura #C2AA80 na manga | `pano`, com `caban` |
| Couro do avental | #C2A684 | #D3BA9A | #846A4B | 0,66; mancha da mão 0,45 | 0 | grão de 0,8; risco a carvão #5A4634; debrum #6E5438; canto rachado | `couro`, com `fabric_leather_02`, tom claro |
| Tira do cesto | #A37B4E | #C49E6C | #573C22 | 0,70 | 0 | fibra ao comprido; tira por baixo e por cima; canto da tira levantado; boca #3A2A1C | `madeira`, parâmetros novos |
| Carvalho | #B0956E | #C9B08A | #735A3C | 0,64; pega 0,48 | 0 | golpe de enxó em faces de 60; veio reto; rasgo mais claro e áspero | `madeira` |
| Lã da calça | #5F5648 | #756A59 | #38312A | 0,95 | 0 | sarja de 2,0; remendo #786B58 com ponto | `pano` |
| Couro escuro | #5A4030 | #7C5B45 | #33231A | 0,60; correia 0,42 | 0 | grão de 0,6 | `couro` |
| Linho | #C4B99C | #D3C9AF | #877C62 | 0,90 | 0 | fio de 1,2 | `linho` |
| Pele | #C0916F | #D0A688 | #93674C | 0,60 | 0 | poro; cola seca nos dedos; vermelho onde a correia roça no pescoço | `pele_base`, `rosto`, `mao` |
| Cabelo | #6E5138 | #8A684A | #412F20 | 0,66 | 0 | madeixas curtas | `cabelo` |

**Sem metal nenhum.** O que separa os materiais: lã felpuda, couro com brilho de mão, tira de madeira com sombra no cruzamento, carvalho em facetas.

## 6. O que varia de um para outro
O jogo sorteia uma vez, ao nascer. **Nenhuma variação muda o esqueleto ou as ações; a silhueta fica dentro da mesma caixa:** nada passa de z 1750, nem de 200 para cada lado.

**Tom:** multiplica a cor, em valor linear, dentro do retângulo daquela peça no atlas.
| Retângulo | Tons (R; G; B) | Resultado |
|---|---|---|
| `tom_tunica` | castanho (1; 1; 1) · palha (1,84; 2,15; 1,98) · cinza de lã (0,87; 1,33; 2,33) | #8E7253 · #BBA273 · #85827C |
| `tom_cabelo` (com a barba) | castanho (1; 1; 1) · quase preto (0,27; 0,36; 0,59) · louro escuro (2,07; 2,37; 1,93) | #6E5138 · #3A302A · #9A7A4E |

**Peças que ligam e desligam:** malhas pequenas no mesmo arquivo, com o mesmo esqueleto, atlas e material.
| Malha | Regra | Forma |
|---|---|---|
| `opc_raios` | **uma carga, sempre** | cinco raios de roda Ø 30, um com a ponta quadrada; topo de z 1560 a 1740 |
| `opc_cabos` | uma carga, sempre | três cabos de ferramenta Ø 34 e um maço de madeira de 130 × 90 |
| `opc_corda` | uma carga, sempre | rolo de corda de 230 pousado na boca e dois raios |
| `opc_tabuas` | uma carga, sempre | duas tábuas de 120 × 22, a desencontrar, topo em z 1700 |
| `opc_cabelo_comprido` | com ou sem | nuca até o ombro e madeixa na testa, por cima do cabelo curto |
| `opc_barba` | com ou sem | rala, 3 de altura, só no queixo e no buço, cor a meio entre a pele e o cabelo |

**Regras:** dois iguais nunca lado a lado; a carga nunca toca na cabeça (40 livres, a cabeça virada). Escala no jogo de **0,97 a 1,03**, com a velocidade do passo pela mesma escala; início em quadro sorteado; giro de cabeça de até ±12° só nos ciclos.
**Conta:** 3 túnicas × 3 cabelos × 2 cortes × 4 cargas × 2 barbas = **144 figuras**.
**Não varia:** cabeça descoberta, cesto, avental, pau.

## 7. Pose parada: meio passo atrás
Peso na perna de trás (a direita), pé esquerdo 160 à frente, pés afastados 260, tronco 8° à frente, queixo adiantado. **O pau atravessado à frente do corpo, segurado como carga, não como arma.**
| Ponto | Posição | Conta |
|---|---|---|
| Ombros, já inclinados | (±178, -60, 1345) | estimado |
| Direção do pau | (0,70; -0,05; 0,712) | 45°, para a esquerda e para cima |
| Palma direita (s 250) | (-230, -260, 900) | a 491 do ombro: 84% do alcance de 583 |
| Palma esquerda (s 640) | (43, -280, 1178) | a 307: 53% |
| Ponta lisa / encaixe | (-405, -247, 722) / (505, -313, 1648) | nunca à frente da cara |

Ocupa 0,91 m de lado, 320 à frente e 410 atrás.

## 8. Ações
30 quadros por segundo; tempo do quadro q = (q - 1) / 30.
| Ação | Quadros | Segundos | Corpo | Pau |
|---|---|---|---|---|
| `idle-loop` | 84 | 2,77 | respira pelo ombro; do 34 ao 54 a esquerda larga o pau, puxa a correia do cesto no peito (120, -160, 1130) e volta | na direita, desce 40 |
| `walk-loop` | 29 | 0,93 | passo de 520, tronco 10°; o cesto range de um lado para o outro 3° | a duas mãos |
| `run-loop` | 21 | 0,67 | passo de 720, curto e pesado; o cesto salta 25; a esquerda vai de punho fechado à frente do peito | na direita, inclinado 60°, encaixe para cima |
| `attack` | 47 | 1,53 | ver abaixo | |
| `hit` | 16 | 0,50 | **o cesto puxa-o para trás:** tronco 15° para trás no 4, um pé recua 140 no 7, volta no 16 | sobe à frente do peito |
| `alert` | 34 | 1,10 | ver abaixo | |
| `death` | 66 | 2,17 | ver abaixo | |

Velocidade no jogo (calculada pelo passo): **1,11 m/s** a andar, **2,16 m/s** a correr. Em ciclo, nada passa de 600 à frente.

### `attack`: pancada de cima, de olhos quase fechados (acerto no 22 = 0,70 s; pose armada segura de 0,23 a 0,53 s; ver `animacao.md`)
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–8 | recua o pé esquerdo e leva o pau, a duas mãos, por cima do ombro esquerdo | |
| **8–17** | **pose armada: é o aviso.** Não congela: a bacia desce e recua 3 cm e o tronco torce mais. O avental fica pousado na coxa | no 17: direita (150, -215, 1215); esquerda (345, 11, 1466); encaixe (674, 392, 1890) |
| 18–21 | o pé direito entra um passo de 470; o tronco destorce e cai à frente | |
| **22** | **contato: encaixe em (43, -1373, 1495)**, ombro ou cabeça | direita (-250, -530, 945); esquerda (-141, -844, 1150); ponta lisa (-319, -331, 815) |
| 23–28 | o pau ressalta | |
| 28–47 | recua em dois passos (35 e 41) e volta à guarda | |

O pau passa por cima do ombro esquerdo, longe do cesto e das varas, que ficam do lado direito. Dano do 21 ao 23; cancelável até o 17 e do 30 em diante.

### `alert`: chama por alguém (pose forte no 13 = 0,40 s)
1–5: a cabeça vira de uma vez; o cesto salta 30. 5–13: um pé atrás, **ergue o pau atravessado por cima da cabeça, a duas mãos, de boca aberta**, a pedir gente. Os olhos não largam o inimigo.
No 13: direita (-195, -180, 1720) em s 250, esquerda (195, -200, 1760) em s 640; pontas em x -445 e +855. Passa 30 acima da cabeça e mais de 300 à frente das varas. Segura até o 22. De cima, uma barra clara tapa a cabeça e o quadrado continua atrás dela.
Garcia também atravessa a haste, mas ao peito, com 1,78 m e sem erguer os braços.

### `death`: sentado contra o cesto, e depois de lado
| Quadros | O que acontece |
|---|---|
| 1–6 | o golpe entra; larga o pau com a esquerda |
| 7–20 | dois passos para trás, puxado pelo peso; o pau cai à frente dele no 16 |
| 21–26 | **cai sentado** no 24; a base do cesto bate no chão no 26 e segura-lhe as costas |
| 27–38 | fica sentado contra o cesto, a olhar as mãos; último suspiro, e a cabeça vai caindo |
| 39–51 | o cesto tomba para a direita e leva-o: ombro no 48, cabeça no 51 |
| 60–66 | tudo parado |

**Repouso:** de lado, sobre o direito, com as pernas ainda dobradas como quem estava sentado e o cesto deitado atrás dele: uma cadeira tombada. Ponto mais alto, o ombro esquerdo, z até 450. Egas cai meio de costas, com a beca aberta;
Estêvão, esticado; Pero escorrega para a esquerda, sem nada atrás.
Sem sangue. Ocupa 1,45 × 1,06 m; o pau fica até 0,7 m à frente.
**Volumes rígidos ao deitar:** a meia largura do cesto (170) é menor que a do ombro (~210): o cesto tomba 5° a mais e assenta. As cargas ficam dentro da largura do ombro. `sec_cesto` acerta o resto.

## 9. Ossos extras e encaixes
**Seis** além dos 52, 58 ao todo: `sec_arma`; `sec_cesto` (`Spine2`: leva o cesto, a carga e a ponta de baixo das correias); `sec_saia_FE`, `FD`, `F`, `T`.
- O avental segue os mesmos ossos da frente da túnica, com os pesos copiados dela: nunca se separam. **`F` e `T` no meio** deixam o couro dobrar entre as pernas quando ele se senta. `comum/saia.py`: `cima` = FE, FD, F, T; `baixo` vazio.
- **Correias:** no ombro seguem a túnica; da axila para trás, `sec_cesto`.
- **Metas:** perna fora 0 nos ciclos e em repouso; cesto nunca dentro das costas (5 ou mais de folga); cotovelo a 30 ou mais do cesto; pano sem corpo por baixo até 30 do chão.

**Encaixes para troca:** cabeça, costas (cesto), quadril (avental), pernas, pés, arma. Ver `design.json`.

## 10. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` | Novo |
|---|---|---|
| Corpo, cabeça, mãos | `corpo.Corpo` do Martim como partida, mais baixo; `cabeca`, `mao_antebraco` | — |
| Cabelo, barba | `mechas.calota`, `plantar`, `sobrancelhas`; o cabelo do Estêvão | nuca comprida |
| Túnica, calça, sapatos, gola | a túnica do Martim; `roupa.calca`, `calcado`, `remendo`; `cabeca_pano.Gola`; `saia_perna.pesos` | — |
| Avental | `avental.folha`, `assentar`, `correia`; o couro do Domingos, em tom claro | riscos, duas voltas |
| **Cesto** | `avental.correia`, `no_pano`; `estudio/props_base.py` | cesto, fundo falso, quatro cargas |
| Pau | `estudio/props_base.py` | cabeça quadrada com rasgo |

## 11. Onde cada detalhe é feito
Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Boca do cesto com aro, fundo falso, varas, rasgo do pau, cantos do avental, duas voltas da correia | malha | malha simples; a carga em varas de quatro lados |
| Entrançado | relevo e cor; as tiras verticais na malha | relevo e cor |
| Riscos, serradura, mancha da mão, remendo, golpe de enxó | cor e relevo | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Cesto alto de tiras de castanho, com cabos e raios | 340 × 270 × 460, boca escura, quatro cargas de trocar | cesto de costas em tiras de madeira |
| Pau de carvalho até o peito, com encaixe quadrado aberto | 1300 × 46, cabeça de 62 com rasgo de 24 × 70 | — |
| Avental claro, riscado, grande, correia em duas voltas | 460 de largo num homem magro; linhas e arcos a carvão | — |
| Olhos quase fechados, recua para ajeitar o cesto | `attack` do 12 ao 18 e no 34 | |
| Cai sentado, contra o cesto | `death` 24 a 38 | |

## Orçamento
| | Malha base | Mais pesado à vista | Tudo o que está no arquivo |
|---|---|---|---|
| Cheia | 12 100 | 13 300 | 14 500 de 18 000 |
| Leve | 3 280 | 3 600 | 3 930 de 5 000 |

Cada peça ligada é uma chamada de desenho a mais: aqui, de uma a três. Se pesar, junte a carga mais comum (`opc_raios`) à malha base e deixe só três tipos no grupo.

## Notas para o Modelador
**Essencial, nesta ordem:** quadrado do cesto com a boca escura; cabeça descoberta; varas claras; avental claro largo demais; pau em diagonal.
**Pode simplificar:** costas da túnica debaixo do cesto, interior do cesto, dentro dos sapatos.
**Não incluir:** chapéu, touca, lenço, ferro nas ferramentas, serrote, martelo, letra ou número nos riscos, corda na cintura, mochila de pano, segunda arma.
**Adulto sempre:** cabeça nunca maior que 227; maxilar e pescoço de homem feito, com ou sem barba.
**T-pose:** o pau fica deitado ao longo de Y, à altura da mão. O cesto não muda a altura do **corpo**: meça-a sem a carga, que passa 60 a cabeça.
