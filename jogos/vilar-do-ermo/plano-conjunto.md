# Plano conjunto: Estúdio de Jogos e Estúdio de Personagens

Pedido do usuário (2026-12-24): "Quero que trabalhem e conjunto definindo juntos a prioridade dos trabalhos para nenhum atrapalhar ou atrasar o outro".
Estado: **combinado entre os dois estúdios** em 2026-12-24.

## Regras
1. **Ninguém espera.** Cada etapa do jogo sai com o que já existe; o que chega de lá melhora a etapa ou entra na seguinte.
2. **Cada um no seu canto.** Jogos: `jogos/`, `estudio-jogos/`. Personagens: `personagens/`, `estudio/`. Cada um no seu branch, sem juntar branches; o jogo busca só os arquivos prontos.
3. **Só o aprovado viaja.** Item aprovado não muda de nome, ossos nem ações sem aviso. Correção depois de entregue: avisar o que mudou.
4. **Quem decide o quê:** o jogo decide o que faz falta e quando; Personagens decide aparência, história e prazo. Troca de ordem se combina por mensagem.
5. **Pouca conversa:** mensagem só em lote aprovado, troca de ordem ou bloqueio. A fila de lá é `personagens/fila.md`; a de cá é este arquivo.

## Etapas lado a lado
| | Jogo constrói | O que mais ajuda, vindo de Personagens | Se não chegar a tempo |
|---|---|---|---|
| A | Atividades dos 7 lugares (em andamento) | Nada | |
| B | Elenco novo na luta: Sancha, Martim e Maria; os outros quatro quando houver espaço | **Já entregue** | |
| C | Base do código e árvore com 3 builds (Procissão, Pira, Mão Fria) | **1. Venâncio leve, kits 1 a 3.** 2. `attack_blade`, `burst`, `order` | Venâncio e gestos de hoje |
| D | Peças com poderes | 3. `attack_1` a `attack_3`. 4. Lacaio: `attack_2`, `attack_wide`, elite, 2 capas. Kits 4 a 6 | Ações de hoje |
| E | Invernos 1 a 3 | 5. Capataz, Rezadeira, Almotacé, Caseira | Provisórios |
| F | Três habilidades e builds que faltam | 6. `breath`, `pit`, `shroud`, `harvest` | `cast` e `summon` |
| G | Vigílias (calabouços) e mundo vivo | 7. Lobo, cão, gralha, ovelha, javali; Miliciano, Corredeira, Ajudante, Vizinha | Sem animais |
| H | Novas regiões e classes | A combinar | |

A segunda família de peças entra onde sobrar tempo; o jogo usa os modelos atuais até lá.

## O que segura cada lado
- **Página do jogo:** 45,6 MB de 50. Só cabem uns 3 personagens novos antes do Venâncio leve. Por isso ele é o primeiro de todos.
- **Personagens:** a fila de animação é o gargalo; por isso as animações vão em três lotes pequenos, na ordem em que o jogo as usa.

## Acertos de Personagens
- História e desenho do lote 5 (Capataz, Rezadeira, Almotacé, Caseira) começam já; os modelos vêm logo depois do Venâncio leve e podem passar à frente de parte do lote 4.
- Kits 4 a 6 saem assim que os 1 a 3 forem aprovados.
- Ações novas são feitas uma vez só: a versão leve tem os mesmos 91 ossos, com os mesmos nomes.
- Venâncio leve: `personagens/venancio-cardo/kits/glb_leve/`, com os mesmos nomes de `kits/glb/`.
- **Nomes para usar no jogo:** Capataz = Soeiro Nogueira, "o Arreda" (`soeiro-nogueira`); Rezadeira = Dórdia Salgueiro, "a Ladainha" (`dordia-salgueiro`); Almotacé = Egas Lamoso, "o Fiel" (`egas-lamoso`); Caseira = Senhorinha Fagundes, "a Três-Vidas" (`senhorinha-fagundes`). Ajudante `bras-carvalhal`, Vizinha `elvira-moreiras`, Miliciano `garcia-barreiro`, Corredeira `marinha-carreira`.
- **Armas trocadas:** Caseira com aguilhada comprida, sem chaves; Almotacé com balança romana, e a pedra na corrente é o `attack_2`.
- **Tempos aceitos:** Rezadeira, chamado completo em 2,47 s; Almotacé, `order` 1,9 s e `call_group` 1,5 s.
- **Lacaio (lote 4):** um arquivo só, com quatro malhas (comum, rala, remendada, elite) no mesmo esqueleto, cerca de 2,1 MB; o jogo mostra uma por lacaio. O arquivo de hoje continua valendo até lá.
  Metas: elite em escala 1,06; `attack_wide` com arco de 200° e lâmina de 1,2 a 1,5 m, contando quem está colado; `carry-loop` com a laje a 1,30 m; altura 0,94 a 1,02, três tons no junco e quadro inicial do parado sorteado.
- **Resistência (fim da fila, depois do lote 6):** `yield` e `yield-loop` (Maria, Sancha e Guiomar primeiro), `block-loop` da Guiomar e a Mécia. O que contrariar a história virá em `personagens/camponeses/resistencia.md`, no branch de lá: ler antes de construir a R1.
- **Desenhos aprovados, sem modelo ainda:** oito inimigos e cinco animais (`design.md` de cada um), lacaios (`lacaio-do-ermo/design-variantes.md`) e segunda família de peças (`venancio-cardo/kits/design-familia-2.md`).
- **Lacaio de elite na história:** o corpo do capataz some na terra e o elite sobe ao lado; um não vira o outro.
- **Estêvão atualizado e aprovado** (acerto em 0,37 a 0,40 s, `alert` novo): trazer na próxima leva. Faltam Catarina e Constança.
- **Regra de texto para o jogo todo:** inimigo que não deu o nome aparece só pela alcunha ("o Cepo", "a Fornada"). O nome inteiro só quando é dado.
- **Catarina aprovada** (acerto em 0,37 s, alvo de 0,6 a 1,0 m). Falta só a Constança.

> **2026-12-24, regra do usuário:** animações de trabalho ficam por último. Luta e habilidade vêm antes.

## Entregas à espera de entrar no jogo
| O quê | Onde (branch de Personagens) | Notas |
|---|---|---|
| Venâncio: `attack_blade` (efeito 0,30 s, cancela 0,50, dura 1,00), `burst` (0,45 / 0,67 / 1,07, mão esquerda), `order` (0,35 / 0,60 / 1,13) | `personagens/venancio-cardo/acoes/venancio_acoes.glb` | Só esqueleto e ações; casam pelo nome dos 91 ossos. Não testado na Godot. `order` e `burst` já servem a Avançar e Estalar de hoje |
| Estêvão atualizado; Catarina | `personagens/estevao-gil/`, `personagens/catarina-esteves/` | Acertos em 0,37 a 0,40 s |
| Constança Gil aprovada: os dez camponeses prontos, cheios e leves | `personagens/constanca-gil/` (conferir o nome da pasta) | `attack`: 0,37 s, dano nos quadros 11 a 13, rastro do 10 ao 14; `alert` 1,10 s, pose em 0,37 s |
| Lacaio: `attack_2` (1,20 s; acerto 0,40; dano 12 a 15; cancela 0,63; 1,2 a 1,6 m), `attack_wide` (1,40 s; 0,55; 13 a 23; 0,90; 1,2 a 1,5 m) e `carry-loop` (guardada) | `personagens/lacaio-do-ermo/acoes/lacaio_acoes.glb` | Colar com `acoes_novas.py anexar BASE.glb SAIDA.glb`. O cabo também acerta, a 1,0 m. Precisa de rastro na lâmina: a 45° os dois golpes se parecem. Não testado no jogo |

## Encomendas do livro, por leva (2026-12-24, ordem acertada entre os dois estúdios)
Fonte: `livro/`. Levas em `builds.md`, 6.1. Luta primeiro, trabalho por último. Nome de classe e fala só fecham depois da resposta do Roteirista (`personagens/classes.md`, no branch deles).
1. Kits 4 a 6 do Venâncio leve.
2. Linha Do Claustro (coifa, cilício, mangas, barra pesada, sandálias) e a vara de cinza: leva 2.
3. Gadanha, modelo novo: leva 4.
4. Pega curta (3 golpes e 1 forte), Matraca e linha Da Cova: leva 5.
5. Raspadeira, Rolo dos mortos, Candeia, Relicário: leva 6.
6. Gigante do Ossário, até 25 mil triângulos: leva 7.
7. Capitão sem Paga.
8. Animações de trabalho.

