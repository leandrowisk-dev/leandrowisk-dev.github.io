# Diablo 4: vida, mana e luta

Pesquisa de 25/12/2026. Páginas abertas e lidas, não resumos de busca. Itens, economia e mundo estão em `diablo4-itens-mundo.md`.

**Versão descrita:** 3.3, temporada 16, dezembro de 2026. Onde o jogo mudou, digo como era.

**Como ler**
- Fato com fonte tem link. As datas das páginas estão na secção 11.
- **[Dados]** = ficheiros do próprio jogo, extraídos pela comunidade (versão 3.3.1, de 15/12/2026). O número é do jogo; o nome do campo, às vezes, é leitura nossa.
- **(conta)** = conta minha sobre os fatos. **(lembrança)** = sei de memória, nenhuma página confirma.

**Em seis linhas**
1. Vida e recurso são **duas barras separadas**. Vida volta por poção; recurso volta por golpe básico e pelo tempo.
2. **Não há poção de mana.** O golpe básico gera, a habilidade principal gasta.
3. Roubo de vida em percentagem do dano **não é atributo comum**: há "vida por golpe", em número fixo.
4. **Há botão de esquiva**, para todas as classes, com 5 s de recarga e sem gastar recurso.
5. Os lacaios sobem quase sozinhos dos corpos. O jogador luta ao lado, não só manda.
6. O jogo ficou mais simples de 2023 para cá: poção sem melhorias, árvore sem passivas, uma só fórmula de defesa.

---

## 1. Mana: o recurso

### 1.1 O ciclo

| Fato | Número | Fonte |
|---|---|---|
| Poção de mana | Não existe. O golpe básico e o tempo fazem o papel dela | [Combate][fxcombat] |
| Golpe básico | Gera recurso, bate fraco, sem recarga | [Necromante][nec] |
| Habilidade principal | Gasta recurso, bate forte e em mais gente | [Necromante][nec] |
| Defesa, corpos e suprema | Quase todas usam **recarga**, não recurso | [Tabela do Necromante][nectab] |
| Encher de graça | Santuário de canalização: nada custa recurso, e 60% menos recarga | [Recarga][cdr] |

**Como o jogo calcula** ([Dados: atributos][datt]):
- Máximo = (base + bônus fixos) × (1 + bônus em %).
- Regeneração = base por segundo × (1 + % de regeneração) × (1 + % de geração), mais uma parte do máximo por segundo se algum poder der.
- "Geração de recurso" aumenta **as duas coisas**: o que o golpe dá e o que volta sozinho ([Atributos][stat]).

### 1.2 Essência do Necromante

| Fato | Número | Fonte |
|---|---|---|
| Regeneração | **3 por segundo** no nível 1 | [Necromante, Fextralife][fxnec] |
| Máximo | **100** (lembrança): nenhuma página aberta diz o número | |
| Segundo recurso | Corpos, no chão | [Necromante][nec] |

**Quem gera** (todos sem custo)

| Golpe básico | Essência | Como é | Fonte |
|---|---|---|---|
| Ceifar | 15 por golpe | Foice em arco, de perto | [Reap][reap] |
| Hemorragia | 13 por golpe | Estoura um alvo a distância | [Hemorrhage][hem] |
| Decompor | 13 **por segundo** | Raio contínuo | [Decompose][dec] |
| Lascas de osso | 10 por golpe | 3 projéteis | [Bone Splinters][spl] |

**Quem gasta**

| Habilidade | Custo | Fonte |
|---|---|---|
| Lança de sangue | 15 | [Blood Lance][lance] |
| Praga; Sega | 20 | [Blight][blight], [Sever][sever] |
| Lança de osso | 25 | [Bone Spear][spear] |
| Jorro de sangue; erguer **1 mago** | 30 | [Blood Surge][surge], [Tabela][nectab] |
| Maldições (Donzela de ferro, Decrepitar) | 10 | [Iron Maiden][maiden], [Decrepify][decrep] |
| Explodir corpo; comandar guerreiros; comandar golem | 0 | [Tabela][nectab] |

