# Lobo ibérico — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-26, 1 rodada de revisão)
**Conceito:** o lobo da serra, magro e de juba cinzenta, que anda em matilha e uiva para chamar os outros.

## No jogo
- **Papel:** inimigo comum do ermo, em grupo. Não tem fala nem roteiro próprio.
- **Silhueta:** cabeça larga de máscara clara, dorso escuro, cauda baixa. De frente, ao longe, é a máscara que diz "lobo".
- **Sem sangue** no ataque e na morte.

## Modelo 3D e animações
Esqueleto próprio de 30 ossos (não é Mixamo), uma malha e um material.

| Versão | Triângulos | Quando usar |
|---|---|---|
| Cheia | 4 930 | poucos na tela ou câmera perto |
| Leve | 2 734 | matilha, celular |

**Animações (7), iguais nas duas:** parado, trote, galope, bote, dano, uivo e morte. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Bote:** encolhe-se e quase para (0,10 a 0,33 s), salta e morde aos 0,47 s. Trota a 2,4 m/s e galopa a 6,5 m/s.

| Uso | Arquivo |
|---|---|
| Godot, web | [lobo.glb](lobo.glb) · [lobo_leve.glb](lobo_leve.glb) |
| Unity (*Rig = Generic*) | [lobo.fbx](lobo.fbx) · [lobo_leve.fbx](lobo_leve.fbx) |

**No jogo:**
- Juntar um rosnar ao aviso do bote: visto de frente, a pose sozinha avisa pouco.
- Escurecer ou desvanecer o corpo caído: de certos lados lembra um lobo a trotar.
- Para a matilha não parecer copiada, variar tamanho, tom e quadro inicial : tamanho 0,94 a 1,04 e cor multiplicada por 0,88 a 1,10.

## Arquivos
- Design: [design.md](design.md) · [design.json](design.json) · [referencias.md](referencias.md) (os 52° e os tempos antigos do design não valem: valem o modelo e a animação)
- Prompts de imagem: [prompts-imagem.md](prompts-imagem.md)
- Notas: [modelo.md](modelo.md) · [animacao.md](animacao.md)
- Licenças: [licencas.md](licencas.md) (tudo feito por código do estúdio, uso comercial livre)
- Revisão: [revisao.md](revisao.md)

## Ressalvas
Não se notam na câmera do jogo; de perto:
- No galope, nos quadros 11 e 12, as mãos cruzam-se debaixo do corpo e uma toca o pé esquerdo.
- No ombro direito há um retalho escuro de borda reta.
- Atrás da coxa esticada, o recorte fica ondulado.

As animações ainda não foram abertas no Godot nem na Unity de verdade.