**Linhas novas:** um modelo por peça, 5 da Do Claustro e 5 da Da Cova; os seis níveis saem por cor e material.

### As 11 animações próprias do Necromante
Nenhuma segura a leva: até chegar, vale a reserva. O segundo é do efeito.
| Leva | Nome | Para | Efeito | Reserva |
|---|---|---|---|---|
| 1 | `shovel_smash` | Pá: pancada de cima, pesada | 0,45 s | `attack` |
| 2 | `snuff` | Tenebrário: apaga as sete velas, golpe-assinatura | 0,35 s | `attack_3` |
| 2 | `ult_tenebrae` | Ofício de trevas | 0,60 s | `burst` |
| 4 | `dash` | Pegada fria: arranque curto | 0,10 s | `run-loop` em ritmo 3 |
| 4 | `scythe_spin` | Gadanha: giro em volta | 0,45 s | `attack_3` |
| 4 | `ult_white_night` | Noite branca | 0,45 s | `burst` |
| 5 | `ult_chapter` | Cabido | 0,50 s | `order` |
| 5 | `ult_grave` | Vala comum | 0,80 s | `pit` |
| 7 | `ult_ossuary` | Ossário de pé: ergue o gigante | 0,90 s | `summon` |
| 8 | `sink` | De cova a cova: afunda e reaparece | 0,40 s | `summon` e escurecer |
| 8 | `ult_wrath` | Dia de ira: transforma-se | 0,60 s | `burst` |

## Venâncio: as dez ações novas, aprovadas (2026-12-24)
Arquivo `personagens/venancio-cardo/acoes/venancio_acoes.glb` (1,9 MB, só esqueleto), no branch deles. Não testadas no jogo. Janelas, arcos e pontos de saída: `animacao.md`, "Ações novas". Além de `attack_blade`, `burst` e `order`:
| Ação | Dura | Efeito | Sai de | Cancela ou emenda | Serve a |
|---|---|---|---|---|---|
| `attack_1` | 0,90 s | 0,20 s | cabeça do cajado | 0,37 s, emenda | Golpe comum |
| `attack_2` | 0,97 s | 0,20 s | cabeça do cajado | 0,37 s, emenda | Golpe comum |
| `attack_3` | 1,20 s | 0,35 s | cabeça do cajado | 0,60 s | Golpe comum, volta inteira |
| `breath` | 1,20 s | 0,45 s | boca | 0,80 s | Sopro |
| `pit` | 1,40 s | 0,70 s | pé do cajado | 0,93 s | Vala |
| `shroud` | 1,13 s | 0,40 s | peito | 0,67 s | Mortalha (a proteção em volta é nossa) |
| `harvest` | 1,40 s | 0,40 s | mão esquerda | 0,93 s | Colher |
- **Emenda:** `attack_2` e `attack_3` começam na pose do golpe anterior aos 0,37 s. Guardar o toque até lá e trocar sem mistura.
- **Cuidar ao pôr:** o alcance pleno é 1,35 a 1,50 m (1,70 no terceiro), e o golpe do jogo pega a 2,0 m. Um rastro ou onda curta tem de cobrir a diferença, sem encurtar o golpe do vale. O ritmo medido não pode cair.

**Chegaram três das onze (2026-12-24), no mesmo `venancio_acoes.glb` (13 ações, 2,4 MB), não testadas no jogo:**
| Ação | Dura | Efeito | Cancela | Cuidar |
|---|---|---|---|---|
| `shovel_smash` | 1,27 s | 0,45 s | 0,85 s | Dano de 0,42 a 0,48 s, ponta a 1,70 m. Repetir: cortar em 0,85 s, mistura 0,10 s |
| `snuff` | 1,07 s | 0,35 s | 0,60 s | Velas apagam de 0,28 a 0,35 s; o fogo sai do centro do corpo |
| `ult_tenebrae` | 1,47 s | 0,60 s | 0,83 s | Voltar a andar: mistura 0,20 a 0,25 s |

O castiçal `arma_t2` tem 5 velas; as outras 2 vêm depois. Até lá a regra conta 7. A seguir: `dash`, `scythe_spin`, `ult_white_night`.

**Venâncio leve, kits 0 a 3 (2026-12-24):** `personagens/venancio-cardo/kits/glb_leve/`, 23 arquivos, no branch deles. Vestido, até 29 850 triângulos e 7 desenhos; `corpo.glb` 2,4 MB, peças de 0,1 a 0,5 MB. Mesmos 91 ossos e nomes. As 13 ações novas colam de `acoes/venancio_acoes.glb`. Não ligar o descarte de faces de trás. Falta a conferência do Revisor deles. **Entra na fatia 0**, com as ações novas.

**Desenhos das levas 4 a 7 prontos (2026-12-24), nada modelado:** `personagens/venancio-cardo/kits/design-armas-novas.md` e `personagens/gigante-do-ossario/design.md`, no branch deles. Decidido:
- **Arma curta e gesto de cajado** (`cast`, `summon`, `order`, `pit`, `shroud`, `ult_white_night`): o báculo surge na mão dele em luz fria durante o gesto e some no fim, com a arma curta escondida. A luz é do jogo.
- **Gadanha:** o corpo alcança 1,7 m; o rastro da lâmina leva o golpe a 2,6 m. Se não se ler, baixar o número.
- **Mão esquerda:** Rolo, Candeia e Relicário pendem da anca. Arma e objeto: 8 desenhos no total.
- **Matraca:** osso novo `sec_matraca_1` (92 ossos). Eles avisam no dia.
- **Gigante do Ossário:** arco de ossos que anda, com vão por onde se passa; 7 730 triângulos na leve, esqueleto próprio, uma pisada a cada 1,5 s.
- **Nome:** "Relicário", sem "de prata".
- **Regra do báculo de luz:** surge de 0 a 0,10 s da ação, de baixo para cima, enquanto a arma curta some; some nos últimos 0,15 s, ou nos 0,15 s da mistura de saída se o gesto for cancelado. Malha: `kits/glb_leve/arma_t0.glb` (3 890 triângulos, 1 desenho), com material de luz fria.

**Leva 4 completa em animação (2026-12-24), no mesmo `venancio_acoes.glb` (16 ações, 3,1 MB), não testada no jogo:**
| Ação | Dura | Efeito | Cancela | Cuidar |
|---|---|---|---|---|
| `dash` | 0,87 s | 0,10 s, desliza até 0,45 s | 0,45 s | Sai para `run-loop` nos 0,57 s dele (mistura 0,12 s), `walk-loop` nos 0,97 s (0,15), `attack_1` do começo (0,10), `idle-loop` (0,20) |
| `scythe_spin` | 1,13 s | 0,45 s | 0,95 s, repete | |
| `ult_white_night` | 1,40 s | 0,45 s | 0,87 s | Entra de qualquer ponto do `hit`, mistura 0,10 s |

- **Gadanha na mão:** só `attack_1` a `attack_3` e `scythe_spin`; em `attack`, `shovel_smash` e `death` a lâmina entra no chão. Na `death`, a arma some.
- `shovel_smash` repete em 0,85 s sem saltar (visto em movimento). `ult_tenebrae` mudou só o braço esquerdo; tempos iguais.

**Lacaio com variantes (2026-12-24):** `personagens/lacaio-do-ermo/lacaio-do-ermo_variantes_leve.glb` (2,1 MB), no branch deles: `comum`, `rala`, `remendada`, `elite`, até 3 995 triângulos cada, dez ações dentro. Mostrar uma e esconder as outras. Elite em escala 1,06 (1,00 no `carry-loop`). Ainda vem `death_elite`; até lá, a `death` comum. Falta o Revisor deles. Entra na fatia 0, se o peso deixar; a elite espera as habilidades que a pedem.
- **`death_elite` chegou** (2,83 s, segurar o fim), no mesmo arquivo e em `acoes/lacaio_acoes.glb`; só para a malha `elite`. Bacia no chão em 0,60 s, crânio 1,17, asa 1,23, tudo parado 2,40; o risco apaga de 1,43 a 2,37 s. A palha afunda até 7 cm: cuidado em piso vazado.
- **Revisor deles (2026-12-24):** variantes do lacaio aprovadas; Venâncio leve 0 a 3 aprovado, menos o castiçal `arma_t2` (cinco velas na leve; o de sete vem com os níveis 4 a 6, não ligar chamas antes). Cuidar da faixa preta de sombra entre as camadas das capas. Em andamento lá: Soeiro, Dórdia, `attack_2` da Maria e do Domingos, `walk_back-loop` da Sancha.

