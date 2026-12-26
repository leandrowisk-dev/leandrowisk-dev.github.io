# Diablo 4, parte 2: itens e poder

Estudo de 26/12/2026. Vale o jogo de hoje: **versão 3.3, temporada 16**. "Era assim" aparece quando a mudança ensina.

**Como ler.** Link = texto oficial da Blizzard. **[EA]** = nosso estudo anterior, [`diablo4-itens-mundo.md`](../diablo4-itens-mundo.md), que tem o link de cada número. **(geral)** = conhecimento geral, sem página lida. **(resumo)** = só o resumo de uma busca, fraco. **(conta)** = conta minha. **(proposta)** = número para testar, ainda não medido. VoH e LoH = expansões pagas de 2024 e 2026. "Hoje" no Vilar foi lido no código e nos dados; nada foi jogado.

---

## O que aprendemos em 10 linhas

1. **Item, árvore e Paragon são uma máquina só.** A árvore escolhe o que se faz, o poder do item muda como funciona, as linhas aumentam, o Paragon multiplica. Nenhum fecha a build sozinho.
2. **A queda é uma pergunta: "será a minha?"** Só emociona se for rara, se se distinguir de longe e se o jogador já souber o que procura.
3. **Lendário demais mata o Lendário.** Em três anos a Blizzard cortou o que cai e deu sinal próprio (som, ícone, luz) só ao que é especial.
4. **Queda ruim nunca é inútil:** vira material, e o poder fica guardado no códice para sempre, no melhor valor já achado.
5. **O poder vem em degraus, não em rampa.** Cada dificuldade abre um degrau de peça e dá motivo para olhar de novo os mesmos encaixes.
6. **Caça-se com endereço.** Cada chefe tem a sua lista e cada atividade dá algo que as outras não dão.
7. **A sorte traz a peça; o trabalho termina.** Têmpera, encantar, aspecto e aprimorar consertam uma peça quase boa. O sorteio que estragava a peça irritou e saiu.
8. **Sempre há duas barras subindo:** uma que depende de sorte (peças) e outra que sobe sempre (Paragon, glifos). Noite sem queda também rende.
9. **Depois de 100 horas segura quem tem vários fins:** peça com mais linhas maiores, glifo, degrau mais fundo, outra build, outra classe, temporada nova.
10. **Cada sistema entra sozinho, no seu nível, e o que complica fica para o fim.** O D4 viveu quase três anos sem conjuntos, Cubo e filtro: não são a base.

---

## O que está errado no nosso jogo, por ordem de gravidade

| # | Problema | Prova | Correção | Peso |
|---|---|---|---|---|
| 1 | **A caça acaba em 13 minutos.** O Poder da peça chega ao teto (30) com a 3ª cidade. Daí em diante, conta-se 15 peças úteis na 1ª hora, 2 na 3ª e menos de 1 na 6ª (conta, sem loja nem prêmio) | `pecas.json`: teto 10, 20, 25, 30; nível para no 12; Tormento só no papel | Abrir **Tormento 1 a 3 junto com a atividade sem fim**, cada um com o seu degrau de Poder, e o nível até 30 | Essencial |
| 2 | **A queda não se sente.** O mesmo som baixinho para Comum e Lendário. Sem luz que suba, sem marca no mapa. Lendário por sorte: 1 a cada 23 min no vale, 1 a cada 44 depois (conta) | `sons_do_jogo.gd`: "peca" a −8 dB para tudo; `despojos.gd`: só um losango no chão | Quatro degraus de som e luz, garantia em elite com nome e chefe, e proteção contra azar (seção "A emoção da queda") | Essencial |
| 3 | **Tudo o que se conta por abate quebra com a horda.** De 19 para uns 60 abates por minuto: cerca de 5 peças/min, com só 6 lugares no chão; experiência e ouro triplicam | `rpg.json`: 6% e 35%; `despojos.gd`: 6 peças | Refazer junto com a horda: **menos peças, melhores**; apanhar sozinho; resto vira Ferro | Essencial |
| 4 | **As linhas não montam build.** Quase todas são "+ um pouco de dano". Nenhuma dá grau de habilidade; nenhuma pode sair especial | `pecas.json`: 23 linhas, faixa estreita | Linha **"+1 grau em [habilidade]"** e **linha maior** (×1,5, com sinal próprio) | Essencial |
| 5 | **Não há caça com endereço.** Chefe dá o mesmo que um elite qualquer; nenhuma Única; nada para escolher | Listas por chefe existem só em `builds.md` 4.4 | Lista de poderes por chefe; tipo de peça à escolha na atividade sem fim; Únicas depois | Essencial |
| 6 | **Não há segunda barra.** Sem Paragon nem glifo, noite sem queda é noite perdida. O "Nível de mestre" do papel acaba em ~9 h, ou ~3 h com a horda (conta) | `builds.md` 4.5: 50 pontos | Manter as páginas, somar **um selo por página que sobe só na atividade sem fim**, e refazer o custo | Importante |
| 7 | **A dificuldade não melhora a queda.** Difícil dá 25% a mais de experiência e ouro, e só | `dificuldade.json` | Cada Tormento muda **o que** cai, não só quanto | Importante |
| 8 | **O ouro perde o uso** depois de ~3 h | `livro/ouro-e-mosteiro.md` | Os degraus de Poder resolvem quase tudo: peça nova, preço novo. Apostas depois | Importante |
| 9 | **O jogador não vê a coleção nem o que falta** | O Livro de poderes guarda, mas nada diz "este cai ali" | No Livro, cada poder que falta mostra **onde procurar** | Importante |
| 10 | **Joias só no papel.** Seis encaixes é pouco para misturar | `joias.md`, etapa 3 | Anéis e amuleto junto com o Tormento 1 | Importante |

**O que já está certo e não se mexe:** poder que muda a regra; desmanchar guarda no Livro; Gravar em Rara; prêmio de cidade 1 de 3; trocar a árvore de graça; Trocar linha mostrando opções; só duas moedas; trancar peça; bônus de 3 peças. É a mesma forma a que o D4 chegou depois de errar.

