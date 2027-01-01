# Brites Louredo, a Bruxa do Fogo — Ficha do personagem

![preview](preview.png)

**Status:** aprovada pelo usuário e pelo Diretor (2027-01-01, 1 rodada de revisão).
**Conceito:** a mulher que fechava as casas dos doentes e levou o lume de cada lareira. Anda com os pés em fogo e deixa pegadas a arder.

## Identidade
- **Quem é:** filha de carvoeiros, 52 anos, viva. Em 1348 defumava casas e fechou algumas com gente dentro.
- **Papel:** terceira classe jogável de Vilar do Ermo, meia distância. Põe fogo no chão e empurra o grupo para dentro.
- **Desejo:** a vila calada. **Medo:** ouvir bater do lado de dentro.
- **Fala:** "Cheguem-se ao lume."

## Personalidade
Segura de si e trocista, voz rouca de fumo, nunca grita. Fecha todas as portas e não dorme debaixo de telhado.

## Visual
- **Silhueta:** gola alta aberta, ombreira de um lado só, trança branca até à cintura, saia rasgada.
- **Roupa:** lã ferrugem e carvão, couro queimado, fechos de cobre batido em diagonal no peito.
- **Marca:** a mão direita e as botas rachadas em brasa, e a orla da saia que ainda arde.

| Paleta | Hex | Uso |
|---|---|---|
| ferrugem | #7C3820 | casaco, panos da saia |
| carvão | #38322F | mangas, calças, saia |
| couro queimado | #2A201B | gola, painel, botas |
| cobre | #A65A34 | fechos, fivelas |
| cabelo | #A39E98 | trança |
| brasa | #FF8A26 | mão, botas, orla |

## Modelo 3D
64 ossos (52 do Mixamo e 12 de saia, trança e ombreira), uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 545 | 2048 | câmera perto |
| Leve | 5 984 | 1024 | em jogo, celular |

| Uso | Arquivo |
|---|---|
| Godot, web | [bruxa-do-fogo.glb](bruxa-do-fogo.glb) · [bruxa-do-fogo_leve.glb](bruxa-do-fogo_leve.glb) |
| Unity | [bruxa-do-fogo.fbx](bruxa-do-fogo.fbx) · [bruxa-do-fogo_leve.fbx](bruxa-do-fogo_leve.fbx) |
| Peças e armas | [pecas/](pecas/) · [pecas_leve/](pecas_leve/) |
| Só as animações, e o fogo | [acoes/](acoes/) |

## Armas
Encaixe de cada uma em [armas.json](armas.json), explicação em [armas.md](armas.md).

| Arma | Ataque | Magia forte |
|---|---|---|
| Varinha | `wand_1`, `wand_2` | `cast_wand` |
| Orbe | `orb_1`, bola de fogo com as duas mãos | `cast_orb` |
| Livro | `book_1`, coluna de fogo | `cast_book` |
| Cajado | `staff_1` | `cast_staff` |
| Sem arma | `attack_1` | `cast` |

## Animações (29)
Parado, andar, correr, investida, dano e morte, com as versões de cada arma, e os golpes acima. Tempos e efeitos em [animacao.md](animacao.md).
**Para o jogo:** o fogo não vai no modelo; o momento, o lugar e o tamanho de cada chama estão em [bruxa_efeitos.json](acoes/bruxa_efeitos.json).

## Outros arquivos
[roteiro.md](roteiro.md) · [design.md](design.md) · [design.json](design.json) · [modelo.md](modelo.md) · [revisao.md](revisao.md) · [licencas.md](licencas.md)

## Ressalvas
- Não foi testada no Godot nem no Unity.
- Quando se agacha, a coxa atravessa a saia até 79 mm.
- Na investida, o livro entra no joelho: o jogo esconde-o ou fecha-o nesse momento.
- Ainda não há o corpo sem armadura (peças `_t0`).
- Por fazer, quando o jogo pedir, por esta ordem: sopro, último fole, largar a nuvem, beber a poção, dia sem sol.