**Venâncio leve completo, níveis 0 a 6 (2026-12-24):** `kits/glb_leve/`, com o castiçal de sete velas. Pior mistura: 29 916 triângulos, 7 desenhos. O `corpo.glb` mudou: trocar junto com as peças. Falta o Revisor deles. Começou a linha Do Claustro (`<encaixe>_t1b.glb`); os seis níveis sairão por troca de textura, com proposta de carga quando o primeiro ficar pronto.
- **Revisor deles:** níveis 4 a 6 e castiçal aprovados; as sete velas batem com a tabela do `LEIA.md`. Vem um retoque em `arma_t4.glb` e `arma_t5.glb` (dente no aro da caveira), só visível de perto: reimportar antes de mostrar a arma de perto no inventário. O conjunto 0 a 6 já está no jogo (fatia 0).

**Três ações pequenas entregues (2026-12-24), nos `.glb` de cada um; falta o Revisor deles. Entram depois da G1:**
| Quem | Ação | Dura | Aviso | Acerto | Cancela | Cuidar |
|---|---|---|---|---|---|---|
| Maria | `attack_2` | 2,03 s | 0,37 a 0,70 s | 0,83 s | 1,10 s | Giro largo, 2,3 m; a menos de 1,6 m pega o cabo. Segurar o aviso em 0,53 s |
| Domingos | `attack_2` | 1,90 s | 0,33 a 0,67 s | 0,87 s | 1,10 s | Alcance de 1 m; a tenaz morde em 0,27 s. Segurar o aviso em 0,50 s |
| Sancha | `walk_back-loop` | 0,93 s | – | – | – | 0,90 m/s para trás. Tiro ao recuar: entrar no `attack` em 0,47 s, mistura 0,10 s; sai 0,23 s depois |

Flecha final: `props/flecha_leve.glb` (47 triângulos). A Maria leve baixa para 1,2 MB, com o mesmo nome.

**Níveis por textura, linhas Do Claustro e Da Cova (combinado em 2026-12-24):** um `<encaixe>_t1b.glb` por peça, que é o nível 1; os níveis 2 a 6 trocam só `<encaixe>_t<nível>b_cor` (sRGB) e `_orm` (linear; verde rugosidade, azul metal, a confirmar) em `kits/glb_leve/niveis/`, 512 px, 68 a 125 KB por peça e nível, carregados quando a peça aparece. Pedimos cor e força da emissão dos níveis 5 e 6 em tabela, e um material por peça. Barra, cilício e coifa aprovados lá na versão cheia; faltam as leves, a vara, as mangas e as sandálias.
- **Confirmado por eles:** canais como no glTF (verde rugosidade, azul metal; vermelho é oclusão só se o material do `.glb` usar), `_cor` em sRGB e `_orm` como dado. No desenho atual só a vara acende; a luz dos níveis 4 a 6 ainda vai ao Designer deles e vem em tabela.
- **Aprovados na revisão deles (2026-12-25):** `attack_2` da Maria (leve em 1,14 MB) e do Domingos, e o recuo da Sancha. Ao ligar: a flecha nasce com posição e giro de `sec_arma` **mais 90° no X local** (o `animacao.md` está errado aí); a pá da Maria anda até 1,15 m por quadro, e o acerto varre o arco entre quadros. A caminho: `yield` e `yield-loop` da Maria, Sancha e Guiomar; Dórdia nos materiais, Egas em modelagem, Soeiro na animação.

**Linha Do Claustro entregue (2026-12-25)**, em `kits/glb_leve/`; entra depois da G1:
- **Aprovadas:** `cabeca_t1b` (Coifa), `peito_t1b` (Cilício), `bracos_t1b` (Mangas), `arma_t1b` (Vara de cinza) e as imagens dos níveis 1 a 6 em `niveis/`.
- **Em correção na malha, por causa da `death`:** `pernas_t1b` (Barra) e `pes_t1b` (Sandálias). Podem ser ligadas; trocar quando avisarem.
- **Luz:** Vara, emissiva do próprio `.glb`, `#3DFFC4` (3,0 nos níveis 1 a 4; 4,0 no 5) e `#9A4DFF` (3,5) no 6. Cilício, `niveis/peito_b_luz.jpg` só no 5 (`#3DFFC4`, 2,0) e no 6 (`#9A4DFF`, 2,5). Como ligar: `kits/LEIA.md`, "Segunda família"; não conferido na Godot.
- **Contas:** linha vestida 29 714 triângulos; pior mistura 29 916 em 7 desenhos; com `carta.glb`, 29 990 em 8. A carta só sobre o Cilício e o peito 0.
- **Trocar também:** `arma_t4` e `arma_t5` retocadas. A caminho: `corpo.glb` leve sem furos no ombro e na nuca, e depois a Gadanha.

**Já no jogo (2026-12-25):** segundos golpes, recuo da Sancha, flecha, linha Do Claustro (a Vara carrega, mas só cai na fatia 2), `arma_t4` e `arma_t5`.
- **Linha Do Claustro aprovada inteira lá (2026-12-25); trocar agora, com os mesmos nomes:** `corpo.glb` (sem furos no ombro e na nuca), `pernas_t1b` e `pes_t1b`, **os três juntos**, e `niveis/*_t3b_cor.jpg` e `*_t6b_cor.jpg` (15% mais escuros). Aceito: na `death`, de 2,47 a 2,53 s, o forro da saia tapa um pedaço da Barra.
- **A caminho lá:** Gadanha, Soeiro (falta o `attack`), Dórdia e Egas em animação, Senhorinha em modelagem.
- **Peso combinado:** Gadanha com 512 no máximo e a mesma imagem onde o nível não muda (o `LEIA.md` dirá qual). Soeiro, Dórdia e Egas leves até 1,2 MB cada; se pesar, dizer que ação dispensar.
- **Rendição APROVADA lá (2026-12-25), pode ligar na fatia G2:** `yield` e `yield-loop` (6,00 s) de Maria, Sancha e Guiomar, no `<slug>_leve.glb` (1,20 / 1,03 / 1,04 MB). A Sancha traz também o verso das penas corrigido: trocar já.

| Quem | `yield` | Sons | Arma no chão, sem colisão |
|---|---|---|---|
| Maria | 2,83 s | disco 0,63 s (baixo), cabo 1,33 s | até 1,7 m à esquerda |
| Sancha | 2,17 s | um só, 1,20 s | até 1,3 m ao lado |
| Guiomar | 2,83 s | cutelo 0,87 s, pé da tampa 1,50 s, tampa 1,83 s (o mais forte) | 40 cm à frente |

  Entrar: do `idle-loop` com mistura de 0,15 a 0,20 s, ou do fim do `hit` sem mistura; do `yield` ao laço, sem mistura. **Sair (voltar ou morrer rendida): sem mistura**, senão a arma voa do chão para a mão. As saídas do `animacao.md` não foram provadas em motor: conferir na Godot.

**Soeiro Nogueira, o Capataz, APROVADO lá (2026-12-25):** troca o Capataz provisório na fatia G2, junto da rendição. `soeiro-nogueira_leve.glb`: 4 987 triângulos, 64 ossos, 1,10 MB; não testado em motor.

