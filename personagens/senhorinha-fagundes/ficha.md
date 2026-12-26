# Senhorinha Fagundes, "a Três-Vidas" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-26, 2 rodadas de revisão)
**Conceito:** a caseira do casal, uma senhora de 60 anos, larga e direita, de lenço cor de palha, que luta com a vara de tocar os bois.

## Identidade
- **Quem é:** caseira, cultiva há quarenta anos terra do mosteiro, 60 anos.
- **Papel:** chefe do casal, para muita gente o primeiro chefe do jogo. O necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão, quer tomar as terras dela. Chama o grupo.
- **Medo:** foi Venâncio quem escreveu o contrato dela, e ela não sabe se aquele livro também conta.
- **Fala:** "Dois anos sem pagar foro. E agora ele vem cobrar tudo de uma vez, em gente."

## Personalidade
Fala com homens e bois no mesmo tom, sem levantar a voz. Aponta com a vara e não repete. Chama "nossa" à terra quando há trabalho e "minha" quando há colheita.

## Visual
- **Silhueta:** cabeça branca no meio de um triângulo claro, ombros largos.
- **Roupa:** vestido azul de lã, lenço grande cor de palha e touca branca.
- **Arma:** aguilhada, a vara de carreiro, mais alta que ela, com ponta de ferro e uma pazinha no pé.
- **Marca:** a bolsa com o contrato, cosida no peito.

## Modelo 3D e animações
Altura 1,70 m, 60 ossos, uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 16 694 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 972 | 512 | vários na tela, celular |

**Animações (8), iguais nas duas:** parado, andar, correr, ataque, dano, morte, alerta e chamar o grupo. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Recua e segura a vara armada (0,23 a 0,53 s) e dá uma estocada longa, de 1,71 m, que acerta aos 0,67 s. **Chamar o grupo:** assobia de 0,27 a 0,50 s e aponta com a vara; vale aos 0,77 s. Anda a 0,87 m/s e corre a 2,00 m/s.

| Uso | Arquivo |
|---|---|
| Godot, web | [senhorinha-fagundes.glb](senhorinha-fagundes.glb) · [senhorinha-fagundes_leve.glb](senhorinha-fagundes_leve.glb) |
| Unity (*Rig = Generic*) | [senhorinha-fagundes.fbx](senhorinha-fagundes.fbx) · [senhorinha-fagundes_leve.fbx](senhorinha-fagundes_leve.fbx) |
| Mixamo | [senhorinha-fagundes_mixamo.fbx](senhorinha-fagundes_mixamo.fbx) (só os 52 ossos) |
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
- Na queda, vê-se o forro por baixo do lenço junto ao cinto; de longe lê-se como sombra.
- No alerta, a vara roça a manga por um instante.
- A versão leve está perto do limite de tamanho (1,13 MB de 1,2): ação nova pede poda.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
