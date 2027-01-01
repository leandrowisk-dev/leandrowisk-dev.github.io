# Jogo sem fim: Ondas, Tormento 1 a 3 e nível 30

**Em uma frase:** o jogador aguenta ondas cada vez mais duras no adro da Ermida para abrir Tormentos e ganhar peças melhores, enquanto os perigos que ele mesmo escolheu se somam contra ele.

Todos os números são de **primeira versão**. *(conta)* = calculado com os JSON de hoje; *(estimativa)* = palpite a medir; nada aqui foi medido no jogo. Onde este arquivo choca com `builds.md` 4.2, `revisao/eventos-diablo4.md` ou `revisao/d4/3-mundo-e-atividades.md`, vale este.

**Uma escada só.** O degrau das Ondas é a única coisa que sobe sem fim. Vencer degraus abre os Tormentos; o Tormento muda o resto do mundo. As cidades vencidas nunca voltam.

## 1. Ondas no adro

| Regra | Número | Porquê |
|---|---|---|
| Onde | Adro da **Ermida da Charneca** (192, 208) | Já existe, tem campas e velas, e o campo em volta dá por onde entrar. O mosteiro fica como casa sem luta |
| Quando abre | Ao tomar o vale (`vale_inteiro()`) | É a resposta ao "não há mais nada por fazer" |
| Como se entra | Tocar no meio do adro, ou **Jogar** em Missões e no Mapa, que leva até lá | Um toque a partir de qualquer lugar sem luta |
| Custo | Nenhum | Chave paga só acrescenta uma ida ao baú; o risco são os perigos |
| Partida | **5 ondas de 45 s + chefe** | 225 s + 4 escolhas de 8 s + chefe de 30 a 45 s = cerca de 5 min *(estimativa)* |
| Em cena | O teto do aparelho: 40, 24 ou 14. **Nunca** o `em_atividade` de 60 | Teto decidido. O prêmio é o mesmo nos três |
| Entrada deles | 6 a cada 1,6 s, a 12,5 m, cada grupo por outro lado | É a regra de `horda.json`; não se inventa outra |
| Limite do lugar | A mais de 22 m do centro aparece "Volte ao adro"; 5 s depois, conta como sair | Impede fugir correndo até o relógio acabar |
| Em volta | Postos a menos de 40 m dormem, o mato não chama e o regente não começa eventos | Uma coisa de cada vez, e o teto de vivos não estoura |

**A onda.** Aos 45 s param de entrar, e quem está de pé foge sem pagar. Corpos e lacaios ficam para a seguinte. Vence a onda quem está vivo no fim. Se todos caírem antes, entra logo o grupo seguinte: não há espera.

**Medido no passo 1 (piloto, nível 10, quatro árvores).** O 45 era palpite: caem **60 a 120 por onda**, porque a luta nunca para. Por isso mudou:

| O quê | Papel | Jogo | Porquê |
|---|---|---|---|
| Dano deles no degrau 1 | × 1 | **× 0,8** | Conta depois do teto do golpe. Com × 1 quase todos já batem no teto de 45% da vida, e o + 6% por degrau não se sentia até ao 11 |
| Fim de onda | nada | **vida cheia e +2 poções** | Cada onda começa do princípio, e o erro de uma não decide a seguinte |
| Poderes da elite | 2 | **1 até à onda 3**, 2 depois | A Brasa com outro poder na onda 2 era a queda mais comum |
| Arqueiras de pé | sem limite | **2** | Ficam atrás e sobram de cada grupo: juntavam-se e davam metade do dano |

| Onda | Receitas de `horda.json` | Em cena, até | Elites |
|---|---|---|---|
| 1 | `ceifa`, `matilha` | 18 | 0 |
| 2 | `feira`, `ceifa` | 22 | 1 |
| 3 | `milicia`, `matilha` | 26 | 1 |
| 4 | `romaria`, `milicia` | 32 | 2 |
| 5 | `milicia`, `feira`, `romaria` | 40 | 2 |
| Chefe | Um dos quatro, com 6 ajudantes | 8 | 0 |

- **Porquê:** cresce em gente e em tipos; as duas primeiras erguem o exército, as duas últimas cobram-no.
- Elites entram aos 10 e aos 25 s, nunca mais de 3 vivas. Cada uma devolve uma poção, como hoje.
- **Chefe:** Caseira, Estevão e Constança, Almotacé e Cravo ou Domingos, ao acaso e nunca o mesmo duas vezes seguidas. Vida × 2 (Caseira × 2,2; Almotacé e Cravo × 1,4 cada), porque sem isso cai em menos de 20 s. Na dupla têm de cair os dois. Não tem relógio.

**A escolha, no fim das ondas 1 a 4.** O jogo para e mostra 3 ofertas, que valem até o fim da partida, chefe incluído, e se somam. Uma é sempre de Almas, uma é sempre de ajuda e a terceira é qualquer uma. Oferta já escolhida não volta. Nenhuma dá dano: **o teto de dano fica intacto**.