---

## A roda

```
   matar  ->  cai peça  ->  serve? --sim-->  vestir  ->  consertar o que falta
     ^                        |                            (têmpera, encantar,
     |                       não                            aspecto, aprimorar)
     |                        v                                   ^    |
     |              desmanchar: material + poder no códice -------+    |
     |                                                                 v
  dificuldade maior  <-------------------------------------  mais forte
     |                                                                 ^
     +--> peças melhores                                               |
     +--> experiência --> nível --> árvore; depois --> Paragon --------+
     +--> Fosso --> glifos --------------------------------------------+
```

- **Cada seta dá motivo para a seguinte.** Tirar uma deixa um sistema solto.
- **A nossa roda para em dois lugares:** "dificuldade maior" não existe acima do vale, e a volta de baixo (Paragon e glifos) não existe.

---

## A emoção da queda

### O que o D4 fez
| Quando | O que mudou | Lição |
|---|---|---|
| 2019 | "Não é Diablo sem toneladas de itens" ([anúncio][feat]) | Ponto de partida |
| 2020 | "O Diablo é o jogo que você continua jogando dentro da cabeça", pensando no que pode cair para a build ([jun. 2020][q20j]) | A emoção começa **antes** da queda: é preciso desejar algo |
| 2021 | Ver um Lendário cair é empolgante, mas reagir ao golpe do monstro importa mais ([dez. 2021][q21]) | O perigo ganha da recompensa, na luz e no som |
| 2023 | Jogadores pediram menos Lendários: o som perdeu a graça de tão repetido ([fórum oficial][forum], resumo) | Repetir gasta |
| Mai. 2024 | **Muito menos itens**, linhas mais fortes; afixo maior com **som e ícone próprios**, no chão e na bolsa ([temporada 4][s4]) | Menos quantidade, mais sinal |
| Ago. 2024 | Mítico cai com **feixe de luz próprio** ([temporada 5][s5]) | O topo tem luz só dele |
| Out. 2024 | O som do Mítico **passa por cima dos outros**; no Tormento, o que não é Lendário nem Único vira material sozinho ([notas 2.0][p20]) | O momento não pode ser abafado |
| Abr. 2026 | Amuleto de conjunto ganhou som de Único e ícone no minimapa porque passava despercebido ([notas 3.0][p30]) | Se ninguém nota, não caiu |
| Set. 2026 | Versões menores dos Míticos famosos foram retiradas: "baratearam o valor" ([temporada 15][s15]) | O topo precisa continuar topo |

### Sinais por raridade
| O que cai | D4 hoje | Vilar hoje | Proposta |
|---|---|---|---|
| Comum | Branco, quase mudo (geral) | Losango e som "peca" | Sem som. Depois do vale vira Ferro sozinho |
| Mágico | Azul, discreto (geral) | O mesmo som | Estalo bem baixo |
| Raro | Amarelo (geral) | O mesmo som | O som de hoje |
| **Lendário** | Laranja, feixe e som forte, ícone no minimapa (geral) | O mesmo som, três pontinhos | **Sino grave próprio, feixe laranja fino de uns 4 m, ponto no minimapa até apanhar** |
| **Linha maior** | Som e ícone próprios ([temporada 4][s4]) | Não existe | Uma estrela sobre a peça e um segundo toque no som |
| **Única** | Cor dourada (geral); som próprio ([notas 3.0][p30]) | Não existe | Feixe dourado, som só dela, nome na tela por 2 s |

Ordem quando tudo soa junto **(proposta)**: aviso de golpe forte, depois Única ou Lendária, depois o resto. O feixe é um efeito só, com a cor trocada: não pesa no jogo nem muda o visual das peças.

### Quantas peças por minuto, e quantas servem
| | D4 | Vilar hoje | Com a horda, sem mexer | Proposta para a horda |
|---|---|---|---|---|
| Peças por minuto | **Sem fonte** | 2 no vale, 1 depois | ~5 | **~2,2 vistas** |
| Quantas se vestem | **Sem fonte**; no fim, quase nenhuma (geral) | Vale: mais da metade. 1ª hora depois: 1 em 5. 3ª hora: 1 em 33 | | Vale: 1 em 2. Cada Tormento novo: 1 em 5 na 1ª hora |
| Lendário por sorte | **Sem número**; na versão de teste de 2023, "a cada poucos minutos" (resumo) | 1 a cada 23 min; depois 1 a cada 44 | 1 a cada 10 min | **1 a cada 8 a 10 min, já com as garantias** |

**Contas.** Hoje: o piloto derruba 256 em 13,3 min; a queda foi sorteada 4 mil vezes com as chances do jogo. "Serve" = mais Poder ou mais linhas; não vê se a linha combina com a build, por isso é otimista. Horda: suposição de 57 comuns e 3 elites por minuto. Hoje, 57 × 6% + 3 × 35% + meia de baú = 5,0.

**Proposta, com as mesmas suposições:**
- **Comum larga 2%, elite 20%**, baús e eventos meia peça por minuto. Total: 2,2 por minuto.
- **Chefe e elite com nome: uma Lendária certa.** O D4 garante em chefes e no duende do tesouro ([notas 1.x][p10], [notas 2.0][p20]).
- **Proteção contra azar:** 12 minutos de luta sem Lendária, e o próximo elite larga uma. Regra nossa; não achei igual no D4.
- **Chance de Lendário: teto de 5% no Tormento 6, não 10%.** O 10% do `builds.md` foi feito para 1 peça por minuto. Com 2,2 daria 13 por hora só de sorte, uma a cada 4,5 min, e cairíamos no erro do D4.
- **Chão com 12 lugares**, e a pior sai primeiro. Nunca some Lendária.

---

## Os sistemas, um a um

