# Constança Gil, "a Restolha" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-24, 4 rodadas de revisão)
**Conceito:** a ceifeira que defende a vila com a foice e procura, entre os mortos do necromante, um homem com quem dançou.

## Identidade
- **Quem é:** ceifeira de Vilar do Ermo, 30 anos, irmã do [Estêvão](../estevao-gil/ficha.md).
- **Papel:** gente comum que defende a vila do necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão.
- **Medo:** derrubar o homem que procura sem saber que era ele.
- **Fala:** "Canta comigo, se és tu. Se não és, sai da frente."

## Personalidade
Rápida de mão e de resposta. Canta baixo enquanto luta e repara se algum dos mortos vira a cabeça.

## Visual
- **Silhueta:** ampulheta curta; vista de cima, um disco de palha com dois volumes ruivos nos quadris.
- **Roupa:** saia-vestido ruiva apanhada no cinto, saia de baixo clara, lenço e chapéu de palha atado.
- **Arma:** foice de mão, de lâmina fina e clara.
- **Marca:** três dedais de cana na mão esquerda, feitos pelo irmão.

## Modelo 3D e animações
Altura 1,63 m sem o chapéu, 62 ossos (52 Mixamo e 10 extras), uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 957 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 965 | 512 | vários na tela, celular |

**Animações (8), iguais nas duas:** parado, andar, correr, ataque, dano, morte, alerta e trabalho. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Ergue a foice atrás do ombro, dá um passo e corta na altura do peito do inimigo (acerto no quadro 12, 0,37 s).

| Uso | Arquivo |
|---|---|
| Godot, web | [constanca-gil.glb](constanca-gil.glb) · [constanca-gil_leve.glb](constanca-gil_leve.glb) |
| Unity (*Rig = Generic*) | [constanca-gil.fbx](constanca-gil.fbx) · [constanca-gil_leve.fbx](constanca-gil_leve.fbx) |
| Mixamo | [constanca-gil_mixamo.fbx](constanca-gil_mixamo.fbx) (só os 52 ossos) |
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
- No golpe e no alerta, visto por trás, um pontinho do vestido aparece no lenço.
- No golpe, a lâmina quase não se vê de cima entre os quadros 12 e 14: um rastro no jogo resolve.
- As versões leves têm rosto facetado; são para a câmera do jogo.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