| id | Nome | Ganha | Perigo |
|---|---|---|---|
| `procissao` | Procissão | Elite vale +2 Almas | +1 elite por onda |
| `chao_em_brasa` | Chão em brasa | +4 Almas por onda | Toda elite tem Brasas |
| `caminho_fechado` | Caminho fechado | +4 Almas por onda | Toda elite tem Paliçada |
| `matilha_solta` | Matilha solta | +5 Almas por onda | Um terço dos que entram são lobos, que não deixam corpo |
| `visita_do_chefe` | Visita do chefe | O chefe dá +18 Almas | O chefe vem com uma elite |
| `ferro_quente` | Ferro quente | Cada elite larga 2 Ferro | Elites com +30% de vida |
| `folego` | Fôlego | Enche as poções agora | Entram a cada 1,2 s em vez de 1,6 |
| `campas_abertas` | Campas abertas | 4 corpos no adro no começo de cada onda | +2 pessoas em cada entrada |
| `reza_alta` | Reza alta | Elite devolve 2 poções em vez de 1 | Uma Rezadeira em cada duas entradas |
| `mira_de_longe` | Mira de longe | A poção volta duas vezes mais depressa | Mais um atirador mira ao mesmo tempo |

Ajuda = `folego`, `campas_abertas`, `reza_alta`, `mira_de_longe`. O valor muda com a build: Matilha solta custa caro a quem vive de lacaios e quase nada a quem conjura.

**Moeda: Almas.** Só existem dentro da partida.

| De onde | Almas |
|---|---|
| Cada 15 quedas, 5 com teto 24 e 3 com teto 14 (até 5 por onda) | 1 |
| Onda vencida | 3 |
| Elite | 3 |
| Chefe | 15 |
| Degrau | +2 por degrau acima do 1, até +20, ao cair o chefe |

**Correção do passo 2:** as vitórias da tabela abaixo estão erradas para baixo. O piloto saía dos 22 m sem ler o aviso, e a partida contava como perdida. As Almas, as quedas e a experiência valem. A medida boa está em "Como sobe sem fim".

**Medido** *(piloto, nível 10, seis Raras de Poder 30, dano × 0,6, 4 árvores, 32 partidas)*. As de teto 40 correram com 2 Almas por onda e 50% da experiência; o jogo ficou com 3 e 60%, e a última coluna é essa conta.

| Ofertas | Venceu | Quedas por onda | Partida vencida | Almas de quem venceu | Experiência | Com os números finais |
|---|---|---|---|---|---|---|
| Só de ajuda | 3 de 8 | 58 a 156 | 256 a 260 s | 53 a 64 | 1.277 a 1.304 | 58 a 69 Almas, uns 1.530 a 1.570 |
| Só de Almas | 4 de 8 | 43 a 128 | 266 a 288 s | 81 a 93 | 1.312 a 1.382 | 86 a 98 Almas, uns 1.570 a 1.660 |

| Só de ajuda, teto 24 | 2 de 8 | 58 a 122 | 258 a 272 s | já com os finais | já com os finais | 63 a 69 Almas, 1.607 a 1.712 |
| Só de ajuda, teto 14 | 3 de 8 | 33 a 114 | 257 a 270 s | já com os finais | já com os finais | 65 a 72 Almas, 1.743 a 1.775 |

O alvo era 63 sem riscos e 90 a 110 com ofertas de Almas. O teto do aparelho não muda o que se ganha.

**Baús no fim.** Pode abrir vários. O que sobra vira 5 de ouro por Alma.

| Baú | Almas | Dá | Porquê |
|---|---|---|---|
| Ouro | 20 | 3 vezes o ouro de um evento (192 no Normal) | Trocar linha e comprar |
| Ferro | 20 | 12 Ferro | Uma peça de Poder 30 melhorada até o fim pede 21 |
| Peças | 35 | 2 peças: uma Rara no encaixe que ele escolher e outra Mágica ou melhor | Tapar um buraco certo |
| Lendário, um por partida, só vencendo | 60 (era 90) | 1 Lendária à escolha entre 3; ao menos uma melhora o que ele veste (regra abaixo) | Vencer sem riscos chega. A 90 só abriu em 1 de 24 partidas (passo 5). Dá uma a cada 17 min *(conta)* |

**A garantia do baú Lendário:** sorteia-se como sempre. Se nenhuma das três melhora a vestida no mesmo lugar, refaz-se uma, no lugar da peça de menos Poder onde ainda há o que melhorar. "Melhora" é a conta da seta "Melhor que a sua", e mais duas condições: não tirar um poder que trabalha, nem trocar o tipo de arma e o elemento dele. O Poder das peças não sobe. **Se todos os lugares já estão no máximo daquele degrau, fica o sorteio normal, e a folha não promete nada.** Vale para qualquer classe.

