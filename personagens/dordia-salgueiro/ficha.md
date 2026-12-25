# Dórdia Salgueiro, "a Ladainha" — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-25, 2 rodadas de revisão)
**Conceito:** a rezadeira de véu claro que diz o nome certo de um lacaio e o faz descansar; é um alvo urgente para o necromante.

## Identidade
- **Quem é:** encomendadeira de almas, 48 anos. Canta pelos mortos dos outros, e cobra.
- **Papel:** apoio da gente que defende a vila do necromante [Venâncio Cardo](../venancio-cardo/ficha.md), o vilão. Solta um lacaio se ninguém a interrompe.
- **Medo:** acertar o nome e errar a pessoa.
- **Fala:** "Servo, não. És o Bento, filho da Urraca, e a tua mãe já deixou de pôr o teu prato. Vai."

## Personalidade
Interesseira sem disfarce, mas paga uma dívida: na peste fugiu com o dinheiro de nove enterros, e voltou para perguntar os nomes.

## Visual
- **Silhueta:** um sino claro: véu largo de linho cru, da cabeça aos joelhos, aberto na frente.
- **Roupa:** vestido escuro de lã.
- **Mãos:** abertas, com uma vela curta num pratinho de barro. Não tem arma.
- **Marca:** colar comprido com nove tabuinhas, uma por cada morto que falta.

## Modelo 3D e animações
Altura 1,60 m, 63 ossos, uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 993 | 2048 | poucos na tela ou câmera perto |
| Leve | 4 982 | 512 | vários na tela, celular |

**Animações (9), iguais nas duas:** parado, andar, correr, ataque, dano, morte, alerta, chamar e fim da chamada. Prévias em
[animacoes/](animacoes/), quadros e valores em [animacao.md](animacao.md).
**Ataque:** Empurrão de corpo inteiro com a palma aberta. Aviso parado de 0,11 a 0,42 s; acerta aos 0,50 s, até 0,85 m à frente. **Chamar:** laço de 1,50 s, de braços abertos; ao terminar, o lacaio se apaga aos 0,30 s. Anda a 0,80 m/s e corre a 2,00 m/s.

| Uso | Arquivo |
|---|---|
| Godot, web | [dordia-salgueiro.glb](dordia-salgueiro.glb) · [dordia-salgueiro_leve.glb](dordia-salgueiro_leve.glb) |
| Unity (*Rig = Generic*) | [dordia-salgueiro.fbx](dordia-salgueiro.fbx) · [dordia-salgueiro_leve.fbx](dordia-salgueiro_leve.fbx) |
| Mixamo | [dordia-salgueiro_mixamo.fbx](dordia-salgueiro_mixamo.fbx) (só os 52 ossos) |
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
- Na queda, um resto do cotovelo passa pelo véu durante um quadro (42).
- Na queda, o forro da saia aparece em faixas escuras dos lados.
- No ataque, o colar balança demais.
- A versão leve tem rosto facetado; é para a câmera do jogo.

As animações ainda não foram abertas no Godot, na Unity nem no Mixamo de verdade.
