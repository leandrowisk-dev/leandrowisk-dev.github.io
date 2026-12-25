# Inventário: o que o jogo tem, o que falta, o que sobra

Foto do código lida em 25/12/2026, sem rodar o jogo. Só inventário: **nada aqui está decidido**. A comparação com o Diablo 4 está sendo feita à parte; o que digo dele abaixo é conhecimento geral do gênero, a confirmar por ela.

**Em uma frase:** a luta, o exército e as cidades estão feitos; o esqueleto de RPG clássico (vida, mana, poção, esquiva, atributos, ouro, loja, ferreiro, item que muda o golpe) falta quase todo.

**Como ler**
- **Sim** = está no código. **Parte** = existe, mas incompleto. **Papel** = só em documento. **Não** = nem isso.
- **A meio** = o Programador está mexendo agora, ainda sem commit. As linhas podem mudar.
- Caminhos de código são dentro de `projeto/`; documentos, dentro da pasta do jogo.

## 1. Os sistemas de um RPG de ação

### Corpo do herói

| Sistema | Hoje | Onde, e o que falta |
|---|---|---|
| Vida | Parte | É o "calor", a mesma barra que paga habilidade. `jogo/frade.gd:516-562`, `dados/classes/necromante.json:8` |
| Mana ou recurso | Não | Uma barra só. Estalar e Avançar custam 0, então quase não há o que administrar |
| Poção de vida | Não | Nem no papel |
| Poção de mana | Não | Nem no papel |
| Globo de vida no chão | Não | O corpo colhido faz esse papel |
| Roubo de vida | Não | Nem como atributo de item |
| Vida por abate | Parte | Todo lacaio que mata cura 2, sem precisar de atributo: `dados/rpg.json:25` |
| Regeneração | Parte | Só parado no marco, 12/s: `dados/rpg.json:29`, `jogo/jornada.gd:549` |
| Escudo ou barreira | Papel | `livro/dados/necromante/poderes.json:33` |
| Esquiva | Não | No lugar, 0,5 s sem levar dano depois de apanhar: `jogo/frade.gd:578`. O modelo já tem a animação `dash` em `dados/elenco.json` |
| Atributos primários | Parte | Os quatro existem, parados em 10 e escondidos: `jogo/heroi.gd:34, 95`. **Defeito:** Vigor dá `calor_maximo_pct` (`dados/combate.json:47`) e nenhum código lê esse campo |
| Atributos secundários | Parte | 8 extras em item: `jogo/itens.gd:9`, `dados/rpg.json:58`. Faltam crítico, velocidade de ataque e de andar, resistência |
| Armadura | Parte | Só "menos dano recebido" na perna. Não há número de armadura |
| Resistências | Parte | Do inimigo, sim (`jogo/estados.gd:139`, a meio). Do herói, só papel |
| Crítico | Parte | 5% de chance e +50%, fixo: `dados/combate.json`, `jogo/balde.gd` (a meio). Nenhum item aumenta |
| Estados | Parte | Lentidão, Queimadura, Atordoamento, Vulnerável, Molhado: `jogo/estados.gd` (a meio). O livro tem dez |

### Progressão e habilidades

| Sistema | Hoje | Onde, e o que falta |
|---|---|---|
| Nível e pontos | Parte | Até o 9, 1 ponto por nível: `jogo/heroi.gd:187`. O plano é 30 |
| Árvore | Parte, a meio | 34 nós: `jogo/arvore.gd`, `interface/tela_da_arvore.gd` |
| Refazer a árvore | Sim, a meio | De graça, num marco: `jogo/heroi.gd:216-412` |
| Barra de habilidades | Parte | 3 espaços; o 4º abre no nível 10, que ainda não existe: `interface/hud.gd:85` |
| Suprema (ultimate) | Papel | Botão escondido: `interface/hud.gd:19`. Seis no livro |
| Classes | Parte | 1 jogável, 6 no papel: `livro/classes.md` |
| Lacaios e ordens | Sim | Limite, ordem de avançar, cortejo. É o forte do jogo |

### Itens

