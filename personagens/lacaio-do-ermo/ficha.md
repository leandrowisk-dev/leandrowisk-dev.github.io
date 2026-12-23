# Lacaio do Ermo — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-23, 2 rodadas de revisão)
**Conceito:** o esqueleto de um roçador de mato que morreu sem que ninguém perguntasse o nome dele, e
que o necromante chama da terra para abrir caminho até a vila que quer tomar.

## Identidade
- **Nome:** ninguém sabe, e é isso que o prende. Venâncio diz *famule*, "servo"; a vila diz "os de junco".
- **O que é:** esqueleto humano animado; um dos vinte e três que morreram na mesma estrada.
- **Papel:** servo invocado de [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão; inimigo de
  Vilar do Ermo.
- **Como se liberta:** alguém dizer o nome certo dele.

## Personalidade
Não tem vontade, tem ofício. Vai à frente do dono, corta o que barra o caminho e só isso: não
persegue, não ameaça, não fala. Só se ouvem o junco, o osso e a batida do cabo. Anda baixo e firme, como quem trabalhou em ladeira.

## Visual
- **Silhueta:** cone largo de junco sobre pernas de osso finas, com uma haste comprida.
- **Roupa:** capa de junco em camadas, como as capas de chuva dos roceiros, e um pano de linho no pescoço.
- **Arma:** roçadoura, uma lâmina curva de ferro num cabo de madeira.
- **Marca:** o risco verde-água no alto do crânio, a falta do nome. Acende ao nascer e apaga ao morrer.

## Modelo 3D e animações
Altura 1,62 m, 58 ossos (52 Mixamo e 6 extras), uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 11 884 | 1024 | poucos na tela ou câmera perto |
| Leve | 3 968 | 512 | vários na tela, celular |

**Animações (7), iguais nas duas:** parado, andar, correr, ataque, dano, morte e surgir. O `spawn` casa
quadro a quadro com o `summon` do Venâncio. Prévias em [animacoes/](animacoes/), quadros e valores em
[animacao.md](animacao.md).

| Uso | Arquivo |
|---|---|
| Godot, web | [lacaio-do-ermo.glb](lacaio-do-ermo.glb) · [lacaio-do-ermo_leve.glb](lacaio-do-ermo_leve.glb) |
| Unity (*Rig = Generic*) | [lacaio-do-ermo.fbx](lacaio-do-ermo.fbx) · [lacaio-do-ermo_leve.fbx](lacaio-do-ermo_leve.fbx) |
| Mixamo | [lacaio-do-ermo_mixamo.fbx](lacaio-do-ermo_mixamo.fbx) (só os 52 ossos) |
| Objetos soltos (sem a textura final) | [props/](props/) |

**No jogo:**
- O ferro só brilha se a cena tiver o que refletir: céu com contraste ou sonda de reflexo.
- Quem acende e apaga o risco é o jogo, mudando a força da emissão nos quadros indicados em `animacao.md`.
- O `spawn` nasce de baixo do chão: o piso precisa ser opaco.

## Arquivos
- Roteiro: [roteiro.md](roteiro.md) · Design: [design.md](design.md) · [design.json](design.json) · [referencias.md](referencias.md)
- Prompts de imagem: [prompts-imagem.md](prompts-imagem.md)
- Notas: [modelo.md](modelo.md) · [materiais.md](materiais.md) · [props.md](props.md) · [animacao.md](animacao.md)
- Licenças: [licencas.md](licencas.md) (texturas CC0, uso comercial livre)
- Revisão: [revisao.md](revisao.md)

## Ressalvas
Não se notam na câmera do jogo; de perto:
- O contorno da capa nos ombros é um pouco poligonal, e os dedos e o crânio da versão leve são facetados.
- Ossos e capa se cruzam por instantes no desmonte da `death` e ao romper a terra no `spawn`.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
