# Guia do Relicário

> **Vestido trocado.** O ferro, a pedra, o couro e o lacre de `nova/` e `../interface.md` valem agora em todo o jogo; onde aqui se lê osso, veludo
> ou Almendra, leia lacre, pedra e IM Fell. As medidas abaixo ainda servem às telas por refazer (Habilidades, Mapa, Missões, lojas).

Para o Programador e a Interface construírem sem adivinhar. Medidas em **unidades de desenho: tela de 1280 × 720**. Peças em [`pecas/`](pecas/LISTA.md), código de exemplo em `fonte/godot/`.

**Em uma frase:** osso e prata em volta, chapa escura por dentro, luz verde no que está aberto ou é seu.

**Já visto na Godot 4.7, em Compatibility:** [`telas/c-prova-na-godot.jpg`](telas/c-prova-na-godot.jpg) é uma foto do motor, em 1920 × 1080, com as peças e o código daqui. As outras telas são desenho.

## Regras que não mudam
1. **Um botão de osso por tela:** a ação principal, em (928, 608), 336 × 100. Exceções: Missões (debaixo do cartão seguido), Prêmio (450, 612) e a janela do código. O resto é botão calado.
2. **Um cartão em moldura grossa por tela:** o que se está a ler. O resto usa a fina.
3. **No máximo dois crânios de remate.** Mais do que isso vira festa.
4. **Laranja `#FF8A2A`, amarelo e azul de raridade só em peças.** Perigo e falta usam a brasa clara, com símbolo e palavra.
5. **Nada fica só pela cor.** Todo estado tem forma, símbolo ou palavra.
6. **Letra 20 no mínimo; o poder da peça, 24.**
7. **Uma ideia por linha.** Número grande, rótulo pequeno. Nunca uma frase cheia de números.

## Cores
| Nome | Valor | Uso |
|---|---|---|
| Claro | `#F0EAD8` | Texto e números |
| Fraca | `#BFC3BD` | Rótulo, texto de apoio |
| Aba parada | `#C9CCC6` | Nome da aba fechada, símbolo calado |
| Aba aberta | `#F4FFF9` | Nome sobre o verde |
| Verde | `#5FE6B8` | Seu, melhor, comprado, vencido, combina |
| Luz | `#37FFC0` | Brilho da Suprema pronta |
| Brasa | `#FF9A5A` | Perigo, falta, fortaleza por vencer |
| Pior | `#FFA08C` | Número que desce. Apagar: `#FFB09C` |
| Ouro | `#FFCF5A` | Moeda. Aviso `#FFD36A` |
| Tinta | `#2A1A0C` | Só sobre o osso |
| Fechado | `#8D908C` | Só sobre a laje fechada |
| Raridade | `#FFFFFF`, `#6FA8FF`, `#FFD84A`, `#FF8A2A` | Comum, Mágica, Rara, Lendária: 0, 1, 2 e 3 losangos. Texto corrido em lendário: `#FF9D45` |
| Vida, mana | `#C4201C`, `#2360D8` | Esferas |

**Contraste medido** no ponto claro de cada fundo:

| Fundo | Claro | Fraca | Verde |
|---|---|---|---|
| Chapa | 13,6 | 9,1 | 10,5 |
| Veludo | 12,2 | 8,2 | 9,4 |
| Laje | 9,2 | 6,2 | 7,1 |
| Laje escolhida | 5,8 | não usar | 4,5 |
| Laje tocada | 5,4 | não usar | 4,2 |
| Laje viva | 4,9; com `#F4FFF9`, 5,8 | não usar | não usar |
| Osso, com tinta | 7,1 | | |

Rótulo pequeno sobre laje escolhida: `#C8F5E4`. Sobre a tocada: claro.