**Prêmio da luta:** nas Ondas, cada queda dá 60% da experiência (o papel dizia 40%) e nada de ouro ou peça no chão. *Porquê:* assim a partida vencida rende uns 1.600 de experiência no Normal, perto do que o vale rende no mesmo tempo *(conta sobre a medida)*. No máximo 60 quedas por onda pagam experiência.

**Cair, sair ou fechar o jogo:** a partida acaba, guarda **3/4 das Almas** e abre os baús, menos o Lendário. Não perde experiência, peças nem degrau, e não conta para a oferta de baixar a dificuldade. **Outra vez** recomeça em menos de 2 s, com poções cheias e os lacaios que tinha ao entrar.

**Como sobe sem fim.** Vencer o degrau *d* abre o *d* + 1. Pode jogar qualquer degrau aberto.

**Quem vence com folga salta degraus.** Só conta no degrau mais alto que ele tem aberto. O relógio é o da luta com o chefe.

| Chefe cai em | Abre |
|---|---|
| até 30 s | 3 degraus |
| até 60 s | 2 |
| mais | 1 |

A entrada diz a regra numa linha, e os baús dizem o que aconteceu: "Chefe em 24 s: abriu 3 degraus". Degrau saltado conta como vencido, também para abrir os Tormentos.

| Por degrau | Conta | Porquê |
|---|---|---|
| Vida deles | × 1,12 ^ (d − 1) | Acompanha o que o herói cresce até o degrau 11 |
| Dano no herói e nos lacaios | × 1,06 ^ (d − 1) | Metade da vida: a parede é matar a tempo, não morrer de um golpe |
| Teto de um golpe | O da faixa; do 11 em diante, +1 ponto por degrau, até 80% | Sem isto, o dano deixaria de subir |

| Degraus | Paga como | Nível previsto | Vencer abre |
|---|---|---|---|
| 1 a 3 | Normal | 10 | o 3 abre Tormento 1 |
| 4 a 6 | Tormento 1 | 14 | o 6 abre Tormento 2 |
| 7 a 10 | Tormento 2 | 20 | o 10 abre Tormento 3 |
| 11 em diante | Tormento 3 | 26 | recorde |

**Medido no passo 2** *(piloto, quatro árvores, ofertas ao acaso; nível 10 até ao degrau 10, nível 12 depois)*:

| Degrau | Nível | Venceu | Chefe |
|---|---|---|---|
| 1 | 10 | 22 de 22 | 16 a 66 s |
| 6 | 10 | 8 de 8 | 32 a 158 s |
| 10 | 10 | 7 de 8 | 64 a 110 s |
| 14 | 12 | 2 de 8 | 46 a 115 s |
| 20 | 12 | 0 de 8 | |
| 29 | 12 | 0 de 8 | |

Nas do degrau 6 os chefes ainda tinham todos vida × 2; nas outras a Caseira tinha × 2,6 ou × 2. Estas correram com dano × 0,6.

**Medido com dano × 0,8** *(piloto, nível 10, quatro árvores, ofertas ao acaso)*:

| O quê | Resultado |
|---|---|
| Degrau 1 | venceu 8 de 8; chefe em 28 a 62 s. Depois dos cortes do passo 3: 7 de 8, 20 a 58 s |
| Degrau 10 | venceu 4 de 8; chefe em 74 a 107 s, 89 em média. Antes de baixar a vida de Estêvão (2 → 1,65) e do Almotacé (1,4 → 1,1): 105 em média. Depois dos cortes do passo 3: 4 de 8, 54 a 89 s, 75 em média |
| Só o chefe do degrau 10, 24 lutas | Caseira 30 a 53 s, Domingos 52 a 81, Almotacé e Cravo 51 a 93, Estêvão 74 a 98; 68 em média |
| Subir sempre ao mais alto, a partir do 1 | três árvores em quatro abriram o 8 em 4 partidas, contando uma queda; a "aguenta" caiu duas vezes e abriu o 7 em 5 |

A parede de quem acaba o vale fica entre os degraus 8 e 14. O alvo pedido era vencer o degrau 1 em 60% das partidas: o piloto vence quase todas. Para chegar aos 60% o dano teria de passar de × 1,3 (10 vitórias em 11), e aí todo golpe forte bate no teto. Fica × 0,8, e quem acha fácil salta degraus.

- O degrau manda sozinho: a dificuldade do mundo não o multiplica. **Exceção:** o Fácil alivia vida e dano nos degraus 1 a 3, e a poção segue sempre a dificuldade escolhida.
- *(conta, dano do meio em 24)* Um inimigo comum pede 0,28 s de dano no degrau 1, 0,32 no 11, 0,71 no 20 e 1,25 no 25. A parede de uma build do meio no nível 30 deve ficar entre os degraus 20 e 25.

