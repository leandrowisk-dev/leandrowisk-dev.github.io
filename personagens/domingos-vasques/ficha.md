# Domingos Vasques, "o Cravo" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-24, 4 rodadas de revisão)
**Conceito:** o ferrador que afiou, sem perguntar para quem, as lâminas dos mortos do necromante, e agora segura a porta com martelo e tenaz.

## Identidade
- **Quem é:** ferrador de Vilar do Ermo, 50 anos, resmungão e bom de ofício.
- **Papel:** gente comum que defende a vila do necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão.
- **Medo:** que alguém morra de um fio que ele fez.
- **Fala:** "Esse corte é meu. Conheço de longe."

## Personalidade
Resmunga, conserta tudo o que é ferro e faz mal as contas. Tem uma briga velha com a Guiomar, mas na defesa ficam lado a lado.

## Visual
- **Silhueta:** um barril de pernas curtas; visto de cima, touca escura e uma frente larga de couro.
- **Roupa:** avental comprido de couro, chamuscado na barra, camisa de linho arregaçada e touca justa.
- **Armas:** martelo na direita e tenaz na esquerda, as duas de trabalho.
- **Marca:** uma ferradura pequena presa no peito, da primeira besta que ferrou.

## Modelo 3D e animações
Altura 1,68 m, 60 ossos (52 Mixamo e 8 extras), uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 987 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 989 | 512 | vários na tela, celular |

**Animações (8), iguais nas duas:** parado, andar, correr, ataque, dano, morte, alerta e trabalho. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Uma martelada em diagonal, de cima do ombro direito, enquanto a tenaz afasta a guarda do outro. Acerta no quadro 13 (0,40 s).

| Uso | Arquivo |
|---|---|
| Godot, web | [domingos-vasques.glb](domingos-vasques.glb) · [domingos-vasques_leve.glb](domingos-vasques_leve.glb) |
| Unity (*Rig = Generic*) | [domingos-vasques.fbx](domingos-vasques.fbx) · [domingos-vasques_leve.fbx](domingos-vasques_leve.fbx) |
| Mixamo | [domingos-vasques_mixamo.fbx](domingos-vasques_mixamo.fbx) (só os 52 ossos) |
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
- Na queda, a camisa e o avental se atravessam por alguns quadros.
- Na animação de trabalho, o ombro direito torce demais ao armar o martelo (quadros 13 a 17); ainda vai ser refeita.
- A versão leve tem rosto facetado; é para a câmera do jogo.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