### 1. Raridades
- **O que é:** a cor diz, antes de ler, quanto a peça promete.
- **Como funciona:** Comum 0 linhas, Mágico 1 ou 2, Raro 3, Lendário 4 e um poder, Único com poder só dele [EA]. Na 3.1 o **Mítico deixou de ser raridade e virou qualidade**: qualquer Único pode ser Mítico, com poder 30% mais forte, e só um fabricado se veste ([3.1][ptr31]). O **ancestral** é um degrau acima, só no Tormento, sempre com ao menos uma linha maior ([2.0][p20]).
- **Sente e decide:** olho ou ignoro? Quase tudo se resolve pela cor.
- **Liga:** recebe da dificuldade; manda para bolsa, códice e desmanche.
- **Vilar:** **tem** Comum, Mágico, Raro e Lendário, com 0, 1, 2 e 3 linhas. Única no papel.
- **Recomendação:** copiar as cinco. **Não** fazer Mítico nem ancestral: o Tormento e a linha maior fazem o mesmo papel com menos nomes. **Essencial** (feito); Única, **importante**.

### 2. Encaixes
- **O que é:** os lugares do corpo onde se veste algo.
- **Como funciona:** 5 de armadura, 1 amuleto, 2 anéis, 1 a 4 armas conforme a classe, mais o Talismã na LoH [EA]. Cada lugar tem a sua vocação: botas para andar, luvas e anéis para bater, peito para aguentar. O amuleto dá +50% ao aspecto; a arma de duas mãos, +100% [EA].
- **Sente e decide:** onde ponho o poder que mais importa, e o que perco ali?
- **Liga:** limita quantos aspectos e linhas cabem. É o orçamento da build.
- **Vilar:** **tem a meio.** 6 encaixes no jogo. Anéis, amuleto e mão esquerda no papel. O poder vai em "gume" ou "pano", boa versão simples da mesma ideia.
- **Recomendação:** copiar 2 anéis e 1 amuleto com o **Tormento 1**. Adaptar: amuleto vale 1,5 vez o poder gravado, para virar uma escolha. Testar no simulador antes. **Importante.**

### 3. Linhas (afixos)
- **O que é:** as frases da peça: "+8% de dano de fogo".
- **Como funciona:** a peça sorteia linhas da lista do seu encaixe, e o Poder define a faixa. Famílias: ataque, defesa, recurso, prático e graus de habilidade [EA]. Em 2024 saíram as condições chatas ("10% em elites não feridos") ([temporada 4][s4]). Grau em habilidade **que ainda não se aprendeu** já a abre ([dez. 2021][q21]).
- **Sente e decide:** esta linha é da minha build? Uma boa peça ruim para mim pode sugerir outra build.
- **Liga:** à árvore (graus), aos estados (fogo, Vulnerável), ao Paragon (atributos), à têmpera e ao encantar, que consertam uma.
- **Vilar:** **tem a meio.** 23 linhas, todas legíveis, com fogo, frio, Vulnerável, área e duração. Sem graus de habilidade; atributos só no papel.
- **Recomendação:** adaptar. Somar **"+1 grau em [habilidade]"** (Raro ou melhor, no máximo uma por peça, +2 graus por habilidade ao todo) e trazer os atributos com o Tormento 1. Em toda queda, metade das linhas de habilidade serve à barra atual, regra que os poderes já usam. **Essencial.**

### 4. Afixo maior
- **O que é:** uma linha que saiu especial, 50% mais forte, com estrela.
- **Como funciona:** ×1,5; garantido em ancestral; som e ícone próprios. No começo não se conseguia encantando ([temporada 4][s4]). Desde dez. 2025 pode sair da têmpera e do aprimoramento ([2.5][p25]).
- **Sente e decide:** motivo para olhar a centésima bota. Peças com 2, 3 e 4 são o sonho das 100 horas.
- **Liga:** à queda, à têmpera (cada uma dá mais uma tentativa) e ao filtro.
- **Vilar:** **não tem.**
- **Recomendação:** copiar, com o nome **linha maior**: ×1,5; só Raro ou melhor, do Tormento 1 em diante; 10% de chance, 1% de vir com duas (proposta). É a caça longa mais barata: não pede modelo novo. **Conta** (Tormento 3, 2,2 peças/min, 1 linha útil em 3): alguma útil por hora, uma em cada encaixe em ~14 h, e os seis com peça de duas em ~140 h. **Essencial.** Entra na conta de dano: simular o pior caso.

### 5. Têmpera
- **O que é:** o ferreiro acrescenta uma linha que o jogador escolhe.
- **Como funciona:** acham-se manuais, que se aprendem para sempre. Hoje: escolhe-se a receita e a linha, 1 por peça, 3 tentativas +1 por afixo maior, e recuperam-se cargas sem limite ([temporada 11][s11sys], [2.5][p25]). **Era:** sorteio com poucas tentativas, que podia estragar a peça.
- **Sente e decide:** "esta peça é boa; agora faço dela minha".
- **Liga:** gasta material do desmanche; cobre o que a sorte não deu.
- **Vilar:** **não tem.** "Trocar linha" cumpre parte do papel.
- **Recomendação:** **não fazer** agora: seria um segundo sistema com o papel do "Trocar linha". Rever quando houver joias. **Depois.**

### 6. Aprimorar
- **O que é:** levar a peça escolhida ao limite.
- **Como funciona:** qualidade de 0 a 25, +1% por ponto em todas as linhas; no fim, uma linha ganha +50% e pode ser sorteada de novo ([temporada 11][s11sys]). Custa 492 a 1.366 Obducite e 7 a 11 milhões de ouro [EA]. **Era:** podia falhar, e o último degrau custava 10 milhões; tiraram a falha e baixaram para 2,5 ([notas 1.4][p13]).
- **Sente e decide:** compromisso. Gasto nesta ou espero uma melhor?
- **Liga:** Obducite vem da Masmorra de Pesadelo: dá motivo para ir lá.
- **Vilar:** **tem diferente.** Melhorar dá +2 de Poder, 5 vezes, até o teto. No teto já não faz nada.
- **Recomendação:** adaptar. Manter as 5 vezes, mas a **5ª escolhe uma linha e a torna maior**, com material que só a atividade sem fim dá. Nunca pode falhar. **Importante**, com o Tormento 1.

