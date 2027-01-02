# Arte do mundo: Vilar do Ermo

Fotos: `revisao/imagem/vale-antes-depois.jpg`, `luta-casal.jpg`, `luta-vilar.jpg`, `luta-pedralva.jpg`.

## Tom
Gótico, sério, bonito e triste. Nada de sangue. O personagem lê primeiro: chão e parede mais escuros e menos saturados que o elenco. Prova: a foto de luta a preto e branco.
Reservados para a leitura da luta, o cenário não os usa em mancha grande: laranja vivo do aviso de golpe e a luz da classe (`cara.luz` na ficha; verde-água no Venâncio).

## Paletas
Moram em `projeto/dados/locais.json`, em `imagem.paletas`. A do lugar cobre a da paisagem quando ele chega.

| Sítio | Sol (altura) | Luz da sombra | Cara |
|---|---|---|---|
| Campo de centeio | `#FFDCAC` (34 graus) | `#8E9CBE` | restolho dourado |
| Castanhal | `#FFD6AE` (42) | `#8C8298` | folha caída, ferrugem, folhas no ar |
| Várzea | `#F2F0D8` (46) | `#92AAB6` | erva verde, água escura, bruma |
| Charneca | `#FFCDB6` (30) | `#8E90B8` | terra arroxeada, urze |
| Serra | `#F8F6F0` (52) | `#90A4C6` | pedra partida, cascalho, luz branca |
| Mosteiro | `#E6E3EC` (40) | `#7F8DBC` | laje fria, folhas nos cantos |
| Casal do Souto | `#FFD6A2` (31) | `#929AB8` | terra e palha, molhos e lenha às paredes |
| Vilar do Ermo | `#FFDCC4` (43) | `#86A0C0` | calçada húmida, bruma do rio, redes e roupa a secar |
| Pedralva | `#E8ECF6` (48) | `#7E90BA` | pedra azulada, pendões, sacos |
| Covas | `#FFC98A` (31) | `#8396C0` | fim de tarde, feixes de sol |
| Moinho | `#FBE8C2` (40) | `#8CA8B4` | poças, sacos, redes |
| Carvoaria | `#EACBB0` (32) | `#8890A6` | cinza e fumo, brasas no chão |
| Pedreira | `#FFF6E4` (55) | `#9CAAC4` | pó claro, meio-dia |
| Anta | `#D4D0EE` (36) | `#7882B4` | violeta, velas |
| Ermida | `#FFCCB0` (25) | `#7C86B4` | sol a pôr-se, laje e velas |
| Arraial | `#EFD0AE` (29) | `#7A88A8` | paliçada, estandartes, lanças |
| Terra tomada | `#F2B48A` (33) | `#5F929A` | sol de brasa sobre sombra verde-azul; fica entre 20 e 28% da cara do sítio |

## Luz
Uma luz só com sombra, o sol, vindo da esquerda da tela; muda de cor e de altura com o sítio. Velas, feixes, lanternas e clarões são pintados (`ar.gdshader`), não são luzes. O pé de tudo o que toca o chão escurece na cor do vértice e na pele do chão. Num raio de 7,5 m à volta do Venâncio o mundo clareia até 40%, para ele se ler ao sol.

## Efeitos de luta
Fotos: `revisao/imagem/efeitos-antes-depois.jpg` e as sequências em `revisao/imagem/efeitos/`.

| O quê | Miolo | Beira | Luz no chão e na gente |
|---|---|---|---|
| Fogo | amarelo quase branco | vermelho fundo, fumo castanho | laranja que treme |
| Frio | azul-gelo | azul fundo | azul |
| Alma (Cova, Cortejo, Ofício) | verde-água claro | verde escuro | verde, fraca |
| Osso (Estilhaço, Estalar, sangramento) | marfim | pó pardo, meio transparente | quase nenhuma |
| Terra | castanho | castanho escuro | nenhuma |

- **Habilidade reconhece-se pela forma:** lança (Estilhaço), galhos (Corrente), leque de cristais deitados (Sopro), gaiola de costelas (Estalar), mão que se fecha (Cova), covas e caveiras (Cortejo), mortos a correr (esqueletos dobrados, osso à vista e luz fria só do lado de cima e de trás, pano azul fundo) e os sulcos deles (Avançar), fios de fogo que se esticam até à mão (Apagar), chama negra de beira larga a arder, depois de um instante de escuro (Ofício). Corpo escuro e beira clara fina; o clarão grande já não se usa. Ver "Habilidades em camadas" em `tecnica.md`.
- Osso é marfim frio, curvo, de cabeça redonda e escuro no pé: nunca reto nem cor de tábua.
- Fogo da gente que arde é claro; fogo do estrondo é negro. Assim vê-se quem lá está.
- Cada golpe tem três tempos: junta-se na arma, clarão curto no chão, resto. O que passa de 0,5 s fica no chão (queimado, geada, rachas) ou é fumo fino.
- Com muita gente a arder as chamas baixam até metade, para se ver quem lá está.
- Os avisos vermelhos pintam-se por cima de todos os efeitos do jogador (`render_priority` 4).
- Sem sangue: o sangramento são lascas e um risco claro.

## Sinais do mundo
Tudo o que o vale diz com luz fala a mesma língua: pedra riscada, brasa no sulco, pó e luz que morre com a distância. Nada de cor lisa.
Um sombreador só, `projeto/arte/claridade.gdshader`; as malhas faz-as `claridade.gd`. O grão é o de `misturas.png`: nenhuma imagem nova.

