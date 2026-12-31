# Telas novas: coisas de verdade, uma luz, uma escolha

Imagens a 2560 × 1184 (a tela de 1280 × 592 em dobro): `1-luta.jpg`, `2-inventario.jpg`, `3-arvore.jpg`
(a árvore toda), `3b-ramo.jpg` (o galho de uma habilidade), `4-mapa.jpg`. `antes-depois.jpg` põe cada
uma ao lado da de hoje. Nada disto está no jogo ainda.

## A ideia, e por quê

As telas de hoje falham por uma razão só: são formulários vestidos. A mesma moldura em tudo, o mesmo
peso em tudo, ornamento desenhado por código, e uma cortina no lugar de um sítio. O jogador não sabe
para onde olhar nem onde está.

A direção nova troca a moldura pelo objeto. Cada tela é **um lugar do mundo do Venâncio, com uma luz**:

- **Luta: o báculo.** Um só ferro forjado, deitado no fundo. Segura a vida, o exército e a mana, e enrola à volta do polegar. Não há rodas soltas.
- **Herói: a cripta de São Romão.** Ele de pé no arco, as peças em seis nichos, a bolsa de couro pendurada.
- **Habilidades: o castanheiro morto.** O que ele aprendeu corre como luz pelas fissuras da casca.
- **Mapa: o pergaminho na mesa.** Lacre vermelho por vencer, lacre preto com vela o que já é dele, fio vermelho o caminho.

O lacre de cera vermelha é o que une tudo: **onde há lacre, é ali que se decide.** Um por tela, sempre
no mesmo canto.

## Regras de uso (iguais em todas as telas)

1. Abas em cima à esquerda, na mesma ordem: Herói, Habilidades, Mapa, Missões. Fechar em cima à direita. O lacre em baixo à direita.
2. Da luta: um toque no livro abre a última aba; o segundo troca de aba. Tocar no minimapa abre logo o mapa.
3. Lê-se em três passos: a cena, o que se tocou (cantos claros à volta), o lacre.
4. Botão que não decide é chapa de ferro, pequeno. Nunca dois lacres.
5. Estado nunca só por cor:

| Onde | Estado | Sinal |
|---|---|---|
| Luta | pronta | desenho aceso |
| | em espera | ponteiro escuro e número |
| | sem mana | cinza, gota com o custo |
| | sem corpo no chão | cinza, caveira riscada |
| | suprema pronta | aro de luz |
| Árvore | tem / pode / falta | certo cheio / aro com mais / cadeado |
| Bolsa | raridade | losangos: 1 mágico, 2 raro, 3 lendário |
| | melhor / pior | seta para cima / para baixo |
| Mapa | por vencer / seu | torre em relevo / vela acesa |

6. Raridade pinta a peça e o nome dela, nunca a tela.

## Medidas (em 1280 × 592)

- Atacar 136 de fora a fora; habilidades e esquiva 84 de toque; suprema 100; poção 80. Mínimo pedido: 67.
- Entre centros de habilidades vizinhas há 90, ou seja, 6 entre toques de 84. A nossa regra é 12. Foi o preço de encolher o arco 16% (raio 176 para 148). Em código, o toque vai para o centro mais perto; falta provar com polegar.
- Textos: 20 a 24 corpo, 27 a 36 título, 40 a 46 número ou nome principal. Mínimo 20.
- Fatia segura: nada de tocar a menos de 24 da beira, salvo a suprema (10), que recua com o recorte do celular.

## Letras e cores

- **IM Fell Double Pica SC** (OFL): títulos e o lacre. **Alegreya Sans 700 e 800** (OFL, já no jogo): tudo o que se lê depressa. Licenças em `fonte/letras/`.
- Osso `#EDE3CC` texto, `#B9AD97` texto fraco, `#7CF0C0` dele ou melhor, `#FF9C86` pior, `#FFD9A0` o que se tocou, `#FF9A45` lendário, `#F3CF55` raro, `#7FB0F5` mágico.
- Materiais: ferro forjado gasto, latão velho só na suprema e em pregos, cera, couro, pedra, casca, pergaminho. Nada de dourado liso, nada de veludo.

## Peças, corte e peso

`python3 fonte/peso.py` mede. Tamanhos já reduzidos para o jogo, em WebP:

| Peça | Tamanho | Peso | Como se corta |
|---|---|---|---|
| Báculo | 1380 × 640 | 66 KB | esquerda (globos) e direita (arco), presos cada um ao seu canto; a haste estica |
| Barra do chefe, aro do minimapa, livro | 1920 × 300 | 21 KB | três recortes; a barra em três fatias |
| Cripta | 1600 × 740 | 109 KB | fundo inteiro |
| Castanheiro | 1600 × 740 | 146 KB | fundo, mais a camada de luz (falta fazer) |
| Galho | 1600 × 740 | 111 KB | um só para as 12 habilidades |
| Mesa e pergaminho | 1920 × 888 | 159 KB | fundo; lacres e velas à parte (falta fazer) |
| Bolsa, lacre, chapa | | 52 KB | bolsa inteira; lacre em três fatias; chapa em nove |
| 14 desenhos de habilidade | 160 × 160 | 46 KB | atlas |
| IM Fell | | 192 KB | cortada às letras usadas cai muito |

**Entram cerca de 0,9 MB. Podem sair 3,5 MB** (`luta.png`, `telas.png`, `vale.jpg`, `veludo.jpg`,
`amendoa.png`, `chapa.jpg`), se nenhuma outra tela ainda os usar. Conte mais uns 0,3 MB para as camadas
que faltam. A página não deve crescer. Os pesos dentro do pacote do Godot têm de ser medidos lá.

Memória de vídeo sem compressão: luta 6 MB; cada fundo 5 a 7 MB. Só um fundo carregado de cada vez.

## Como se constrói no Godot

- **Luta.** Atlas com o ferro; o líquido dos globos é um shader com máscara redonda; espera é um shader de ponteiro. Nove desenhos e um ferro: cabe em poucas chamadas com atlas único.
- **Herói.** Fundo com nichos vazios (`python3 fonte/cripta.py vazia`) e o Venâncio 3D do jogo por cima, com duas luzes iguais às da imagem: quente da esquerda, verde por trás. A peça tocada já aparece no corpo antes de vestir.
- **Árvore.** Duas imagens por cena, apagada e acesa, e um mapa que diz de que galho é cada ponto. Um shader mistura as duas por galho e faz a luz subir ao gastar o ponto. `fonte/arvore.json` e `fonte/ramo.json` trazem os nós e as curvas. O galho serve às 12: mudam os desenhos e os nomes.
- **Mapa.** Fundo sem marcas; lacres, velas, fio, anel e nomes por cima, nas posições de `locais.json` e `mundo.json`.
- Texto é sempre texto, nunca pintado na imagem.

## O que ficou de fora e precisa de lugar

- **Opções** (a engrenagem de hoje). Proposta: ao lado do fechar, do mesmo tamanho, em todas as telas.
- **Trancar, Ver mais e os atributos** da tela do herói. Proposta: trancar segurando a peça; atributos ao tocar nos quatro números.
- **Especializações** e **Apagar tudo** da árvore. Proposta: três nós na raiz do tronco; apagar dentro de Minhas builds.
- **Perigo** em caveiras no mapa: as imagens trazem o nível no lugar dele.

## O que é ilustração nestas imagens

- Os números da comparação de peças, do ouro e dos atributos são exemplos, não saíram do jogo.

- As telas mostram um herói de nível 7, com 6 pontos gastos e 1 por usar, conforme `arvore_livre.json`.
- "Nível 7" em Vilar do Ermo e "acaba em 4:12" são exemplos: não achei nível por fortaleza nos dados.
- "145 m" foi medido no fio desenhado, não na estrada do jogo.
- Viajar para uma fortaleza por vencer leva ao ponto dele mais próximo. É proposta de regra.

## Licenças

Texturas e luz do Poly Haven, CC0: `fabric_leather_02`, `brown_leather`, `dark_rock_02`, `bark_brown_02`,
`wood_table_worn`, `velour_velvet`, `sepulchral_chapel_basement`. O Venâncio, o lacaio, o livro e as peças
são os modelos do Estúdio de Personagens, sem alteração.

## Refazer

As texturas ficam fora do repositório, em `$NOVA_TMP/tex/`. Depois, em `fonte/`: `python3 desenho_mapa.py`,
`luta.py`, `icones.py`, `pecas.py`, `cripta.py`, `arvore.py`, `arvore.py ramo`, `mapa.py`; no fim
`bash monta.sh <tela>` e `bash guarda.sh <tela> <nome>`.