**(conta)** 1 principal de 25 = cerca de 2 golpes básicos. Barra de 100 = 4 principais seguidas. Só pela regeneração de 3/s, encher do zero leva 33 s: o básico é obrigatório no começo.

### 1.3 O que mexe na essência

| Origem | Efeito | Fonte |
|---|---|---|
| **Árvore** | Prisão de osso +50 (e +25 em chefe); Tentáculos +35; Explodir corpo +15; Donzela de ferro deixa de custar e dá 5 por inimigo; Lascas +5; Ceifar +2 por inimigo | [Tabela][nectab] |
| | Lança de osso custa 5 a menos; Sega, 4; Lança de sangue, 3 | [Tabela][nectab] |
| **Lacaios** | Variante: cada mago vivo aumenta a regeneração em 50% (o mago passa a pedir um corpo) | [Tabela][nectab] |
| | Variante: o mago gasta **toda** a essência e sai mais forte, por pouco tempo | [Tabela][nectab] |
| | Sacrificar os magos de sombra: +20% de regeneração e **+40** de máximo (era +20) | [Livro dos Mortos][fxbook], [3.3][b33] |
| **Item, linha comum** | Máximo (amuleto, elmo); geração (joias); custo menor (joias, luvas, armas); recurso por morte; 5% de chance de devolver ao acertar | [Atributos][stat] |
| **Item, poder** | Básico gera 15 a 25 a mais, uma vez por habilidade; orbe de sangue dá 20 a 30; com barreira, 15 a 25 por segundo | [Necromante, Fextralife][fxnec] |
| | +7 a 10 de máximo por lacaio vivo | [Necromante, Fextralife][fxnec] |
| | Lacaios batem 35 a 55% mais, mas cada um **drena 2 por segundo** | [Necromante, Fextralife][fxnec] |
| | Mais dano por ponto de máximo, contado até **200** | [Necromante, Fextralife][fxnec] |
| **Atributo** | Vontade: 0,5% de geração por 100 pontos | [Necromante][nec] |

**Passivas:** desde a 3.0 (abril de 2026) a árvore não tem mais passivas; o que davam foi para poderes de item e melhorias de habilidade ([3.0][b30]). Antes havia uma de +3 de máximo por grau (lido só em trecho de busca).

### 1.4 As outras classes

| Classe | Recurso | Volta sozinho? | O básico dá | A principal custa | Fonte |
|---|---|---|---|---|---|
| Bárbaro | Fúria | Não: **cai** fora da luta | 7 a 15 | 20 a 35; giro, 15 por segundo | [Bárbaro][barb], [Tabela][barbtab], [Upheaval][upheaval] |
| Druida | Espírito | Só com um poder: 5 por segundo em forma humana | 15 a 20 | 30 a 35 | [Druida][druid], [Tabela][druidtab], [Pulverize][pulv] |
| Ladino | Energia | Sim | Quase nada: 3 por segundo num deles | 25 a 35 | [Ladino][rogue], [Invigorating Strike][invig], [Flurry][flurry], [Penetrating Shot][penet] |
| Feiticeiro | Mana | Sim | Nada nas páginas lidas | 15 a 40 | [Feiticeiro][sorc], [Ice Shards][shards], [Frozen Orb][orb] |
| Espiritual | Vigor | Pouco claro | 8 a 11 | 30 | [Espiritual][spirit], [Thrash][thrash], [Rock Splitter][rock], [Quill Volley][quill] |
| Paladino | Fé | Sim, devagar | 14 a 20; o grito Rally dá 16 | 10 a 28 | [Paladino][pala], [Clash][clash], [Rally][rally], [Blessed Shield][bshield] |
| Bruxo | Ira e **Domínio** | Pouco claro | 10 de Ira | Ira 30 a 35; Domínio 7 a 20, para demônios maiores | [Bruxo][warl], [Tabela][warltab] |