| Ação | Tempos |
|---|---|
| `walk-loop`, `run-loop` | 1,15 e 2,50 m/s |
| `attack` | aviso parado de 0,23 a 0,53 s (para segurar mais, parar em 0,40 s); dano de 0,63 a 0,67 s; alcance 1,63 m à frente, na altura do peito |
| `alert` | vara apontada em 0,37 s, segura até 0,73 s; daí emenda em `run-loop` ou `attack` com mistura de 0,12 a 0,20 s |
| `order` (1,90 s) | vara no chão em 0,23 e 0,40 s (sons); a ordem vale em 1,17 s; segura até 1,50 s |
| `death` (2,57 s) | vara no chão em 1,70 s, chapéu em 1,83 s; parado desde 2,13 s; ocupa 2,55 × 3,56 m com a vara |

- **A caminho lá:** Gadanha feita (seis níveis, 687 KB), em revisão; depois a Matraca, que acrescenta o osso `sec_matraca_1` (filho da mão direita) no fim da lista do `corpo.glb`, sem mudar os atuais. Dórdia, Egas e Senhorinha continuam.

**Gadanha APROVADA lá (2026-12-25):** entra na fatia 3. Tudo em `kits/LEIA.md`, secção "Gadanha"; não testada em motor.
- **Malha:** `glb_leve/arma_gadanha_t1.glb`, 2 335 triângulos, 319 KB, encaixe `arma`; pior mistura 28 345 triângulos em 7 desenhos.
- **Níveis 2 a 6:** `glb_leve/niveis/arma_gadanha_*`; os seis somam 687 KB. Só há dois `_orm`: 2 e 6 usam `t2_orm`; 3, 4 e 5 usam `t3_orm`. Não pedir `t1_*`, `t4_orm`, `t5_orm` nem `t6_orm`.
- **Luz:** imagem já no `.glb`, com força 0. Nível 5 `#3DFFC4` com 3,0; nível 6 `#9A4DFF` com 3,5.
- **Golpes:** `attack_1` a `attack_3` e `scythe_spin` (que passa de `arma_t3` a `arma_gadanha`). Ponta a 1,59 a 1,93 m no acerto; até 2,6 m é do rasto.
- **Nunca com ela:** `attack`, `shovel_smash` e `death` (a lâmina entra no chão). Trocar a arma ou escondê-la, também ao morrer com ela na mão.
- **`corpo.glb`:** só reimportar com `sec_matraca_1` quando avisarem que a Matraca foi aprovada.

**Do Claustro na Godot (2026-12-25):** nuca, ombro em `burst` e `death`, e Barra na `death`: bons. Pedido sem pressa, junto com a Matraca: na `attack_3`, de 0,35 a 0,60 s, a barra clara da capa do corpo sai por cima do Cilício no ombro direito. O branco dos níveis 2, 3 e 6 estoura no mosteiro: medir primeiro a nossa luz.

**Matraca APROVADA lá (2026-12-25):** só entra quando vierem os golpes e a corrida da pega curta, que o Animador deles faz a seguir. `kits/LEIA.md`, secção "Matraca"; não testada em motor.
- **`corpo.glb`:** pode ser trocado já: 92 ossos, `sec_matraca_1` no fim, o resto igual; `venancio_acoes.glb` serve.
- **Arma:** `glb_leve/arma_matraca_t1.glb`, 1 366 triângulos, 201 KB; seis níveis em 461 KB (`niveis/arma_matraca_*`). `_orm` só `t2`, `t3` e `t5`: o nível 4 usa `t3_orm`; 1 e 6 usam o do `.glb`. Não pedir `t1_*`, `t4_orm` nem `t6_orm`.
- **Luz:** nível 5 `#3DFFC4` com 3,0; nível 6 `#9A4DFF` com 3,5.
- **Abrir:** X local do osso: 0 fechada, 58 graus aberta, 62 no máximo, nunca negativo. No inventário, fechada.
- **Nunca com ela:** a `run-loop` atual, e `attack_2` ou `attack_3` com ela aberta. Para prova, `attack_1` fechada.
- **O ombro da `attack_3`** eles corrigem só no Cilício. Dórdia animada, no Revisor.
- **Pega curta, a caminho (seis ações no `venancio_acoes.glb`):** `idle_light-loop`, `walk_light-loop`, `run_light-loop` (velocidade e ciclo das atuais, para misturar); `clap_1` e `clap_2` (estalo a 0,35 s, repetem a cada 0,60 s); `clap_strong` (estalo a 0,45 s). Série: 1, 2, 1, 2, forte. Abrem `sec_matraca_1` sozinhas. `attack_light_1` a `attack_light_4` ficam para a Raspadeira (leva 6).
- **Ordem combinada:** ombro do Cilício, Dórdia, pega curta, Egas e Senhorinha.
- **Câmera, combinado com o outro estúdio (2026-12-25):** as próximas peças são provadas a 42° (a do jogo, fixa), 32° de campo, 14 m; o que foi aprovado a 52° fica. Dórdia aprovada, menos a pose final da `death` (joelhos furam a saia), em correção.

**Decisão do usuário (2026-12-25), vale mais que o que está acima:** a **Matraca saiu do jogo** (parar `clap_*`) e a **Gadanha vira Foice**, só com a lâmina refeita, bem curva; o arquivo continua `arma_gadanha`. Substituta da Matraca por escolher: Chicote de ossos, Mangual de caveira ou Crânio falante. Arma nova é mostrada em desenho ao usuário antes de se pedir o modelo.
- **Regra do usuário (2026-12-25): "Quando for fazer armas, armaduras e joias primeiro me manda o concept art".** Nenhuma arma, armadura ou joia vai a modelo final sem ele ver o conceito e aprovar. Vale já para a Foice, a linha Da Cova, a Raspadeira, o Rolo, a Candeia e o Relicário.
- **Pronto para trocar (2026-12-25), na próxima reimportação:** `peito_t1b.glb` com o ombro corrigido (só ele; níveis e `corpo.glb` servem). Conferir também a `ult_tenebrae` com ele. `venancio_acoes.glb` tem 19 ações: as 16 iguais, mais `idle_light-loop` (3,20 s), `walk_light-loop` (1,20 s, 0,60 m/s) e `run_light-loop` (0,67 s, 2,40 m/s), mistura de 0,15 s; faltam o Revisor deles e a arma curta.
- **A caminho lá:** Foice, duas formas para o usuário escolher; Brás na pintura; Dórdia, Egas e Senhorinha.
- **Foice escolhida pelo usuário (2026-12-25): forma B, "Foice de guerra"**, lâmina larga em meia-lua, gancho fechado e ponta menor atrás do encaixe. Imagens em `personagens/venancio-cardo/conceitos/` do branch deles. Em modelo, nos mesmos arquivos `arma_gadanha`; a que já existe é a antiga, não ligar. A prancha da linha Da Cova começou.

**Classes e armas fechadas pelo usuário (2026-12-25), valem mais que o que está acima:**

| Classe | Era | Armas |
|---|---|---|
| Necromante | – | Cajado (com Pá e Tenebrário), Varinha, Foice, Grimório |
| Cavaleiro da Morte | Capitão sem Paga | Espada e escudo, Machado de guerra, Lança, Maça |
| Bruxa das Águas | Barqueira | Tridente, Chicote, Adagas, Orbe |
| Bruxa do Fogo | Defumadora | Varinha, Orbe, Livro, Cajado (trocadas pelo usuário em 2026-12-30) |
| Clérigo Sombrio | Dizimeiro | Cetro, Livro de maldições, Martelo, Besta |
| Caçador Sombrio | nova | Arco, Adagas duplas, Besta de mão, Armadilhas |

A Raspadeira sai. Rolo, Candeia e Relicário ficam para a outra mão. Próximos concept arts, depois da linha Da Cova: Varinha e Grimório.

