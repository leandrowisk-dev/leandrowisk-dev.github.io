# Sancha Rodrigues, "a Garça" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-24, 1 rodada de revisão)
**Conceito:** a caçadora sem família que defende com o arco a única vila onde alguém ainda a conhece.

## Identidade
- **Quem é:** caçadora de 25 anos, vinda de uma aldeia que a peste esvaziou.
- **Papel:** gente comum que defende a vila do necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão.
- **Medo:** ser esquecida, o mesmo dele.
- **Fala:** "Ele tem medo de ficar só. Eu também. E não fiz mal a ninguém por isso."

## Personalidade
Fala pouco e escuta antes de olhar. Atira recuando e muda de lugar a cada tiro. Disputa com o Afonso quem acerta mais longe.

## Visual
- **Silhueta:** alta e estreita, peso numa perna só, pescoço esticado.
- **Roupa:** túnica verde até o joelho sobre calça justa, aljava baixa no quadril: roupa do irmão morto.
- **Arma:** arco curto de olmo, com flechas na aljava.
- **Marca:** a pena cinza de garça no cordão da trança.

## Modelo 3D e animações
Altura 1,75 m, 64 ossos (52 Mixamo e 12 extras), uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 707 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 985 | 512 | vários na tela, celular |

**Animações (10), iguais nas duas:** parado, andar, correr, ataque, recuo, dano, morte, alerta, render-se e rendida. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Tira a flecha da aljava, encaixa, puxa até o rosto e solta no quadro 22 (0,70 s). A flecha da mão some nesse quadro e o jogo cria `props/flecha.glb`; posição e direção em [animacao.md](animacao.md).

| Uso | Arquivo |
|---|---|
| Godot, web | [sancha-rodrigues.glb](sancha-rodrigues.glb) · [sancha-rodrigues_leve.glb](sancha-rodrigues_leve.glb) |
| Unity (*Rig = Generic*) | [sancha-rodrigues.fbx](sancha-rodrigues.fbx) · [sancha-rodrigues_leve.fbx](sancha-rodrigues_leve.fbx) |
| Mixamo | [sancha-rodrigues_mixamo.fbx](sancha-rodrigues_mixamo.fbx) (só os 52 ossos) |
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
- No ataque, a corda passa pelo punho por um ou dois quadros ao trocar de lado.
- No dano, as penas das flechas entram na manga direita; o braço tapa.
- A versão leve tem rosto facetado; é para a câmera do jogo.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
