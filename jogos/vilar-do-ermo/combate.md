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

## 5. Aberto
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

## 6. Encomendas
Ao Estúdio de Personagens. Hoje o jogo disfarça cada uma com cor, escala ou ritmo.

| Quem | O quê | Acerto desejado | Por quê |
|---|---|---|---|
| **Venâncio** | Versão leve (já pedida) | – | Sozinho gasta 103 mil dos 250 mil triângulos |
| **Venâncio** | Sequência de 3 golpes em arco, o último mais largo | 0,20 / 0,20 / 0,35 s | Segurar repete sempre o mesmo gesto |
| **Venâncio** | Gesto de ordem, de braço estendido | 0,35 s | Avançar, Estalar e colher usam a mesma `cast` |
| **Lacaio** | Segundo golpe, diferente | 0,40 s | Sete iguais batendo do mesmo jeito |
| **Ajudante** | Camponês comum, com ferramenta leve | 0,45 s | Hoje é o Estêvão com outra cor; confunde com o Cepo |
| **Vizinha** | Camponesa comum | 0,40 s | Hoje é a Constança com outra cor |
| **Domingos** | Golpe que erra, com a tenaz fechando no vazio | 0,50 s | Quem escapa não vê que escapou |
| **Domingos** | Chamado, batendo o martelo na tenaz | 0,80 s | O reforço usa o `alert`, que é de susto |
| **Todos da vila** | Andar de costas | – | Recuar com medo usa o andar de frente |
