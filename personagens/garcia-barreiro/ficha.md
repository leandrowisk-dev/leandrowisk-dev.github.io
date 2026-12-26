# Garcia Barreiro, "o Emprestado" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-26, 1 rodada de revisão)
**Conceito:** o miliciano, telheiro e ex-soldado de 38 anos, de gorro de ferro, gibão acolchoado, faixa cor de vinho e chuço.

## Identidade
- **Quem é:** faz telha em Pedralva da Feira e voltou à guarda para pagar uma multa. O gorro e o chuço são do concelho e têm de voltar.
- **Papel:** inimigo duro, aparece repetido. Não recua. Luta contra o necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão.
- **Medo:** os próprios pés. Um dia, na serra, foi ele o primeiro a virar costas.
- **Fala:** "O gorro é do concelho, a cabeça é minha. Queria devolver os dois inteiros."

## Personalidade
Chama teimosia de coragem e arrasta com ele quem está ao lado. Planta os pés abertos e fica onde está, mesmo quando devia sair.

## Visual
- **Silhueta:** uma cúpula de ferro fosco, o único capacete do vale, e um risco cor de vinho em diagonal sobre um corpo claro.
- **Roupa:** gibão de linho grosso cosido em riscas, calça de burel, touca branca por baixo do gorro.
- **Arma:** chuço da altura dele, com ponta de ferro simples.
- **Marca:** os pés, que não saem do lugar nem quando leva pancada.
- **Variações:** 66 combinações de cor com a mesma malha. Valores em [materiais.md](materiais.md); máscaras em `garcia-barreiro_mascara.png` e `garcia-barreiro_leve_mascara.png`.

## Modelo 3D e animações
Altura 1,78 m, 58 ossos, uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 514 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 725 | 512 | vários na tela, celular |

**Animações (7), iguais nas duas:** parado, andar, correr, ataque, dano, morte e alerta. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Puxa o chuço para trás com o corpo torcido e segura (0,23 a 0,53 s), depois estoca com a bacia: acerta aos 0,67 s, a 1,42 m. **Alerta:** vê-te aos 0,10 s e atravessa o chuço à frente como uma barra, dos 0,40 aos 0,73 s. Anda a 1,12 m/s e corre a 2,40 m/s.

| Uso | Arquivo |
|---|---|
| Godot, web | [garcia-barreiro.glb](garcia-barreiro.glb) · [garcia-barreiro_leve.glb](garcia-barreiro_leve.glb) |
| Unity (*Rig = Generic*) | [garcia-barreiro.fbx](garcia-barreiro.fbx) · [garcia-barreiro_leve.fbx](garcia-barreiro_leve.fbx) |
| Mixamo | [garcia-barreiro_mixamo.fbx](garcia-barreiro_mixamo.fbx) (só os 52 ossos) |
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
- O golpe visto bem de frente é a vista mais fraca: a haste encurta.
- Na queda, de frente, vê-se por um instante o avesso do gibão.
- O golpe que leva é discreto de propósito: convém um clarão ou um som no jogo.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
