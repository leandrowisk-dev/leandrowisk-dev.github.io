# A gente do mosteiro — Modelo

Aldara Tourém, Rui Fragoso e Telo Alvão são variantes do [lacaio](../lacaio-do-ermo/modelo.md): corpo, capa, linho, pesos, os 58 ossos e o
atlas saem dos `.glb` aprovados dele, sem mudar um píxel nem um vértice do que fica. As peças novas são geradas e pintadas por código.

![Os três, frente e costas](preview.png)

## Ficheiros
| Ficheiro | O que faz |
|---|---|
| `<nome>/<nome>.glb` e `.fbx`; `_leve.glb` e `_leve.fbx` | os modelos, com as duas ações de cada um ([`animacao.md`](animacao.md)); descanso em T-pose |
| `modelo.py` | comanda tudo: `glb`, `fbx`, `poses`, `medir`, `imagens` ou `tudo` |
| `montagem.py`, `pecas.py`, `tinta.py` | cortar e juntar; geometria das peças; pintura |
| `poses.py`, `poses.json` | pose parada e alto do gesto: os números e o resultado por osso |
| `regua.py`, `fotos.py` | folgas em mm; as duas imagens |
| `cranio_sem_risco.py` e a pasta | o bloco do crânio repintado sem o risco |
| `<nome>/design.json` | gerado, só para o inspetor |

## Números
| | Cheia | KB | Leve | KB |
|---|---|---|---|---|
| Aldara | 13 740 | 2 238 | 4 820 | 839 |
| Rui | 12 332 | 2 103 | 4 672 | 797 |
| Telo | 13 514 | 2 226 | 4 410 | 814 |

Os KB contam com as ações. **`modelo.py glb` e `modelo.py fbx` regravam os ficheiros sem elas:** depois, corra sempre `animacao.py aplicar` e `animacao.py fbx`.

Uma malha, um material opaco de uma face (`doubleSided: false`), como o do lacaio, 58 ossos (52 Mixamo e 6 `sec_*`), no máximo 3 influências por vértice. Textura de 1024 na cheia e 512 na leve,
**a mesma imagem nas três pessoas**. Inspetor com `"problemas": []` nos seis `.glb`.

## Peças
| Quem | Objeto em `pecas.py` | Técnica | Osso |
|---|---|---|---|
| Aldara | `veu` | calota de pano sobre o crânio, com avesso | `Head`; na barra, quase só `sec_capa` |
| | `chapeu` | revolução amolgada, tombada 8°; pintura em disco, visto de cima, sem emenda | `Head` |
| | `tabuleiro`, `pao`, `rolo`, `novelo` | tábuas e sólidos, já no lugar | `sec_arma` |
| | `correia` | duas tiras de couro cosido, assentes na palha; a mesma pintura das tiras do Rui | os pesos da palha que tem por baixo; de z 1085 para baixo passa a `sec_arma` |
| Rui | `avental_pala` | pala redonda de couro grosso, com avesso inteiro | `sec_capa`; na queda, 60% do painel vizinho |
| | `avental_aba` | peitilho e avental numa folha só, do peito ao joelho, por fora da pala | os da pala em cima, `sec_linho` de z 1080 para baixo |
| | `avental_tiras` | duas tiras dos cantos do peitilho, cruzadas nas costas | os mesmos pesos da pala |
| | `avental_cinta` | cinta com nó e duas pontas atrás | `sec_linho` à frente, `Spine` dos lados e atrás |
| | `franja` | as pontas da camada de baixo da capa do lacaio | os mesmos pesos da pala |
| | `cabo`, `ferro` | tubo e revolução | `sec_arma` |
| Telo | `capuz` | a mesma calota do véu, com uma bainha virada a toda a volta do rosto: 18 de largura, 11 acima do pano | `Head`; em volta do pescoço, `sec_capa` |
| | `bico` | tubo oval sobre a palha; a raiz nasce da superfície do capuz, sem degrau | `Head` → `sec_capa` → `sec_capa_T` |
| | `escada`, `remendo` | tábuas, tubos e corda | `sec_arma` |

Do corpo sai a roçadoura; no Rui, também a palha tapada e as pontas do linho; em Aldara e Telo, o crânio debaixo do pano. As pontas do linho
do Telo têm metade do comprimento.