**A lição (conta):** há três famílias. Quem **bate para encher** (Bárbaro, Druida, Espiritual), quem **espera encher** (Ladino, Feiticeiro) e quem faz os dois (Necromante, Paladino).

---

## 2. Vida

### 2.1 A poção

| | Agora | Antes |
|---|---|---|
| Cura | **35% da vida, na hora** ([2.5][b25], [Dados][dpot]) | Um pouco na hora e 35% em 3 s ([Poções][fxpot]) |
| Cargas | **4**, mais as que a calça der ([2.5, resumo][b25blog], [2.5][b25]) | Começava em 5, +1 por região ([Poções][fxpot]) |
| Volta sozinha | **1 carga a cada 30 s** ([2.5][b25], [Dados][ddrink]) | Não voltava |
| Volta lutando | Matando, e ao tirar partes da vida de elites e chefes ([Defesa][def]) | Orbes no chão ([Poções][fxpot]) |
| Entre dois goles | 0,5 s ([Dados][ddrink]) | |
| Melhorar | Não há ([2.5][b25]) | 9 níveis, com ervas e ouro ([Poções][fxpot]) |

- Não se bebe com a vida cheia ([2.0][b20]). Bebe-se atordoado ou preso, menos derrubado ([Hardcore][hc]).
- Sem beber: curandeiro na cidade e poços de cura no mundo ([Defesa][def]).
- Só por item: beber dá resistência ou corrida ([2.2][b22]).
- **30 e não 12:** o teste público usou 12 s. A nota final traz os dois números, com o 12 riscado.

### 2.2 As outras curas

| Fonte de vida | Número | Fonte |
|---|---|---|
| Vida base | 50 no nível 1, **1 526 no 70** | [Defesa][def] |
| **Vida por golpe** | Número fixo, em luvas, armas, escudo, amuleto e anéis. Tinha saído; **voltou em dez/2025** | [2.5][b25] |
| Vida por morte | Pequena na armadura, grande em joias, luvas e armas | [2.5][b25] |
| Vida por segundo | Pequena na armadura, grande em joias e luvas | [2.5][b25] |
| % de cura recebida | Armadura, joias, escudo | [2.5][b25] |
| **Roubo de vida (% do dano)** | Só num poder de chefe da temporada 8. Não vi como linha de item | [2.2][b22] |
| Orbe de sangue (Necromante) | **10% da vida** (era 15%), e cura também os lacaios em 10% | [3.3][b33] |
| Maldição que cura | 5% da vida, uma vez por segundo (era 10%) | [3.3][b33] |

O guia diz que vida por morte e por segundo rendem pouco perto do dano sofrido: cura-se sobretudo com poção ([Defesa][def]).

### 2.3 Barreira e Fortificar
- **Barreira:** gasta-se antes da vida, dura alguns segundos, no máximo igual à vida ([Defesa][def]).
- **Fortificar agora:** uma reserva que vira cura. Cheia, cura 10% da vida por segundo; quase vazia, 1% ([Defesa][def], [Dados][dglob]). **Antes:** 10 a 15% menos dano ([Fortificar][fxfort], [2.0][b20]).
- **Saudável** é acima de 80% da vida; **ferido**, abaixo de 35%. Muitos poderes olham para isso ([Atributos, Fextralife][fxstat]).

---

## 3. Esquiva

| Pergunta | Resposta | Fonte |
|---|---|---|
| Tem botão? | **Sim, próprio, em todas as classes** | [Evade][evade], [Controles][fxctrl] |
| Recarga | **5 s** | [Evade][evade], [Dados][devade] |
| Cargas | **1**; bota dá +1 | [Dados][devade], [Atributos][stat] |
| Custo | Nada | [Evade][evade] |
| Duração | **0,4 s** | [Dados][devade] |
| Distância | **4 unidades** do jogo, cerca de 4 m. O campo chama-se "raio": leitura minha | [Dados][devade] |
| Rapidez | 10 por segundo, contra 4,5 a correr (conta) | [Dados][devade], [Dados][dnec] |
| Invulnerável? | **Tudo indica que não.** O ficheiro não traz imunidade a dano nem a controle. Livra-se saindo do lugar. Nenhuma página oficial o diz por escrito | [Dados][devade] |
| Solta de prisão? | Não quebra controle; pode ser usada sob alguns | [Dados][devade] |

