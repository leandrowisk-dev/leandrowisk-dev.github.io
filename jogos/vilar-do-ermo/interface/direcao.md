# Três direções para a interface

> **Escolhida pelo usuário em 2026-12-27: C, Relicário.**

**Para escolher:** [as três lado a lado](escolha.jpg), depois [A](proposta-a.jpg), [B](proposta-b.jpg) e [C](proposta-c.jpg). Telas em 2560 × 1440 na pasta `telas/`.

São imagens de conceito, ainda não funcionam. O lugar, o Venâncio e as peças são os nossos modelos. Os números são exemplo. A arrumação é igual nas três; muda só o estilo.

## A minha recomendação: C, Relicário
1. **Lê melhor.** Letra clara em fundo escuro: 13 para 1 de contraste no cartão. Na A é 9,5 para 1.
2. **É dele.** Osso, prata e verde-água já estão na lanterna, no capuz e nos lacaios.
3. **Separa as cores.** Laranja, amarelo e azul só aparecem nas peças. Na B, a brasa parece Lendário.
4. **Não parece outro jogo.** A B é a mais bonita de longe, mas é a mais próxima do gótico que todo jogo do gênero usa.

**A segunda é a A.** É a mais original e a que melhor conta a história. Perde por ser clara: abrir uma página clara no meio de um jogo escuro cansa à noite.

## As três
| | A. Livro do Venâncio | B. Ferro e pedra | C. Relicário |
|---|---|---|---|
| **Paleta** | Pergaminho `#cdb27e`, tinta `#24140a`, couro `#4a2f20`, ouro `#c9963f`, azul-noite `#25406e`, cera verde `#2c6e60` | Ferro `#4b4a4b`, pedra `#45433f`, chapa `#262220`, texto `#efe6d8`, luz de vela | Osso `#d9c9a1`, prata `#7f8488`, chapa `#262b30`, veludo `#3d1f3d`, luz `#37ffc0` |
| **Letras** | Grenze Gotisch e Alegreya | Texturina e Faustina | Almendra e Alegreya Sans |
| **Molduras** | Filete e ramos a tinta; ouro só no herói e no escolhido | Cantoneiras rebitadas, arco de igreja | Ossos encadeados, volutas de prata, costelas em volta do herói |
| **Vida e mana** | Tinteiros com aro de latão | Rosáceas de vitral | Vidro preso por garras |
| **Desenho das habilidades** | Gravura a tinta | Figura com luz de brasa | Figura com luz dos mortos |
| **Botão principal** | Lacre de cera | Barra de ferro com vela por trás | Placa de osso entalhada |
| **Risco** | Letra gótica cansa em texto longo: só em títulos. Raridade perde força no claro | Genérica; ferrugem e textura sujam em tela pequena | Osso demais vira festa de caveira: um crânio por tela, no máximo dois |

## Estados do botão
Iguais nas três, e nenhum depende só da cor.

| Estado | O que se vê |
|---|---|
| Pronto | Desenho aceso |
| Carregando | Desenho cinza, sombra que gira, segundos no pé do botão |
| Falta mana | Desenho cinza e gota riscada |
| Suprema pronta | Aro só dela, velas acesas, luz em volta |
| Tocado | Encolhe um pouco e clareia |
| Escolhido (peça, aba) | Moldura a mais, em relevo |

Raridade: cor e losangos (nenhum, 1, 2 ou 3), como hoje.

## Quanto custa
| | A | B | C |
|---|---|---|---|
| Desenhos da interface, em 1× | 0,35 MB | 0,33 MB | 0,27 MB |
| Memória de vídeo, sem comprimir | 10 MB | 10 MB | 9 MB |

- **Medido** nos arquivos deste conceito, em WebP a metade do tamanho. Os 45 ícones de peça a 128 px somam mais 0,12 MB nas três.
- **Letras:** A 235 KB, B 153 KB, C 368 KB (dois pesos), arquivos inteiros. Cortadas para o português devem cair; falta medir.
- **Desenhos por quadro (palpite):** 15 a 25 na luta, com tudo numa folha só. Medir na primeira tela.
- **Molduras** são de nove partes. Relevo e desgaste vêm pintados; não há efeito em tempo real.
- **O herói** na bolsa seria o modelo do jogo com luz própria. Ele troca de peça ao tocar em Vestir.