## 2. Tormento 1 a 3

Escolhe-se onde hoje se escolhe a dificuldade, fora de luta de chefe. São três linhas novas em `dificuldade.json`, com `pede: {"degrau": 3 | 6 | 10}`. Muda-se quando quiser, para cima ou para baixo.

| Campo | Difícil, hoje | T1 | T2 | T3 | Porquê |
|---|---|---|---|---|---|
| `vida_deles` | 1,4 | 1,6 | 2,2 | 3,0 | Um comum pede sempre cerca de 0,3 s de dano no nível previsto |
| `dano_deles` | 1,3 | 1,35 | 1,55 | 1,75 | O 1,1 do papel bateria menos que o Difícil |
| `dano_em_lacaio` | 1,3 | 1,2 | 1,45 | 1,75 | Cresce com a vida do lacaio, que ganha 7% por nível |
| `teto_do_golpe_pct` | 55 | 50 | 50 | 50 | Dois golpes derrubam, nunca um |
| `nivel_previsto` (novo) | não tem | 14 | 20 | 26 | Hoje o teto é feito para o nível 6 e anularia o dano |
| `experiencia` | 1,25 | 1,4 | 1,7 | 2,0 | Paga o tempo a mais |
| `ouro` | 1,25 | 1,4 | 1,6 | 1,8 | Melhorar peça de Poder maior custa mais |
| Poder máximo | 30 | 40 | 45 | 50 | Sobra o 60 para depois. Vale em queda, prêmio, loja e melhoria |
| Raro / Lendário por sorte | 10% / 2% | 14% / 3% | 16% / 4% | 18% / 5% | O Lendário certo vem do baú, não da sorte. A 2,5/3/3,5% o campo do T2 dava 0,75 por hora |
| `gente_no_campo` | 1 | 1,25 | 1,4 | 1,55 | Mais gente, não mais força: os bandos, quem vem atrás e a horda do mato. Até 40 vivos; quem não cabe entra quando o bando cai a metade |

`espera_da_investida` 0,5, `atacantes_a_mais` 0, poção como no Difícil. No bando do campo, os poderes de elite continuam em 2.

*(conta, sem peças, vale já tomado)* Golpes que derrubam no nível previsto, e golpes de um cepo que um lacaio aguenta:

| | Normal | Difícil | T1 | T2 | T3 |
|---|---|---|---|---|---|
| Vida de um cepo | 101 | 141 | 161 | 222 | 302 |
| Golpe de um cepo no herói | 58 | 71 | 89 | 107 | 125 |
| Golpes para derrubar o herói | 2,2 | 1,8 | 2,0 | 2,0 | 2,0 |
| Golpes de cepo que o lacaio aguenta | 1,9 | 1,5 | 2,2 | 2,3 | 2,2 |

- **Teto de dano:** o Tormento só mexe neles e no Poder, e nenhuma linha nova multiplica dano. O simulador já mede o nível 20 com Poder 50 e o 30 com Poder 60, e ali a pior combinação ficou dentro de 150% do meio. O jogo fica abaixo disso.
- **Teto do Poder:** vale o maior Tormento **aberto** para melhorar no Ferreiro, e o que está **ligado** para o que cai. Nas Ondas vale a faixa do degrau. Voltar ao Normal não estraga peça nenhuma.
- **Poder que cai:** nos 10 abaixo do teto, como hoje, mas em Tormento nunca abaixo de 30.
- **Borda:** duas quedas no mesmo lugar oferecem o Tormento de baixo; do T1, o Difícil.

## 3. Nível 12 até 30

**A curva fica como está:** 45 × nível ^ 1,5. Só sai o corte no 12.

| Trecho | Experiência *(conta)* | Onde | Luta *(estimativa)* |
|---|---|---|---|
| 8 a 12 | 5,3 mil | Fim do vale, degraus 1 a 3 | 25 min |
| 12 a 18 | 15,0 mil | T1, degraus 4 a 6 | 45 min |
| 18 a 24 | 25,1 mil | T2, degraus 7 a 10 | 65 min |
| 24 a 30 | 36,9 mil | T3, degraus 11 e mais | 80 min |

Cerca de **3 h 35 de luta, perto de 5 h com telas e caminho**, a 230 de experiência por minuto antes do multiplicador.

**Cada nível dá** o que já dá: 1 ponto, +6 de vida, +6% de dano, +7% de vida e +6% de dano de lacaio, poções cheias e +1 no atributo principal a cada 2 níveis. Não há lacaio novo: o limite fica em 7.

**Os pontos chegam para tudo? Não, e é o que se quer** *(conta)*:

| | Pontos |
|---|---|
| Nível 12 | 14 |
| Nível 30 (29 + 3 extras) | **32** |
| Uma build completa | 53 |
| Tudo o que a árvore deixa gastar (13 habilidades, 91 escolhas, uma por ramo) | 101 |

