# Elvira Moreiras, "a Espreita" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-26, 1 rodada de revisão)
**Conceito:** a vizinha, tecedeira de 42 anos, cheia de ancas, com uma rodilha de pano na cabeça e uma vassoura de giesta nas mãos.

## Identidade
- **Quem é:** tecedeira de linho, 42 anos. Na peste avisou que a casa do lado tinha doente; pregaram a porta, e ela calou que ainda batiam lá dentro.
- **Papel:** inimiga fraca e numerosa, aparece repetida e foge cedo. Luta contra o necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão.
- **Medo:** que olhem para a casa dela como ela olhou para aquela.
- **Fala:** "Eu vi. Eu vejo sempre. Desta vez, vim."

## Personalidade
Trabalha à porta, de frente para a rua, e nada lhe escapa. Conta a verdade de todos, menos a sua. Anda depressa, a direito, com o pescoço firme de quem leva peso à cabeça.

## Visual
- **Silhueta:** de cima, um anel claro na cabeça e o leque da vassoura na ponta de um risco comprido.
- **Roupa:** saia de lã castanha com corpo atacado, camisa de linho de mangas arregaçadas, avental largo com barras de tear.
- **Arma:** vassoura de giesta de cabo comprido, a duas mãos.
- **Marca:** a rodilha, que cai e rola quando ela morre.
- **Variações:** cores da saia, do lenço, das barras e do cabelo com a mesma malha. Valores em [materiais.md](materiais.md); máscaras em `elvira-moreiras_mascara.png` e `elvira-moreiras_leve_mascara.png`.

## Modelo 3D e animações
Altura 1,58 m, 60 ossos, uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 16 164 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 818 | 512 | vários na tela, celular |

**Animações (7), iguais nas duas:** parado, andar, correr, ataque, dano, morte e alerta. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Leva a vassoura para trás do ombro direito e segura (0,23 a 0,50 s), entra com o pé e bate de lado, à altura do peito e da cara: acerta aos 0,63 s, a 1,54 m. **Alerta:** vê-te aos 0,10 s, ergue a vassoura a prumo e grita com a mão na boca aos 0,40 s. Anda a 1,11 m/s e corre a 2,27 m/s.

| Uso | Arquivo |
|---|---|
| Godot, web | [elvira-moreiras.glb](elvira-moreiras.glb) · [elvira-moreiras_leve.glb](elvira-moreiras_leve.glb) |
| Unity (*Rig = Generic*) | [elvira-moreiras.fbx](elvira-moreiras.fbx) · [elvira-moreiras_leve.fbx](elvira-moreiras_leve.fbx) |
| Mixamo | [elvira-moreiras_mixamo.fbx](elvira-moreiras_mixamo.fbx) (só os 52 ossos) |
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
- No golpe, de costas, um ponto escuro do forro aparece na barra da saia durante dois quadros, na versão leve.
- Na corrida e no começo da queda, o forro da barra aparece em pontos soltos.
- No alerta, a 45°, a mão tapa boa parte da cara.
- A morte usa escala nos ossos da saia: no Unity, manter a escala ligada.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