## Letras
| Uso | Fonte | Tamanho |
|---|---|---|
| Nome do jogo | Almendra 700 | 62 |
| Botão de osso | Almendra 700 | 38 a 42 |
| Nome da peça, do lugar, da habilidade | Almendra 700 | 33 a 39 |
| Aba, botão calado | Almendra 700 | 27 |
| Nome de escolha, de grupo | Almendra 700 | 24 a 25 |
| Texto do poder | Alegreya Sans 700 | **24**, linha 27 a 28 |
| Apoio | Alegreya Sans 700 | 21 a 23 |
| Rótulo curto | Alegreya Sans 700 | 20 |
| Número grande | Alegreya Sans 800 | 31 a 50 |
| Poder no canto da casa | Alegreya Sans 800 | 20 |

- **Números sempre alinhados:** as fontes trazem algarismos antigos, que sobem e descem. Usar `FontVariation` com `lnum` ligado. `prova.gd` mostra como.
- **Número nunca em Almendra:** o 1 parece um i. Em "Usar 1 ponto", o 1 é Alegreya Sans.
- **Sombra** só no texto sobre a luta, a laje ou o veludo: preta, 2 para baixo. Na chapa, nenhuma.

## Como recortar para a Godot
As peças têm **o dobro** da medida de desenho, para telas de 1080. Os fundos têm uma vez e meia.

1. **Importar** com `mipmaps/generate` ligado, `fix_alpha_border` ligado e filtro `Linear Mipmap`.
2. **Nove partes: usar `CaixaRelicario`** (`fonte/godot/caixa_relicario.gd`). O `StyleBoxTexture` da Godot desenha o canto no tamanho do arquivo, e aqui sairia dobrado. A `CaixaRelicario` é um `StyleBox`: entra no `Theme` como qualquer outro.
3. **Peças soltas** (aros, casas, ícones): `TextureRect` com `EXPAND_IGNORE_SIZE`.
4. **Brancas** (`simbolo/`, `queda/`, `mapa/evento`, `botao/conta`): cor pelo `modulate`.
5. **Fundos** só nas telas cheias. Podem ser guardados com perda; os ícones e molduras, sem perda.

| Moldura | Arquivo | Corte no arquivo | Passa da borda | Menor tamanho |
|---|---|---|---|---|
| Grossa | `moldura/grossa` | 256 | 11 | 260 × 260 |
| Fina | `moldura/fina` | 136 | 6 | 140 × 140 |
| Fio | `moldura/fio` | 96 | 5 | 100 × 80 |
| Laje, 5 estados | `laje/*` | 60 | 0 | 64 × 62 |
| Osso, 3 estados | `botao/principal_*` | 150 aos lados, 70 em cima e embaixo | 0 | 270 × 90 |
| Cantos de escolha | `casa/escolhida` | 90 | 10 | 100 × 96 |

O fundo do cartão é `fundo/chapa`, esticado, no parâmetro `chapa` da `CaixaRelicario`.

## Peças e estados
Todos à vista em [`telas/c-estados.jpg`](telas/c-estados.jpg).

| Peça | Medida | Estados |
|---|---|---|
| **Aba** | Altura 70, y 3, primeira em x 22, 6 entre elas | Fechada `laje/normal`. Aberta `laje/viva`, com dois ossos. Tocada `laje/tocada` |
| **Aviso** | Círculo de 28 no canto da aba, 32 no Livro | Só com número maior que zero |
| **Botão de osso** | 336 × 100 | Normal, tocado, fechado. **Fechado diz porquê:** "Falta 300 de ouro" |
| **Botão calado** | Altura 74 a 84 | Normal, tocado, fechado |
| **Escolha** | 286 × 76 | Pode comprar: laje. A que se lê: tocada, mais cantos de osso. Comprada: ossos nos quatro lados e visto. Fechada: cadeado e "nível 4" |
| **Transformação** | 228 × 150, aro da Suprema de 84 | Os mesmos |
| **Casa de peça** | 74 a 118 | Fundo, halo da raridade a 45%, peça a 88%, aro, losangos no alto à esquerda, Poder embaixo à direita, seta verde embaixo à esquerda se for melhor |
| **Grau** | 30, passo 34 | Comprado, por comprar, e amarelo se vem de uma peça |
| **Habilidade na luta** | 94; Suprema 112; Esquiva 100; Atacar 156 | Abaixo |
| **Esfera** | 136 | `vazio`, líquido cortado pelo nível, `vidro`, `aro` por cima (145) |

