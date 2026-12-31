# Vilar do Ermo: combate

Números em `projeto/dados/regras.json` e `rpg.json`. Medir: `python3 medir.py --partidas 40` (iniciante: `--esquiva 0.35 --vagar 2`).

## 1. Referências
**Aviso:** a rede bloqueou os sites. Os fatos vêm de **resumos de busca**; nenhuma página foi aberta e lida inteira.

| Jogo | Fato com fonte | O que virou aqui (escolha nossa) |
|---|---|---|
| Diablo Immortal | [Botão de ataque é o maior; segurar repete](https://diabloimmortal.wiki.fextralife.com/Combat) | Atacar é o maior botão; segurar repete e anda até o alvo |
| Diablo Immortal | [Ataque básico mira sozinho](https://www.techradar.com/news/ive-played-diablo-immortal-how-blizzards-dark-action-rpg-plays-on-smartphones) no mais perto ou para onde você anda | Mira com peso do direcional |
| Diablo Immortal | [Limite de 6 lacaios](https://diabloimmortal.wiki.fextralife.com/Skeletal+Mage) entre campeões e magos | 7 cabe na faixa do gênero |
| Diablo III | [A equipe tirou a antecipação dos golpes](https://www.pcgames.de/Diablo-3-Spiel-21367/News/Animations-gameplay-feel-Wyatt-Cheng-1562506/) para responder rápido (fonte secundária) | Toque até o acerto: 0,33 → 0,27 s |
| Diablo III | [Reviver ergue até 10 corpos por 15 s](https://diablo.fandom.com/wiki/Revive_(Diablo_III)) | Cortejo: os que passam das contas são 2 e duram 12 s |
| Diablo III | [Chefe solta cura a 75, 50 e 25%](https://diablowiki.net/Health_orb) | Domingos chama gente ao perder vida: são corpos novos |
| Diablo IV | [Densidade de monstros aumentada na 1.1.1](https://primagames.com/news/diablo-4-mob-density-increases-detailed) | De 14 para 40 inimigos, mais fracos |
| Diablo II | [Só tropeça com golpe acima de 1/12 da vida](https://diablo-archive.fandom.com/wiki/Faster_Hit_Recovery) | Mesma regra no Venâncio |
| Diablo II | [Empurrão varia com o tamanho; chefe não anda](https://maxroll.gg/d2/resources/crowd-control) | Ajudante 0,9; Cepo 0,35 |
| Path of Exile | [Comuns em bando, raro à frente](https://www.poewiki.net/wiki/Monster) | Um Cepo por grupo, o resto fraco |
| Grim Dawn | [Lacaios seguem ordem de ataque](https://grimdawn.fandom.com/wiki/Pets) | O exército prefere por 3 s quem o Venâncio acertou |

- **Não achei** tempo oficial de queda de inimigo em nenhum Diablo. V Rising: só fontes fracas; não usei.
- **Lembrança, sem fonte:** comum cai em 1 ou 2 golpes; lacaio passivo é fraco e o jogador o fortalece.

## 2. Diagnóstico da versão anterior
Inimigo demorava 4,8 s para cair, o golpe pegava um só (0,9), o exército era 1,4 lacaio de pé, e só colher vencia 98%: o tema do jogo era opcional.

## 3. Mudanças
| | Antes | Depois |
|---|---|---|
| Golpe do Venâncio | 1 alvo, ritmo 1 | Arco de até 5 alvos, ritmo 1,25; empurra; andar corta a recuperação |
| Lacaios | 3; vida 45, dano 10 | 7; vida 65, dano 5 (dobra com Avançar) |
| Erguer / colher | Custo 15; corpo rende 35 e 20 | Custo 8; rende 20, 12, 8 e 6; dízimo de 2 |
| Corpo | 14 s, até 4 | 18 s, até 3; um botão: toque ergue, segurar 0,3 s colhe |
| Habilidades | Nenhuma | Avançar (12 s), Estalar (10 s), Cortejo (30 s e 20 de calor, até 2 além das contas), abertas desde o início |
| Gente da vila | 6 Cepos e 8 Restolhas, 5 por vez, 2 atacando | 40 e até 8 reforços, 8 por vez, 3 atacando (4 se não houver lacaio) |
| Comuns novos | – | Ajudante (vida 30) e Vizinha (vida 15), modelos do Estêvão e da Constança com cor e escala |
| Chefe | – | Domingos: a tenaz prende e bate duas vezes; chama gente duas vezes |
| Peso do golpe | – | Números, pausa de 0,05 s (0,08 na queda), aviso no chão do Cepo e do Domingos |

## 4. Medidas (piloto; antes → depois)
| | Misturar | Só colher | Só erguer |
|---|---|---|---|
| Mediano vence (40 partidas) | 95 → **98%** | 98 → **0%** | 50 → **58%** |
| Iniciante vence (20 → 30 partidas) | 50 → **60%** | 25 → **0%** | 0 → **10%** |
| Duração, mediano | 87 → 90 s | 86 s → – | 73 → 82 s |
| Segundos de luta por morte | 4,80 → 1,35 | 5,03 → 1,58 | 4,25 → 1,31 |
| Alvos por acerto | 0,90 → 1,29 | 0,80 → 1,75 | 0,91 → 1,34 |
| Lacaios de pé | 1,4 → 5,4 | 0 | 1,6 → 5,0 |

- **Bancada** (inimigos parados em volta): 1,8 → 2,2 golpes/s; 0,9 → 3,6 alvos; 24 → 120 de dano/s.
- **Quem fere** (misturar, mediano): golpe dele 35%, Estalar 34%, lacaios 31%.
- **Primeiro golpe até a queda** (mediana): Vizinha na hora, Ajudante 2,0 s, Restolha 2,1 s, Cepo 6,8 → 3,6 s, Domingos 16 s.
- **O piloto também mudou:** segura o ataque, usa habilidades e decide melhor quando erguer. Parte da diferença é dele, não só do jogo.

## 5. Segunda rodada: o vale inteiro
O usuário jogou: "morri uma vez na cidade grande, só lá encontrei dificuldade, o resto tava fácil", e não soube dizer se encontrou a coluna.

### O que apertou (números em `defesas.json` e `rpg.json`)
| Onde | Antes | Depois | Por quê |
|---|---|---|---|
| Casal, corrida | Uma mensageira por tentativa, 2,3 m/s | Caiu a primeira, outra tenta no grupo seguinte; 2,6 m/s, sai em 0,7 s | Derrubar uma vez resolvia a cidade: o ferro nunca tocava |
| Casal e Vilar, casas | Os das casas entram com 2 de pé | Com 3; 4 em Vilar depois da 1ª conquista e no Casal depois da 2ª. Um ou dois a mais por grupo | O grupo chegava aos pedaços |
| Vilar, linha fechada | O golpe valia inteiro | Vale metade na linha fechada; lâmina presa segue em dobro. Estouro abre por 4, 3 e 2,5 s conforme as conquistas | Bater de frente ganhava sem usar a janela |
| Estrada | A ronda e mais ninguém | Chegam 2, 3 ou 4 depois; força +1 depois da 1ª conquista | Ronda caía antes de reagir |
| Caseira e Estêvão | O golpe pegava um só | Varre tudo que o aviso no chão mostra, você e os mortos. Dano do Estêvão 1,25 para 1,0 | Chefe era o trecho mais fácil da cidade |
| Quem cai | Voltava tudo igual | **Folga:** a vila se dá por salva; um de casa por grupo vai embora, e da 2ª queda em diante a força baixa. Chefe também | Aperta sem prender o iniciante |

### Medida (16 jornadas por ordem; nenhuma travou)
Calor perdido por luta, antes para depois. C = Casal, V = Vilar, P = Pedralva.
| Piloto, ordem | Casal | Vilar | Pedralva | Estrada | Mortes por vale |
|---|---|---|---|---|---|
| Mediano, C V P | 13 → 16% | 13 → 19% | 19 → 17% | 12 → 16% | 0,1 → 0,4 |
| Mediano, C P V | 14 → 17% | 15 → 19% | 20 → 23% | 9 → 17% | 0,2 → 0,4 |
| Mediano, V C P | 13 → 19% | 16 → 28% | 18 → 18% | 2 → 3% | 0,1 → 0,3 |
| Iniciante, C V P | 23 → 32% | 22 → 32% | 33 → 31% | 19 → 21% | 1,2 → 2,4 |
| Iniciante, C P V | 23 → 30% | 26 → 34% | 43 → 40% | 15 → 17% | 2,6 → 3,8 |
| Iniciante, V C P | 21 → 37% | 35 → 49% | 33 → 27% | 8 → 10% | 1,8 → 3,1 |

- **Pior etapa do iniciante:** 53% (4º quarteirão de Pedralva em segundo; era 47%). No Casal, 57 a 70%; em Vilar, 55 a 64%.
- **Pedralva primeiro** (8 jornadas por ordem, ninguém aconselha ir lá antes): o iniciante passa 32 e 36% no 4º quarteirão; era 24 e 27%. É o ponto mais duro do
  jogo, abaixo da meta de 50%. Com a folga, ninguém caiu mais de 3 vezes na mesma etapa e todos terminaram o vale. Mandar dois por grupo para casa, em vez de um, não ajudou.
  O mediano, nessas ordens, morre 0,8 a 1,0 vez.
- **Quem joga bem** (esquiva 0,9; 8 jornadas, medido um passo antes do ajuste final): fora de Pedralva, de 7 a 8% para 13 a 15% por luta. No Casal em primeiro não subiu: 8 para 5 ou 6%.

### Tentado e desfeito (8 jornadas)
| Tentativa | Resultado |
|---|---|
| Estêvão varrendo 2,1 m em cone largo | Mediano passa 30 a 62%; iniciante 5 a 21%, e 2 jornadas travaram |
| Caseira chamando duas vezes, varrendo largo | Iniciante passa 47 a 53% no primeiro chefe do jogo |
| Uma pessoa a mais por grupo no Casal em primeiro | Iniciante cai para 57 a 67% no primeiro quarteirão |

### A coluna
**Causa:** ela saía em todas as jornadas (48 de 48), mas 60 s depois da conquista, quando a última cidade já estava em luta. O aviso era uma linha pequena,
no lugar dos outros textos e com o sino das cidades, e ela marchava longe dele. O piloto mediano a viu em 23 de 48 e lutou em 18.
**Agora:** sai 5 s depois da segunda conquista, com ele em paz; vem atrás dele; recado grande que segura os outros textos, corno próprio, ponta na tela, estandarte.
**Medida:** vista em 48 de 48 e enfrentada em 44, mediano. Indo direto à última cidade, nas 6 ordens: vista em 36 de 36, enfrentada em 35.

## 6. Terceira rodada: três que lutam diferente
### Referências
| | |
|---|---|
| **Fato** | Diablo IV monta famílias em que [cada um tem um papel](https://blizzardwatch.com/2020/02/26/diablo-4-monster-families/): o grande, o de longe, o de perto, o enxame. Os de perto ficam na frente dos que atiram. Lido em resumo de busca |
| **Fato** | Na temporada 11 os ataques foram refeitos para [cada monstro ter papel próprio](https://www.icy-veins.com/d4/news/diablo-4-season-11-brings-major-monster-reworks/), porque estavam previsíveis. Idem |
| **Não achei** | Fonte com o tempo de aviso, em segundos, de golpe de longe |
| **Lembrança** | Aviso no chão que enche até o acerto; mira que trava um pouco antes do tiro |
| **Escolha** | Aviso de 0,7 a 1,2 s, e nunca menos de 0,55 s depois que a mira trava |

### Como cada um luta
Os golpes dos modelos acertam em 0,40 a 0,70 s, cedo demais para se ler. **O corpo para na pose de antecipação e depois solta no ritmo de sempre**
(`Ator.segurar`): nada de câmera lenta, e o pé não desliza.

| | Garça ("Arqueira") | Vara ("Forcado") | Fornada ("Padeira") | Domingos ("o Cravo") |
|---|---|---|---|---|
| Vida; dano em você; no lacaio | 20; 9; 10 | 32; 10; 10 | 50; 11; 12 | 330; 10 e 14; 28 |
| Alcance | 9 m de mira, flecha a 14 m/s | 1,0 a 2,45 m, faixa de 1 m | 2,1 m, em arco | 1,9 m |
| Aviso até o acerto | 1,20 s, mais o voo | 0,80 s | 0,88 s | 0,69 s (era 0,49) |
| Depois que a mira trava | 0,57 s | 0,60 s | 0,68 s | 0,56 s |
| O que faz | Procura lugar à vista, mira, atira, muda de lugar. Foge de quem chega a 2,6 m, uma vez a cada 5 s | Estoca por cima da primeira fila. Afasta-se uma vez a cada 4 s | Varre você e os mortos e joga a 1,7 m | Pegou, prende e bate de novo; errou, fica aberto |
| Resposta | Sair da risca; um lacaio na frente leva a flecha; Avançar vai nela sozinho; qualquer golpe a cala | Colar nele: a menos de 1 m o golpe passa | Sair do arco e bater enquanto a pá volta (dano em dobro) | Sair do primeiro golpe livra dos dois |

- **A Garça nunca atira do que não se vê:** só mira dentro do quadro da tela deitada. Em pé, uma ponta vermelha diz de que lado vem.
- **Não se somam:** uma mira e uma estocada por vez, e as duas contam nos 3 que podem atacar você. No máximo um dos novos a cada 4 pessoas, nunca dois iguais.

### Onde aparecem (n = cidades já tomadas; F = força)
| | n = 0 | n = 1 | n = 2 |
|---|---|---|---|
| Casal | Ninguém | Vara | Garça e Vara |
| Vilar | Só pelo sorteio | Garça e Fornada soltas; Vara atrás da 1ª linha | O mesmo, e Vara atrás das duas |
| Pedralva | Fornada | Fornada e Garça, menos no 4º quarteirão | Os dois, em todos |

Estrada, dobre e guarda do chefe: Vara e Fornada desde F 1, Garça desde F 2, por sorteio. Coluna: sempre uma Garça e um Vara. Fornada nunca na guarda do
chefe: os dois varrem, e não sobra exército.

**Aperto e folga:** quem ainda não morreu no vale os encontra, da segunda cidade em diante, com vida e dano vezes 1,5 (`aperto.sem_cair`). A primeira morte desfaz;
quem cai numa cidade não os vê mais nela; com 2 mortes no vale, em lugar nenhum. Volta exatamente o grupo de antes.

### Medida (16 jornadas por ordem e piloto, 48 por linha; nenhuma travou)
| Mortes por vale | C V P | C P V | V C P | Média |
|---|---|---|---|---|
| Mediano, antes → depois | 0,4 → 1,0 | 0,4 → 0,6 | 0,4 → 0,8 | **0,40 → 0,79** |
| Hábil | 0,1 → 0,1 | 0,2 → 0,1 | 0,1 → 0,2 | 0,15 → 0,17 |
| Iniciante | 2,4 → 3,1 | 3,3 → 4,0 | 3,4 → 3,9 | 3,04 → 3,65 |

Calor perdido por luta, antes → depois:
| | Mediano | Hábil | Iniciante |
|---|---|---|---|
| Casal (C V P; C P V; V C P) | 15 → 18; 16 → 17; 20 → 24% | 8 → 7; 8 → 7; 13 → 14% | 33 → 29; 32 → 32; 36 → 33% |
| Vilar | 18 → 20; 23 → 22; 28 → 29% | 12 → 15; 14 → 18; 15 → 13% | 33 → 36; 36 → 34; 45 → 48% |
| Pedralva | 18 → 21; 21 → 26; 19 → 22% | 11 → 13; 11 → 16; 12 → 13% | 30 → 31; 38 → 41; 28 → 33% |
| Estrada | 15 → 19; 14 → 14; 3 → 2% | 8 → 11; 10 → 12; 1 → 2% | 21 → 33; 19 → 14; 10 → 12% |

- **4º quarteirão de Pedralva em segundo, iniciante:** 53% (30 tentativas) → 46% (35). Lá não há nenhum dos três nessa ordem.
- O piloto aprendeu a sair da risca de lado, a preferir a Garça (menos o iniciante) e a mandar Avançar nela.

### Tentado e corrigido, iniciante
| Passo | Mortes por vale |
|---|---|
| Antes | 3,0 |
| Vida e dano cheios (Fornada 75 e 15), vara e flecha por cima dos 3 atacantes | 7,6 (48 jornadas) |
| Vara e flecha dentro dos 3 | 9,0 (16): não era isso, mas fica, por justiça |
| Vida, dano e dano no lacaio mais baixos | 5,1 (16) |
| Folga na cidade inteira, e depois no vale | 4,3 (32) e 3,9 (32) |
| Comuns sorteados como antes, novos por cima | 3,8 (48) |
| Corpo dos novos rende mais calor (22, 22 e 28) (**ficou**) | 3,6 (48); mediano 0,54, hábil 0,04 |
| Mais duros para quem não caiu (**ficou**) | 3,65 (48); mediano 0,79, hábil 0,17 |

Causa provável (leitura dos números, não medida à parte): o exército. Cada varrida ou flecha tirava lacaios, e sem eles quem matava eram os comuns.

### Varinha e Besta do Ossário (2026-12-31)
Piloto sem habilidades nem lacaios nas armas; 10 lutas por linha. Vida perdida já com armadura e Guarda.

| Nível 10 | Num só, por s | Fila de 5 | Roda de 5 | Bando de 14, a recuar | Chefe, parado |
|---|---|---|---|---|---|
| Cajado | 37 | 97 | 156 | 10,6 s, perde 5% | 21,8 s, 43% |
| Pá | 68 | 67 | 95 | 20,0 s, 71% | 16,7 s, 41% |
| Tenebrário | 37 | 61 | 97 | 13,8 s, 45% | 35,2 s, 222% |
| Varinha | 46 | 92 | 92 | 14,6 s, 9% | 17,8 s, 31% |

- **Varinha:** a melhor de longe num só; em bando demora mais um terço que o Cajado. O 4º tiro empurra 1,2 m, e não 0,5: no chefe perde 26 a 51% da vida, em vez de 74 a 131%, com o mesmo dano.
- **O vale inteiro, Normal, 8 jornadas cada, até ao nível 8,6:** Varinha 0,8 mortes e 23,5 min; Cajado 0,6 e 18 min. Nenhuma travou. Em Pedralva a Varinha perde 57% da vida por luta e o Cajado 38%.
- **Tentado e deixado:** andar mais depressa a atirar (0,7 a 0,9) não mudou nada além do acaso.
- **Besta, a regra:** o Ofício mata, a Besta segura. Ruge ao entrar e a meio: comuns e elites a 8 m largam o herói e atacam-na por 3 s. O chefe não obedece. O pisão não mudou.

| 30 lutas iguais, Besta menos Ofício | Tempo, nível 6 | Tempo, nível 12 | Vida perdida, nível 6 | Vida perdida, nível 12 |
|---|---|---|---|---|
| Roda de 24 comuns | −0,6 ±0,3 s | −0,2 ±0,3 s | −6 ±3 pontos | −2 ±1 |
| Elite com guarda | −1,4 ±0,5 s | −1,0 ±1,2 s | −10 ±5 | −3 ±5 |
| Chefe | +0,3 ±0,3 s | **+1,2 ±0,4 s** | +6 ±4 | +10 ±5 |

- **O rugido por si:** na elite, menos 10 a 17 pontos de vida perdida do que a mesma Besta calada. O piloto passou a soltá-la com 4 a 7,5 m, e não a 5 m.
- **Ondas, 8 partidas cada, nível 10, dano deles × 0,6:** no degrau 1 vencem todas. No 10, Cajado com Ofício 5, Varinha com Ofício 5, Cajado com Besta 6. Nenhuma proibida nem obrigatória.
- **Pior combinação:** 148%, igual a antes. Está perto do teto: com 2,28 alvos por pisão em vez dos 2,18 medidos já dava 150%.
- **Tentado e deixado:** encurtar o rugido até 1,2 s, ou o raio para 6 m, quase não muda o que o pisão apanha. Pisão a 24 passava do teto (151%).

## 7. Aberto
- **No chefe, a Besta fica atrás do Ofício no nível 12** (1,2 s). É a troca pedida: o chefe não ouve o rugido. Só gente a jogar diz se parece justa.
- **Horda e elites (2026-12-27):** medidas em `revisao/d4/mapa.md`, "Equilíbrio da horda". Só o usuário responde: se as elites de Pedralva parecem duras ou injustas, e se o chão a arder se lê com 24 em cena.
- **O iniciante ficou um pouco pior: 3,0 para 3,65 mortes por vale.** A diferença está no limite do acaso (erro de uns 0,4). Os novos quase não o matam; ele cai uma vez a mais antes de a folga agir.
  Se o usuário achar demais, `folga.sem_especiais_no_vale_com` 1 os tira na primeira morte.
- **O hábil segue sem morrer** (0,17). Perde um pouco mais de calor em Vilar e Pedralva, e só. Apertá-lo mais pede outra ideia, não número.
- **Save antigo com 2 mortes ou mais não encontra os três nas cidades.** Só um jogo novo os mostra.
- **Só o usuário responde:** se dá para ver a risca com a tela cheia; se colar no Vara é descoberta ou acaso; se a pá que empurra irrita; se o som do arco avisa.
- **Palpite, sem medida:** pausa na pose, sons, tremor da pá, tamanho da flecha (1,7 vez o real, para se ver).
- **Meta não cumprida: uma morte por vale para o mediano. Deu 0,3 a 0,4.** Subir mais derruba o iniciante abaixo de 50%. Fiquei com ele, e olhei o calor perdido por luta.
- **Só o usuário responde:** se Casal e Vilar deixaram de ser passeio; se a volta dos chefes parece justa; se o corno e o recado bastam; se a linha que apara metade se entende.
- **Estrada em V C P quase não mudou:** nessa ordem ele cruza só as duas primeiras rondas.

### Da primeira rodada, na ponte
- **Meta não cumprida:** misturar devia ficar entre 80 e 95% e deu 98%. Apertar derruba o iniciante, que é muito mais sensível:

  | Ajuste testado (40 partidas, antes do limite de 2 extras no Cortejo) | Mediano | Iniciante |
  |---|---|---|
  | Lacaio 58 de vida, 2º golpe do Domingos 16 | 98% | 48% |
  | Lacaio 55 de vida | 98% | 30% |
  | Lacaio 55, todos batendo mais | 90% | 15% |
  | Lacaio 50, Domingos e Ajudante batendo mais | 88% | 20% |

  Fiquei com o lado do iniciante, por ser o primeiro lugar do jogo. O aperto deve vir da força das cidades seguintes.
- **Só colher em 0%** cumpre a meta, mas talvez puna demais quem ainda não entendeu o exército. Ver com gente de verdade.
- **O piloto golpeia menos que antes** (0,51 → 0,47/s): passa mais tempo mandando e erguendo.
- **Palpite, sem medida:** pausa do golpe, tremor, tamanho dos números, 0,3 s do botão Corpo.
- **Não feito:** lacaio de elite, ordem do Capataz, Rezadeira, Corredeira pelo flanco, itens que caem, força (F) na luta.
- **Não testado:** celular de verdade, mão de gente, itens e níveis na luta, outra fase além da ponte.

## 8. Encomendas
Ao Estúdio de Personagens. Hoje o jogo disfarça cada uma com cor, escala ou ritmo.

| Quem | O quê | Acerto desejado | Por quê |
|---|---|---|---|
| **Venâncio** | Versão leve (já pedida) | – | Sozinho gasta 103 mil dos 250 mil triângulos |
| **Venâncio** | Sequência de 3 golpes em arco, o último mais largo | 0,20 / 0,20 / 0,35 s | Segurar repete sempre o mesmo gesto |
| **Venâncio** | Gesto de ordem, de braço estendido | 0,35 s | Avançar, Estalar e colher usam a mesma `cast` |
| **Lacaio** | Segundo golpe, diferente | 0,40 s | Sete iguais batendo do mesmo jeito |
| **Ajudante** | Camponês comum, com ferramenta leve | 0,45 s | Hoje é o Estêvão com outra cor; confunde com o Cepo |
| **Vizinha** | Camponesa comum | 0,40 s | Hoje é a Constança com outra cor |
| **Sancha** | `walk_back-loop` | – | Recua correndo, de costas para você |
| **Maria** | `attack_2`, giro largo | 0,85 s | A varrida é o único golpe |
| **Domingos** | Golpe de quem segura e bate | 0,40 s | A segunda batida repete a primeira |
| **Domingos** | Golpe que erra, com a tenaz fechando no vazio | 0,50 s | Quem escapa não vê que escapou |
| **Domingos** | Chamado, batendo o martelo na tenaz | 0,80 s | O reforço usa o `alert`, que é de susto |
| **Todos da vila** | Andar de costas | – | Recuar com medo usa o andar de frente |