### 7. Encantar
- **O que é:** trocar a linha ruim de uma peça boa.
- **Como funciona:** só uma linha por peça, sempre a mesma; o ocultista mostra 2 opções ou fica a antiga [EA]. O ouro sobe a cada vez, com teto desde 2024 ([temporada 4][s4]). **Era:** o preço disparava e o jogador desistia ([notas 1.x][p10]).
- **Sente e decide:** qual sacrifico? Quanto insisto?
- **Liga:** maior ralo de ouro; amplia o que conta como peça aproveitável.
- **Vilar:** **tem.** Trocar linha mostra 3 opções, sempre a mesma linha, preço ×1,5 com teto de 4 vezes. Mais generoso que o D4.
- **Recomendação:** manter. Uma regra nova: linha maior não sai daqui. **Essencial** (feito).

### 8. Aspectos e Códice
- **O que é:** o poder que muda uma habilidade, e o livro que o guarda.
- **Como funciona:** desmanchar um Lendário guarda o aspecto para sempre, no melhor valor achado, com uso sem limite ([temporada 4][s4]). Grava-se num Raro, que vira Lendário. **Era:** gravava-se uma vez e enchia a bolsa. Em set. 2026 aumentaram os Lendários do Tormento 1 a 5 para ajudar a completar o códice ([temporada 15][s15]).
- **Sente e decide:** nenhum Lendário é lixo. A coleção cresce sozinha e a build nova já nasce meio pronta.
- **Liga:** é a dobradiça entre item e árvore. A Blizzard levou os aspectos mais marcantes **para dentro da árvore** na LoH ([LoH][loh]).
- **Vilar:** **tem**, e bem: 25 poderes, Livro, Gravar, primeira cidade ensina três.
- **Recomendação:** manter e completar: o Livro mostra **o que falta e onde cai**; e achar um melhor diz "subiu de 18 para 22%". Na árvore livre, conferir que poder e pedra-chave não façam a mesma coisa. **Essencial.**

### 9. Únicos e Míticos
- **O que é:** peças com nome, história e um poder que nenhuma outra tem.
- **Como funciona:** cada um tem um chefe com a sua lista. Desde a 3.1 têm 2 linhas garantidas e o resto sorteado ([3.1][ptr31]); quanto mais afixos maiores, menos varia o poder: "não é bom" achar uma ótima com poder ruim ([2.1][p21]). Desde a 15 caem **do nível 1, em qualquer dificuldade** ([temporada 15][s15]). Míticos também se fabricam com Sparks: o esforço garante o que a sorte negou.
- **Sente e decide:** é o item que se conta a um amigo. Ocupa um encaixe inteiro: vale perder o aspecto?
- **Liga:** a chefes, à matança repetida e à escolha da build.
- **Vilar:** **no papel** (6 e mais 11, uma só vestida).
- **Recomendação:** adaptar. Regra "um visual só por peça" vale: a Única usa o modelo da sua família, com brilho e nome próprios. Cada uma muda a regra, nunca só número. Começar com **uma por chefe**, para a classe jogada; proteção: certa na 8ª vitória sobre aquele chefe (proposta). Sem Mítico. **Importante**, depois da lista de poderes por chefe.

### 10. Gemas
- **O que é:** pedras que se encaixam na peça.
- **Como funciona:** 7 tipos; o efeito depende do lugar: dano na arma, atributo na armadura, resistência na joia. Tira-se de graça [EA]. **Era:** caíam e enchiam a bolsa; viraram fragmentos, só um número ([notas 1.2][p10]). Na LoH as de arma são por elemento e mais fortes ([3.0][p30]).
- **Sente e decide:** pouco. É ajuste de resistência e elemento.
- **Liga:** engaste disputado com as runas; joalheiro no nível 20.
- **Vilar:** **não tem**; "mais tarde" no plano.
- **Recomendação:** **não fazer** antes das joias e dos elementos completos. Hoje seria só +% e mais uma tela no celular. **Depois.**

### 11. Runas
- **O que é:** duas pedras formam uma frase: "quando eu andar, me teleporto".
- **Como funciona:** a de causa gera oferenda e a de efeito gasta; o que sobra reforça. Ex.: andar 5 m dá 50; o teleporte pede 500 ([teste da 2.0][ptr20]). Até 2 pares [EA]. Pode emprestar habilidade **de outra classe**. Antes de lançar, tiraram as de dano puro, porque todos usariam as mesmas ([notas 2.0][p20]). O número de runas diverge: ver "Contradições".
- **Sente e decide:** inventar. É a parte mais criativa dos itens.
- **Liga:** usa dois engastes, chefes e Cubo (3 viram 1).
- **Vilar:** **não tem.** Alguns poderes já têm forma de causa e efeito.
- **Recomendação:** guardar para **uma expansão**, como o D4 fez. Quando vier: 1 par só, nunca dano puro, limite por segundo escrito. **Depois.**

### 12. Talismã e conjuntos
- **O que é:** conjunto é bônus por vestir várias peças irmãs. O Talismã põe isso fora da armadura.
- **Como funciona:** o Selo abre até 6 lugares; os amuletos dão linhas, e os de conjunto, bônus com 2, 3 e 5. "Em vez de a armadura definir o conjunto", ele soma à build ([LoH][loh]). Na 3.3, peças Horádricas contam para o conjunto ([3.3][ptr33]).
- **Sente e decide:** completar. O risco velho: o conjunto manda e todos vestem igual (geral, Diablo 3).
- **Liga:** Cubo, chefes, filtro.
- **Vilar:** **tem diferente.** Oito armaduras com bônus de 3 peças. Sobram 3 encaixes livres, o que evita o uniforme.
- **Recomendação:** manter o nosso; **não** fazer Talismã. Bônus de 5 ou 6 peças nunca: mataria a mistura. **Essencial** (feito); Talismã, **não**.