**Botas:** +1 carga, ou cada ataque corta 0,5 a 1 s da recarga, ou corrida depois de esquivar ([Atributos][stat], [2.5][b25]).

**Não confundir:** "chance de esquivar" (Destreza) é outra coisa, um sorteio que anula o golpe inteiro ([Defesa][def]).

**Imune de verdade** só por habilidade: a Névoa de sangue do Necromante, 3 s, recarga de 24 s ([Tabela][nectab]).

---

## 4. Atributos e dano

| Fato | Número | Fonte |
|---|---|---|
| Atributos | 4: Força, Inteligência, Vontade, Destreza | [Atributos][stat] |
| Por nível | +1 em cada, sozinho; o jogador não distribui | [Atributos][stat] |
| Para todos | Força: 2 de armadura. Inteligência: 0,4 de resistência. Vontade: cura. Destreza: chance de esquivar | [Necromante][nec] |
| Principal do Necromante | Inteligência: 12,5% de dano por 100 pontos. Outra página dá valor maior | [Necromante][nec], [Dano][dmg] |
| Crítico | **5% de chance, ×1,5** | [Dano, básico][dmgb], [Dados][dglob] |
| Vulnerável | **×1,2** | [Dano][dmg], [Dados][dglob] |
| Sobrepujar agora | +15% por carga, até 4, por 4 s. **Antes:** sorteio fixo de 3% | [Dano][dmg], [Dano, básico][dmgb] |
| Velocidade de ataque | Dois tetos de 100% cada | [Velocidade][as] |
| Recarga | Teto de 75% | [Recarga][cdr] |
| Dano com o tempo | Bate a cada 0,5 s; não dá crítico | [Dano com o tempo][dot], [Dano, básico][dmgb] |

**A ordem** ([Dano][dmg]):
`arma × % da habilidade × atributo × (1 + soma dos "+%") × cada "×%" × crítico × vulnerável × defesa do inimigo`

O "+%" soma tudo num só grupo e rende cada vez menos. O "×%" multiplica: é o que faz uma build.

---

## 5. Defesa

| Fato | Agora | Antes | Fonte |
|---|---|---|---|
| Armadura | Reduz **todo** o dano | Quase só o físico, com teto por dificuldade | [2.5, resumo][b25blog] |
| Resistências | 6: físico, fogo, frio, raio, veneno, sombra | 5, sem a física | [Defesa][def] |
| Limite | A curva achata e chega perto de **90%** | Teto rígido | [Defesa][def], [Dados][dglob] |
| Fórmula, nível 70 | A ÷ (A × 10/9 + 5 678); resistência, 1 136 | | [Defesa][def] |
| Resumo na ficha | **Resistir** (Toughness): quanto dano aguenta | Não havia | [Dificuldade][diff] |
| Enfraquecido | Inimigo bate 20% menos; elite, 15%; chefe, 10% | | [Defesa][def] |

- Reduções multiplicam entre si; não somam ([Defesa][def]).
- **Chefe não fica atordoado à toa:** o controle enche uma barra; cheia, ele cambaleia e aí vale tudo ([Atributos, Fextralife][fxstat]).
- **Estados:** frio que vira gelo, lentidão, preso, atordoado, pasmo (anda, não ataca), medo, provocado, derrubado, empurrado, vulnerável, enfraquecido; e sangrar, queimar, veneno, corrupção ([Atributos, Fextralife][fxstat], [Dano com o tempo][dot]).

---

## 6. Habilidades