- No 30 ele tem 60% de uma build completa: cada ponto continua a ser escolha, e trocar é grátis fora da luta.
- **Ponto fraco:** a árvore abre tudo até o nível 11. Do 12 ao 30 o nível engorda, não estreia nada. As novidades desse trecho são os Tormentos, a 5ª e a 6ª peça Lendária e os degraus. Mais pontos quebrariam o teto simulado: não dar.
- **Depois do 30:** 10 de experiência viram 1 de ouro. Níveis de mestre ficam fora desta etapa.

## 4. O laço

| Tempo | O que faz | O que ganha |
|---|---|---|
| **10 minutos** | Uma partida de Ondas, os baús, trocar peça ou ponto, começar outra | 60 a 110 Almas, um degrau, 1 a 3 peças boas; um nível por partida no começo |
| **1 hora** | 5 a 7 partidas com a Maré e o campo do vale pelo meio | 3 a 5 degraus, um Tormento, 4 a 6 níveis no começo, 3 a 5 Lendárias |
| **1 semana** (meia hora por dia, umas 3 h 30) | Subir ao T2 ou T3, montar uma segunda build, buscar a parede | Nível 24 ou mais, os 23 poderes Lendários quase todos, recorde próprio |

**Para nunca ficar sem o que fazer:** Missões mostra sempre três metas, tiradas do que já existe: o próximo degrau, o próximo Tormento (ou o recorde) e um poder Lendário que falta no Livro. Sem relógio, sem prazo e sem castigo por faltar.

## 5. Save: versão 13

| Campo novo | Onde | Vale ao migrar |
|---|---|---|
| `ondas.degrau_aberto` | herói | 1 |
| `ondas.partida` = `{degrau, onda, almas}` ou `{}`; depois de acabar leva também `{baus, venceu, abertos}` | herói | `{}` |
| `ondas.apresentado` | herói | `false` |
| `ondas.ultimo_chefe` | herói | `""` |
| `recordes.ondas_degrau`, `recordes.ondas_almas` | herói (`recordes` já existe) | 0 |
| `tormento_aberto` | herói | 0 |

- **`_de_12_para_13`** só acrescenta. Nível, pontos, peças, ouro e cidades ficam iguais. Quem está no 12 começa o 13 com experiência 0, porque o jogo já a zerava no topo.
- Vale já tomado: as Ondas aparecem abertas, com a apresentação uma vez.
- `ondas.partida` é gravada no fim de cada onda. Ao abrir o jogo com ela preenchida, paga como quem caiu e mostra os baús. Só se apaga **depois** de o prêmio entrar.
- Dificuldade gravada que não esteja aberta cai no Difícil.
- Acrescentar os campos a `TIPOS_DO_HEROI` e, já agora, `armas_vistas`, que é gravado e falta lá.

## 6. Telas

| Tela | Reaproveita | Mostra |
|---|---|---|
| **Entrada das Ondas** | Folha de `tela_das_missoes.gd` | Degrau com − e +, o que ele paga, o que vencer abre, recorde, **Jogar** |
| **Medidor** | `medidor_do_evento.gd` | "Onda 3 de 5", segundos, Almas e os ícones das ofertas em vigor |
| **Escolha** | `escolha.gd` | 3 cartões: nome, o que ganha em verde, o perigo em brasa. Espera de 0,5 s contra toque sem querer |
| **Baús** | `escolha.gd`, 4 cartões | Almas que restam, preço, o que dá, **Acabar** e **Outra vez** |
| **Missões** | A mesma | Folha fixa das Ondas e as três metas. Sai a frase "Não há mais nada por fazer. O vale é seu." |
| **Mapa** | O mesmo | Marca das Ondas na Ermida, com o degrau; tocar abre a entrada |
| **Dificuldade** | Os três seletores de hoje | Só as abertas, mais a próxima trancada: "Vença o degrau 3 das Ondas" |
| **Vale tomado** | `_vencer`, em `principal.gd` | Um recado: "As campas da Ermida se abriram", com **Ir** |

Nenhum botão novo durante a luta.

## 7. Ordem de construção

Conteúdo e números nascem em `livro/dados/comum/jogo/` (`ondas.json` novo, `tormento.json` corrigido) e são copiados. A regra das Ondas é uma classe nova que herda de `Atividade`.

**Passo 1. Uma partida inteira de Ondas.** Degrau 1, as 5 ondas, 6 ofertas (`procissao`, `chao_em_brasa`, `matilha_solta`, `visita_do_chefe`, `folego`, `campas_abertas`), Domingos no fim, os 4 baús, cair e recomeçar, save 13. O nível ainda para no 12.
*É a fatia mais divertida: a horda mais a escolha.*
- As 5 ondas duram 45 s cada e nunca há mais de 40 de pé, nem mais que o teto do aparelho.
- Nenhum programa é montado durante a luta e a cena não passa de 150 desenhos.
- Duas ofertas somam-se e valem no chefe; nenhuma se repete na partida.
- Cair dá 3/4 das Almas (era metade), não tira peça nem experiência, e **Outra vez** entrega o controle em menos de 2 s.
- Fechar o jogo na onda 3 e reabrir paga uma vez só.
- Saves das versões 2 a 12 que estão em `testes/` abrem sem perder nada.