**Habilidade na luta** (`fonte/godot/botao_de_luta.gd`): o aro ocupa 1,07 do que se toca; o ícone, 0,78 do aro.
| Estado | O que se vê |
|---|---|
| Pronta | Aceso |
| Carregando | Ícone cinza a 80%, fatia escura que encolhe, segundos num círculo **no pé do botão** |
| Sem mana | Ícone cinza, gota riscada no pé |
| Suprema pronta | Halo `#37FFC0` atrás, respira devagar |
| Estalar | Círculo de aro verde com os corpos ao alcance; sem corpos, cinza e "0" |

**Movimento:** tocar encolhe para 96% em 0,08 s e volta. Tela abre em 0,15 s, só com transparência. Nada mais se mexe. Com "menos movimento" ligado, nem isso.

**Símbolos:** um significado cada, o mesmo em todas as telas.
| Símbolo | Diz | Símbolo | Diz |
|---|---|---|---|
| `torre` | Fortaleza | `vela` | Ponto de viagem |
| `abadia` | Mosteiro | `porta` | Masmorra |
| `circulo` | Círculo | `mare` | Maré |
| `rolo` | Encomenda | `elo` | Combina; especializações |
| `grupo`, `alvo`, `junta` | Efeito em muitos, num só, puxa | `defesa`, `mana`, `cranio` | Protege, dá mana, exército |
| `fogo`, `gelo` | Elemento | `suprema` | Prêmio Lendário; grupo Suprema |

## As telas
Coordenadas: x, y, largura × altura.

### Todas as cheias
Veludo atrás. Abas em cima; engrenagem (1118, 4) e fechar (1192, 4), 68 × 66. Ouro (876, 19) e ferro (1008, 18) só onde se gasta: Herói e lojas. O painel da direita começa em x 944, com 320 de largura; o botão de osso fica debaixo dele, no polegar.

### Luta: [`c-luta`](telas/c-luta.jpg)
Medidas pelo centro. As de baixo prendem-se à borda de baixo; as de cima, à de cima.
| Peça | Centro | Lado |
|---|---|---|
| Atacar, Esquiva, Poção | (1174, 612), (1024, 642), (918, 600) | 156, 100, 94 |
| Habilidades 1 a 4 | (1036, 530), (1114, 458), (1220, 458), (1026, 388) | 94 |
| Suprema | (934, 466) | 112 |
| Vida, mana | (500, 640), (780, 640) | 136 |
| Lacaios | (640, 677) | 160 × 62 |
| Experiência | (640, 712) | 136 × 6 |
| Minimapa, Livro | (1180, 92), (1046, 72) | 150, 84 × 97 |
| Missão | direita em 1256, y 172 | letra 27 e 23 |
| Chefe | (640, 73) | 504 × 66 |
| Andar | (193, 575) | 150, nasce onde o dedo toca |

**Tela baixa (menos de 640 de altura):** esferas de 112, centro a 66 da borda. Os botões não encolhem. Ver [`c-luta-592`](telas/c-luta-592.jpg).
**Recorte e cantos:** tudo soma a margem de `get_display_safe_area()` do seu lado.

### Horda: [24](telas/c-horda-24.jpg) e [40](telas/c-horda-40.jpg)
O alto do meio troca o chefe por nome, cinco losangos de onda e "Faltam 39". A missão da direita some: uma voz por vez.
Para se ler, o mundo tem de ajudar:
- **O herói tem um aro verde no chão, visível por cima de quem o tapa.** Sem ele, perde-se entre 40.
- **Só elite e chefe têm aro laranja.** Inimigo comum não tem aro nem barra de vida.
- **A roupa dos comuns** fica um pouco mais apagada do que a dos lacaios. A testa verde do lacaio não pode ser imitada por inimigo.