| Sistema | Hoje | Onde, e o que falta |
|---|---|---|
| Encaixes de equipamento | Parte | 6: arma, cabeça, peito, braços, pernas, pés (`jogo/itens.gd:5`). Anéis, amuleto e mão esquerda só no papel |
| Raridade | Parte | 4, com nome e cor próprios: `dados/rpg.json:52`. A 3ª é a laranja e a mais rara é verde-água, o contrário do hábito do gênero |
| Tipos de arma | Parte | 2, cajado e pá: a pá e os elementos estão a meio |
| Poder lendário | Papel | O motor existe (`jogo/registro.gd`, `dados/efeitos.json`), sem nenhum poder real |
| Únicos e conjuntos | Papel | 17 e 9 em `livro/dados/necromante/` |
| Inventário | Parte | 12 espaços: `dados/rpg.json:84`. Sem ordenar nem trancar peça |
| Baú na base | Não | Só citado em `builds.md` 6.1 |
| Pegar do chão | Sim | Sozinho, a 1,5 m: `jogo/despojos.gd:48` |
| Filtro de itens | Não | |
| Comparar peça | Parte | Uma seta, por nota aproximada: `jogo/itens.gd:13`, `interface/ficha_do_heroi.gd:213`. Não mostra "+5 dano, −10 vida" |
| Ficha de atributos | Não | Só calor, dano e lacaios na tela da árvore: `interface/tela_da_arvore.gd:223` |

### Economia

| Sistema | Hoje | Onde, e o que falta |
|---|---|---|
| Moeda | Papel | "Tinta", reservada no save: `dados/rpg.json:99` |
| Mercador, vender | Não | `gdd.md:330` deixa de fora |
| Ferreiro | Papel | Com outro nome, "Scriptorium": `livro/equipamentos.md` 11 |
| Desmanchar | Parte | Vira experiência, não material: `jogo/heroi.gd:452`. **Defeito:** no nível máximo rende 0, e o botão ainda promete "+N de exp." (`interface/ficha_do_heroi.gd:205`) |
| Melhorar, encantar | Papel | `livro/equipamentos.md` 11 |
| Gemas e engastes | Não | |
| Materiais | Não | |

### Mundo e missões

| Sistema | Hoje | Onde, e o que falta |
|---|---|---|
| Missão principal | Parte | Uma linha de objetivo: `cenas/principal.gd:477`. Sem lista nem história contada |
| Missões secundárias | Não | Há 7 lugares com atividade própria: `jogo/lugares/` |
| Personagens que falam | Não | |
| Cidade-base | Parte | O mosteiro, vazio: marco e ossário |
| Mapa e névoa | Sim | `mundo/mapa.gd`, `mundo/estado_do_mundo.gd:183` |
| Minimapa | Não | Há seta para o destino |
| Viagem rápida | Sim | `jogo/jornada.gd:1022` |
| Montaria | Não | Na estrada, sem luta, ele anda mais depressa |
| Masmorras | Papel | `mundo-vivo.md` 8 |
| Baús no mundo | Sim | Um por quarteirão tomado: `jogo/jornada.gd:735` |
| Elites | Parte | Só o Capataz. Sem poderes sorteados |
| Chefes | Sim | 3 lutas nas cidades |
| Chefe de mundo | Papel | `eventos.md` 2 |
| Eventos | Parte | 3 de 11: `jogo/eventos/` |
| Conquista e guerra | Sim | 3 cidades, defesa e retomada: `jogo/guerra.gd` |
| Reputação | Não | |
| Dia, noite e clima | Papel | `mundo-vivo.md` 8 |

### Dificuldade, fim de jogo e serviços

| Sistema | Hoje | Onde, e o que falta |
|---|---|---|
| Escolher dificuldade | Não | O jogo muda sozinho e não avisa: `dados/defesas.json:3-7` |
| Níveis de mundo | Papel | "Invernos": `builds.md` 4 |
| Pós-jogo | Parte | A guerra continua. Desafios e nível infinito só no papel |
| Temporadas | Papel | `eventos.md` 5 |
| Morte e penalidade | Sim | Perde o exército e 10% da experiência do nível; volta em menos de 2 s: `jogo/jornada.gd:1089-1146` |
| Tutorial | Parte | Dicas que aparecem uma vez: `interface/conselhos.gd` |
| Salvar | Sim | Automático, 1 lugar, com cópia: `jogo/guardar.gd` (versão nova a meio). Não guarda a vida atual |
| Opções | Não | A pausa só tem Continuar e Jogo novo: `cenas/principal.gd:215` |
| Acessibilidade, idioma | Não | |
| Sons | Sim | `nucleo/som.gd` |
| Música | Não | A função existe (`nucleo/som.gd:55`), mas ninguém a chama |
| Números de dano | Sim | `interface/numeros.gd` |
| Multiplayer | Papel | `expansao.md` 3 |
| Conquistas (troféus), placar | Não | |

