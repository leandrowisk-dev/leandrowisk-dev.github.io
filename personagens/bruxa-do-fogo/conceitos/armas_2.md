# Armas da Bruxa do Fogo, segunda volta: maga pura

Desenho para o usuário escolher; não é o modelo de jogo. Imagem: `armas_2.jpg`. Código: `armas_2.py`, que usa as ferramentas de `armas.py`. As quatro armas da primeira volta continuam guardadas em `armas.*`.

| Arma | Mão | Medidas (m) | Largura no jogo (11 mm por pixel) | Maior risco |
|---|---|---|---|---|
| **Varinha** | direita, nos dedos | 0,37; punho Ø 0,023; haste Ø 0,014 a 0,002 | haste: 1 px; punho: 2 px; risco de fogo: uns 4 px | some quando está parada |
| **Orbe** | direita, a flutuar | bola 0,21; com aros e lascas 0,32 | bola: 19 px; com aros: 29 px | ler-se como a chama da mão, só que maior |
| **Livro** | esquerda | capa 0,27 × 0,21; aberto 0,43 | uns 39 px | muitas folhas finas: caro e a tremer no jogo |
| **Cajado** | as duas, a 0,43 uma da outra | 2,07; cabeça 0,64 | cabeça: uns 58 px | grande demais: tapa o cenário e passa perto da cara |

## A ideia
Tudo sai das lareiras das casas que ela fechou.
- **Varinha:** varinha de bruxo clássica, uma peça só de madeira, quase direita, a afinar do punho à ponta. O punho é torneado, com caneluras, e só leva um anel fino de cobre. A haste escurece até virar brasa. Desenho original.
- **Orbe:** um sol a apagar. Crosta em placas, que se soltam de um lado, sobre miolo em brasa; um aro de cobre rebitado e outro mais fino, os dois partidos. Não é bola de vidro, que fica livre para a Bruxa das Águas.
- **Livro:** as folhas abrem em leque e ardem pelas pontas. Capa de couro queimada em dois cantos, com cantoneira e dobradiças de cobre, como de porta de forno. O do Venâncio é um retângulo chato e claro; este é uma coroa de pontas acesa.
- **Cajado:** a forquilha do bastão, com um braço comprido, outro curto e partido, e o cepo em brasa preso por garras de ferro. O do Venâncio é claro e fechado em volta do crânio; este é escuro e aberto.

## Como se segura a varinha
- Nos dedos, não no punho fechado: polegar estendido ao longo da madeira, indicador quase esticado e apontado, os outros três à volta do punho.
- Prolonga o antebraço: 25 graus de desvio na guarda e 18 a lançar. Nunca atravessada na mão.
- A folha mostra a mão de perto, vista de dois lados, e o lançamento de braço estendido. Os ângulos dos dedos estão em `PEGA`, prontos para o animador.

## Lê-se em pequeno?
- **Varinha: sozinha, não.** A 64 px a madeira desaparece; ficam um ponto aceso e o risco de fogo. Com o risco, lê-se como "ela lança fogo pela mão direita", não como "varinha". Para se notar sem lançar, o jogo tem de manter a ponta acesa e um risco curto quando ela anda. Não a engrossar: perdia a forma que o usuário pediu.
- **Orbe:** sim, como bola de fogo escura. Os aros já não se veem.
- **Livro:** sim, pelo leque.
- **Cajado:** sim, é o que melhor se lê.
- **Com as do Venâncio** nenhuma se confunde, nem em forma nem em cor.

## Recomendação
Modelar as quatro. **Cajado primeiro**, que é a arma imponente. Depois o **livro**, o mais original. A **varinha** vale pela pose e pelo efeito: só fica boa com a pega certa e o risco de fogo, por isso deve ser feita junto com o animador.

## Para o modelo de jogo
- Origem no meio da pega e +Z para o lado do polegar. No orbe, a origem é o centro; no livro, o lombo.
- Fogo e risco são efeitos à parte. Só as brasas têm emissão.
- **Orbe:** substitui a chama da mão. Aros e lascas rodam devagar, em 2 ou 3 peças soltas. O centro fica cerca de 0,20 acima da palma.
- **Livro:** juntar as folhas em 6 a 8 folhas grossas. A chama da mão direita continua.
- **Cajado:** manter o fogo a 0,25 ou mais da cara.
- **Varinha:** a pose de lançar sai fora do corpo, à direita dela, para a câmera de cima a ver.
- As poses da folha são só de prova.

Tudo gerado por código do estúdio, CC0; nenhuma imagem baixada. O corpo e as armas de comparação são os `.glb` do próprio estúdio.
