# Marinha Carreira, "a Poeira" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-26, 2 rodadas de revisão)
**Conceito:** a corredeira, moça de recados de 25 anos, magra e rápida, de capinha com duas pontas que voam quando corre e um canudo às costas.

## Identidade
- **Quem é:** leva recados a pé entre as aldeias, por atalhos, 25 anos.
- **Papel:** inimiga rápida, aparece repetida. Dá a volta aos lacaios e vai direta ao necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão.
- **Medo:** não sabe ler. Levou ao mosteiro um canudo fechado e nunca soube o que ia dentro.
- **Fala:** "Recado eu levo. Nome, não. Nem o teu, nem o meu, nem por dobro."

## Personalidade
Não sabe estar parada: muda o peso de um pé para o outro e olha sempre para a saída. Mente nas horas. Repete o recado baixinho enquanto corre.

## Visual
- **Silhueta:** uma seta, com o bico à frente e duas pontas de pano atrás.
- **Roupa:** capinha de lã cor de ferrugem, saia castanha pelo joelho sobre calça fechada.
- **Arma:** faca de mato larga e curta.
- **Marca:** o canudo de recados, de cana, atravessado nas costas.
- **Variações:** capinha ferrugem, palha, castanho ou cinza; saia castanha, cinza ou ferrugem escura; cabelo castanho, quase preto ou castanho claro. Valores no [design.md](design.md), secção 6; máscaras em `marinha-carreira_mascara.png` e `marinha-carreira_leve_mascara.png`.

## Modelo 3D e animações
Altura 1,58 m, 63 ossos, uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 246 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 617 | 512 | vários na tela, celular |

**Animações (7), iguais nas duas:** parado, andar, correr, ataque, dano, morte e alerta. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Segura a faca armada atrás (0,13 a 0,43 s), investe e corta de baixo para o lado: acerta aos 0,53 s, a 1,12 m. Depois salta para trás. **Alerta:** vê-te aos 0,10 s e fica em posição de partida aos 0,37 s; daí pode emendar na corrida. Anda a 1,29 m/s e corre a 3,60 m/s.

| Uso | Arquivo |
|---|---|
| Godot, web | [marinha-carreira.glb](marinha-carreira.glb) · [marinha-carreira_leve.glb](marinha-carreira_leve.glb) |
| Unity (*Rig = Generic*) | [marinha-carreira.fbx](marinha-carreira.fbx) · [marinha-carreira_leve.fbx](marinha-carreira_leve.fbx) |
| Mixamo | [marinha-carreira_mixamo.fbx](marinha-carreira_mixamo.fbx) (só os 52 ossos) |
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
- Na corrida, vista de lado, a saia fica redonda por cima da coxa.
- Na queda, a trança e as pontas ficam no ar por um instante antes de pousar.
- Com a capinha cinza, o pó das pontas puxa um pouco a verde.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