| Fato | Agora | Antes | Fonte |
|---|---|---|---|
| Barra | **6 habilidades**, abertas desde o nível 1. Poção e esquiva à parte | Abriam aos poucos | [2.5][b25], [Árvore][tree] |
| Suprema | 1 só, a partir do nível 19 | Nível 25 | [Árvore][tree], [Combate][fxcombat] |
| Graus | Até 15, cada um perto de +10% | 5 | [Árvore][tree] |
| Escolhas em cada habilidade | 2 pares de melhorias (uma de cada) e 1 variante de 3 | 1 melhoria e 1 de 2 | [Árvore][tree] |
| Passivas | **Nenhuma** | Dezenas, e uma passiva-chave | [3.0][b30] |
| Pontos | 69 por nível, 12 a 14 da temporada | | [Árvore][tree] |
| Refazer | **De graça, em qualquer lugar** | Ouro | [Árvore][tree], [Primeiros passos][first] |

Grupos, por nível de abertura: Básica 1, Principal 3, depois 4, 8, 13 e Suprema 19 ([Árvore][tree]).

---

## 7. Lacaios e o Livro dos Mortos

| Lacaio | Como nasce | Limite | Ordem (botão) | Fonte |
|---|---|---|---|---|
| **Guerreiros** | **Sozinhos**, de um corpo perto, 1 a cada 2 s | 6, até 11 com melhorias | Saltam e batem; 10 s | [Tabela][nectab], [Guia de lacaios][neclv] |
| **Magos** | 30 de essência cada | 3, até 5 | Não têm | [Tabela][nectab] |
| **Golem** | Volta 10 s depois de cair | 1 | Salta e atordoa 3 s; 10 s | [Tabela][nectab] |
| Exército dos mortos | Suprema, temporário | | 60 s | [Army of the Dead][army] |

- **Antes da 3.0:** uma habilidade só, "erguer esqueleto", apertada em cima do corpo ([Raise Skeleton][raise]).
- Os lacaios herdam 100% dos atributos do dono (página de 2024: [Livro][bookm]) e **morrem** ([Tabela][nectab]).
- **Curam-se** com orbes de sangue (10%) e com o Sacerdote, uma variante que cura 100% em 8 s ([3.3][b33], [Necromante, Fextralife][fxnec]).

**Livro dos Mortos:** 3 lacaios × 3 tipos. Em cada tipo: 1 melhoria de 2, **ou** sacrificar.

| Sacrificar | Agora | Antes | Fonte |
|---|---|---|---|
| Custo | **Metade** dos lacaios; golem, metade do dano | Perdia todos | [Livro][fxbook], [Livro, 2024][bookm] |
| Guerreiros | 5% de crítico e 10% de velocidade; ou +100% de resistência; ou principais +40% | | [3.3][b33] |
| Magos | Essência; ou 20% menos dano sofrido; ou +40% de dano | | [3.3][b33] |
| Golem | +10% de velocidade; ou +40% de vida; ou +15% de dano crítico | | [Livro][fxbook], [3.3][b33] |

---

## 8. Armas e golpe comum
- **O alcance é da habilidade, não da arma.** O Necromante com foice ou varinha ceifa de perto e lança osso de longe. A arma dá dano e velocidade ([Armas][fxweap], [Dano][dmg]).
- **Exceção:** Ladino (lâminas ou arco) e Bárbaro (4 armas ao mesmo tempo): a habilidade escolhe a arma ([Puncture][punct], [Bárbaro][barb]).
- **O golpe comum é a habilidade básica.** Existe um golpe de arma por defeito nos dados, usado quando não há outra (leitura minha) ([Dados][dnec]).

| Classe | Armas principais ([Armas][fxweap]) |
|---|---|
| Bárbaro | Espada, machado, maça, haste; 4 ao mesmo tempo |
| Druida | Machado, maça, cajado; totem na outra mão |
| **Necromante** | **Foice, espada, varinha; foco ou escudo** |
| Ladino | Duas lâminas e um arco ou besta |
| Feiticeiro | Varinha, adaga, cajado; foco |
| Espiritual | Haste, glaive, bordão |
| Paladino | Uma mão e escudo, mangual |

---

