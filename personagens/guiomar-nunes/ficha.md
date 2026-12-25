# Guiomar Nunes, "a Tranca" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-24, 3 rodadas de revisão)
**Conceito:** a taberneira viúva que guarda as chaves das casas vazias e fecha a porta da vila com o próprio corpo.

## Identidade
- **Quem é:** taberneira de Vilar do Ermo, 55 anos, viúva.
- **Papel:** gente comum que defende a vila do necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão.
- **Medo:** que o frade bata, peça licença, e alguém, por educação, abra.
- **Fala:** "Fechado. Para os vivos, volto a abrir amanhã."

## Personalidade
Ouve tudo e repete pouco. Tem uma briga velha com o Domingos, mas na defesa ficam lado a lado. Não avança: é o outro que tem de entrar.

## Visual
- **Silhueta:** redonda e firme, queixo erguido, tampa junto ao corpo.
- **Roupa:** vestido escuro até o chão e véu de viúva preso para trás.
- **Armas:** cutelo na direita e tampa de barril como escudo na esquerda.
- **Marca:** a argola com as chaves de ferro no cinto.

## Modelo 3D e animações
Altura 1,60 m, 64 ossos (52 Mixamo e 12 extras), uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 863 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 992 | 512 | vários na tela, celular |

**Animações (9), iguais nas duas:** parado, andar, correr, ataque, dano, morte, alerta, render-se e rendida. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Empurra com a tampa (quadros 9 e 10), abre a guarda e desce o cutelo por cima. Acerta no quadro 14 (0,43 s).

| Uso | Arquivo |
|---|---|
| Godot, web | [guiomar-nunes.glb](guiomar-nunes.glb) · [guiomar-nunes_leve.glb](guiomar-nunes_leve.glb) |
| Unity (*Rig = Generic*) | [guiomar-nunes.fbx](guiomar-nunes.fbx) · [guiomar-nunes_leve.fbx](guiomar-nunes_leve.fbx) |
| Mixamo | [guiomar-nunes_mixamo.fbx](guiomar-nunes_mixamo.fbx) (só os 52 ossos) |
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
- As pontas do cinto ficam um pouco no ar, em V.
- O véu tem um osso só: na queda, a barra dele fica reta sobre a cintura.
- A versão leve tem rosto facetado; é para a câmera do jogo.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
