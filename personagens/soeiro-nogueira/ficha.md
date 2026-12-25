# Soeiro Nogueira, "o Arreda" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-25, 2 rodadas de revisão)
**Conceito:** o capataz que manda no grupo com uma vara comprida; é ele que o jogador precisa achar primeiro.

## Identidade
- **Quem é:** capataz de pontes e calçadas, 44 anos, com um joelho duro.
- **Papel:** chefe da gente que defende a vila do necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão. Dá ordens e o grupo avança.
- **Medo:** dar uma ordem errada e ser obedecido.
- **Fala:** "Quando eu disser agora, é agora. Raiva de mim vocês têm depois."

## Personalidade
Fala curto e conta os seus em voz alta antes de cada luta. Decide por todos e só explica depois, quando explica.

## Visual
- **Silhueta:** alto e largo, chapéu de aba e uma vara que passa muito da cabeça.
- **Roupa:** túnica de lã, botas, corda a tiracolo e meia capa de couro no ombro direito.
- **Arma:** vara comprida com um pano vermelho na ponta.
- **Marca:** o pano vermelho, que se vê de longe quando ele manda.

## Modelo 3D e animações
Altura 1,85 m, 64 ossos, uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 965 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 987 | 512 | vários na tela, celular |

**Animações (8), iguais nas duas:** parado, andar, correr, ataque, dano, morte, alerta e ordem. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Recua um pé, arma a vara no alto (pose parada de 0,23 a 0,53 s) e bate em diagonal com o peso do corpo. Acerta no quadro 21 (0,67 s), até 1,63 m à frente. **Ordem:** bate duas vezes no chão (0,23 e 0,40 s) e aponta; vale aos 1,17 s. Anda a 1,15 m/s e corre a 2,50 m/s.

| Uso | Arquivo |
|---|---|
| Godot, web | [soeiro-nogueira.glb](soeiro-nogueira.glb) · [soeiro-nogueira_leve.glb](soeiro-nogueira_leve.glb) |
| Unity (*Rig = Generic*) | [soeiro-nogueira.fbx](soeiro-nogueira.fbx) · [soeiro-nogueira_leve.fbx](soeiro-nogueira_leve.fbx) |
| Mixamo | [soeiro-nogueira_mixamo.fbx](soeiro-nogueira_mixamo.fbx) (só os 52 ossos) |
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
- Na queda (quadros 47 a 49), a bota direita atravessa a canela esquerda.
- No alerta e na ordem, a ponta da capa encosta na vara.
- Ao andar, as pontas do cinto entram um pouco nas pregas da túnica.
- A versão leve tem rosto facetado; é para a câmera do jogo.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