### 13. Cubo
- **O que é:** a caixa que transforma peças.
- **Como funciona:** põe, tira ou troca linha, sobe raridade, junta gemas e runas, faz apostas que trancam a peça ([LoH][loh]). Comuns e Raros **voltaram a cair** no Tormento, como base ([LoH][loh]). Em set. 2026 ganhou receitas que protegem o que já é bom ([temporada 15][s15]).
- **Sente e decide:** projeto longo. Peça simples perfeita vira tesouro.
- **Liga:** a tudo; e pede guia. É o sistema mais difícil de ler.
- **Vilar:** **não tem**; "juntar" mais tarde.
- **Recomendação:** adaptar uma receita só, no Rui: **3 Lendárias do mesmo encaixe viram 1 com poder que falta no Livro.** Fecha a coleção sem depender só de sorte. O resto, não. **Importante**, depois do Tormento.

### 14. Santificar e transfigurar (a aposta final)
- **O que é:** um último sorteio que pode melhorar muito, e tranca a peça.
- **Como funciona:** veio como Santificação na temporada 11 ([sistemas][s11sys]); hoje é uma receita do Cubo [EA].
- **Sente e decide:** coragem. Só se faz numa peça pronta, ou numa cópia.
- **Liga:** cria uso para a segunda melhor peça.
- **Vilar:** **não tem.**
- **Recomendação:** **não fazer.** Para quem não é veterano, o azar numa peça querida só frustra. **Depois**, se pedirem.

### 15. Ouro e materiais
- **O que é:** o troco da caça.
- **Como funciona:** vender dá ouro; desmanchar dá material. O material raro diz de onde veio: Obducite do Pesadelo, Forgotten Soul de ancestral [EA]. Em dez. 2025 vender passou a render 60% menos ([2.5][p25]). O ouro travava o aprimoramento e baixaram o custo em 2024 ([notas 1.4][p13]).
- **Sente e decide:** ouro ou material? E em qual peça gasto?
- **Liga:** a todos os consertos. É a cola da roda.
- **Vilar:** **tem**, melhor na clareza: Ouro e Ferro. O ouro sobra depois de ~3 h.
- **Recomendação:** manter duas moedas e somar **uma só**, da atividade sem fim, para a 5ª melhoria e a receita de juntar. Mais do que três, não. **Importante.**

### 16. Vendedores
- **O que é:** a gente da cidade que compra, vende e conserta.
- **Como funciona:** ferreiro no 10, joalheiro no 20, ocultista no 25, apostas e lojas comuns [EA]. Cada um abre por uma missão curta que ensina um sistema. Comprar na loja quase não importa no fim (geral).
- **Sente e decide:** descanso. Volta-se a cada 15 a 20 minutos [EA].
- **Liga:** é onde a roda vira: queda vira poder.
- **Vilar:** **tem.** Rui conserta e grava; Aldara vende 6, com 1 Rara, e troca a montra a cada 10 min.
- **Recomendação:** manter os dois; não criar um por serviço. Botão "arrumar tudo" que respeite as trancadas: meta de **menos de 60 s** no mosteiro. Sem conserto por durabilidade: é só imposto. **Importante.**

### 17. Apostas (óbolos)
- **O que é:** comprar peça às cegas, escolhendo só o encaixe.
- **Como funciona:** óbolos vêm de eventos; 25 a 100 por peça, teto de 25 mil [EA], ([3.1][ptr31]).
- **Sente e decide:** "falta-me uma bota": direção para a sorte, e pequena abertura de presente.
- **Liga:** paga os eventos do mundo; ajuda no encaixe atrasado.
- **Vilar:** **não tem.** O ouro sobra: falta-lhe isto.
- **Recomendação:** adaptar **sem moeda nova**: Aldara vende "embrulho" de um encaixe, por ouro, Raro ou melhor, com as mesmas chances da queda. Preço a sair da conta de ouro por hora. É só ouro do jogo, nunca dinheiro real. **Importante**, barato de fazer.

### 18. Bolsa e baú
- **O que é:** onde se carrega e onde se guarda.
- **Como funciona:** cada peça ocupa um lugar só, para não "interromper a ação com arrumação" ([fev. 2020][q20f]). Baú com 50 por aba, a 2ª por 100 mil [EA]. Marca-se lixo ou favorita. O **Arsenal** guarda builds inteiras, 5 por personagem, e troca de uma vez ([2.1][ptr21]).
- **Sente e decide:** guardar para a build que ainda não tenho?
- **Liga:** Arsenal junta peça, árvore e Paragon: é o que torna barato experimentar.
- **Vilar:** **tem.** Bolsa 24, baú 40, trancar. Não guarda conjunto de build.
- **Recomendação:** copiar o Arsenal: **3 vestimentas salvas** (peças, árvore, barra). Não contradiz "sem builds prontas": quem salva é o jogador. Com seis classes, baú comum a todas. **Importante**, com a árvore livre.

### 19. Filtro
- **O que é:** o jogador diz o que quer ver no chão.
- **Como funciona:** 25 regras por raridade, Poder, linhas, afixos maiores; esconde, pinta ou mostra; liga num toque ([LoH][loh]). Só chegou no terceiro ano.
- **Sente e decide:** silêncio. O que aparece vale olhar.
- **Liga:** salva a emoção da queda quando há peça demais.
- **Vilar:** **não tem**; botões "até Mágicos" na oficina.
- **Recomendação:** adaptar a **uma pergunta**: "Mostrar a partir de: Mágico, Raro, Lendário". O resto vira Ferro sozinho. Exceções sempre à vista: linha maior e poder que falta. **Essencial, na mesma leva da horda.**

