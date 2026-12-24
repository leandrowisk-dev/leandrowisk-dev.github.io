# Camponeses — Pedido (na fila, começa quando o Lacaio do Ermo for aprovado)

## Pedido original
> Quando terminar com o lacaio eu quero que faça 10 componeses diferentes com roupas e armas
> diferentes 5 homens e 5 mulheres.

> São inimigos do necromante, só que o necromante é o cara mau da história e os camponeses moram
> numa vila na qual o necromante quer tomar.

## Proposta do Diretor (o usuário ainda não confirmou)
Gente do vale abaixo do mosteiro, serra de Trás-os-Montes, 1350. Cada um com ofício, corpo, idade,
roupa e silhueta próprios. A arma é a ferramenta do ofício. Todos adultos.

| # | Quem | Arma | Roupa que dá a silhueta | Corpo |
|---|---|---|---|---|
| H1 | Lavrador | forcado de madeira | túnica curta, chapéu de palha largo | magro, alto, 40 |
| H2 | Lenhador | machado de lenha | colete de pele de ovelha, mangas arregaçadas | largo, forte, 30 |
| H3 | Pastor | funda e faca | capa grossa com capuz, bolsa de pedras | baixo, seco, 25 |
| H4 | Ferrador | martelo e tenaz | avental comprido de couro, touca | barrigudo, braços grossos, 50 |
| H5 | Debulhador velho | mangual | camisa larga, calça remendada, touca de linho | curvado, 65 |
| M1 | Ceifeira | foice de mão | saia presa na cintura, lenço e chapéu de palha | média, firme, 30 |
| M2 | Padeira | pá de forno | avental claro, mangas arregaçadas, lenço | grande, forte, 45 |
| M3 | Caçadora | arco curto | túnica até o joelho, calça justa, aljava | alta, magra, 25 |
| M4 | Lavadeira | batedor de roupa | saia molhada na barra, manto curto cruzado no peito | baixa, robusta, 35 |
| M5 | Taberneira viúva | cutelo e tampa de barril como escudo | vestido escuro, véu, cinto com chaves | cheia, 55 |

## Premissas
- Humanos realistas, mesmo esqueleto Mixamo dos outros, para Godot, Unity, Mixamo e web.
- Duas bases (homem e mulher) com corpo variado de verdade, não o mesmo boneco com outra roupa.
- Versão cheia e leve, como no lacaio: podem aparecer vários na tela.
- Rosto simples, sem rodada extra. O esforço vai para silhueta, roupa, caimento e ferramenta.
- Metal com metal 0,9 ou mais e relevo, conferido na luz com reflexos do painel.
- Não repetir a roçadoura do lacaio nem o cajado do Venâncio.
- Fazer um homem e uma mulher completos primeiro, mostrar, e só depois os outros oito.

- São gente comum defendendo a casa, não soldados: arma de trabalho, roupa de trabalho, coragem e medo.
  Pose de quem defende, nunca de guerreiro treinado. O vilão é o necromante.

## Log
- 2026-12-23 — Roteirista: Vilar do Ermo e os dez camponeses; Venâncio reescrito como vilão. Diretor aprovou. Espera o lacaio terminar.
- 2026-12-23 — Diretor: primeira dupla é **Estêvão, "o Cepo"** (`estevao-gil`) e **Constança, "a Restolha"** (`constanca-gil`), irmãos. Juntos testam quase tudo que os outros oito vão usar: corpo largo e corpo médio, lã de ovelha, linho, saia presa, palha, couro, madeira e lâmina de metal. Cada camponês tem sua pasta em `personagens/<slug>/`; o que é comum (corpo, roupa, exportação) fica em `personagens/camponeses/comum/`.
- 2026-12-23 — Lição para os outros oito: a borda de dentro da gola já deve nascer como fundo do vão (até 30 mm para dentro), nas duas versões, para não abrir fresta quando a cabeça vira.
- 2026-12-23 — **Pedido do usuário:** o ataque parecia trabalho. Cada camponês passa a ter **oito ações**: o `attack` é de combate (alvo de pé, golpe no peito, ombro ou cabeça, investida e volta à guarda) e o gesto do ofício vira `work-loop`, que se repete. Vale mais que o `design.*` de cada um. Estêvão, Constança e Domingos: o `attack` antigo vira `work-loop`. Afonso e Sancha: o `attack` da funda e do arco já é de combate; falta o `work-loop` (Afonso chama as ovelhas com o chocalho; Sancha agacha e lê um rasto).
- 2026-12-23 — **Prioridade do usuário:** primeiro as sete ações principais de todos. O `work-loop` não é prioridade: só entra já onde o gesto está pronto (Estêvão, Constança, Domingos, Maria); nos outros seis fica para o fim.

## `alert` refeito (2026-12-24, pedido do usuário)
O `alert` serve para mostrar ao jogador que **o camponês o avistou**. Os gestos do `design.md` de cada um (enxugar a mão,
tocar no alecrim, ajeitar o chapéu, olhar para o vizinho) não dizem isso e duram demais. **Esta seção vale no lugar deles.**

- **Duração:** 0,9 a 1,3 s. Até 0,15 s a cabeça vira de uma vez para a frente (o inimigo está à frente), com o susto no
  corpo: ombros sobem, peso vai para trás. Até 0,45 s chega à pose forte, de arma apontada ou erguida. Segura cerca de
  0,3 s e volta à pose 1 do `idle-loop`, sem tranco.
- **Olhar** no inimigo do começo ao fim. Ninguém olha para o lado nem para o chão.
- **Leitura:** a silhueta muda claramente a 52° e em tamanho pequeno. No `animacao.md`, diga o quadro da pose forte: dali o
  jogo pode emendar direto na corrida ou no ataque.

| Quem | Pose forte |
|---|---|
| Estêvão | abre os pés, o machado sobe atravessado no peito, queixo para a frente |
| Constança | aponta o inimigo com o braço esquerdo esticado; a foice sobe atrás do ombro |
| Domingos | aponta o martelo para o inimigo; a tenaz sobe à frente do peito |
| Maria | recua um pé e abaixa a pá como lança, com o disco no inimigo |
| Martim | leva um susto de corpo inteiro (o chapéu pula) e baixa o forcado para o inimigo |
| Pero | ergue o mangual e abre o braço esquerdo de lado, barrando a passagem |
| Catarina | braço esquerdo esticado, palma aberta para o inimigo ("para aí!"); a pá sobe na direita, acima do ombro |
| Guiomar | aponta o cutelo; a esquerda agarra o molho de chaves contra o corpo |
| Afonso | agacha um pouco, aponta com a esquerda; a direita já ergue a funda |
| Sancha | aponta com dois dedos da direita; o arco sobe na esquerda, na direção do inimigo |
