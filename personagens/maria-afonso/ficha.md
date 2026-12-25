# Maria Afonso, "a Fornada" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-24, 3 rodadas de revisão)
**Conceito:** a padeira que jurou não deixar o forno da vila apagar e ocupa a rua inteira com a pá.

## Identidade
- **Quem é:** padeira de Vilar do Ermo, 45 anos, viúva do primeiro morto.
- **Papel:** gente comum que defende a vila do necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão.
- **Medo:** uma manhã sem fumo.
- **Fala:** "Come primeiro. Depois a gente tem medo."

## Personalidade
Sabe quem está com fome antes que a pessoa diga. É amiga da Catarina e lembra as coisas por ela.

## Visual
- **Silhueta:** a maior das mulheres, ombros largos, plantada de frente.
- **Roupa:** vestido ocre, avental claro enfarinhado, mangas arregaçadas e lenço atado atrás.
- **Arma:** pá de forno comprida.
- **Marca:** o carimbo de pão, de madeira, num cordão ao pescoço.

## Modelo 3D e animações
Altura 1,76 m, 64 ossos (52 Mixamo e 12 extras), uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 952 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 996 | 512 | vários na tela, celular |

**Animações (11), iguais nas duas:** parado, andar, correr, ataque, segundo golpe, dano, morte, alerta, trabalho, render-se e rendida. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Varre com a pá de cima para baixo, da esquerda para a direita dela. Acerta no quadro 14 (0,43 s).

| Uso | Arquivo |
|---|---|
| Godot, web | [maria-afonso.glb](maria-afonso.glb) · [maria-afonso_leve.glb](maria-afonso_leve.glb) |
| Unity (*Rig = Generic*) | [maria-afonso.fbx](maria-afonso.fbx) · [maria-afonso_leve.fbx](maria-afonso_leve.fbx) |
| Mixamo | [maria-afonso_mixamo.fbx](maria-afonso_mixamo.fbx) (só os 52 ossos) |
| Objetos soltos (sem a textura final) | [props/](props/) |

**No jogo:**
- Godot: desligar *Remove Immutable Tracks* na importação, senão o pano pode ficar torto ao trocar de ação.
- O `.glb` já sai com material de duas faces. No `.fbx`, ligar duas faces na engine.
- O ferro só brilha se a cena tiver o que refletir: céu com contraste ou sonda de reflexo.

## Arquivos
- Roteiro: [roteiro.md](roteiro.md) · Design: [design.md](design.md) · [design.json](design.json) · [referencias.md](referencias.md)
- Prompts de imagem: [prompts-imagem.md](prompts-imagem.md)
- Notas: [modelo.md](modelo.md) · [materiais.md](materiais.md) · [props.md](props.md) · [animacao.md](animacao.md)
- Licenças: [licencas.md](licencas.md) (texturas CC0, uso comercial livre)
- Revisão: [revisao.md](revisao.md)

## Ressalvas
Não se notam na câmera do jogo; de perto:
- Na queda, saia e avental se atravessam por alguns quadros, e um canto da saia fica duro no fim.
- A versão leve tem rosto facetado; é para a câmera do jogo.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