### Herói: [`c-bolsa`](telas/c-bolsa.jpg)
Janela de costelas (9, 82) 410 × 506; casas de 84 em x 20 e x 324, y 126, 266 e 406; quatro números (20, 596) 388 × 104; vestida (434, 100) 184 × 492; nova (628, 92) 294 × 508; bolsa em x 936, y 96, 4 × 6 casas de 74, passo 81.

### Habilidades: [`c-habilidades`](telas/c-habilidades.jpg)
A árvore é uma **costela:** a habilidade é a cabeça, os ajustes são as costelas, as transformações o fim da espinha.
| Zona | Lugar |
|---|---|
| Seis grupos | (14, 88) 178 × 70, passo 77. Grupo fechado: cadeado e "nível 6" |
| Especial (especializações), Builds (as três guardadas) | (14, 570) e (14, 642), 178 × 64 |
| Habilidades do grupo | (206, 86), altura 82. Com mais de 2: só o ícone de 82; o nome fica embaixo |
| Pontos | (716, 90) |
| Habilidade | Aro de 112 em (561, 226); nome à esquerda; graus (632, 222); mais (822, 184) 94 × 84 |
| Ajustes | (206 e 630, 292 e 376) 286 × 76. A costela acende do lado comprado |
| Transformações | (206, 447 e 688, 462) 228 × 150 |
| Barra | Centros em y 666, x 318, passo 80, 68 de lado; Suprema 78 em x 650 |
| Aviso da barra | (722, 634). **Só o que falta:** "Falta defesa". Nada falta, nada aparece |
| Leitura | (944, 96) 320 × 408; Provar (928, 524) 336 × 74; osso |

**Mudei do esboço da árvore:** as seis luzes da barra viraram uma frase com o que falta; o número em cada grupo saiu, porque com pontos na mão quase todos teriam um.
**Botão de osso:** "Usar 1 ponto", "Trocar" (se o ramo já tem outra) ou "Tirar". Provar só aparece no que ainda não é dele.
**Tocar na casa da barra** e depois numa habilidade troca as duas.

### Mapa: [por vencer](telas/c-mapa.jpg), [vencida](telas/c-mapa-viagem.jpg)
Mapa (14, 84) 916 × 622, moldura fina sem chapa. Arrastar move, dois dedos aproximam, tocar no marco abre o painel.
| Marco | Forma |
|---|---|
| Fortaleza por vencer | Aro de garras, torre brasa, 84 a 92 |
| Vencida | Aro de osso, torre verde, visto e vela, 80. As luzes da vila passam a verdes |
| Mosteiro | Aro de osso, abadia e vela, 88 |
| Masmorra | Laje quadrada, 58; só aparece com a fortaleza vencida |
| Evento | Losango, com o tempo por baixo |
| Você | Seta branca com halo |

Marco menor que 84 tem área de toque de 84. Botão de osso: "Ir até lá" marca o caminho e fecha; "Viajar" só onde há vela.
**A imagem do mapa** tem hoje as luzes das vilas pintadas. Para mudarem com a vitória: gerar uma versão por estado, ou pôr um halo tingido por cima. `pecas_c.py mapa` gera.

### Missões: [`c-missoes`](telas/c-missoes.jpg)
Três cartões em x 24, 442 e 860, y 98, 396 × 492. **Sempre três,** de tipos diferentes. Cada um: foto do lugar, tipo, nome, uma medida, **o prêmio**. O seguido tem moldura grossa e o osso "Ir até lá"; os outros, "Seguir".