## 2. O que um jogador de Diablo estranharia

Peso = quanto custa ao jogador entender. Opinião minha, para decidir depois.

| O que | O que estranha | Peso | Opinião |
|---|---|---|---|
| **Calor** é vida e recurso | Usar habilidade machuca; não há mana para olhar | Alto | **Tirar.** Vida vermelha e mana, com esses nomes |
| **Dízimo** | Cura sem ter roubo de vida, o que o usuário apontou | Médio | **Tirar da base.** Vira atributo: "vida por abate" |
| **Colher corpo** cura | De graça e sem limite de poção | Médio | **Simplificar.** Manter o gesto; dar mana, não vida |
| **Caminhos** | Escolha grande logo cedo, e cada um tira algo | Médio | **Manter**, com nome comum ("Especialização") |
| **Transbordo** | Fome, nomes soltos, Espanto, caçada e covas: cinco contas num evento | Alto | **Simplificar:** uma barra e um baú |
| **Dobre** | Ninguém sabe o que é | Baixo | **Trocar o nome:** "dominar a praça" |
| **Contas** | É o limite de lacaios, e ainda dá bônus se passar | Médio | **Trocar o nome** e tirar o bônus |
| **Lacaio emprestado** | Igual aos outros, mas conta em umas coisas e não em outras | Médio | **Tirar** |
| **Guerra:** gente, ferro, raiz, guarda, leva, trégua | Seis contas; boa parte não aparece | Alto | **Simplificar.** Mostrar só "vão atacar em X" e a guarda |
| **Tributo ou Arrancar os nomes** | A escolha é boa; o segundo nome não se explica | Baixo | **Manter**, trocar o nome |
| **Raridades** próprias | A cor engana quem vem de outro RPG | Médio | **Trocar** por Comum, Mágico, Raro, Lendário, Único |
| **Dificuldade escondida** | Muda sem avisar | Médio | **Trocar** por escolha do jogador |
| **Marco, ossário, chão frio, gume, brasa** | Cinco palavras para ponto de volta, bênção e bônus de terreno | Médio | **Trocar o nome** |
| **Nomes do papel:** Inverno, Vigília, Rol, Necrológio, Caderno, Selo, Emenda, Rubrica, Scriptorium e seus 6 verbos | Um dicionário novo para coisas que já têm nome | Alto | **Trocar ou cortar** antes de construir |
| **Alcance do papel:** 6 classes, 49 armas | Tamanho grande antes de uma classe inteira pronta | Alto | **Adiar** |

São cerca de 26 palavras próprias já no jogo e mais umas 20 no papel. A história pode ter palavras próprias; as regras, não.

## 3. Remendos

Regras que existem porque falta outra.

| Remendo | Falta de quê | Se a base entrar |
|---|---|---|
| Aquecer parado no marco, 12/s (`dados/rpg.json:29`) | Poção | Vira "encher vida e poções no santuário" |
| Conselho "Você tem pouco calor. Aqueça-se num marco" (`interface/conselhos.gd`) | Poção. Nasceu porque o piloto morria no Transbordo (`tecnica.md`, "Juízo") | Sai |
| +40% ao tomar quarteirão, +50% ao subir de nível (`jogo/jornada.gd:734, 428`) | Poção | Subir de nível fica (é comum); quarteirão vira poção no baú |
| Dízimo de 2 por abate | Roubo de vida | Vira atributo |
| Teto de 8 de calor em 10 s (`dados/combate.json:37`) | Vida e recurso separados: sem teto, a cura pagaria as habilidades sem fim | Refazer, um teto para cada barra |
| Habilidade nunca gasta o último ponto (`jogo/frade.gd:174`) | Mana: sem isso, o jogador se mataria sozinho | Sai |
| Mão Fria volta ao golpe normal com 10 ou menos (`jogo/frade.gd:318`) | Mana, pelo mesmo motivo | Vira "sem mana, golpe normal" |
| Brasa: calor acima do máximo | Escudo | Vira escudo |
| "Volta 2 de calor por golpe de perto" (`combate-distancia.md`, papel) | Roubo de vida, com outro nome | Vira atributo |
| 0,5 s sem levar dano depois de apanhar | Esquiva | Diminui, quando houver esquiva |
| Desmanchar dá experiência | Moeda e material | Dá material |
| Folga, aperto e alívio escondidos (`dados/defesas.json`, `dados/resistencia.json`) | Escolha de dificuldade | Quase tudo sai |
| Seta "melhor ou pior" por nota aproximada | Ficha de atributos | Vira diferença linha a linha |
| Emprestado não conta no dobre | Regra simples de limite de lacaios | Sai |
| Regras 11 a 17 de `livro/combate.md`: descansos e tetos | Base testada: seguram um sistema grande que ainda não existe | Rever depois da base |