### 20. Níveis
- **O que é:** o número que sobe enquanto se joga.
- **Como funciona:** máximo 70; era 100, depois 60 [EA]. 1 ponto por nível. Baixaram para chegar mais depressa ao pós-jogo e separar o Paragon ([2.0][ptr20]). O inimigo acompanha o jogador.
- **Sente e decide:** a cada poucos minutos, uma escolha nova.
- **Liga:** abre habilidades, vendedores, sistemas, um por vez.
- **Vilar:** **tem a meio.** Curva até 30, teto 12 no jogo.
- **Recomendação:** abrir até 30 junto com o Tormento. **Conta:** pela curva, 30 pede 85 mil de experiência; o vale dá ~210 por minuto, ou uns 400 min sem bônus. Com a horda a três vezes, cairia para ~2 h: refazer a experiência por abate. Meta: **5 a 6 h**, a que está no papel. **Essencial.**

### 21. Árvore
- **O que é:** onde se escolhe o que o herói faz.
- **Como funciona:** até 83 pontos. Desde abril de 2026, cada habilidade tem três ramos; o terceiro **muda a natureza dela**: elemento, categoria, forma. As passivas pequenas saíram, e aspectos-chave entraram ([LoH][loh]). Parte dos pontos vem de fora: 11 pela Patente da temporada ([temporada 16][s16]).
- **Sente e decide:** "quem sou eu nesta luta?". Tirar os +2% deixou só escolhas que se veem.
- **Liga:** define quais linhas e aspectos valem. **Sem ela, item é só número.**
- **Vilar:** **tem a meio**, em redesenho (`arvore-livre.md`). Trocar é grátis.
- **Recomendação:** copiar a estrutura: ramo que muda elemento ou alvo; nada de passiva de +%. Dar valor aos **graus acima do comprado**, para a linha "+1 grau" ter onde pegar. **Essencial.**

### 22. Paragon
- **O que é:** a segunda árvore, só para depois do nível máximo.
- **Como funciona:** 300 níveis, até 342 pontos, até 5 quadros de 9 por classe [EA]. Casas normais ligam; mágicas dão pouco; raras têm bônus se o atributo bastar; uma lendária por quadro. O quadro gira para encurtar o caminho ([dez. 2021][q21]). Os pontos valem para todas as personagens ([2.0][ptr20]). Limitaram a 5 quadros para a escolha pesar.
- **Sente e decide:** rota: vou direto à lendária ou passo pelas raras?
- **Liga:** os atributos **das peças** acendem as casas raras: trocar uma peça mexe no quadro. É o elo que prende tudo.
- **Vilar:** **no papel:** Nível de mestre, 50 pontos, 2 páginas de 5 × 5 com um centro que muda uma regra. Boa redução para celular.
- **Recomendação:** adaptar o que está no papel, com três mudanças: (a) 4 cantos com condição de atributo, para as peças importarem; (b) um selo por página (sistema 23); (c) custo que nunca acaba, mas com ponto novo cada vez mais raro. O teto de 50 dura ~9 h na conta de hoje (347 mil de experiência, Tormento 6). **Importante**, logo depois da atividade sem fim.

### 23. Glifos
- **O que é:** uma peça que se encaixa no quadro e fortalece as casas em volta.
- **Como funciona:** até o nível 150, só no Fosso [EA]. Subir aumenta o raio; perto do 45, vira Lendário: linha extra e raio 5. Cada corrida dá 3 tentativas, **mais uma se não morrer**; degrau bem acima do glifo sobe vários de uma vez ([2.0][ptr20]). **Era:** experiência lenta nas masmorras: "cansativo sem necessidade".
- **Sente e decide:** progresso garantido. E um motivo para arriscar um degrau mais fundo.
- **Liga:** Fosso, dificuldade, atributos em volta.
- **Vilar:** **não tem.**
- **Recomendação:** adaptar: **um selo por página**, níveis 1 a 30, que sobe só na atividade sem fim: 2 por vitória, 3 sem cair. No 15, o alcance cresce. É a melhor resposta para "a noite não rendeu". **Importante.**

### 24. Dificuldade como fonte de peça
- **O que é:** escolher sofrer mais para ganhar melhor.
- **Como funciona:** Normal a Penitent, depois 12 Tormentos, abertos no Fosso; do T1, ancestrais [EA]. Na 3.3 o jogador ainda escolhe **o tipo** de prêmio nas Táticas dos Planos ([3.3][ptr33]).
- **Sente e decide:** consigo mais um?
- **Liga:** é a volta grande da roda.
- **Vilar:** **tem a meio:** Fácil, Normal e Difícil. Seis Tormentos no papel, com degraus de Poder 40, 50 e 60.
- **Recomendação:** copiar o que está no papel e **antecipar os três primeiros.** Não passar de seis: no D4 a vida dos inimigos chega a 11 milhões de vezes a base [EA], número que ninguém lê. **Essencial.**

---

## Como a build se fecha: peça, árvore e Paragon juntos

Ninguém recebe a build. O jogador responde quatro perguntas, e cada sistema responde uma:

| Pergunta | Quem responde no D4 | Exemplo no Vilar |
|---|---|---|
| O que eu faço? | Árvore: habilidade e ramo | Estourar corpos |
| Com que regra? | Aspecto e Único | "O estouro acende outro corpo" |
| Quanto e com que ritmo? | Linhas, têmpera, gema | +1 grau em Estalar, dano de fogo, menos recarga |
| O que multiplica? | Paragon, glifo, conjunto | Página Cinzas: a cada 5 corpos, a próxima sai de graça |

**Quatro regras que fazem prender:**
1. **Uma peça convida.** Cai um poder de frio em quem joga de fogo: "e se...?". Por isso metade das quedas serve à barra e a **outra metade não deve servir**. A nossa regra de 50% está certa.
2. **Trocar custa pouco; terminar custa muito.** Experimentar é de graça; a versão perfeita leva semanas.
3. **Cada sistema pede algo aos outros.** A casa rara pede atributo, que vem da peça, que tira lugar de outra linha.
4. **Nenhum sistema dá todo o tipo de poder.** Na LoH os multiplicadores de dano das peças passaram a **somar entre si** ([LoH][loh]), para o item não explodir a conta. É a nossa regra das quatro partes: linha maior, grau e selo entram numa parte já existente, nunca numa nova.