**Passo 2. Degraus sem fim.** Escolha de degrau, contas de vida e dano, recorde, as 10 ofertas, os 4 chefes, marca no Mapa e folha em Missões. Todos ainda pagam como Normal. **Feito.** No Mapa, tocar na marca abre o cartão das Ondas e o lacre **Jogar** abre a entrada: a Ermida ainda tem as velas dela para fazer.
- Vencer o degrau 1 abre o 2; cair não abre.
- Os degraus 1, 10, 25 e 60 dão a vida da conta, sem erro nem número negativo.
- Cada chefe luta fora da cidade dele, chama gente e acaba a partida ao cair.
- O piloto perde antes do degrau 30 com qualquer das quatro árvores.

**Passo 3. Nível 30.** Troca `maximo_fatia_2` por `maximo` em `heroi.gd`, no livro e em `copiar_do_livro.py`; experiência a mais vira ouro. **Feito.** O teto e os 10 por 1 estão em `rpg.json`, `nivel`.
- Um herói no 12 com 0 chega ao 13 com 1.871 de experiência e ganha 1 ponto.
- No nível 30 tem 32 pontos, 7 lacaios, e a experiência vira ouro.
- `livre.py 20 30` passa, com a pior combinação até 150%. **Não passava:** quatro iam além (Num só 155% no 20 e 156% no 30, Em 40 151%, Aguentar 150%). Agora a pior é 146% nos dois níveis e 147% nos quatro que se medem; com o dobro das buscas, 149%. Cada corte de um lado fazia a busca achar outra combinação, por isso são muitos e pequenos:

| O que passava | O que a fazia | Corte |
|---|---|---|
| Num só | **Procissão** com tudo o que faz um alvo levar mais, e lacaios depressa | Procissão: lacaios +12 → **+8%**. Abre a guarda: 3 → **2 s**. Marca o alvo: 30 → **20%**. Fica cravada: 30 → **20%**. Primeiro golpe pesado: 2,5 → **2,2 vezes**. Mortos apressados: 38 → **33%**. Mortos em brasa: 55 → **50%**. Cilício do Avesso\*: a cada 2 → **4 s**. Elo solto\*: 30 a 45 → **18 a 27%** |
| Em 40 | **Pira**, Estalar e Estilhaço com Estouro em cadeia | Estouro em cadeia: 40 a 60 → **30 a 45%**. Mais forte no centro: 30 → **25%**. Mais larga: 1,35 → **1,2 vezes**. Três em leque: 52 → **50%**. Vai e volta: 12 → **10%** |
| Os dois | Olho de copista em cinco das seis piores | Olho de copista: 5 a 8 → **3 a 5%** |
| Aguentar | **Procissão e Mão Fria** com Corda cortada | Corda cortada\*: 1 a 1,5 → **0,7 a 1 s** |

\* ainda não está no jogo.

**Passo 4. Tormento 1 a 3.** Linhas de dificuldade, abertura por degrau, seletores com filtro, `nivel_previsto`, Poder e raridade por linha, Ferreiro e loja com o teto certo, degraus a pagar pela faixa. **Feito**, com os números da secção 2. Abre-se da entrada das Ondas, de Missões, das Opções e do aviso, que vem uma vez por Tormento.
- Dificuldade fechada não se liga pela tela nem por um save alterado.
- T3 não larga peça acima de 50 nem abaixo de 30; o Normal continua em 30.
- Um herói com a vida prevista e sem armadura não cai de um golpe só.
- Mudar de Tormento não devolve nenhuma cidade.
- Em 20 min de T1, T2 e T3 no nível previsto, o piloto cai entre 1 e 4 vezes e os lacaios fazem ao menos metade da parte do dano que faziam no Normal.

**Medido no passo 4, já com os bandos maiores.** Dois modos: só o campo, 20 min, quatro árvores, no nível previsto, com o Poder 5 abaixo do teto e até 40 vivos; e uma carreira do 13 ao 30 (uma partida das Ondas, 5 min de campo no maior Tormento aberto, e outra vez; 1 min de telas por partida). As medidas anteriores do campo foram feitas com 24 vivos, o número com que o jogo começa, e não com 40.

