# Brás Carvalhal, "o Lasca" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-26, 2 rodadas de revisão)
**Conceito:** o ajudante, aprendiz de carpinteiro de 23 anos, magro, com um cesto de raios de roda às costas e um pau grosso nas duas mãos.

## Identidade
- **Quem é:** aprendiz de carpinteiro de carros, 23 anos. O mestre morreu na peste antes de lhe ensinar a fechar a roda.
- **Papel:** inimigo fraco e numeroso, aparece repetido. Segue o Capataz e bate logo atrás dos outros. Luta contra o necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão.
- **Medo:** que o deixem sozinho com a decisão.
- **Fala:** "Eu só carrego as ferramentas. Hoje trouxe todas."

## Personalidade
Pergunta tudo duas vezes, para a culpa ser de quem respondeu. Anda meio passo atrás de alguém e copia-lhe a postura. Endireita as correias do cesto antes de falar.

## Visual
- **Silhueta:** um cesto quadrado de boca escura atrás de uma cabeça descoberta, com raios claros a sair para cima.
- **Roupa:** túnica de lã castanha, avental de couro claro remendado, calça cinza.
- **Arma:** pau grosso de 1,30 m com encaixe na ponta, a duas mãos.
- **Marca:** o cesto de raios, que balança com atraso.
- **Variações:** 36 combinações de túnica, avental e cabelo com a mesma malha. Valores em [materiais.md](materiais.md); máscaras em `bras-carvalhal_mascara.png` e `bras-carvalhal_leve_mascara.png`.

## Modelo 3D e animações
Altura 1,68 m, 58 ossos, uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 079 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 929 | 512 | vários na tela, celular |

**Animações (7), iguais nas duas:** parado, andar, correr, ataque, dano, morte e alerta. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Leva o pau por cima do ombro esquerdo e segura (0,23 a 0,53 s), entra com o pé e bate de cima: acerta aos 0,70 s, a 1,37 m. **Alerta:** vê-te aos 0,10 s, ergue o pau atravessado por cima da cabeça aos 0,40 s e sacode-o a chamar gente. Anda a 1,11 m/s e corre a 2,16 m/s.

| Uso | Arquivo |
|---|---|
| Godot, web | [bras-carvalhal.glb](bras-carvalhal.glb) · [bras-carvalhal_leve.glb](bras-carvalhal_leve.glb) |
| Unity (*Rig = Generic*) | [bras-carvalhal.fbx](bras-carvalhal.fbx) · [bras-carvalhal_leve.fbx](bras-carvalhal_leve.fbx) |
| Mixamo | [bras-carvalhal_mixamo.fbx](bras-carvalhal_mixamo.fbx) (só os 52 ossos) |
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
- De costas, o cesto tapa quase todo o corpo.
- No alerta, a 45° do lado esquerdo dele, o antebraço tapa meia cara.
- No golpe, a túnica passa por cima da bainha do avental por poucos milímetros, na versão leve.
- Com a túnica cinza, aproxima-se do Soeiro na cor.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