### Loja, um molde: [Ferreiro](telas/c-ferreiro.jpg), [Mercador](telas/c-mercador.jpg)
| Zona | Lugar | Rui | Aldara |
|---|---|---|---|
| Abas | topo | Melhorar, Trocar linha, Gravar, Desmanchar | Comprar, Vender, Recomprar |
| Quem | janela (4, 86) 320 × 472, nome (20, 562) 288 × 142 | Fala curta | Tempo das peças novas |
| Peças | (330, 92) 342 × 608 | No corpo e na bolsa, 3 colunas de 94 | Seis casas de 118 com preço |
| Comparar | (698, 100) 566 × 484 | Agora e Depois | No corpo e Com este |
| Preço | (698, 614) 218 × 86 | Ouro e ferro | Ouro |
| Osso | canto | Melhorar | Comprar |

O preço que não dá para pagar fica na cor Pior, e o osso fecha com "Falta 300 de ouro". Vender e Desmanchar em lote são botões calados debaixo da grade, com confirmação.

### Prêmio: [`c-premio`](telas/c-premio.jpg)
A luta para e escurece. Três cartões de 372; tocar escolhe, o osso confirma. **Dois toques de propósito:** não há volta. A linha de baixo diz se serve à barra dele, em verde, ou o que lhe falta, em cinza.

### O que cai no chão: [`c-queda`](telas/c-queda.jpg)
| | Feixe, largura × altura | Chão | Nome |
|---|---|---|---|
| Comum | nenhum | nada | não |
| Mágica | 22 × 90 | halo | não |
| Rara | 34 × 210 | halo | com 2 losangos, letra 22 |
| Lendária | 58 × 400, miolo branco | halo, aro duplo que gira | com 3 losangos, letra 26 |

A altura diz a raridade a quem não vê a cor. Na Godot: `queda/feixe` num plano virado para a câmera, soma de luz, sem sombra. A peça no chão pode ser o próprio ícone, virado para a câmera. **Nome só do que está a até 6 m;** com mais de três, só o melhor.

### Início: [`c-inicio`](telas/c-inicio.jpg), [código](telas/c-inicio-codigo.jpg)
Três janelas de costelas em x 20, 320 e 620, 288 de largura. Lugar vazio mostra "Novo herói"; com os três cheios, some. Tocar no herói escolhe, e o painel muda. "Continuar" já abre no último jogado: **um toque para jogar**. Apagar pede confirmação e oferece o código antes.
O código da imagem é exemplo. Se o verdadeiro for longo, mostrar o começo e o fim; Copiar leva tudo.

## Peso
- 171 arquivos, 4,6 MB em PNG e JPG.
- **55 MB de memória de vídeo** se tudo estiver carregado sem compressão. Não pode estar: a luta precisa só dos aros, dos ícones da barra, das esferas e da laje. Carregar cada tela ao abrir e soltar ao fechar.
- **Se pesar,** cortar primeiro `moldura/amendoa` e os fundos para metade.
- **Desenhos:** a cena da prova na Godot, que não é a tela de luta, fez 78. Juntar aros, símbolos e ícones da luta numa folha (`AtlasTexture`) baixa isso.

## O que foi visto e o que não foi
- **Visto:** todas as telas, abertas uma a uma. Horda com fotos do nosso protótipo: 39 e 23 de pé, com os nossos modelos. Peças, botões e letras dentro da Godot.
- **Com 40 em 1280 × 720 lê-se,** com o aro no herói. A interface cobre cerca de 24% da tela; em 1280 × 592, cerca de 27%. É conta pelas medidas, com o direcional e a barra do chefe incluídos.
- **Fraco:** em 592 de altura, quem vem de baixo entra atrás das esferas. A câmera devia pôr o herói um pouco acima do meio nessas telas.
- **Fraco:** inimigo atrás dos botões da direita não se vê. Vale um sinal na borda quando ele prepara um golpe.
- **Por ver:** celular de verdade, toque com o robô, a tela de luta montada na Godot, "Letra maior", telas em pé, os ícones das outras classes.
- **Exemplo, não regra:** números, textos de fala, tempos e prêmios das imagens. Vale o que estiver nos dados.