## 9. Morte
- As peças perdem **10% de durabilidade**. Em 0, perdem quase todo o efeito. Ouro no ferreiro repara ([Ferreiro][smith]).
- Uso normal não gasta; ser levantado por um amigo também não ([Ferreiro][smith]).
- Volta-se no último ponto seguro ([Defesa][def]). Não li, em página nenhuma, perda de ouro ou experiência.
- Modo Hardcore: morreu, acabou o personagem ([Hardcore][hc]).

---

## 10. O gênero

### Nos quatro grandes

| | Diablo 2 | Diablo 3 | Path of Exile | Diablo 4 |
|---|---|---|---|---|
| Vida | Poções aos montes, cura em segundos ([D2][d2]) | 1 poção sem fim, 60%, 30 s ([D3][d3]) | Frascos que enchem matando ([PoE][poe]) | 4 cargas de 35% |
| Mana | **Poção de mana** ([D2][d2]) | Só pela classe ([D3, Necromante][d3nec]) | **Frasco de mana** ([PoE][poe]) | Só pela classe |
| Roubo de vida | % do dano físico, cortado a 1/2 e 1/3 nas dificuldades altas ([D2][d2]) | Não vi | Não vi | Vida por golpe, fixa |
| Morte | Ouro, experiência, corpo com o equipamento ([D2][d2d]) | Não vi | Não vi | 10% de durabilidade |

**Comum a todos (conta):** barra de vida à parte do recurso; cura que se bebe; recurso que se gasta e volta; crítico, armadura e resistências; vida por golpe ou por morte **em item**; inimigos especiais com poderes; pena leve ao morrer.

**Só do D4:** esquiva para todos com recarga, Fortificar, Vulnerável como regra geral, barra de cambalear do chefe, Livro dos Mortos.

### No celular: Diablo Immortal
- **3 poções** ([Immortal, 2025][im25]). Há **poção automática**, com o limite de vida à escolha, junto do modo de luta automática ([Immortal, 2026][im26]).
- Anda-se com o polegar; os botões mudam de lugar ([Immortal, 2022][im22]). Interface maior no celular ([Immortal, abril de 2022][im22a]).

---

## 11. Datas das fontes

| Página | Data |
|---|---|
| Notas 3.3 / 3.0 / 2.5 / 2.2 / 2.0 (Blizzard) | 24/11/2026, 23/04/2026, 03/12/2025, 11/06/2025, 15/11/2024 |
| Dados do jogo | Versão 3.3.1.74542, 15/12/2026 |
| Maxroll: Dano; Defesa; Dano básico; Necromante e classes | 15/10/2026; 16/08/2026; 25/07/2026; julho de 2026 |
| Maxroll: Guia de lacaios; Atributos; Árvore; Recarga | 30/11/2026; 25/04/2026; 26/04/2026; 14/05/2026 |
| Maxroll: Livro dos Mortos | 04/10/2024: só para o "antes" |
| Fextralife: Atributos, Poções | 23/09/2026, mas com texto antigo misturado |
| Fextralife: habilidades | Números das versões 3.2 e 3.3 |

## 12. Lembrança minha, sem fonte aberta
- Máximo base de 100 em todos os recursos.
- Mana e Energia voltam bem mais depressa do que Essência.
- Nível máximo de 100 no lançamento; hoje 70.
- Diablo Immortal: ataque e 4 habilidades, sem mana.

## 13. O que não consegui confirmar
1. **Máximo base** dos recursos. O Fextralife não o diz e não o achei nos dados.
2. **Regeneração por segundo** das outras classes. A do Necromante (3/s) vem de um guia só, e fala do nível 1.
3. **Se a esquiva tem um instante de imunidade.** Os dados não mostram; falta teste em jogo.
4. A distância exata da esquiva em metros.
5. Quanto vale cada ponto do atributo principal: duas páginas do Maxroll discordam.
6. Em que nível abre o Livro dos Mortos: os dados dizem 5 ([Dados][dnec]), um guia da T16 diz 15.
7. Immortal: recarga da poção e quantos botões. O site do jogo não abriu.
8. Icy Veins, Wowhead, fóruns e outros recusaram a ligação; não insisti.