**Origem provável:** a pesquisa foi rasa, como o usuário desconfiou. `combate.md` 1 e `builds.md` 0 registram que nenhuma página foi lida inteira, só resumos de busca. Nas tabelas de pesquisa, poção e mana nem aparecem.

## 4. O que depende do calor

Cerca de 74 arquivos de `projeto/` citam a palavra; 28 são testes. Muitos são só cor ou texto. Tamanhos: P, M, G. São **estimativas**, não medidas.

| Parte | O que muda | Tamanho |
|---|---|---|
| Herói: `jogo/frade.gd:516-562` | Hoje tudo passa por `recurso`, `cabe_o_custo`, `pagar`, `curar`, `aquecer`. O Programador já deixou esta porta pronta (a meio) | P |
| Regras: `luta.gd`, `heroi.gd`, `comando.gd`, `lamina_fria.gd`, `jornada.gd`, `corpo.gd` | Cada ganho diz se é vida ou mana | M |
| Lugares: carvoaria e ermida | Tiram e dão calor | P |
| Dados: `rpg.json`, `regras.json`, `combate.json`, `necromante.json`, `locais.json`, `mundo.json` | Separar máximos, custos e ganhos | M |
| Itens: `itens.gd` e os extras `calor_maximo`, `dizimo_calor`, `calor_colhido_pct` | Separar; juntar roubo de vida, vida por golpe, regeneração, mana | M |
| Interface: `medidor.gd`, `hud.gd`, `numeros.gd`, textos da árvore e dos conselhos | Segunda barra, botão de poção com contagem, cores | M |
| Save: `jogo/guardar.gd:20` | Trocar `calor_fixo`; guardar poções | P |
| Livro: 21 linhas de `habilidades.json`, mais árvore, poderes, armaduras, conjuntos | Quase todo custo vira mana só trocando o nome; os ganhos se decidem um a um | M |
| Simulador: `livro/simular.py:23-28, 241-249, 321-323` | Supõe 1,3 de calor por segundo sobrando e mede a sobrevivência com a mesma barra. São duas contas novas | M |
| Testes e pilotos | Cerca de 28 arquivos | M |
| **Equilíbrio** | Refazer as 17 builds e todas as medidas de luta | **G** |

**Ganhos a decidir, um a um, vida ou mana:** colher, dízimo, Cova que paga, Osso limpo, Brasa guardada, Último calor, Tirar o calor, Apagar, Noite branca, carvoaria, ermida, relicário, Arrancar os nomes (+12 no máximo), peito (+10 por nível), nível (+6), Vigor.

**Caso mais difícil:** a Procissão e a Fila gelada. O ponto fraco delas é "não colhe, logo fica sem calor". Com duas barras, essa fraqueza precisa ser refeita.

**Risco que muda:** hoje gastar mal machuca, e isso dá peso às habilidades. Com mana e poção, o jogo fica mais fácil se nada mais mudar. O custo das habilidades e o dano dos inimigos têm de ser vistos juntos.

**Quando:** logo depois que o Programador fechar a árvore e antes de pôr no jogo mais conteúdo do livro. Cada poder novo feito sobre o calor é um a refazer.

## 5. Documentos atrasados

| Documento | O que está errado |
|---|---|
| `eventos.md`, `resistencia.md` | Dizem que nada foi construído; a primeira parte de cada um já está no jogo |
| `gdd.md` | Ainda descreve os treinos, trocados pela árvore |
| `builds.md` e `livro/combate.md` | Um diz seis grupos na conta do dano; o outro, quatro |