## A estrutura do Diablo 4, e onde mudei
Segui o estudo em `revisao/d4/4-tela-gente-e-tempo.md` e `mapa.md`.

| Igual ao Diablo 4 | Mudei por causa do toque |
|---|---|
| Vida e mana em esferas, com a barra de habilidades, embaixo | A barra vira arco no polegar direito. As esferas ficam no meio, encostadas nele |
| Minimapa em cima à direita, missão por baixo | O minimapa é também o botão do mapa |
| Nome e vida do inimigo em cima, no meio | – |
| Herói grande, peças dos dois lados, bolsa à direita | A grade tem 6 linhas à vista, sem rolar |
| Peça nova ao lado da vestida | Lá aparece ao passar o mouse. Aqui o cartão fica fixo e a melhor peça nova já vem escolhida |
| Atributos num painel que se abre | Abre ao tocar nos quatro números |
| Abas no topo | Vestir fica sempre no canto do polegar |

**Onde discordo do estudo**
- **Vida no alto à esquerda:** pus embaixo ao meio. É a estrutura que o usuário pediu, e está mais perto do olhar e da poção. O dedo não tapa ali.
- **Abas na esquerda:** pus no topo, como no Diablo 4. À esquerda tiravam largura do herói.
- **Letra mínima 24 na leitura:** os números têm 24 ou mais, o poder tem 24, os rótulos curtos 20. Com "Letra maior", o cartão da vestida fecha e o novo ocupa o lugar dele.

**Alvos na luta:** 10, e 11 com o "Usar". Atacar 156 px, Suprema 112, Esquiva 100, os outros 94, com 12 px entre eles. "Usar" aparece por cima dos lacaios, só quando há o quê.

## O mapa novo das telas
```
LUTA ─ Livro ──── Herói (bolsa e corpo) ─ Atributos
  │        ├───── Habilidades
  │        ├───── Mapa      <- também pelo minimapa
  │        ├───── Missões
  │        └───── Opções (engrenagem)
  ├─ falar ────── Aldara · Rui · Baú   (a mesma moldura, grade à direita)
  └─ vencer ───── Prêmio
```

| Some | Junta-se |
|---|---|
| Pausa: abrir o Livro já para o jogo | Bolsa, Herói e Árvore viram um Livro |
| Botões Bolsa, Mapa e II da luta | Os três viram Livro e minimapa |
| Aba Builds: cada jogador monta a sua | O Livro de poderes entra em Gravar, no Rui |
| Aviso de ataque, trégua, tributo e contas da guarda | – |
| Nomes debaixo dos botões: aparecem ao segurar | – |

O mapa mostra fortaleza (por vencer ou vencida), ponto de viagem, masmorra e evento, cada um com a sua forma.

| Ação, a partir da luta | Toques |
|---|---|
| Vestir a peça nova já escolhida | 2 (Livro, Vestir) |
| Vestir outra peça | 3 |
| Ver os atributos | 2 |
| Gastar um ponto | 4 (Livro, aba, habilidade, Aprender); 3 se o Livro abrir onde está a novidade |
| Ver o mapa | 1 |
| Viajar | 3 (minimapa, lugar, Viajar) |
| Seguir uma missão | 3 |
| Desmanchar todos os comuns, no Rui | 3 com a confirmação |
| Voltar à luta | 1 |

## Depois da escolha
- O Relicário está em [`guia.md`](guia.md), com todas as telas em `telas/c-*.jpg` e as peças em `pecas/`.
- **Resolvido:** Avançar lê-se enquanto carrega; o poder tem letra 24; as telas que faltavam existem; a luta foi vista com 23 e 39 inimigos de pé e em 1280 × 592.
- **Continua por ver:** celular de verdade, e o chefe em cena com a barra dele.

## Origem e licenças
- **Letras:** Google Fonts, licença OFL 1.1, em `letras/`, com o texto de cada licença.
- **Fundo da luta:** foto do nosso jogo, sem a interface.
- **Herói, peças, crânio, livro e frasco:** os nossos modelos. As peças vêm do outro estúdio, ramo `claude/affectionate-heisenberg-1schjr`.
- **Texturas, molduras e ornamentos:** feitos por código, em `fonte/`. Nada foi copiado do Diablo nem do Path of Exile. A pasta guarda o código, mas para rodar faltam os modelos, a foto e o three.js.
- **Diablo 4:** usei o estudo acima e o que já sei. Não abri as páginas da Blizzard.
