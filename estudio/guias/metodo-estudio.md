# Método do estúdio: o que tira o ar de "plástico"

Lições de um personagem que o diretor aprovou (um cavaleiro feito 100% por código e
mostrado em three.js), traduzidas para o nosso pipeline em Blender. Valem para todos os
setores. Quando este guia e outro discordarem, vale este.

**Referência ensina técnica, não peça.** Um personagem de referência mostra *como* fazer
(pano com peso, peça rígida por volume, contraste, luz, conferência). Não copie as peças
nem a identidade dele: o necromante não ganha cota de malha, placa ou cruz de templário.
Para cada técnica, pergunte onde ela faz sentido **no design deste personagem**.

Os números (pano, SDF, folgas, materiais, luz, medidas) e o **gosto do diretor** estão em
`tecnicas-referencia.md`. Leia a seção 8 dele antes de propor qualquer forma.

## 1. Ordem de produção
1. **Conceito primeiro.** Sempre que houver imagem de conceito (desenhada ou gerada fora
   daqui, porque aqui não há GPU), ela vira o **alvo**. Toda rodada termina com o modelo
   **lado a lado** com o conceito.
2. **Corpo primeiro**, conferido antes de vestir.
3. **Roupa peça por peça, de dentro para fora** (ex.: camisa → túnica → saia → cinto →
   capa → capuz). A camada de fora nunca é furada pela de dentro.
4. **Detalhes** (costura, rebite, desgaste) só depois das formas grandes aprovadas.
5. **Armas e props** por último. Depois as **animações**.
6. **Uma peça por vez**, no máximo **2 rodadas por peça**. Cada rodada é mostrada com os
   pontos fracos, sem esconder nada.

## 2. Três técnicas, conforme o tipo de peça
| Tipo | Exemplos | Técnica no Blender | Por quê |
|---|---|---|---|
| **Justa** | camisa, malha, luva, meia | pele recortada e empurrada pela normal (`casca`), herdando os pesos da pele | acompanha o corpo sem rasgar |
| **Rígida** | elmo, placa, bota, fivela, crânio, sino | forma desenhada como volume (SDF/metaballs ou malha grossa) → **Remesh voxel** fino → alisar → **Decimate** → projetar de volta na forma original (Shrinkwrap) para tirar a rebarba | quinas boleadas, beirada virada, espessura real, reflexo liso |
| **Solta** | saia longa, hábito, capa, mozeta, capuz caído, tabardo | **pano simulado** (Cloth) com peso, preso nas fileiras de cima (pinning), colidindo com o corpo, assentado por gravidade e aplicado | **é o que dá caimento e pregas. Casca da pele em pano solto vira balão de plástico** |

Regras do pano solto:
- Lã grossa **dobra largo e não amassa**: rigidez de dobra alta, amortecimento alto.
- **Meça o embolo**: % de vértices vizinhos com normais opostas. Alvo: abaixo de ~8%.
- A capa **nunca passa para a frente** de onde nasce. Os braços ficam sempre por fora.
- O cós da saia segue a pele do cinto, para a saia não subir por cima dele.
- Espessura: folha de dentro e parede na barra (Solidify fino).
- Rasgo é **corte de verdade** na malha, com borda irregular, nunca vinco ou dobra quebrada.

## 3. Materiais e apresentação
- **Metal precisa de ambiente para refletir.** Sem ambiente, o aço vira chapa cinza. Os
  renders usam luz de estúdio com reflexo: fundo escuro azulado, luz principal quente,
  contraluz fria dos dois lados e ambiente fraco.
- **Contraste entre materiais** faz a peça ler: um personagem todo de um tom vira massa
  única. Separe valores (claro/escuro) e acabamentos (fosco/brilhante) entre peças vizinhas.
- Desenho fino (cruz, runa, trama, rachadura) fica em **textura ou shader**, não na malha.
- **Cada material, a sua malha** (na versão de trabalho). Dividir uma malha reduzida por
  material serrilha a divisa.
- Alise normais nas peças de metal, ou cada triângulo aparece no reflexo.
- Sujeira só onde o conceito pede: pano "sujo e velho" demais também lê como errado.

## 4. A lição mais importante
**Forma orgânica feita por código vira manequim. Vestir esconde o que o código faz mal.**
Pele exposta (rosto, mãos, pés) é o ponto mais fraco: mostre o mínimo, e o que aparecer
precisa de variação de cor e de rugosidade.

## 5. Conferência (todo setor, toda rodada)
- **4 vistas** (frente, 3/4, **costas**, 3/4 de costas) **mais closes**, com luz de estúdio,
  em pose (não só em T-pose) e, quando houver, em quadros das animações.
- **"Nada atravessa nada" se mede**, não só se olha: distância mínima entre camadas e
  contra o corpo, em mm, por região. Diga os números.
- Termine com uma **lista honesta de pontos fracos**.
- Modo leve para testar, sem estourar a máquina.
