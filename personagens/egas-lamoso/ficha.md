# Egas Lamoso, "o Fiel" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-25, 2 rodadas de revisão)
**Conceito:** o chefe de Pedralva, um fiscal de feira enorme de garnacha cor de vinho, que luta com uma balança comprida como lança.

## Identidade
- **Quem é:** almotacé, o fiscal de pesos e preços da feira de Pedralva, 53 anos.
- **Papel:** chefe da vila que o necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão, quer tomar. Dá ordens e chama o grupo.
- **Medo:** que alguém ponha a pedra de peso dele, que mandou raspar, numa balança honesta.
- **Fala:** "Aqui tudo se pesa antes de entrar. Vossa mercê, pelo que vejo, já vem com falta."

## Personalidade
Voz de pregão, frases de regulamento. Não corre: os outros é que chegam. Castiga nos outros o roubo miúdo que ele fez em grande.

## Visual
- **Silhueta:** o maior retângulo de cor da vila, de ombros muito largos.
- **Roupa:** garnacha comprida de lã cor de vinho, de mangas abertas, e corrente de ofício de estanho com medalha.
- **Arma:** balança romana de braço comprido, com ponta de ferro e uma pedra de peso pendurada.
- **Marca:** a pedra que balança na ponta da vara.

## Modelo 3D e animações
Altura 1,88 m, 64 ossos, uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 15 808 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 808 | 512 | vários na tela, celular |

**Animações (10), iguais nas duas:** parado, andar, correr, ataque, dano, morte, segundo golpe, alerta, ordem e chamar o grupo. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Mede o alvo com a ponta parada (0,23 a 0,53 s) e estoca aos 0,65 s. **Segundo golpe:** gira a pedra, avisa de 0,50 a 0,85 s e acerta com o peso em 1,00 s. **Ordem:** bate o ferro no chão aos 0,30 s; vale em 1,10 s. **Chamar o grupo:** ergue a vara deitada, vale aos 0,63 s. Anda a 0,75 m/s e apressa-se a 1,77 m/s.

| Uso | Arquivo |
|---|---|
| Godot, web | [egas-lamoso.glb](egas-lamoso.glb) · [egas-lamoso_leve.glb](egas-lamoso_leve.glb) |
| Unity (*Rig = Generic*) | [egas-lamoso.fbx](egas-lamoso.fbx) · [egas-lamoso_leve.fbx](egas-lamoso_leve.fbx) |
| Mixamo | [egas-lamoso_mixamo.fbx](egas-lamoso_mixamo.fbx) (só os 52 ossos) |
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
- Ao levar dano, bem de frente, o antebraço esquerdo aponta quase para a câmera por um décimo de segundo.
- A corrente entra um pouco na lã nesse mesmo golpe.
- O arquivo do Mixamo ainda traz um remendo escuro na manga esquerda; os do jogo não.
- A versão leve está quase no limite de tamanho (1,19 de 1,20 MB): ação nova pede poda.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
