# Catarina Esteves, "a Rã" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-24, 2 rodadas de revisão)
**Conceito:** a lavadeira que deu o nome ao necromante quando teve febre e agora guarda o vau do rio, de noite, com o batedor de roupa.

## Identidade
- **Quem é:** lavadeira de Vilar do Ermo, 35 anos, a voz mais alta do rio e a melhor amiga da [Maria](../maria-afonso/ficha.md).
- **Papel:** gente comum que defende a vila do necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão. É uma dos sete que lhe deram o nome.
- **Medo:** acordar sem saber por que luta.
- **Fala:** "Se eu perguntar quem és, diz só: do teu lado."

## Personalidade
Fala alto e ri fácil. Está esfriando desde o verão e já não sente a água gelada, por isso é ela quem vigia o rio.

## Visual
- **Silhueta:** baixa e larga, pés chatos no chão, como uma pedra de rio.
- **Roupa:** vestido cor de terra com a barra escura de molhada, manto mostarda cruzado no peito, lenço claro.
- **Arma:** batedor de roupa, de madeira, a duas mãos.
- **Marca:** o cordel de sete nós na cintura; cada nó é uma coisa que ela não quer esquecer.

## Modelo 3D e animações
Altura 1,55 m, 64 ossos (52 Mixamo e 12 extras), uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 931 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 949 | 512 | vários na tela, celular |

**Animações (7), iguais nas duas:** parado, andar, correr, ataque, dano, morte e alerta. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Puxa a pá para trás do ombro e varre de chapa, na altura da cabeça do inimigo (acerto no quadro 12, 0,37 s).

| Uso | Arquivo |
|---|---|
| Godot, web | [catarina-esteves.glb](catarina-esteves.glb) · [catarina-esteves_leve.glb](catarina-esteves_leve.glb) |
| Unity (*Rig = Generic*) | [catarina-esteves.fbx](catarina-esteves.fbx) · [catarina-esteves_leve.fbx](catarina-esteves_leve.fbx) |
| Mixamo | [catarina-esteves_mixamo.fbx](catarina-esteves_mixamo.fbx) (só os 52 ossos) |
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
- Na versão leve, a canela roça a saia por alguns quadros da queda: um risco claro de 1 cm.
- Na queda, de lado, a borda de cima do remendo faz um pouco de sombra.
- As versões leves têm rosto facetado; são para a câmera do jogo.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
