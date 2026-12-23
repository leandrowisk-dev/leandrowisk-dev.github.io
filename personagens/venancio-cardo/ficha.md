# Venâncio Cardo — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-22, 5 rodadas de revisão)
**Conceito:** um monge copista que perdeu 41 irmãos para a peste, aprendeu a chamá-los de
volta e agora quer tomar a vila vizinha para que os vivos paguem o preço por ele.

## Identidade
- **Nome:** Irmão Venâncio Cardo, "o Frade do Ermo" ou "o Escrivão dos Mortos".
- **Idade:** 50 anos. Humano.
- **Origem:** Mosteiro de São Romão do Ermo (fictício), serra entre Trás-os-Montes e a
  Galiza, em 1350, dois anos depois da peste.
- **Papel:** necromante e vilão; inimigo dos camponeses de Vilar do Ermo.

## Personalidade e motivação
- **Traços:** meticuloso, cortês sem piedade, teimoso em silêncio, erudito, gentil com os
  mortos e distante dos vivos.
- **Desejo:** guardar os 41 irmãos consigo sem gastar mais nada de si.
- **Necessidade:** viver o luto e aceitar que lembrar alguém não exige prendê-lo.
- **Medo:** ser o último que se lembra deles e um dia esquecer também.
- **Conflito:** cada chamado custa calor e memória. Ele escreve no livro o nome de gente viva
  da vila, que paga no lugar dele: esfria, esquece os seus e morre.

## Visual
- **Silhueta:** ampulheta alta e estreita, capuz redondo e saia larga de pregas, com um
  cajado mais alto que ele.
- **Roupa:** hábito de lã carvão, capuz e capa curta cinza-osso, escapulário preto bordado com
  uma coluna de vértebras nas costas.
- **Armadura:** ombreiras de osso com moldura de ferro, cinto largo de couro e braçadeira.
- **Objetos:** Báculo da Espinha (o crânio do abade dentro de uma curva de vértebras, com uma
  campainha), Livro dos Defuntos na corrente, tinteiro de chifre, terço de osso e um crânio
  pequeno no cinto.
- **Corpo:** olhos acesos na sombra do capuz; mão e antebraço direitos necrosados.

| Paleta | Hex | Uso |
|---|---|---|
| habito (dominante) | #3A393F | túnica e mangas |
| tinta_preta | #1F1E24 | escapulário e forro do capuz |
| cinza_mortalha | #66635E | corda, linho, base do capuz |
| osso | #CBBE9C | crânios, vértebras, ombreiras, terço |
| couro | #4A352A | cinto, correias, braçadeira |
| ferro | #8A8C90 | sino, corrente, molduras |
| espectral (acento) | #3DFFC4 | a luz dos mortos: órbitas, veias, runa |
| vermelho_rubrica | #7A1C18 | fita do livro |

## Kits de equipamento
Só as peças trocam (máscara, peito e ombreiras, braçadeiras, bacia, botas e arma). A roupa, o
corpo e as animações são sempre os mesmos, e os níveis se misturam.

| Nível | Kit | Arma |
|---|---|---|
| 0 | visual base | Báculo da Espinha |
| 1 | de Couro | Pá de Coveiro |
| 2 | de Ferro | Tenebrário de Finados |
| 3 | de Aço | Duas Penas |
| 4 | Gravado | Báculo do Abade |
| 5 | Encantado | Lanterna dos Mortos |
| 6 | do Abismo | Voz do Abismo |

Como trocar as peças em Godot, Unity e web: [kits/LEIA.md](kits/LEIA.md).

## Modelo 3D e animações
- **Números:** 1,72 m, 95 176 triângulos (até ~107,5 mil com kit), 91 ossos (52 Mixamo e 39 extras
  para pano, livro, sino e terço).
- **Animações (10):** parado, andar, correr, ataque, conjurar, invocar, dano, morte e virar
  para os dois lados. Prévias em [animacoes/](animacoes/), detalhes em [animacao.md](animacao.md).

| Uso | Arquivo |
|---|---|
| Godot, web | [venancio-cardo.glb](venancio-cardo.glb) |
| Unity | [venancio-cardo.fbx](venancio-cardo.fbx) |
| Mixamo | [venancio-cardo_mixamo.fbx](venancio-cardo_mixamo.fbx) (só os 52 ossos) |
| Kits | [kits/glb/](kits/glb/): `corpo.glb` e uma peça por encaixe e nível |
| Objetos soltos | [props/](props/) |

## Arquivos
- Roteiro: [roteiro.md](roteiro.md)
- Design: [design.md](design.md) · [design.json](design.json) · [cajado.md](cajado.md) · [armadura-v3.md](armadura-v3.md) · [kits.md](kits.md)
- Prompts de imagem: [prompts-imagem.md](prompts-imagem.md)
- Modelo: script [modelo.py](modelo.py) · notas [modelo.md](modelo.md) · [materiais.md](materiais.md) · [props.md](props.md)
- Licenças: [licencas.md](licencas.md) (texturas e base humana CC0, uso comercial livre)
- Revisão: [revisao.md](revisao.md)

## Ressalvas
Nenhuma é obrigatória nem se nota na câmera do jogo; de perto:
- A manga esquerda entra um pouco sob o escapulário em poucos quadros de `cast`, `hit`, `death`,
  `turn_l` e `turn_r`.
- Na `death`, a corrente e a manga entram até 5 cm no chão no fim.
- No `run-loop`, a arma do nível 6 passa a 23 mm da ombreira (o alvo era 30).

Ideias para depois: versão leve para celular (hoje o `.glb` tem 19 MB), mais pregas na capa curta
e as costelas da nuca do nível 6 menos parecidas com um inseto.
