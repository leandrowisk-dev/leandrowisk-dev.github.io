# A gente do mosteiro — Modelo

Aldara Tourém, Rui Fragoso e Telo Alvão são variantes do [lacaio](../lacaio-do-ermo/modelo.md): corpo, capa, linho, pesos, os 58 ossos e o
atlas saem dos `.glb` aprovados dele, sem mudar um píxel nem um vértice do que fica. As sete peças novas são geradas e pintadas por código.

![Os três, frente e costas](preview.png)

## Ficheiros
| Ficheiro | O que faz |
|---|---|
| `<nome>/<nome>.glb` e `.fbx`; `_leve.glb` e `_leve.fbx` | os modelos, em T-pose, sem animações |
| `modelo.py` | comanda tudo: `glb`, `fbx`, `poses`, `medir`, `imagens` ou `tudo` |
| `montagem.py`, `pecas.py`, `tinta.py` | cortar e juntar; geometria das peças; pintura |
| `poses.py`, `poses.json` | pose parada e alto do gesto: os números e o resultado por osso |
| `regua.py`, `fotos.py` | folgas em mm; as duas imagens |
| `cranio_sem_risco.py` e a pasta | o bloco do crânio repintado sem o risco |
| `<nome>/design.json` | gerado, só para o inspetor |

## Números
| | Cheia | KB | Leve | KB |
|---|---|---|---|---|
| Aldara | 13 623 | 2 108 | 4 743 | 716 |
| Rui | 11 014 | 1 936 | 3 776 | 653 |
| Telo | 13 399 | 2 129 | 4 246 | 697 |

Uma malha, um material opaco, 58 ossos (52 Mixamo e 6 `sec_*`), no máximo 3 influências por vértice. Textura de 1024 na cheia e 512 na leve,
**a mesma imagem nas três pessoas**. Inspetor com `"problemas": []` nos seis `.glb`.

## Peças
| Quem | Objeto em `pecas.py` | Técnica | Osso |
|---|---|---|---|
| Aldara | `veu` | calota de pano sobre o crânio, com avesso | `Head`; na barra, quase só `sec_capa` |
| | `chapeu` | revolução amolgada, tombada 8° | `Head` |
| | `tabuleiro`, `pao`, `rolo`, `novelo` | tábuas e sólidos, já no lugar | `sec_arma` |
| | `correia` | duas tiras assentes na palha | os pesos da palha que tem por baixo; de z 1085 para baixo passa a `sec_arma` |
| Rui | `avental_pala` | pele de couro com quina e queda | `sec_capa`; na queda, 60% do painel vizinho |
| | `avental_aba` | folha cavada na cintura | `sec_capa` em cima, `sec_linho` de z 1080 para baixo |
| | `franja` | as pontas da camada de baixo da capa do lacaio | os mesmos pesos da pala |
| | `cabo`, `ferro` | tubo e revolução | `sec_arma` |
| Telo | `capuz` | a mesma calota do véu | `Head`; em volta do pescoço, `sec_capa` |
| | `bico` | tubo oval sobre a palha | `Head` → `sec_capa` → `sec_capa_T` |
| | `escada`, `remendo` | tábuas, tubos e corda | `sec_arma` |

Do corpo sai a roçadoura; no Rui, também a palha tapada e as pontas do linho; em Aldara e Telo, o crânio debaixo do pano. As pontas do linho
do Telo têm metade do comprimento.

## O que mudou do design
| Pedido | Ficou | Porquê |
|---|---|---|
| Barra do véu em z 1335 | cerca de 40 mais alta e mais larga (±160) | ali já é palha: furava-a |
| Tampo do avental plano | a cumeeira vai de ombro a ombro e cai até 50 nas quinas da frente e de trás | plano, lia-se como uma caixa ou mesa |
| Franja escondida | pontas abertas até 46 para fora; a barra de trás do couro sobe 16 | é a beirada clara que recorta o quadrado |
| Cintura da aba, 110 de meia largura | 90, com as beiras recuadas | passagem do antebraço esquerdo |
| Correia em x ±200 no tabuleiro | ±164 | os antebraços passam por fora no gesto |
| Palmas de Aldara em (±262, -330, 985) | (±270, -318, 966), por fora da borda | os ossos da mão entravam na tábua |
| Tabuleiro avança 130 | 105 | alcance do braço direito |
| Malho sobe 180 | 140, e vem 32 para a frente | o antebraço tocava na barra da pala |
| Palma esquerda do Rui a 905 e do Telo a 1030 | 921 e 1072 | as duas mãos sobrepunham-se |
| Escada em (-170, -320) | 16 mais à frente e 4 mais fora | degrau de z 1120 e canto da capa |
| Tronco do Telo desenrola até 5° no gesto | até 8° | o mesmo canto |
| Palma do Telo virada para baixo | polegar 38° para cima, no mesmo ponto | o braço passava de 60° da vertical; assim fica em 48°, cotovelo em 61° |
| Joelhos a 5° e 8° (Aldara, Telo) | 10° | com menos, os pés saem do chão |
| `dupla_face: false` | duas faces no `.glb` | pedido do Diretor. Todas as peças novas têm avesso: pode ser desligado |

## Folgas
`python3 modelo.py medir`, cheia e leve, parado e gesto. Quase nada se cruza; o que resta está escondido ou é contacto:

| Par | Quanto entra, mm |
|---|---|
| Véu e chapéu com o crânio, debaixo da aba; capuz com o queixo | até 1,3 |
| Correia de Aldara na palha | cheia: 2,5 só no gesto; leve: até 1,8 |
| Mãos no tabuleiro | até 2,6 |
| Mãos no cabo e no montante, cheia | até 6 |
| As mesmas, na leve | até 14; as do lacaio, no cabo da roçadoura, 11 a 14 |

A boca do bico entra no capuz de propósito. Folgas abaixo do pedido: escada à capa no gesto, 2,4 (alvo 12); antebraço do Rui à aba, 14
(alvo 15); correia à palha, 1 (alvo 4).

## Simplificações
- O avesso das peças repete quatro remendos de forro; o fundo do tabuleiro é uma tábua só.
- As duas metades de cada pano usam a mesma pintura, espelhada.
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

## Dúvidas para o Designer
1. **Duas faces ou uma?** O design pede uma e o pedido do Diretor pede duas. Na leve, com duas, aparecem as faixas escuras entre as camadas da
   capa que o lacaio já tinha. Sugiro uma.
2. **Tronco do Telo no gesto.** Para voltar aos 5°, a escada tem de se afastar mais uns 15 mm do corpo ou perder o degrau de z 1120.