| Só campo | Normal | T1 | T2 | T3 |
|---|---|---|---|---|
| Quedas em 20 min (T2 e T3: oito corridas) | 0 | **0** | **0,25** | **0,75** |
| O mesmo, antes (24 vivos, bandos de sempre) | | 0,25 | 0,5 | 0,75 |
| Experiência por minuto | 144 | 185 | 229 | 263 |
| O mesmo, antes | | 184 | 220 | 232 |
| Lendárias por hora, a 3/4/5% (quatro corridas) | 0,8 | 3,0 | 2,3 | 3,8 |

- **As quedas não cumprem a meta de 1 a 4.** Mais gente não chegou: das oito corridas em T3 só caiu a árvore que queima (2 e 4 vezes); em T2, a mesma, 2 vezes numa e nenhuma na outra. O dano não foi mexido, por ordem. Antes, tentado e desfeito: dano até 2,4, teto do golpe 55, mais um atacante, uma elite em cada dois bandos.
- **Vivos:** no campo nunca mais de 40. Num evento chegou a 46: ali o limite já era 60 (`horda.json`, `em_atividade`).
- **Parte dos lacaios no dano:** cumpre. Fica quase igual à do Normal em cada árvore.
- **Carreira do 13 ao 30:** 3 h 35 (estoura) e 3 h 32 (queima); com o 8 ao 13 *(conta)*, cerca de 4 h. A terceira árvore não foi corrida outra vez. Quedas em 20 min de campo: 0 em T1, 1,0 em T2, 0,9 em T3. Experiência por minuto nas Ondas 577, mais do dobro do campo.
- **Lendárias na carreira:** 29 em 7 h 07, **4,1 por hora** (3,3 e 4,8), dentro das 3 a 5 da secção 4. Antes, a 2,5/3/3,5%, eram 2,5.
- **Memória de vídeo, teto 155 MB: cumpre nas três telas do robô**, com a nitidez travada. O pior é a folha do herói no computador, 154,0; a pior luta é Pedralva com 40 em T3, 152,0. Com o dobro dos pontos (1688x780, como num celular de ecrã denso) **não cumpre**: 142 a 175, o pior na mesma luta. Falta medir num celular de verdade.

**Passo 5. O que puxa de volta.** As três metas em Missões, o recado do vale tomado e o acerto dos números com o que os passos 1 a 4 mediram.
- Missões nunca está vazia, com qualquer save.
- Uma hora de piloto depois do vale dá uma peça que melhora a dele a cada 15 min ou menos.
- **O teste que manda (falta):** o usuário joga três partidas seguidas por vontade. Se não jogar, volta-se à luta e às ofertas, não ao prêmio.

**Passo 5, feito, menos uma meta que não cumpre:**
- **Missões:** sempre três metas, com qualquer save. Cumprida uma, entra a seguinte, e um aviso curto espera pelo fim da luta. "Não há mais nada por fazer" saiu; tomar o vale leva às Ondas. Sem relógio, prazo nem castigo.
- **Uma hora depois do vale** *(piloto, quatro árvores, uma corrida cada, nível 10 com seis Raras de Poder 30; conta só a peça achada, não a comprada nem a melhorada no Ferreiro)*: **não cumpria** os 15 min.
- **Porquê:** o baú Lendário traz peça melhor em 68 a 100 de cada 100, a Rara do baú Peças em 0 a 48 e o que cai no campo em 1 a 7. Mas custava 90, e quem venceu saiu com 54 a 91. Por isso passou a 60. Dano e dificuldade ficaram como estavam.

| Árvore | Peças melhores, a 90 | Maior espera, a 90 | Maior espera, a 60 *(conta)* |
|---|---|---|---|
| manda | 4 | 37 min | 21 min |
| estoura | 0 | 63 min | 30 min |
| queima | 1 | 38 min | 34 min |
| aguenta | 1 | 50 min | 23 min |

- Esta conta supunha que cada Lendária serve. **Jogada, não se confirma:** ver a seguir.

**A hora jogada com o Lendário a 60, e o baú Peças a três preços** *(piloto, quatro árvores, duas corridas de uma hora cada; maior espera em minutos, contando a que a hora corta no fim)*:

| Árvore | Peças a 35 (fica) | a 20 | a 10 |
|---|---|---|---|
| manda | 27 e 37 | 54 e 22 | 22 e 30 |
| estoura | 17 e 22 | 35 e 23 | 21 e 20 |
| queima | 23 e 46 | 23 e 21 | 63 e 34 |
| aguenta | 63 e 19 | 46 e 23 | 43 e 36 |
| **Média** | **32** | **31** | **34** |
| Corridas até 15 min | 0 de 8 | 0 de 8 | 0 de 8 |
| Lendárias por hora | 5,0 | 3,9 | 4,4 |

