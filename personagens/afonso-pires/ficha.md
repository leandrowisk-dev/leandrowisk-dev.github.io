# Afonso Pires, "o Pedrisco" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-24, 2 rodadas de revisão)
**Conceito:** o pastor que quer trazer o irmão morto de volta para a cova e derruba os outros a pedra de funda.

## Identidade
- **Quem é:** pastor de Vilar do Ermo, 25 anos.
- **Papel:** gente comum que defende a vila do necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão.
- **Medo:** reconhecer o irmão pelo andar.
- **Fala:** "Contei as ovelhas e faltava gente."

## Personalidade
Passa meses sozinho e, quando desce, fala sem parar. Conhece cada pedra do vale. Divide a vigia do alto com a Sancha, e os dois disputam quem acerta mais longe.

## Visual
- **Silhueta:** pequeno, agachado, sempre pronto a correr.
- **Roupa:** capa grossa de burel com capuz, comprida demais: era do irmão.
- **Arma:** funda, com bolsa de pedras a tiracolo.
- **Marca:** o chocalho de ovelha no cinto, entupido de lã para não tocar.

## Modelo 3D e animações
Altura 1,58 m, 64 ossos (52 Mixamo e 12 extras), uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 980 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 983 | 512 | vários na tela, celular |

**Animações (7), iguais nas duas:** parado, andar, correr, ataque, dano, morte e alerta. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Gira a funda por cima da cabeça e dispara no quadro 20 (0,63 s). Depois se agacha e já põe outra pedra.

| Uso | Arquivo |
|---|---|
| Godot, web | [afonso-pires.glb](afonso-pires.glb) · [afonso-pires_leve.glb](afonso-pires_leve.glb) |
| Unity (*Rig = Generic*) | [afonso-pires.fbx](afonso-pires.fbx) · [afonso-pires_leve.fbx](afonso-pires_leve.fbx) |
| Mixamo | [afonso-pires_mixamo.fbx](afonso-pires_mixamo.fbx) (só os 52 ossos) |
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
- A pedra em voo é por conta do jogo: o ataque só marca o quadro em que ela sai.
- Na versão leve, vista de costas, uma prega da capa corta a correia por alguns quadros no ataque e ao levar dano.
- Na versão leve, o rosto é facetado; ela é para a câmera do jogo.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