**Teste para cada sistema novo:** muda o que o jogador faz ou só o quanto? Pelo menos um poder, uma linha e uma pedra-chave devem se procurar em cada tema (fogo, frio, corpos, lacaios, golpe, Vulnerável), em cada uma das seis classes e das suas quatro armas.

---

## A curva de poder, da 1ª à 200ª hora

As horas do D4 são **estimativas**: campanha e níveis em [EA]; do Paragon em diante, relatos de fórum (resumo).

| Hora | D4: o que cresce | D4: o que se procura | Vilar hoje | Vilar, proposta |
|---|---|---|---|---|
| 0 a 1 | Nível a cada poucos minutos; 1ª habilidade no 2 | Qualquer peça com número maior | **Vale inteiro (13 min)**; Poder no teto; nível 8 a 12 | Vale; primeira Lendária no 1º chefe; três poderes |
| 1 a 5 | Ferreiro no 10, joalheiro no 20 | Primeiros aspectos | Nada novo | Tormento 1 e 2: Poder 40, anéis, linhas maiores; Ondas no adro |
| 5 a 20 | Ocultista no 25; campanha | Peças que combinam | Nada | Nível 30, Tormento 3; chefes com lista; páginas de mestre |
| 20 a 50 | Nível 70, Paragon, Tormento | Build completa, ainda imperfeita | Nada | Tormento 4 a 6: Poder 50 e 60; linha maior em todo encaixe; Únicas |
| 50 a 100 | Glifos, aprimorar, ancestrais | Afixo maior certo | Nada | Selos altos, degraus fundos, 2ª build salva |
| 100 a 200 | Paragon perto de 300 (~80 h só do 161 ao 300, relato) | 2, 3, 4 afixos maiores; Mítico | Nada | Peça de duas linhas maiores; 2ª e 3ª classe; Caderno novo |

**Forma da curva:** muito poder no começo, degraus no meio, quase nada de número no fim. No fim o que cresce é **a certeza da build e o degrau vencido**.

**Lições do D4 sobre o ritmo**
- Em mar. 2024 o Poder passou a subir **em degraus**, a cada 5 níveis, para dar tempo de olhar as linhas ([notas 1.3][p13]).
- Em out. 2024 tiraram uma camada inteira de peças (Sagradas): "artificial" na segunda vez ([2.0][ptr20]).
- Logo: **três degraus depois do vale (40, 50, 60) bastam.** Cada um precisa trazer uma novidade, não só número.

---

## O que mantém a caça viva depois de 100 horas

| Motivo | D4 | No Vilar | Custo para nós |
|---|---|---|---|
| Peça sempre um pouco melhor | Afixos maiores | Linha maior | Baixo: regra, som e luz |
| Progresso garantido | Paragon e glifos | Páginas e selos | Médio: uma tela |
| Medir-se | Fosso, 150 degraus | Ondas no adro, recorde por classe | Já na ordem |
| Alvo com nome | Chefe com lista | Lista por chefe, Únicas | Baixo, depois médio |
| Outra build | Códice, Arsenal, troca barata | Livro, troca grátis, vestimentas salvas | Baixo |
| Outra classe | 9 quadros por classe; pontos divididos | Seis classes, quatro armas; Livro e mestre comuns | Já no plano |
| Mundo que muda | Temporada de ~3 meses | Cadernos | No papel |
| Coleção | Códice e aparências | Livro com "onde cai" | Baixo. **Sem** aparências: um visual por peça |

**O que cansa, pelas mudanças que a própria Blizzard fez:** separar lixo; material demais; sorteio que estraga; glifo lento; topo que cai muito, ou tão raro que revolta. O alvo é o meio: **uma melhoria pequena por sessão, uma grande por semana, um sonho por mês** (proposta).

---

## O que o D4 tentou e tirou

| Tentou | Tirou | Para nós |
|---|---|---|
| Linhas com condição, difíceis de comparar | 2024 | Nenhuma linha com "quando" e "se"; isso é papel do poder |
| Aspecto que se gasta ao usar | 2024 | O nosso Livro já guarda |
| Gemas na bolsa | 2023 | Nada pequeno ocupa lugar |
| Aprimorar que falha; têmpera que estraga | 2024 e 2025 | Nunca estragar peça |
| Peças Sagradas, uma camada a mais | 2024 | Três degraus, não cinco |
| Poder demais só no item | Parte foi para a árvore em 2026 | Equilibrar com a árvore livre |
| Passivas de +% | 2026 | A árvore livre nasce sem elas |
| Mítico em versão menor | 2026, ainda no teste | O topo não tem cópia barata |
| Comum e Raro fora do Tormento | Voltaram em 2026, com uso no Cubo | Só deixar cair o que tem uso |

---

## Ordem de fazer, dentro da que já está no plano

| Passo do plano | O que entra desta parte |
|---|---|
| **Horda** | Nova conta de queda, experiência e ouro; quatro degraus de som e luz; Lendária garantida e proteção contra azar; "Mostrar a partir de" |
| **Árvore livre e interface** | Linha "+1 grau"; Livro com "onde cai"; 3 vestimentas salvas |
| **Atividade sem fim** | Tormento 1 a 3, Poder 40 e 50, nível 30; linha maior; terceiro material e 5ª melhoria; lista por chefe; tipo de peça à escolha |
| **Dificuldade** | Cada Tormento muda o que cai; embrulho da Aldara |
| **Depois** | Anéis e amuleto, se não couberem antes; páginas de mestre com selos; Únicas; juntar 3 em 1 |
| **Expansão** | Runas; talvez gemas |
| **Não fazer** | Mítico, ancestral, Talismã, transfigurar, conserto, mais de três materiais, bônus de 5 ou 6 peças |

**Decisão que o plano ainda não tem:** Tormento 1 a 3 sobe de lugar, para junto da atividade sem fim. Sem ele, as ondas não têm o que dar.