- **A meta continua por cumprir, e o preço do baú Peças não a resolve: ficou a 35.** Entre os três preços a diferença é acaso; a mesma árvore varia mais de uma corrida para a outra.
- **Porquê:** quem cai sai com 8 a 30 Brasas. A 20 abre às vezes uma Rara, a 10 quase sempre, mas a Rara só melhora em 0 a 48 de cada 100. A 10 seriam umas 10 Raras por hora.
- **Dar mais Brasas a quem cai também não** *(só conta, sobre as partidas do passo 5)*: a guardar tudo em vez de metade, a maior espera média desce 0 a 2 min.
- **Onde está a espera:** com Peças a 35, 9 dos 31 baús Lendários abertos não trouxeram peça melhor, e 7 das 11 esperas de mais de 15 min têm um desses baús no meio. Outras 7 têm uma derrota (há esperas com os dois).
- Daqui saiu a garantia do baú Lendário, medida a seguir.

**Com a garantia** *(as mesmas oito corridas; meta nova: espera média até 20 min, pior até 35)*. "Fechada" acaba numa peça melhor. "Final" é o trecho que a hora corta: a espera verdadeira é esse número ou mais.

| Minutos | Sem garantia, metade | Com garantia, metade | **Com garantia, 3/4 (fica)** |
|---|---|---|---|
| Maior espera fechada, média das corridas | 15,5 | 17,0 | **16,7** |
| Maior espera fechada, pior corrida | 23 | 24 | **24** |
| Trecho final, média | 28 | 20 | **20** |
| Trecho final, pior | 63 | 46 | **46** |
| Pela seta das telas: fechada, média e pior | não medida | 14 e 21 | **14 e 21** |
| Pela seta das telas: final, pior | não medida | 10 | **11** |
| Lendárias por hora | 5,0 | 5,0 | **5,2** |

- **Nas esperas fechadas a meta cumpre-se, mas já se cumpria sem a garantia.** O que ela corrigiu foi o pior trecho final: a árvore que aguenta passou 63 min sem peça melhor e agora espera 24.
- **Falta:** dois trechos finais passam de 35 (queima 46, manda 37). São de quem cai duas vezes seguidas no degrau 8, e sem vencer não há baú Lendário. A nota do piloto é mais exigente do que a seta: pede 1% e conta poderes e arma. Pela seta nenhum trecho passa de 21.
- **3/4 das Brasas a quem cai:** ficam, porque não houve inflação (5,2, teto 5,5). Nas esperas quase não se nota; é gentileza, não remédio.
- A garantia só pela seta quase não mudava as corridas: a peça "melhor" levava-lhe um poder ou trocava a arma. Por isso as duas condições a mais.
- As Lendárias por hora estão no limite de cima (5,2 em oito corridas): não baixar mais o baú Lendário.
- Repetir: `testes/medir_tormento.tscn -- --carreira=30 --horas=1 [--sementes=0-1] [--pecas=20] [--caiu=0.5]` e, sem luta, `testes/medir_baus.tscn`.

**Fora desta etapa:** chave de entrada, masmorra, níveis de mestre, anéis e amuletos, joias, linha maior, 5ª melhoria com material próprio, Tormento 4 a 6, chefes e criaturas novos. Nada aqui espera por encomenda.

## 8. Riscos e o que está por provar

| Risco | Como se vê | O que se faz |
|---|---|---|
| 45 quedas por onda era palpite | **Medido:** 43 a 156 | Feito: 60% e "1 a cada 15" |
| Aparelho com teto 24 ou 14 mata menos e ganha menos | **Medido:** 58 a 69, 63 a 69 e 65 a 72 Almas | Feito: 1 a cada 15, 5 e 3 |
| A Ermida com 40 em cena pode passar de 150 desenhos ou de 250 mil triângulos | **Medido:** 80 a 87 desenhos e 146 a 167 mil triângulos com 40; pico do roteiro 120 e 172 mil; vídeo 130 a 138 MB | Nada a tirar |
| A capela fecha o lado norte; gente presa atrás dela | **Medido:** a capela não prende ninguém. Quem parava empurrava uma paliçada de frente, ou tinha gente à frente | Feito: contornam a paliçada, e quem não sai do lugar em 2 s dá a vez. O pior caso desceu de 6,0 para 4,6 s |
| Chefes foram feitos para a praça deles; o pedido de ajuda passa por `conquista.gd` | **Provado:** os quatro chegam-se, acertam, pedem ajuda e acabam a partida | Ficam os quatro |
| Do nível 12 ao 30 nada estreia | O usuário diz que subir não muda nada | A próxima etapa são os níveis de mestre, não mais pontos |
| Dois golpes derrubam em todo Tormento: pode cansar | Mortes por elite no piloto (hoje é quem mais mata) | Baixar o teto do golpe para 45 |
| Uma Lendária a cada 17 min pode encher as 6 peças em 2 h | **Medido** com o baú a 60: 5,2 Lendárias por hora no piloto, uma a cada 12 min | Baú Lendário a 70 |
| Varinha e Besta estão a ser equilibradas noutro ramo | Refazer as contas depois da junção | Só contas; nada aqui depende delas |
