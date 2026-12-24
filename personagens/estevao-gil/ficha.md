# Estêvão Gil, "o Cepo" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-24, 4 rodadas de revisão)
**Conceito:** o lenhador que vendeu ao mosteiro a lenha e o atalho, e agora fecha com o machado o caminho que ensinou.

## Identidade
- **Quem é:** lenhador de Vilar do Ermo, 30 anos, irmão da [Constança](../constanca-gil/ficha.md).
- **Papel:** gente comum que defende a vila do necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão.
- **Medo:** que a irmã saiba do atalho por outra boca.
- **Fala:** "Fui eu que ensinei o caminho. Então sou eu que fecho."

## Personalidade
Ri alto, come por dois e não sabe pedir desculpa. Não é guerreiro: planta os pés e racha, como quem racha lenha.

## Visual
- **Silhueta:** quase quadrado, pés abertos; visto de cima, um bloco claro com a cabeça escura no meio.
- **Roupa:** colete de pele de ovelha, túnica ruiva de manga enrolada, calça de lã com remendo.
- **Arma:** machado de lenha de 84 cm.
- **Marca:** a cunha de madeira do pai, pendurada no cinto.

## Modelo 3D e animações
Altura 1,77 m, 58 ossos (52 Mixamo e 6 extras), uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 985 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 980 | 512 | vários na tela, celular |

**Animações (8), iguais nas duas:** parado, andar, correr, ataque, dano, morte, alerta e trabalho. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Ergue o machado atrás do ombro e racha de cima para baixo no peito do inimigo (acerto nos quadros 12 e 13, 0,37 a 0,40 s).

| Uso | Arquivo |
|---|---|
| Godot, web | [estevao-gil.glb](estevao-gil.glb) · [estevao-gil_leve.glb](estevao-gil_leve.glb) |
| Unity (*Rig = Generic*) | [estevao-gil.fbx](estevao-gil.fbx) · [estevao-gil_leve.fbx](estevao-gil_leve.fbx) |
| Mixamo | [estevao-gil_mixamo.fbx](estevao-gil_mixamo.fbx) (só os 52 ossos) |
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
- No fim do ataque, a manga direita aparece por cima da pele de ovelha por uns 0,2 s.
- De joelhos, na queda, a túnica abre um pouco dos lados.
- As versões leves têm rosto facetado; são para a câmera do jogo.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