## 14. O que mais nos falta
Comparado com `inventario.md`. Só a lista, sem proposta.

| Falta | Hoje no nosso jogo | No D4 |
|---|---|---|
| **Vida e recurso separados** | Uma barra, o calor, faz os dois | Duas |
| **Golpe básico que gera** | O golpe não enche nada; o corpo e os lacaios sim | É o centro do ciclo |
| **Custo nas habilidades fortes** | Avançar e Estalar custam 0 | Toda principal custa |
| **Poção de vida** | Não há | 4 cargas, 35%, voltam sozinhas |
| **Cura como atributo de item** | Todo lacaio que mata cura 2, sempre | Só quem veste a linha |
| **Esquiva** | Não há | Botão próprio, 5 s |
| **Armadura e resistência do herói** | Só "menos dano" na perna | Um número de cada, na ficha |
| **Crítico em item** | Fixo em 5% | Linha comum |

[nec]: https://maxroll.gg/d4/resources/necromancer-class-overview
[neclv]: https://maxroll.gg/d4/build-guides/minion-necromancer-leveling-guide
[bookm]: https://maxroll.gg/d4/resources/necromancer-book-of-the-dead
[barb]: https://maxroll.gg/d4/resources/barbarian-class-overview
[druid]: https://maxroll.gg/d4/resources/druid-class-overview
[rogue]: https://maxroll.gg/d4/resources/rogue-class-overview
[sorc]: https://maxroll.gg/d4/resources/sorcerer-class-overview
[spirit]: https://maxroll.gg/d4/resources/spiritborn-class-overview
[pala]: https://maxroll.gg/d4/resources/paladin-class-overview
[warl]: https://maxroll.gg/d4/getting-started/warlock-class-overview
[def]: https://maxroll.gg/d4/getting-started/defenses-for-beginners
[stat]: https://maxroll.gg/d4/getting-started/stats-for-beginners
[dmgb]: https://maxroll.gg/d4/getting-started/damage-for-beginners
[dmg]: https://maxroll.gg/d4/resources/in-depth-damage-guide
[tree]: https://maxroll.gg/d4/getting-started/skill-trees
[first]: https://maxroll.gg/d4/getting-started/first-steps-in-diablo-4
[cdr]: https://maxroll.gg/d4/resources/cooldown-reduction
[as]: https://maxroll.gg/d4/resources/attack-speed-mechanics
[dot]: https://maxroll.gg/d4/resources/damage-over-time-mechanics
[hc]: https://maxroll.gg/d4/resources/hardcore-guide
[diff]: https://maxroll.gg/d4/resources/difficulty-overview
[smith]: https://maxroll.gg/d4/resources/blacksmith-upgrade-salvage
[b20]: https://news.blizzard.com/en-us/article/24140808
[b22]: https://news.blizzard.com/en-us/article/24196854
[b25]: https://news.blizzard.com/en-us/article/24244466
[b25blog]: https://news.blizzard.com/en-us/article/24244465
[b30]: https://news.blizzard.com/en-us/article/24267729
[b33]: https://news.blizzard.com/en-us/article/24316980
[fxcombat]: https://diablo4.wiki.fextralife.com/Combat
[fxctrl]: https://diablo4.wiki.fextralife.com/Controls
[fxnec]: https://diablo4.wiki.fextralife.com/Necromancer
[fxbook]: https://diablo4.wiki.fextralife.com/Book_of_the_Dead
[fxpot]: https://diablo4.wiki.fextralife.com/Healing_Potions
[fxfort]: https://diablo4.wiki.fextralife.com/Fortify
[fxstat]: https://diablo4.wiki.fextralife.com/Stats_and_Attributes
[fxweap]: https://diablo4.wiki.fextralife.com/Weapons
[nectab]: https://diablo4.wiki.fextralife.com/Necromancer_Skills_2_Necromancer_Skills_Comparison_Table
[barbtab]: https://diablo4.wiki.fextralife.com/Barbarian_Skills_2_Barbarian_Skills_Comparison_Table
[druidtab]: https://diablo4.wiki.fextralife.com/Druid_Skills_2_Druid_Skills_Comparison_Table
[warltab]: https://diablo4.wiki.fextralife.com/Warlock_Skills_2_Warlock_Skills_Comparison_Table
[evade]: https://diablo4.wiki.fextralife.com/Evade
[raise]: https://diablo4.wiki.fextralife.com/Raise_Skeleton
[reap]: https://diablo4.wiki.fextralife.com/Reap
[hem]: https://diablo4.wiki.fextralife.com/Hemorrhage
[dec]: https://diablo4.wiki.fextralife.com/Decompose
[spl]: https://diablo4.wiki.fextralife.com/Bone_Splinters
[lance]: https://diablo4.wiki.fextralife.com/Blood_Lance
[blight]: https://diablo4.wiki.fextralife.com/Blight
[sever]: https://diablo4.wiki.fextralife.com/Sever
[spear]: https://diablo4.wiki.fextralife.com/Bone_Spear
[surge]: https://diablo4.wiki.fextralife.com/Blood_Surge
[maiden]: https://diablo4.wiki.fextralife.com/Iron_Maiden
[decrep]: https://diablo4.wiki.fextralife.com/Decrepify
[army]: https://diablo4.wiki.fextralife.com/Army_of_the_Dead
[upheaval]: https://diablo4.wiki.fextralife.com/Upheaval
[pulv]: https://diablo4.wiki.fextralife.com/Pulverize
[invig]: https://diablo4.wiki.fextralife.com/Invigorating_Strike
[flurry]: https://diablo4.wiki.fextralife.com/Flurry
[penet]: https://diablo4.wiki.fextralife.com/Penetrating_Shot
[punct]: https://diablo4.wiki.fextralife.com/Puncture
[shards]: https://diablo4.wiki.fextralife.com/Ice_Shards
[orb]: https://diablo4.wiki.fextralife.com/Frozen_Orb
[thrash]: https://diablo4.wiki.fextralife.com/Thrash
[rock]: https://diablo4.wiki.fextralife.com/Rock_Splitter
[quill]: https://diablo4.wiki.fextralife.com/Quill_Volley
[clash]: https://diablo4.wiki.fextralife.com/Clash
[rally]: https://diablo4.wiki.fextralife.com/Rally
[bshield]: https://diablo4.wiki.fextralife.com/Blessed_Shield
[datt]: https://raw.githubusercontent.com/DiabloTools/d4data/HEAD/attributes.json
[devade]: https://raw.githubusercontent.com/DiabloTools/d4data/HEAD/json/base/meta/Power/Evade.pow.json
[ddrink]: https://raw.githubusercontent.com/DiabloTools/d4data/HEAD/json/base/meta/Power/PotionDrink.pow.json
[dpot]: https://raw.githubusercontent.com/DiabloTools/d4data/HEAD/json/base/meta/Global/health_potions.glo.json
[dglob]: https://raw.githubusercontent.com/DiabloTools/d4data/HEAD/json/base/meta/Global/globals.glo.json
[dnec]: https://raw.githubusercontent.com/DiabloTools/d4data/HEAD/json/base/meta/PlayerClass/Necromancer.pcl.json
[d2]: https://maxroll.gg/d2/resources/life-mana-mechanics
[d2d]: https://maxroll.gg/d2/resources/death
[d3]: https://maxroll.gg/d3/resources/legendary-potions
[d3nec]: https://maxroll.gg/d3/resources/necromancer
[poe]: https://maxroll.gg/poe/getting-started/flasks-for-beginners
[im25]: https://news.blizzard.com/en-us/article/24179387
[im26]: https://news.blizzard.com/en-us/article/24271371
[im22]: https://news.blizzard.com/en-us/diablo-immortal/23805083/
[im22a]: https://news.blizzard.com/en-us/diablo-immortal/23797159/