## O que mudou do design
| Pedido | Ficou | Porquê |
|---|---|---|
| Barra do véu em z 1335 | cerca de 40 mais alta e mais larga (±160) | ali já é palha: furava-a |
| Pala quadrada de tampo plano | pala redonda: cai 27° a 32° do pescoço ao ombro (à frente e atrás, 38°) e vira para baixo depois dele | lia-se como uma caixa ou mesa pousada nos ombros |
| Aba pendurada debaixo da pala | peitilho e avental numa peça só, por fora da pala, de z 1300 a 380, com cinta a z 1010 | tem de se ver de onde o avental sai |
| Costas iguais à frente | barra de trás 80 mais alta que a dos ombros, em curva; tiras em cruz, nó da cinta e palha à vista | lê-se como avental também de costas |
| Franja escondida | a camada de baixo da palha aparece dos lados e atrás, até 24 mais aberta | recorta a barra do couro |
| Cintura da aba, 110 de meia largura | 90 | passagem do antebraço esquerdo |
| Bojo do malho Ø 110 | Ø 140 (27% maior), com face plana clara de Ø 104 | é o que diz ferreiro a 42° |
| Cabeça do malho em (-340, -340, 58) | (-340, -368, 73) | assentar no chão e livrar o pé direito |
| Capuz e bico em burel castanho #4F3A2A | o mesmo burel, tingido: #42454F, crista #5F6371, vale #292B33. É o `pano_azul` do design (#5F6375), escurecido | a 42°, o castanho liso lia-se como cabelo com franja e rabo de cavalo; em cinzento-pardo, perdia-se na palha e lia-se como cabelo grisalho |
| Rolo de 10 na abertura do rosto, da cor do capuz | bainha clara #957950, cosida, repetida na barra do pescoço e na ponta do bico | separa o pano do osso; sem a linha escura da testa nem a da raiz do bico |
| Correia da cor da madeira | couro | tinha veio e nós de tábua |
| Correia em x ±200 no tabuleiro | ±164 | os antebraços passam por fora no gesto |
| Palmas de Aldara em (±262, -330, 985) | (±270, -318, 966), por fora da borda | os ossos da mão entravam na tábua |
| Tabuleiro avança 130 | 105 | alcance do braço direito |
| Malho sobe 180 | 140, e vem 32 para a frente | o antebraço tocava na barra da pala |
| Palma esquerda do Rui a 905 e do Telo a 1030 | 921 e 1072 | as duas mãos sobrepunham-se |
| Escada em (-170, -320) | 16 mais à frente e 4 mais fora | degrau de z 1120 e canto da capa |
| Tronco do Telo desenrola até 5° no gesto | até 8° | o mesmo canto |
| Palma do Telo virada para baixo | polegar 38° para cima, no mesmo ponto | o braço passava de 60° da vertical; assim fica em 48°, cotovelo em 61° |
| Joelhos a 5° e 8° (Aldara, Telo) | 10° | com menos, os pés saem do chão |

## Uma face só
Medido com uma grelha de raios na pose parada, de baixo, de lado, de trás e a 42°, contando os que só encontram faces de costas (ver-se-ia o fundo
através da peça). Nas cheias, até 3 em mais de 12 000 por vista; nas leves, até 12 em 19 000 (Rui, de baixo). São pontos isolados na junta
das peças; o lacaio tem até 2. As imagens daqui seguem a mesma regra de `vitrine.py`: a câmara não vê as costas,
e só faz sombra a face virada para a luz. Na `_leve` do lacaio, e por isso na da Aldara e na do Telo, o avesso da camada de baixo da palha passa até
uma dezena de mm à frente dela: com uma face não se vê, mas um motor que projete a sombra das costas pode escurecer essa faixa.

## Folgas
`python3 modelo.py medir`, cheia e leve, parado e gesto. Quase nada se cruza; o que resta está escondido ou é contacto:

| Par | Quanto entra, mm |
|---|---|
| Véu e chapéu com o crânio, debaixo da aba | até 1,3 |
| Bainha do capuz com o queixo do Telo | até 0,9, nas duas ações |
| Peitilho do Rui na barra da pala, cheia | encosta, 0,0 |
| Correia de Aldara na palha | cheia: 2,5 só no gesto; leve: até 1,8 |
| Mãos no tabuleiro | até 2,6 |
| Mãos no cabo e no montante, cheia | até 6 |
| As mesmas, na leve | até 14; as do lacaio, no cabo da roçadoura, 11 a 14 |

A boca do bico entra no capuz de propósito. Nas duas ações do Telo, a escada fica a 45 ou mais do capuz e a 15,1 ou mais da capa. Folgas abaixo do pedido: escada à capa no gesto, 2,4 (alvo 12); antebraço do Rui à aba no gesto, 12 na leve
(alvo 15); correia à palha, 1 (alvo 4).

## Simplificações
- O avesso das peças repete quatro remendos de forro; o fundo do tabuleiro é uma tábua só.
- As duas metades de cada pano usam a mesma pintura, espelhada. O chapéu não: ali a emenda dava uma risca clara a 42°, porque o mipmap trazia
  o branco do véu, que é vizinho no atlas.
- Em T-pose os braços atravessam a queda da pala do Rui, como atravessam os painéis da capa do lacaio. Com os braços descidos, não.
- As mãos da leve têm dedos em bloco (malha do lacaio): apertam o cabo e o montante como as dele apertam a roçadoura.

## Uso
- **Godot:** importe o `.glb`; em Advanced > Skeleton3D, `BoneMap` com `SkeletonProfileHumanoid` (reconhece os nomes Mixamo). Os `sec_*` ficam fora do mapa.
- **Unity:** `.fbx`, Rig = Humanoid. O metal e a suavidade vêm numa imagem só.
- **Mixamo:** envie o `.fbx` da cheia. O que está em `sec_arma` não acompanha as mãos em animações de lá.
- **Web:** `GLTFLoader` do three.js, sem mais nada.
- **Pose sem Python:** `poses.json` traz translação e quaternion locais por nó; é só copiá-los.

## Para o Animador
- `poses.Pessoa(quem).pose("parado")` devolve as matrizes de cada osso com o motor de `acoes_novas.py`. `POSES` tem os números de partida.
- `sec_arma` de Aldara é o deslocamento do tabuleiro desde a T-pose (na pose parada, zero). No Rui e no Telo, a origem é o ponto da mão direita.
- Os painéis `sec_capa_E` e `sec_capa_D` têm de copiar os braços: a correia e a queda do avental vão com eles.
- `sec_linho` do Rui: -14° no parado e -8° no gesto, para a aba cair a prumo.

## Decisões do Diretor
Uma face nos seis `.glb`. O tronco do Telo fica a 8° no gesto. A correia da Aldara fica encostada à palha.