**Grimório, preferência dos dois estúdios:** o livro que ele já traz à cintura, aberto na mão; o que cai são encadernações novas. O usuário escolhe na prancha entre isso e um livro diferente. Se aprovar: segundo `corpo.glb` sem o livro (~870 triângulos a menos, mesmo esqueleto e imagem), trocado pelo jogo ao equipar; parado, andar e correr a partir das `*_light`, e no máximo três ações novas (magia, reforço, golpe fraco). A `cast` atual não serve com ele na mão; `death`, `dash` e `hit` vêem-se uma a uma.
- **Dórdia (Rezadeira) aprovada (2026-12-25, commit 999773d lá):** `dordia-salgueiro_leve.glb`, 4 982 triângulos, 63 ossos, 1,07 MB. Entra na G2, com o Soeiro. Nove ações: `idle-loop`, `walk-loop` (0,80 m/s), `run-loop` (2,00 m/s), `attack` (aviso parado de 0,11 a 0,42 s, acerto aos 0,50 s, 0,85 m), `hit`, `alert`, `call-loop` (1,50 s), `call_end` (0,97 s; o lacaio apaga-se aos 0,30 s), `death` (2,43 s, segurar o fim). Não foi provada em engine: a prova é nossa. A seguir lá: Egas e a Foice, no Revisor.
- **Foice de guerra aprovada (2026-12-25, commit f8d50d4 lá):** mesmos nomes de ficheiro (`arma_gadanha_t1.glb`, 2 379 triângulos, e `niveis/arma_gadanha_t2..t6_cor.jpg`, `t2_orm` para 2 e 6, `t3_orm` para 3 a 5). Luz: nível 5 #3DFFC4 força 3,0; nível 6 #9A4DFF força 3,5. Ligar na fatia 3.
  - Proibidas com ela: `attack`, `shovel_smash` e `death`. **Na morte a Foice solta-se da mão e cai ao lado, por código nosso** (na pose, a lâmina entraria 0,53 m no chão).
  - Ponta no acerto: `attack_1` 1,62 m, `attack_2` 1,72, `attack_3` 1,92, `scythe_spin` 1,58. Efeito a meio da lâmina: (325, -226, 2417) mm. Secção "Foice" do `kits/LEIA.md`.
  - A ver com a nossa luz: a chapa do nível 3 fica branca cerca de um quadro na `attack_3`.
