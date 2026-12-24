# Pero Anes, "o Moinha" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-24, 4 rodadas de revisão)
**Conceito:** o velho que sabe de cor a memória da vila e a defende com o mangual, no compasso da eira.

## Identidade
- **Quem é:** debulhador, 65 anos, o mais velho de Vilar do Ermo e pai do Martim.
- **Papel:** gente comum que defende a vila do necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão.
- **Medo:** dizer o nome dormindo.
- **Fala:** "O frade tem um livro. Eu tenho a cabeça. Vamos ver qual dos dois queima."

## Personalidade
Sabe quem casou com quem em três gerações e repete isso, à noite, aos que estão esquecendo. Faz vigília no adro, onde estão a mulher e dois filhos.

## Visual
- **Silhueta:** curvado da cintura, cabeça erguida para enxergar, joelhos tortos.
- **Roupa:** camisa larga de linho, calça muito remendada e touca atada sob o queixo.
- **Arma:** mangual de debulhar, com o pau solto na ponta.
- **Marca:** o raminho de alecrim seco no peito.

## Modelo 3D e animações
Altura 1,60 m, 60 ossos (52 Mixamo e 8 extras), uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 913 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 983 | 512 | vários na tela, celular |

**Animações (8), iguais nas duas:** parado, andar, correr, ataque, dano, morte, alerta e trabalho. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Gira o mangual por cima da cabeça e deixa o peso do pau cair. Acerta no quadro 17 (0,53 s).

| Uso | Arquivo |
|---|---|
| Godot, web | [pero-anes.glb](pero-anes.glb) · [pero-anes_leve.glb](pero-anes_leve.glb) |
| Unity (*Rig = Generic*) | [pero-anes.fbx](pero-anes.fbx) · [pero-anes_leve.fbx](pero-anes_leve.fbx) |
| Mixamo | [pero-anes_mixamo.fbx](pero-anes_mixamo.fbx) (só os 52 ossos) |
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
- Na queda, a coxa passa à frente da camisa por alguns quadros enquanto ele vira.
- Na versão leve, o rosto é facetado; ela é para a câmera do jogo.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