**Como saber que deu certo (sim ou não)**
1. De olhos fechados, distingue-se Lendária de Rara?
2. Com 40 inimigos em cena, vê-se a Lendária no chão em menos de 1 segundo?
3. Em 10 minutos de horda, cai ao menos uma Lendária em 9 de 10 tentativas?
4. Depois de cada sessão, arrumar tudo leva menos de 60 segundos?
5. Uma hora depois do vale, ainda se veste uma peça nova a cada 15 minutos?
6. O jogador sabe dizer qual peça procura e onde?
7. A pior combinação com linhas maiores, graus e selos fica abaixo do teto de 150% do simulador?

A proteção é de 12 minutos: para cumprir a 3, ela conta também o chefe ou elite com nome que a atividade traz a cada 5 a 8 minutos. Quem confirma é o piloto.

---

## Contradições entre fontes

| Assunto | Uma diz | Outra diz | Fico com |
|---|---|---|---|
| Linhas do Raro e do Lendário | 2 e 3 (temporada 4) | 3 e 4 [EA] | 3 e 4: subiu em dez. 2025 |
| Linhas do Mágico | 1 ou 2 | 1 | Em aberto [EA] |
| Glifo vira Lendário | Nível 45 (teste da 2.0) | Nível 46 (lançamento) | 46 na 2.0; não confirmei na 3.3 |
| Quantas runas | 17 e 28 (teste da 2.0) | 13 e 19 [EA] | A lista de hoje, 13 e 19, sem certeza |
| Tentativas de têmpera | 5 (antes) | 3 (2.5) | 3, com recarga sem limite |
| Pontos de habilidade da Patente | 12 (LoH), 14 (temp. 15) | 11 (temp. 16) | 11: muda a cada temporada |
| Joalheiro | Nível 1 (notas 2.0) | Nível 20 [EA] | 20 na versão atual |
| Lendários no fim | "Demais, o som cansou" (2023) | Aumentaram no T1 a T5 (set. 2026) | As duas: cedo há de menos, tarde há demais |

---

## Lacunas

**Sem fonte confiável, e por isso sem número**
- Chance de queda por raridade, peças por minuto e quantas se vestem no D4. A Blizzard não publica nas páginas que li.
- Horas reais até o 70, o Paragon 300 e uma build pronta: só relatos e resumos, que se contradizem.
- Som, duração e altura do feixe de cada raridade: a Blizzard só descreve Mítico, afixo maior e amuleto de conjunto. O resto é (geral).
- Faixa de valores de cada linha e lista completa por encaixe na 3.3.
- Quanto do poder final vem de peça, árvore ou Paragon, em percentagem.
- Receitas completas do Cubo e nomes de todos os conjuntos.
- Limite de graus por habilidade: achei "12" só em resumo; não usei.
- Números das páginas de notas podem ter mudado em correções pequenas que não vi.

**Páginas que não consegui abrir:** mein-mmo.de, gamesradar.com e dexerto.com (fora da rede permitida). Teriam horas e opinião de jogadores.

**Do nosso lado**
- Nada foi jogado nem testado para este estudo. As contas da horda usam **suposições** de abates por minuto; só a prova em `horda/` diz o valor.
- Falta medir: quantas peças o jogador veste de verdade, e quanto tempo passa na oficina.
- As propostas de linha maior, grau, selo e amuleto ainda **não passaram pelo simulador**. Podem furar o teto de 150%: hoje a pior combinação já está em 141%.

[EA]: ../diablo4-itens-mundo.md
[feat]: https://news.blizzard.com/en-us/article/23189677/diablo-iv-feature-overview
[q20f]: https://news.blizzard.com/en-us/article/23308274/diablo-iv-quarterly-updatefebruary-2020
[q20j]: https://news.blizzard.com/en-us/diablo4/23463858/diablo-iv-quarterly-update-june-2020
[q21]: https://news.blizzard.com/en-us/article/23746639/diablo-iv-quarterly-updatedecember-2021
[forum]: https://us.forums.blizzard.com/en/d4/t/my-solution-to-too-many-legendaries/5551
[s4]: https://news.blizzard.com/en-us/article/24077223/galvanize-your-legend-in-season-4-loot-reborn
[s5]: https://news.blizzard.com/en-gb/article/24119591/slay-endless-demons-in-season-of-the-infernal-hordes
[p10]: https://news.blizzard.com/en-us/article/24092662/diablo-iv-patch-notes-1-0-1-2
[p13]: https://news.blizzard.com/en-us/article/24140806/diablo-iv-patch-notes-1-3-1-5
[ptr20]: https://news.blizzard.com/en-us/article/24130178/the-2-0-ptr-what-you-need-to-know
[p20]: https://news.blizzard.com/en-us/article/24140808/diablo-iv-patch-notes-2-0
[ptr21]: https://news.blizzard.com/en-us/article/24162193/the-2-1-ptr-what-you-need-to-know
[p21]: https://news.blizzard.com/en-gb/article/24171214/diablo-iv-patch-notes-2-1
[s11sys]: https://news.blizzard.com/en-us/article/24243142/sanctuary-ignites-with-itemization-systems-changes
[p25]: https://news.blizzard.com/en-us/article/24244466/diablo-iv-patch-notes-2-5
[loh]: https://news.blizzard.com/en-us/article/24267729/prepare-for-the-reckoning-lord-of-hatred-draws-near
[p30]: https://news.blizzard.com/en-us/article/24271857/diablo-iv-patch-notes-3-0
[ptr31]: https://news.blizzard.com/en-us/article/24259077/the-3-1-ptr-what-you-need-to-know
[s15]: https://news.blizzard.com/en-us/article/24295394/celebrate-30-years-of-diablo-in-season-of-hell-s-legacy
[ptr33]: https://news.blizzard.com/en-us/article/24302578/the-3-3-0-ptr-what-you-need-to-know
[s16]: https://news.blizzard.com/en-us/article/24316979/advance-the-war-against-death-in-season-of-tyraels-gambit