- **Também aprovados:** ombro do Cilício, `idle_light`, `walk_light`, `run_light`. `ult_tenebrae` limpa em imagem. Prancha da Varinha com o usuário.
- **Varinha (2026-12-25):** o usuário escolheu a forma A, "Osso torcido" (`conceitos/varinha_1_formas.png` lá). Vai ao modelo como `arma_varinha_t1`, rígida na mão direita, sem osso novo; faltam os seis níveis. A luz da ponta tem uns 5 píxeis no jogo: **o rasto e o clarão do tiro, do nosso lado, é que a fazem ler-se.**
- **Decisões do usuário (2026-12-25), acima de qualquer documento antigo:** Cajado e Varinha atacam de longe; vida volta por poção, ou por roubo de vida se houver esse atributo; mana como no Diablo 4 (golpe básico gera, habilidade principal gasta, sem poção de mana). O "calor" como vida e recurso acaba. Plano em `revisao/`.
- **Um visual por peça (decisão do usuário, 2026-12-25):** acabam os seis níveis de visual e não há acabamentos. Do Ossário e os seis cajados têm malha própria por nível: podem virar peças diferentes. Do Claustro e a Foice são uma malha com seis imagens: contam como uma peça cada.
- **Grimório (2026-12-25):** o usuário escolheu a forma B, "Livro proibido", um segundo livro maior. `arma_grimorio_t1`, mão esquerda, direita vazia; o livro da cintura fica, sem troca de corpo.
- **Varinha "Osso torcido" modelada (2026-12-25, commit 92bdd13 lá), por rever:** `kits/glb_leve/arma_varinha_t1.glb`, 986 triângulos, 241 KB. Entra na etapa 2v, só depois da revisão com `wand_1` e `wand_2`. Emissão **branca, força 1,0** (a imagem já traz a cor; não multiplicar por #3DFFC4). Tiro sai de (-0,034; 0,089; 0,482) m em `mixamorig:RightHand`.
- **A caminho lá, por ordem:** `drink` (mão esquerda; com o Livro Proibido ela está ocupada, ver na etapa 4), `staff_bolt`, `wand_1`, `wand_2`; frasco em duas formas; Livro Proibido em modelo; Couro da Cova em conceito.
- **Gente do mosteiro (2026-12-25), história aprovada lá, `personagens/mosteiro/roteiro.md`:** Aldara Tourém, "a Troca" (mercadora); Rui Fragoso, "o Bigorna" (ferreiro); Telo Alvão, "o Escada" (missões). Corpo do lacaio sem o risco aceso: quem tem risco luta, quem não tem conversa. Parado e `talk`. No pátio, Rui e Telo de costas um para o outro, Aldara no meio. Entram na B3 e na B4; ler as falas antes de escrever textos.
- **Decisões do usuário (2026-12-25, dadas na sessão de lá):**
  - Do Claustro = pintura 3 (linho branco e preto com fio de ouro): malhas `_t1b` com `glb_leve/niveis/<peça>_t3b_cor.jpg` e `_t3b_orm.jpg`.
  - Foice de guerra = pintura 3 (aço): `arma_gadanha_t3_cor.jpg` e `_t3_orm.jpg`, **luz a força 0**. As outras pinturas podem sair do jogo (B1b, junto do visual único).
  - Frasco da poção: forma A, redonda, base de ferro, líquido vermelho; modelo e ícone PNG (256 e 96 px). O mesmo para as seis classes.
  - Da Cova aprovada em conceito, um visual; modelo só depois dos nove essenciais.
- **`drink` pronta lá (2026-12-25; o Revisor ainda a vê; não testada em Godot):** `acoes/venancio_acoes.glb`, 21 ações; detalhes em `animacao.md`, "Beber". Efeito 0,25 s, cancela 0,40, dura 0,60; mistura 0,08 a entrar e 0,10 a sair.
  - `drink`: por cima de parado, andar e `*_light`. Máscara: `LeftShoulder` e `Neck` com tudo abaixo, mais `sec_ombro_E1`, `sec_ombro_E2`, `sec_rosario_1` (24 ossos). Coluna fora.
  - `drink_run`: por cima de `run-loop` com Cajado ou Foice; a mesma máscara mais `RightShoulder` e tudo abaixo (47).
  - Não beber a meio de golpe a duas mãos. Frasco em `mixamorig:LeftHand`, bojo em (0,066; 0,085; 0) m, boca para +Z, visível de 0,06 a 0,51 s; até chegar o modelo, esfera vermelha.
- **`staff_bolt` pronta lá (2026-12-25; o Revisor ainda a vê; não testada em Godot):** `acoes/venancio_acoes.glb`. Efeito 0,30 s, cancela 0,50, dura e repete a 1,00; corpo inteiro. Bola sai de `mixamorig:RightHand`, local (-0,017; 0,093; 0,815) m, **reta para a frente do personagem, na horizontal** (o eixo da haste sobe 9°, não o usar). Serve para os seis cajados e a Vara de Cinza. De frente parece-se com `attack_blade`: a bola tem de sair com clarão bem visível. Entra na B1b.
- **Livro proibido modelado (2026-12-25), AINDA NÃO ligar:** `kits/glb_leve/arma_grimorio_t1.glb`, 1 064 triângulos, 244 KB, `mixamorig:LeftHand`, luz em (0,094; 0,212; 0,004) m, força 1,0. Com as `*_light` corta a saia. Precisa de parado, andar, correr, `dash`, `hit`, `death`, `drink` próprios e dos `book_*`: **combinado fazer num lote só, depois do lobo e da gralha**, para a etapa 4.
- **Frasco da poção pronto (2026-12-25; provado só no Blender):** `personagens/venancio-cardo/kits/glb_leve/frasco_vida.glb` (497 triângulos, 60 KB) e `frasco_vida_aberto.glb` (enquanto bebe); um material opaco, origem no bojo, gargalo +Y, emissão 1,0. Ícones `kits/icones/frasco_vida_256.png` e `_96.png`.
  - Na mão: `mixamorig:LeftHand`, (0,066; 0,085; 0), giro +90° em X, de 0,06 a 0,51 s. No cinto: `sec_barra_FD1`, (-0,0030; 0,0907; -0,0975), quaternião xyzw (0,9608; 0,0030; -0,2568; 0,1050). Tabela em `kits/LEIA.md`, "Frasco".
- **`wand_1` e `wand_2` (2026-12-25), VOLTARAM ao Animador lá: o usuário viu o braço direito partido; talvez mudem também as `*_light`. Não importar até aviso. Etapa 2v; tempos, máscara e ponto não mudam:** 0,70 e 0,75 s; efeito 0,12, cancela e repete a 0,35; alternar 1-2. Por cima de `*_light`, máscara `Spine` e tudo abaixo (54 ossos). Mistura 0,08 a entrar e entre tiros, 0,10 a sair. Tiro de `mixamorig:RightHand` (-0,034; 0,089; 0,482) m, lido no instante do efeito, **para o alvo** e não pelo eixo da varinha. Rasto curto na ponta. Na `death` a mão fica erguida: ver no jogo se incomoda. Detalhes em `animacao.md`, "Varinha".
- **Revisão de lá fechada (2026-12-25):** aprovados `drink`, `staff_bolt`, frasco, ícones, e os modelos da Varinha e do Livro proibido. `drink_run` vai mudar só o cotovelo direito: voltar a importar o ficheiro de ações quando avisarem. `wand_1` e `wand_2` ainda em correção.
- **Egas Lamoso, o Almotacé, APROVADO lá (2026-12-25):** `egas-lamoso_leve.glb`, 4 808 triângulos, 64 ossos, 1,19 MB, 10 ações. `attack`: aviso 0,23 a 0,53, acerta 0,65 s. `attack_2` (pedra): 0,50 a 0,85, acerta 1,00. `order` vale em 1,10; `call_group` em 0,63; `hit` 0,57. Anda 0,75 e corre 1,77 m/s. Entra na R1/G2.
- `drink_run` corrigida no branch de lá: reimportar. `wand_*` e `*_light-loop` ainda mudam, e **o ponto do tiro da Varinha também**: não fixar o número.
- **Varinha FECHADA (2026-12-25, braço conferido aqui em imagem):** `wand_1`, `wand_2`, as três `*_light-loop`, `drink_run` e `arma_varinha_t1.glb` rodada na palma. **Trazer os dois ficheiros juntos** (etapa 2v). Ponto do tiro novo: `mixamorig:RightHand` **(-0,034; 0,403; 0,361) m**; os dois anteriores não servem. Tempos e máscara iguais. Em `hit`, `turn_*`, `dash` e `death`, tocar por cima os dedos da direita do `idle_light-loop`.
- **A caminho lá:** Marinha na pintura; Aldara e Telo na animação; lobo no modelo; armadura "Manto de Finados", escolhida pelo usuário, no modelo (`<encaixe>_manto_t1.glb`, cinco peças); Senhorinha com `attack` a acertar aos 0,67 s.
- **Senhorinha Fagundes, a Caseira, APROVADA lá (2026-12-26):** `personagens/senhorinha-fagundes`, usar os `.glb` novos (leve 1,13 MB). `attack`: aviso 0,23 a 0,53 s, acerta 0,67 s, alcance 1,71 m; `call_group` vale aos 0,77 s. Anda a 0,87 m/s, corre a 2,00. Guardada para a etapa em que entrar gente nova; ainda não importada.
- **Lá, em 2026-12-26:** Aldara, Rui e Telo na animação (`idle-loop`, `talk`); Marinha pintada, na animação; lobo com modelo aceite; Manto de Finados modelado, falta o braço esquerdo da `dash` (a ação muda por dentro, tempos iguais: **voltar a importar as ações quando avisarem**).
- **Lobo APROVADO lá (2026-12-26), ainda não importado:** `personagens/lobo/lobo_leve.glb`, 2 734 triângulos, 30 ossos próprios (não Mixamo), 438 KB, 7 ações. `walk-loop` 2,4 m/s, `run-loop` 6,5 m/s (tocar de 0,7 a 1,1). `attack` 1,47 s: armado 0,10 a 0,33, morde 0,47 (dano 0,43 a 0,50), cancela 0,90. `alert` = uivo que chama a matilha, som 0,40 a 1,17. `hit` 0,47; `death` 1,63, parada desde 1,23.
  - Ao ligar: rosnar desde 0,07 s; se o aviso parecer curto, segurar o quadro 8 mais 0,10 a 0,15 s; escurecer ou desvanecer o corpo morto. Matilha: escala 0,94 a 1,04, cor × 0,88 a 1,10, quadro inicial sorteado.
- **Aldara (mercadora), Rui (ferreiro) e Telo (missões) APROVADOS lá (2026-12-26); para a B3 e a B4, ainda não importados:** `personagens/mosteiro/<aldara-tourem|rui-fragoso|telo-alvao>/*_leve.glb`, 4 410 a 4 820 triângulos, ~800 KB, 58 ossos (os do lacaio). `idle-loop` e `talk` (1,50 / 1,40 / 1,47 s), que começa e acaba no primeiro quadro do parado; de outro ponto, misturar 0,12 a 0,15 s. Malho do Rui: som aos 0,63 s. Falas em `roteiro.md`, avisos em `animacao.md`.
  - Aldara de frente para a câmera; Rui e Telo de frente ou a 45° do lado do malho / da escada. Telo em chão claro ou com luz perto. Não remover as faixas `sec_*`.
- **`dash` corrigida lá e mais golpes a corrigir em `venancio_acoes.glb`:** só voltar a importar quando vier o aviso do Manto de Finados.
- **Gralha APROVADA lá (2026-12-26), ainda não importada:** `personagens/gralha/gralha.glb`, duas malhas sem esqueleto e sobrepostas, `pousada` (142 triângulos) e `voando` (150): escolher pelo nome. Movimento por `gralha_pousada.gdshader` e `gralha_voando.gdshader` (corridos no Godot 4.7.2 Compatibility). Copiar o bloco "Montar um bando" do `modelo.md`.
  - MultiMesh: ligar `use_colors` e `use_custom_data` antes de `instance_count`, e `set_instance_color(i, Color.WHITE)` em cada uma; senão a asa não bate. Ao levantar, `INSTANCE_CUSTOM.z` = 1 e descer a 0 em 0,3 s ou mais. `look_at` com `use_model_front = true`; `extra_cull_margin = 0.3`. Bando em chão claro.
- **Marinha Carreira, a Corredeira, APROVADA lá (2026-12-26), ainda não importada:** `personagens/marinha-carreira/marinha-carreira_leve.glb`, 4 617 triângulos, 63 ossos, 1 material, 905 KB, 7 ações. Anda a 1,29 e corre a 3,60 m/s.
  - `attack` 1,23 s: armada 0,13 a 0,43 s, **acerta aos 0,53 s** (o pedido dizia 0,40: usar 0,53), dano 0,50 a 0,57, alcance 1,12 m, cancela 0,90; o salto para trás já vem na ação, não somar outro.
  - `alert` 0,97 s, posição de partida aos 0,37: daí emendar em `run-loop` com mistura 0,10 a 0,15. `death` 1,83 s, larga a faca. Não filtrar `sec_*`; Remove Immutable Tracks desligado. Cores em `_mascara.png` e `design.md`, secção 6. Não testada em Godot.
- **Armadura Da Cova APROVADA lá (2026-12-26), ainda não importada; entra com os itens da B3:** `personagens/venancio-cardo/kits/glb_leve/<cabeca|peito|bracos|pernas|pes>_cova_t1.glb`, 9 109 triângulos, 879 KB, um visual só, um material por peça, sem ossos novos. Mistura com `t1`, `t3`, `t6`, `t1b`, `manto_t1`; serve com todas as armas. Conjunto com corpo e a arma mais pesada: 29 257 triângulos, 7 desenhos.
  - Luz só na escrita das tampas e no nó das costas: a cor já vem na imagem, força **1,25**; não multiplicar pela `#3DFFC4`. Não testada em Godot.
  - Defeitos pequenos aceites: a tampa direita some um pouco na saia na `dash` e na `death`; com a Varinha, a meada de cordas abre em bico. Ver no jogo, à distância da câmera.
- **Armadura Manto de Finados APROVADA lá (2026-12-26), ainda não importada; entra com os itens da B3:** `personagens/venancio-cardo/kits/glb_leve/<cabeca|peito|bracos|pernas|pes>_manto_t1.glb`, 8 690 triângulos, 648 KB, um visual só, sem ossos novos; mistura com `t1`, `t3`, `t6`, `t1b`, `cova_t1`. De perto, em alguns golpes a haste roça a beira do manto; na `attack_blade` e na `dash` a arma toca o capuz por uns quadros.
- **`venancio_acoes.glb` novo LIBERADO (2026-12-26):** trocar o ficheiro inteiro. Mudaram `dash`, `attack_1/2/3`, `attack_blade`, `scythe_spin` (braço esquerdo), `shroud` e `pit` (haste longe do capuz); nomes, durações e momentos iguais. Pedido ao Programador para o fim da B1b.
- **Livro Proibido COMPLETO e aprovado lá (2026-12-26); etapa 4, ainda não importado.** `venancio_acoes.glb` de 6,8 MB e 35 ações: as 24 de antes iguais, mais `idle_book-loop`, `walk_book-loop` (0,60 m/s), `run_book-loop` (2,40), `dash_book`, `hit_book`, `death_book`, `book_page`, `book_command`, `book_cast`, `drink_book`, `drink_run_book`. A B1b fica com o ficheiro de 24; ao trazer este, importar só as ações que o jogo usa.
  - Arma `kits/glb_leve/arma_grimorio_t1.glb`, mão esquerda; com ela só as `*_book` (as outras fazem o livro atravessar o corpo). Sem `turn_l` nem `turn_r`: rodar o personagem.
  - Efeito / cancela / dura: `book_page` 0,35 / 0,60 / 0,90 s (repete aos 0,60, mistura 0,10); `book_command` 0,35 / 0,60 / 1,10; `book_cast` 0,45 / 0,70 / 1,10.
  - Beber com a direita: frasco em `mixamorig:RightHand` (-0,066; 0,085; 0), +90° em X.
  - **Manter o clarão na ponta dos dedos aos 0,35 s da `book_page`:** de frente o braço encurta e sem ele não se lê. Em `death_book` o livro cai com ele. Tabela de troca em `animacao.md`, "Livro proibido".
- **Brás Carvalhal, o Ajudante, APROVADO lá (2026-12-26), ainda não importado; G2/R1 ou antes:** `personagens/bras-carvalhal/bras-carvalhal_leve.glb`, 4 929 triângulos, 58 ossos, 7 ações. Anda a 1,11 e corre a 2,16 m/s.
  - `attack` 1,53 s: aviso parado 0,23 a 0,53, **acerta aos 0,70 s** (dano 0,67 a 0,73), alcance 1,37 m, cancela até 0,53 e desde 0,97. `alert`: emenda em `run-loop` desde 0,70 s, mistura 0,15. `death` 2,17 s, segurar o último quadro.
  - 36 combinações de roupa e cabelo por máscara, mesma malha: shader em `materiais.md`, não testado em Godot. Remove Immutable Tracks desligado.
- **Elvira Moreiras, a Vizinha, APROVADA lá (2026-12-26, commit a91e885), ainda não importada; G2/R1 ou antes:** `personagens/elvira-moreiras/elvira-moreiras_leve.glb`, 4 818 triângulos, 60 ossos, 512 px, 7 ações. Anda a 1,11 e corre a 2,27 m/s.
  - `attack`: aviso parado 0,23 a 0,50, **acerta aos 0,633 s** (dano 0,60 a 0,67; não os 0,45 do pedido), alcance 1,54 m, cancela até 0,50 e desde 0,97. `alert`: pose forte aos 0,40, emenda em `run-loop` desde 0,73. `death`: deitada aos 1,20 s e usa escala nos ossos da saia: **não remover faixas de escala na importação**.
  - 72 combinações de cor por máscara (`materiais.md`), shader não testado em Godot.
- **Garcia Barreiro, o Miliciano, APROVADO lá (2026-12-26, commit 919dd26), ainda não importado; G2/R1 ou antes:** `personagens/garcia-barreiro/garcia-barreiro_leve.glb`, 4 725 triângulos, 58 ossos, 512 px, 7 ações. Anda a 1,12 e corre a 2,40 m/s.
  - `attack`: aviso parado 0,23 a 0,53, **acerta aos 0,667 s** (dano 0,63 a 0,70), alcance 1,42 m, cancela até 0,53 e desde 0,90. `alert`: pose forte 0,40 a 0,73, chuço atravessado com 1,78 m de largura. `death`: parado desde 1,87 s. `hit` discreto, ele não cede: dar clarão ou som.
  - 66 combinações de cor por máscara (`materiais.md`), shader não testado em Godot.
- **Gigante do Ossário, recusado pelo usuário em 2026-12-26: nem A nem B.** Pedido desenho novo, do zero, em três propostas: colosso de costelas, besta de ossos, rei dos mortos. Com cabeça e olhos, poucos ossos grandes, mãos e pés que se reconhecem. O vão por onde se passa deixa de ser obrigatório. Nada vai a modelo antes de ele aprovar. O que segue sobre A e B fica só como registro.
- **Gigante do Ossário, em desenho (etapa 4):** o arco lê-se como portal, não como gigante. Pedidas duas formas para o usuário escolher: A, o arco; B, gigante de tronco curvado e braços compridos (a que recomendamos). Tempos: `spawn` com 1ª pisada em 1,40 s, baques em 0,70 e 2,20 s na volta de 3 s, efeito da Ultimate em 0,90 s.
  - **Do nosso lado:** pontilhar o gigante quando houver alguém tapado atrás dele; ao pisar, nunca a menos de 30° de estar de lado para a câmera.
- **Em curso lá:** Mécia, que não luta (modelo).

- **Comuns para horda (conversa de 2026-12-26, sem pedido fechado):** o outro estúdio propõe uma família por ambiente: um corpo, 6 variações de silhueta, 2 ou 3 cores, 1 500 a 2 000 triângulos, cerca de 25 ossos, um atlas, ações parado, andar, golpe e duas mortes. Estimativa deles. Fecha-se depois da prova em `horda/`, com triângulos, ossos, formato da animação e quem são. O conceito passa pelo usuário antes do modelo.
- **Proposta retirada no mesmo dia.** O outro estúdio relata que o usuário respondeu "Já temos bastante variações". A horda usa quem já existe: os dez aldeões, o Lobo, o Lacaio e as 4 variantes, com mistura e troca de cor. A eles só se pede versão mais leve dos que a redução automática estragar, com imagem e limite de triângulos.

## Só o necessário (usuário, 2026-12-27), vale sobre tudo o que está acima
Pedido dele: ver se tudo o que o Estúdio de Personagens faz é necessário e, se não for, dar o caminho. Enviado a eles:
- **Parar:** Mécia (a assembleia saiu; guardar modelo e pintura), `yield`, `yield-loop`, `block-loop`.
- **Continuar:** os três desenhos do Gigante do Ossário; modelo só com aprovação dele.
- **A seguir:** 1. versões leves que a prova da horda pedir; 2. conceito do Cavaleiro da Morte e das quatro armas.
- **Parado, sem data:** javali, ovelha, cão, ações de trabalho, `ult_chapter`, `ult_grave`, `ult_wrath`, `sink`, outras quatro classes, armas e armaduras a mais, Rolo, Candeia, Relicário.
- **Besta do Ossário escolhida pelo usuário, na sessão de lá (2026-12-27):** proposta 2, quatro apoios, crânio de touro; pasta `gigante-do-ossario`. 3,62 m de altura, 3,26 de largura, 4,1 de fundo. Dano aos 0,70 e 2,20 s, roda de 3 m, 1,20 m à frente. Colisão do jogo: só paredes, círculo de 1,0 m. Etapa 4. Mudar "gigante" para "Besta do Ossário" nos textos do livro nessa etapa.
- **Modelos de horda entregues (2026-12-27):** `<slug>_horda.glb` de Sancha, Pero, Afonso e Martim, até 1 489 triângulos; duas faces no material.
- **Cavaleiro da Morte:** história escrita lá; três propostas de desenho em curso.
- **Besta do Ossário, tempos fechados (2026-12-27; `personagens/gigante-do-ossario/design.md` lá):** `spawn` 1,5 s, começa no efeito de `ult_ossuary` e emenda no `stomp-loop`; vindo de parado ou de andar, começar o golpe em 2,53 s, mistura 0,15 a 0,20. Sete golpes em 12 s, de 2,67 a 11,67 s. `walk-loop` 1,6 m/s (0,8 a 1,4). `death` 2,2 s, monte de ossos que nós afundamos; emissão a zero em 0,27 s. Colisão: raio 1,0 m. Onda no centro da roda, pó no punho.
- **Besta do Ossário APROVADA lá (2026-12-27, commit ae247dd); etapa 4, ainda não importada:** `gigante-do-ossario_leve.glb`, 7 711 triângulos, 1,8 MB, 41 ossos próprios; `ficha.md` e `animacao.md`. `spawn` 1,50 s e segue em `stomp-loop` desde 2,533, sem mistura; acertos em 0,70 e 2,20; `death` entra a 1,033 do golpe, parada desde 1,80; `hit` somada. Emissão dos olhos sobe de 0,63 a 0,77 s no `spawn`. A andar ocupa 3,3 m. `ult_ossuary` em curso. Não provada em Godot.
- **`ult_ossuary` do Venâncio APROVADA lá (2026-12-27, commit 57709fe); etapa 4, ainda não importada:** em `acoes/venancio_acoes.glb`. Dura 1,87 s; cajado crava em 0,40; efeito e `spawn` da Besta em 0,90; cancelável desde 1,10. A Besta nasce a 2,5 m dele se lhe der as costas, a 3 m se o olhar de frente. Entrada: `idle-loop` 0,10, `run-loop` 0,12 a 0,20, `walk-loop` 0,15, `hit` 0,10, `dash` 0,12. Cancelar em 1,10: andar ou correr 0,20 a 0,25, `idle-loop` 0,20, `attack_1` 0,15. Não provada em Godot: pedem uma imagem dos dois juntos, a mandar quando a Besta entrar no jogo.
- **Regra do usuário (2026-12-27), orçamento curto:** no máximo 2 agentes ao mesmo tempo em cada estúdio, em rodízio por demanda e prioridade. Nos jogos: agora o Programador (prêmios e elites); depois o Designer de combate (equilíbrio); depois a árvore livre.
- **2026-12-27, segundo o estúdio de personagens:** o usuário escolheu a proposta 1 do Cavaleiro da Morte ("O Cavaleiro sem Cavalo", `conceitos/proposta_1b.png`); modelo em curso, com os encaixes do Venâncio; as quatro armas passam antes por desenho. O capuz do Manto de Finados (`cabeca_manto_t1`) vai ser refeito, menor, porque ele o achou grande demais. Ao chegar: reimportar a peça e refazer os ícones que a mostram (o do capuz e o da esquiva). Até lá, não a pôr em destaque em fotos nem no painel.
- **Capuz novo do Manto de Finados no jogo (2026-12-27, commit aadf457 deles):** peça importada, ícones do capuz e da esquiva refeitos, olhos à vista. Muito de perto, a sombra faz riscas no capuz: ver no passo de imagem (`revisao/d4/visual.md`).

## Armas das outras classes, dito pelo Estúdio de Personagens em 2026-12-30
- **Cavaleiro da Morte** (`e297b85`): espada grande e escudo, machado de guerra, lança e maça, já modeladas. Falta o ok final do usuário no personagem.
- **Bruxa do Fogo: fechadas.** O pedido dela regista que o usuário aprovou em 2026-12-30 varinha, orbe, livro e cajado (`personagens/bruxa-do-fogo/conceitos/armas_2.jpg`, no ramo do outro estúdio). Saem mangual, tocha, frascos e bastão. O livro de combate dela acerta-se depois da árvore livre. Modelos entregues em `4186d24` (`armas.json`, `pecas_leve/`); o orbe segue a palma sem rodar (`flutua`); faltam os golpes.
- **Varinha do Venâncio:** completa em `2570b73` (`kits/glb/arma_varinha_t1.glb`, leve, e `acoes/venancio_acoes.glb`). **Preparar, mas não dar por final:** o usuário escolheu o desenho e ainda não aprovou os tiros; o outro estúdio avisa.
  - Ponto do tiro: (−0,061; 0,348; 0,168) no `mixamorig:RightHand`. Tempos iguais: 0,12 s, cancelamento 0,35 s.
  - Com a varinha, tocar por cima os dedos da direita do `idle_light-loop` em `hit`, `dash`, `death` e `turn_*`.
  - É fina: a ponta acesa e o rasto verde no tiro são indispensáveis para se ver.

## Versões leves para a luta cheia (2026-12-30)
- **Lacaio de horda PRONTO lá (commit `06f3459`), por importar:** `lacaio-do-ermo_variantes_horda.glb`, 1.555 a 1.688 triângulos (antes 3.968 a 3.995), mesmos nós, ossos e ações. Usa as imagens do próprio arquivo. Tem buracos visto de baixo ou rente ao chão: conferir a sombra. Entra em `elenco.json` (`cena`, `commit`, `opcoes.modelo`) e em `horda/cozer.py` e `horda/projeto/horda/vitrine.gd`, que têm o nome antigo; depois assar a multidão de novo. Fazer quando a Arte ou o Programador entregar, para não disputar a máquina.
- **Venâncio leve, ordem pedida:** `corpo`, `arma_t0`, `peito_t1`; parar aí e medir. Sem buracos de 0 a 54 graus em volta toda, porque a tela de equipamento o mostra de frente e o jogador o roda.
- **Varinha: PARADA (2026-12-30, dito pelo outro estúdio).** Não importar a pegada nem `wand_1`/`wand_2` de `2570b73` ou `933bb1c`: a pegada e os dois tiros vão ser refeitos, no Venâncio e na Bruxa do Fogo. O modelo não deve mudar; a posição na mão e o ponto do tiro anotados acima podem mudar. Esperar o aviso de aprovado.
- **Venâncio leve:** sairá em `kits/glb_jogo/`, com os mesmos nomes; o `importar_personagem.py` ainda só lê `glb_leve/` e `glb/`, precisa de saber da pasta nova.
- **Varinha: APROVADA pelo usuário, segundo o outro estúdio (2026-12-30, commit `c60f3ab`).** Vale sobre o que está acima. Trocar tudo junto: `kits/glb_leve/arma_varinha_t1.glb` e `acoes/venancio_acoes.glb` (`idle_light`, `walk_light`, `run_light`, `wand_1`, `wand_2`).
  - Tiro aos 0,16 s (`wand_1`) e 0,14 s (`wand_2`); duração 0,70 s, corta aos 0,35 s. Não atirar mais depressa do que 0,30 s.
  - Ponto do tiro: (−0,006; 0,208; 0,281) no `mixamorig:RightHand`. Mandar a bola ao alvo, na horizontal, não para onde a ponta aponta.
  - `wand_*` são parciais, por cima dos três ciclos leves (máscara em `animacao.md`); em `hit`, `dash`, `turn_*` e `death`, dedos por cima.
  - Com o rasto e a ponta acesa. Faz o Programador, depois da árvore livre.
  - Bruxa do Fogo: orbe, livro e cajado ainda sem aprovação dele.
- **Varinha, versão final: usar o commit `0069308`, não o `c60f3ab`.** Braço esquerdo mais aberto nos golpes; mesmos tempos (0,16 e 0,14 s). Defeito conhecido: a correr, o terço entra na saia 1 a 2 quadros e toca no Manto em 3; experimentar mola em `sec_rosario_1` com colisão na saia. As folgas não foram medidas com o corpo de `kits/glb_jogo/`: ver nas fotos.

## Bruxa do Fogo, ataques aprovados (2026-12-31, dito pelo outro estúdio)
- O usuário aprovou os ataques de varinha, orbe, livro e cajado: usar o commit `734786f` quando ela voltar à fila. A magia forte (`cast`) com cada arma está em curso lá.
- **O orbe mudou:** já não vai ao alvo nem volta. Ela empurra com as duas mãos, o orbe dispara uma bola aos 0,32 s, que explode no alvo; total 1,03 s. Em `acoes/bruxa_efeitos.json`, `orb_1` traz `orbe.brilho`, `tiros`, `explosao` e `passos`.
- **A mudar no nosso livro** (`livro/armas.md`, `revisao/arvore-bruxa-do-fogo.md` e os dados dela): o orbe de lá e volta com dois golpes já não existe. Orbe e cajado passam a ser duas bolas que rebentam; têm de se distinguir. Ponto de partida: orbe = explosão certeira e mais larga num alvo escolhido; cajado = bola lenta que atravessa a fila e só rebenta no fim. Medir de novo.
