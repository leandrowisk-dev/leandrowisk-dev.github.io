# Martim Peres, "o Vara" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-24, 3 rodadas de revisão)
**Conceito:** o lavrador que ficou pela mulher, que já não o reconhece, e segura os mortos longe com um forcado comprido.

## Identidade
- **Quem é:** lavrador de Vilar do Ermo, 40 anos, filho do Pero.
- **Papel:** gente comum que defende a vila do necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão.
- **Medo:** que a mulher morra num dia em que o ache um estranho.
- **Fala:** "Bom dia. Eu moro aqui também. Já acendi o lume."

## Personalidade
Fala com os bois mais do que com gente. Usa os braços compridos para manter o inimigo longe.

## Visual
- **Silhueta:** comprido, de ombros caídos e joelhos meio dobrados.
- **Roupa:** túnica curta que sobra na cintura e chapéu de palha largo.
- **Arma:** forcado de madeira.
- **Marca:** a fita de cabelo da mulher, atada no pulso.

## Modelo 3D e animações
Altura 1,84 m sem o chapéu, 59 ossos (52 Mixamo e 7 extras), uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 973 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 983 | 512 | vários na tela, celular |

**Animações (8), iguais nas duas:** parado, andar, correr, ataque, dano, morte, alerta e trabalho. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Uma estocada de forcado: gira o quadril para trás, investe e acerta no quadro 13 (0,40 s).

| Uso | Arquivo |
|---|---|
| Godot, web | [martim-peres.glb](martim-peres.glb) · [martim-peres_leve.glb](martim-peres_leve.glb) |
| Unity (*Rig = Generic*) | [martim-peres.fbx](martim-peres.fbx) · [martim-peres_leve.fbx](martim-peres_leve.fbx) |
| Mixamo | [martim-peres_mixamo.fbx](martim-peres_mixamo.fbx) (só os 52 ossos) |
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
- Na animação de trabalho, o cabo do forcado corta a barra da túnica por alguns quadros (33 a 35); ainda vai ser corrigida.
- A versão leve tem rosto facetado; é para a câmera do jogo.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