| Sinal | Desenho | Cor |
|---|---|---|
| Porta que se abre (Pedralva) | a casa por dentro com lareira, folha encostada, ombreira acesa, clarão no chão até 3 m | lareira `#FFA84D` |
| Porta armada | luz por baixo da porta e nas frinchas; quem espera passa à frente dela | a mesma |
| "Vem cá" (lugares, eventos) | dois riscos na pedra e um feixe de pó | ouro; verde-folha quando está certo |
| Grito, ordem, sino, ferro | frente de pó aceso que corre | bronze `#F2BD5C` |
| Praça do dobre | risco na pedra | a luz da classe |
| Golpe que vai cair, chão que fere | zona escurecida como carvão, fio quase branco entre duas linhas vermelhas na borda da regra, frinchas de brasa que acendem à medida que enche, a frente mais quente | **laranja-vermelho, só aqui e no aro das elites** |
| Janelas | vidro em losangos de chumbo, candeia fora do meio, metade com cortina | âmbar; a luz dele quando tomada |

| Aro do herói (qualquer classe) | fio fino de metal claro, chanfrado, aberto à frente, com uma seta para onde ele olha | metal marfim; rente ao chão, fraca, a luz da classe |
| Aro de elite | ferro em brasa com quatro espinhos | laranja queimado |
| Aro de chefe | dois fios e uma coroa de doze pontas, quatro maiores | o mesmo |

- **Aros:** `aro_de_quem.gdshader`, um programa para os três. A forma diz quem é; a cor só confirma. O chanfro apanha o sol sempre do mesmo lado, vire-se quem se virar. Ficam no chão: o corpo tapa-os.
- **Avisos:** o traço é um só, `AvisoNoChao.TRACO`; o `FardosAVista` usa o mesmo. Nos parâmetros dele não se repete nome de `uniform`: a Godot recusa.
- **Ver tudo de uma vez:** roteiro `sinais` (aros com 1, 24 e 40; avisos na praça, na lama, na água, nas Adegas e sobre o Ofício; Avançar quadro a quadro). Provas `aros` e `avisos_parados` em `cenas/provas.gd`.

Provas: `interface/construido/luzes-*.jpg`; `revisao/imagem/sinais-antes-depois.jpg`.

## Peças (triângulos por peça, contados ao montar o vale inteiro)
Dentro de um lugar do campo sai a versão cheia; no resto do vale, a leve.

| Peça | No lugar | No resto do vale |
|---|---|---|
| Casa do Casal, do Vilar, de Pedralva | 119 (moinho) | 176 a 273, 115 a 404, 107 a 397 |
| Muro de pedra solta | 382 a 454 | 42 a 162 |
| Árvore seca | 1490 a 1542 | 696 a 758 |
| Penedo | 73 a 87 | 22 a 68 |
| Degrau de granito | 82 a 346 | 168 a 354 |
| Cruzeiro | 755 a 767 | 755 a 769 |
| Campa | 378 a 661 | |
| Parede em ruína | 208 a 350 | |
| Lápide velha, ossada, velas de cova | 109 a 129, 145, 140 | |
| Tenda, estandarte, lanças | 28, 22, 66 a 90 | |
| Saco, molho, toco, lasca, rede | 40, 30, 30, 105 a 117, 110 | |
| Castanheiro, amieiro, salgueiro | | 238, 96 a 136, 182 |
| Moitas (urze, giesta, feto, junco, silva) | | 10 a 32 |

## Origem e licença
Tudo foi feito aqui, por código, e não tem nada de terceiros:
- `projeto/mundo/relevo/*.png` e `projeto/arte/texturas/recorte.png`: `python3 arte_relevo.py [nome]`.
- Restantes `projeto/arte/texturas/*.png`: `python3 arte.py`.
- Folhas dos efeitos, `projeto/arte/folhas/*.png`: `python3 arte_efeitos.py [fogo marcas]` (fumo e chama simulados em numpy, geada e rachas ramificadas).
- Peças: `projeto/mundo/casario*.gd`. Ar: `ar_do_lugar.gd` e `sombreadores/ar.gdshader`. Rio: `projeto/arte/agua.gdshader`.

Personagens e criaturas são do Estúdio de Personagens; o cenário não lhes muda cor nem material.

## Galeria da Pedreira (2027-01)
- **Luz:** penumbra fria a neutra, poças quentes das tochas, paredes que morrem no escuro acima de 2,4 m. Única luz com sombra: a de sempre, mais a pique e mais fraca.
- **Musgo e água** só no Poço. O vermelho só na Forja, e fraco no meio da sala, para o laranja dos avisos se ler.
- **Peças:** todas de código (`projeto/mundo/pecas_da_galeria.gd`), com as imagens de relevo que já havia. Nenhum ficheiro de fora, nenhuma imagem nova.

## Adegas de Vilar (2027-01)
- **Luz:** a mesma penumbra pintada, mais quente, com candeias de azeite nos pilares. Sem erva e sem musgo.
- **Paredes:** cantaria direita, arcos cegos de granito com pipas de topo lá dentro; no chefe, os tonéis grandes ao fundo.
- **Peças:** todas de código (`projeto/mundo/pecas_da_adega.gd`, `projeto/arte/coisas_da_masmorra.gd`), com as imagens de relevo que já havia. Nenhum ficheiro de fora, nenhuma imagem nova.
