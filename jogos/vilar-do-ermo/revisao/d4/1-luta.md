# Diablo 4, parte 1: a luta

**Versão estudada:** a de hoje, 3.3 / temporada 16 (dez/2026), com o caminho desde 2019.
**O que isto é:** leitura de notas oficiais, imprensa e relatos de jogadores, mais leitura do nosso código. **Ninguém jogou nem mediu nada para este estudo.**

**Como ler as etiquetas**
- **[O1], [O2]...** página oficial da Blizzard; **[I1]...** imprensa; **[J1]...** relato de jogador, que é opinião e não medida. Os links estão no fim.
- **[L]** já provado com link em `revisao/diablo4-luta.md`.
- **(conhecimento geral)** sei do jogo, mas sem página que o prove aqui.
- **(escolha nossa)** proposta para o Vilar, sem fonte: é palpite de projeto até ser medido.
- Peso: **essencial** (sem isto a luta não funciona), **importante**, **depois**.

---

## O que aprendemos em 10 linhas

1. **A luta do Diablo é contra o grupo, não contra o inimigo.** O bicho fraco existe para a área ser gostosa; o perigo nasce da mistura de papéis.
2. **Um grupo é uma receita de papéis:** enxame (muitos, fracos), corpo a corpo (escudo dos de trás), de longe, brutamontes, e quem ajuda os outros. Arma e silhueta dizem o papel de relance.
3. **O grupo tem um centro: a elite.** Desde a temporada 11 ela nasce com lacaios que herdam parte dos poderes dela, e a regra é "mate-a primeiro".
4. **O ciclo é puxar, juntar, limpar, colher e correr para o próximo.** A maior queixa sobre densidade foi o tempo morto entre grupos, não só o tamanho deles.
5. **Não existe número oficial de "quantos segundos vive um comum".** A Blizzard só diz os dois erros: "sacos de carne" (demora) e "tudo de papel" (rápido demais). Passou três anos a corrigir para um lado e para o outro.
6. **Chefe que não reage é parede.** Por isso trocaram imunidade por uma barra de cambalear: todo atordoamento conta, e o prêmio é uma janela de dano.
7. **O golpe gostoso é uma ordem, não um efeito:** o som confirma, o impacto segue a direção da arma, a morte mostra **qual** habilidade matou, e o que é perigo fura todo o resto.
8. **O Necromante tem dois recursos.** A essência paga o golpe grande; o corpo paga a explosão, a puxada e o exército. Matar dá o material para matar mais.
9. **A build muda como se joga, não só quanto dói.** Em 2026 tiraram os pontos passivos da árvore e puseram escolhas dentro de cada habilidade.
10. **Muita coisa foi tentada e tirada:** dano com condições demais, monstros imunes, elites que seguram o jogador, fases em que o chefe não leva dano, vida a mais nos monstros. Não precisamos repetir esses erros.

---

## O que está errado no nosso jogo, por ordem de gravidade

| # | Erro | O que está no código hoje | O que falta | Peso |
|---|---|---|---|---|
| 1 | **Não há horda** | 8 inimigos vivos no máximo; grupos de 2 a 6; só **3 atacam** o Venâncio, o resto fica em volta à espera | Grupos de 10 a 20 com receita de papéis, e dois ou três grupos que se somam ao puxar | essencial |
| 2 | **O ataque não limpa grupo** | Estilhaço atravessa só **2**; o estouro do Cajado tira 12,5 e a Vizinha tem 15: **o mais fraco sobrevive** ao golpe em área | Uma habilidade principal de área, uma puxada, e o enxame a cair com um estouro | essencial |
| 3 | **O ciclo do Necromante está partido** | 3 corpos no chão; Estalar **gasta um lacaio vivo**, 20 de mana e 10 s de recarga | Corpo como segundo recurso: muitos no chão, explosão grátis e em cadeia, sem matar o próprio exército | essencial |
| 4 | **A elite é só um inimigo gordo** | Só o Capataz; nenhum poder sorteado; o grupo não herda nada | Elite que manda, com 1 ou 2 poderes legíveis, séquito e prêmio certo | essencial |
| 5 | **Nem perigo nem recompensa crescem com o número** | Depois de levar um golpe ele fica **0,5 s sem levar mais nada**: 3 ou 30 inimigos acertam no máximo 2 vezes por segundo. Uma animação de queda por pessoa, igual para todo golpe | Tirar esse escudo invisível aos poucos; queda na direção do golpe e com a cara da habilidade | essencial |
| 6 | **Chefe sem capítulos** | Chama gente a 66/33% (ou 50%), mas a luta segue igual | Uma regra nova por trecho de vida | importante |
| 7 | **Pausa de impacto por alvo** | Cada alvo atingido por ele congela 0,05 s, e a câmera treme por alvo | Um só impacto por golpe, medido pelo maior acerto. Com 40 em cena isto vira soluço | importante, **antes** da horda |
| 8 | **Cambalear pune quem joga bem** | Cada vez ×1,5 mais difícil, para sempre | Resistência alta só por um tempo, que depois passa | importante |
| 9 | **Exército sem variedade** | Um tipo de lacaio, 7 no máximo, sobe sozinho | Um que bate, um que atira, um grande com botão | importante |

**A ordem importa.** Pôr 40 inimigos sem corrigir 2, 5 e 7 daria, pelo que li, uma luta lenta, sem perigo e aos soluços.
Primeiro 7 e 2, depois 1 em degraus, com 3, 4 e 5 a acompanhar cada degrau.

### A conta que mostra o problema
Conta feita com os números dos nossos dados, sem jogar. Um grupo de 12: 9 Vizinhas (15), 2 Ajudantes (30) e 1 Lenhador (60) = **255 de vida**.

| Situação | Dano por segundo | Tempo para limpar |
|---|---|---|
| Hoje, com os 1,29 alvos por acerto da medida antiga do piloto | cerca de 22 | cerca de **11 s** |
| Hoje, com o estouro sempre cheio (5 alvos) | cerca de 69 | cerca de **4 s**, se nada se desperdiçasse |

Ou seja: não basta baixar a vida deles. É preciso que o grupo **chegue junto** e que o golpe **pegue muitos**.
(A medida de 1,29 é de antes de o Cajado virar tiro; serve de ordem de grandeza.)

---

## A roda da luta

```
puxar o grupo -> juntar -> gastar o recurso em área -> cadáveres e prêmio no chão
     ^                                                          |
     |                                                          v
 andar depressa <- escolher peça / subir nível <- corpos viram explosão, puxada, exército
```

Quebrou um elo, a roda para. **No Vilar faltam hoje "juntar", "gastar em área" e "corpos viram explosão".**

---

## Como se forma, se lê e se limpa uma horda

### Quantos
| Dado | De onde |
|---|---|
| 3 a 5 por grupo no Fosso, dito como queixa (pedia o dobro) | [J1] |
| 4 a 7 esqueletos comuns, e às vezes perto de 20 mais elites | [J2] |
| Campeões em grupos de 3 a 5, no teste da temporada 11 | [I1] |
| Subida de cerca de 50% na densidade em 1.1.1 (estimativa de um site, não oficial); a nota oficial confirma só que subiu, em Pesadelo e Maré | site; [O7] |
| Em abr/2026 o Fosso passou a ter grupos grandes em todos os andares | [O12] |
| **Máximo de monstros na tela** | **sem fonte, nem oficial nem de imprensa** |

O que se conclui: três anos de notas puxam sempre para **mais gente e menos vazio**. E um grupo de 5 é lido pelos jogadores como pouco. Os nossos são de 2 a 6.

### Que papéis
A Blizzard mostrou a receita em 2020 [O1]. A coluna da direita é o que já temos.

| Papel | Para que serve na luta | Como se lê | No Vilar já existe |
|---|---|---|---|
| **Enxame** | Vem em grupo para a área ser gostosa | pequeno, rápido, muitos | Vizinha, Ajudante |
| **Corpo a corpo** | Fecha o caminho e **protege os de trás dos projéteis** | arma média, à frente | Forcado, Ceifeira |
| **De longe** | Obriga a sair do lugar | arma comprida, atrás | Arqueira |
| **Brutamontes** | Muita vida, golpe lento e grande | silhueta larga | Lenhador, Miliciano, Padeira |
| **Quem ajuda** | Cura, levanta ou manda | gesto diferente, fica atrás | Rezadeira, Capataz |
| **O que vem por fora** | Quebra o conforto de ficar parado | corre pelo lado | Corredeira |

**Não falta nenhum papel. Falta quantidade e formação.** Isto respeita a decisão de usar os inimigos que já temos.

### Como o grupo vira perigo
- A ameaça é a **combinação**: um cerca, outro atordoa, e aí o golpe lento acerta [O1].
- Nem toda família tem todos os papéis. Os canibais não têm ninguém de longe: compensam com corrida e salto [O1]. **Família é o buraco na receita**, não só o visual.
- O jogador bom **move-se para arrastar os da frente até aos de trás**, e então uma área pega os dois [O1].
- Desde a temporada 11 os monstros amontoam-se um pouco menos, de propósito, para não cair tudo num golpe [O10]. É ajuste fino de um jogo onde limpar já era fácil demais. **Não é o nosso caso.**

### O ciclo, passo a passo
| Passo | No Diablo 4 | No Vilar hoje |
|---|---|---|
| 1. Ver | O grupo aparece inteiro, em repouso, com a elite marcada | Aparece a 18 m; a elite mal se distingue |
| 2. Puxar | Passa perto, corre, junta outro grupo (conhecimento geral) | Acorda a 9 m; o grupo seguinte **não nasce** antes de 4 s de respiro |
| 3. Juntar | Porta, canto, ou habilidade que puxa e prende | Não há puxada |
| 4. Limpar | Uma ou duas áreas levam o enxame; sobram brutamontes e elite | O golpe leva 1 ou 2 |
| 5. Colher | Corpos, orbes, peça, ouro | Corpos (3), mana, peça |
| 6. Seguir | Poucos segundos até ao próximo | Estrada com grupos que voltam a cada 240 s |

Dois detalhes que ninguém nota jogando:
- **Os retardatários vêm atrás do jogador**, para ele não caçar o último pelo mapa [O6].
- **O ritmo é de picos e vales** [O1]. Densidade máxima o tempo todo cansa.

### Receita proposta para o Vilar (escolha nossa, para testar em degraus)
| Degrau | Vivos em cena | Grupo | Receita | Atacam ao mesmo tempo |
|---|---|---|---|---|
| Hoje | 8 | 2 a 6 | misturado | 3 |
| 1 | 14 (o número já no plano) | 6 a 8 | 5 enxame, 1 ou 2 médios, 1 pesado | 4 |
| 2 | 24 | 10 a 12 | 7 enxame, 2 médios, 1 pesado, 1 de longe, às vezes elite | 6 |
| 3 | 40, com 60 no pico (alvo do plano) | 12 a 20, dois juntos | 60 a 70% enxame, 1 elite com séquito | 8 a 10, com **1 ou 2 golpes grandes de cada vez** |

- **Frente e trás:** enxame e médios à frente, de longe e apoio atrás.
- **Quem espera, espera andando.** Quarenta parados à espera da vez leem-se como público. O enxame deve apertar o cerco.
- **O golpe grande é que se limita, não o pequeno.** A fila de 3 deve virar uma fila só para golpes avisados.
- O degrau 3 depende da prova técnica de `horda/`, que **ainda não tem medidas** de fluidez no celular.

---

## Quanto tempo vive cada um

### O que se sabe
| Alvo | Diablo 4 | Fonte |
|---|---|---|
| Comum | Sem número. Direção oficial: nem "saco de carne", nem "papel" | [I2] |
| Comum, no fim, com build forte | Cai em bloco, num golpe ou dois | (conhecimento geral) |
| Elite | Sem número. Em 2.0 ganhou 20 a 25% de vida, e a superelite 50%, para **o salto até ao chefe ser menor** | [O8] |
| Chefe, com build forte | 3 a 4 s, contado como **defeito** face a cerca de 2 min no Path of Exile 2 | [I3] |
| Chefe, com build normal | Sem número confiável | lacuna |

**O caminho ensina:** em 2.0 os monstros ganharam 25% de vida [O8]; depois a conversa virou para "menos vida, mais perigo" (relato de fórum, não confirmado). Aumentar vida é o conserto mais fácil e o pior: só demora.

### Metas para o Vilar (escolha nossa)
"Tempo" = do primeiro golpe à queda, com equipamento do nível do lugar.

| Alvo | Hoje (medida antiga do piloto) | Meta | O que o jogador deve pensar |
|---|---|---|---|
| Enxame | na hora, **só no golpe mirado** | 1 estouro em volta | "limpei" |
| Médio | 2,0 a 2,1 s | 1 a 2 s, com outros a morrer junto | "mais um" |
| Pesado | 3,6 s | 3 a 5 s, sozinho no fim | "esse fica para o fim" |
| Elite | não medido | 8 a 12 s | "esse é o alvo" |
| Chefe de lugar | 16 s (Domingos) | 60 a 90 s, com 2 mudanças | "aprendi a luta" |
| Grupo inteiro de 12 | não existe | 6 a 10 s | "quero outro" |

**Como mexer:** primeiro alvos por golpe, depois puxada, **por último** a vida. `equilibrio-b1a.md` decidiu não mexer na vida dos inimigos; para o enxame basta o estouro passar de 12,5 para 15 ou mais. Isto é um pedido ao Game designer, não um facto consumado.

---

## O que torna um golpe gostoso

| Camada | O que o Diablo 4 faz | Vilar hoje | Falta |
|---|---|---|---|
| **1. Resposta** | Esquiva corta o golpe; ataque segurado repete | Tiro sai em cerca de 0,27 s; botão guardado 0,25 s; andar corta a recuperação | nada grave |
| **2. Som** | Confirma o dano, o botão e **a força**; varia sempre; limita sons iguais; o som de perigo tem prioridade [O3] | Tom varia em cada som; 12 vozes em roda | o 13º som **corta o mais antigo**, mesmo que seja o aviso de perigo. Falta limite de sons iguais e lugar reservado ao perigo |
| **3. Direção** | O corpo cai para onde a força empurrou, a partir do ponto atingido [O4] | Empurrão de 0,55 m e a mesma animação | queda na direção do golpe |
| **4. Assinatura** | A morte mostra a habilidade: gelo parte, fogo carboniza, peso esmaga [O4] | Igual para tudo | 3 ou 4 mortes por tipo |
| **5. Forma** | O efeito acompanha a arma e mostra a área **verdadeira** do dano [O4] | Rastro e estouro existem | conferir se o brilho tem o tamanho exato da área |
| **6. Hierarquia** | Efeito gritante só na suprema; básico discreto [O4] | Parecido | regra escrita antes de haver 40 em cena |
| **7. Pausa e tremor** | Sem número publicado | 0,05 s no golpe, 0,08 na queda; tremor 0,035 a 0,3 | **um por golpe**, não por alvo |

- **Referência geral de jogos de ação, não do Diablo:** pausa de 35 a 90 milésimos lê-se como peso; acima de 120 lê-se como travada [I4]. Os nossos 50 e 80 estão certos **por golpe**. Somados em cinco alvos, não.
- **Sem sangue também funciona.** O que dá força é direção, som e assinatura. O nosso caminho é osso, terra, pano, cera e sombra, e nada disso contraria a regra do jogo.
- **O mais barato com mais efeito:** a morte em grupo. Se cinco caem do mesmo golpe, um atraso de 0,03 a 0,06 s entre as quedas, a partir do centro, faz uma onda em vez de um corte (escolha nossa).

---

## Como o Necromante joga, do nível 1 ao fim

### No Diablo 4
| Trecho | O que tem na mão | Como joga | O que sente |
|---|---|---|---|
| **1 a 5** | Um básico e logo a primeira principal: ela abre depois de 1 ponto gasto, e **todos os espaços da barra estão abertos desde o nível 1** [O10] | Básico para encher, principal para gastar | "bato e solto" |
| **5 a 15** | Corpos: guerreiros, explosão, puxada (conhecimento geral quanto à ordem) | Mata um, o corpo dele mata três | "o chão é meu" |
| **cerca do 19** | A suprema [L] | Guarda para o grupo grande ou o chefe | "agora" |
| **15 a 40** | O Livro dos Mortos: 3 tipos de lacaio com 3 variantes cada, **ou sacrificar** por força própria [O5] | Escolhe: exército ou sozinho | "a build é minha" |
| **40 a 70** | Peças que mudam habilidades | A peça decide o ciclo | "achei a minha" |
| **Depois do 70** | Fosso, Tormento, Torre | Puxa dois grupos, limpa em segundos, corre | velocidade e tabela |

**Para subir de nível, lacaios são a escolha mais aceite** (guias de T16). A Lança de osso é fraca cedo, porque pede juntar o grupo e gastar bem. No fim, os guias **discordam** sobre a melhor build.

### Os quatro jeitos, desde 2022 [O5]
| Jeito | Regra | Decisão a cada segundo |
|---|---|---|
| **Osso** | Dano num golpe, crítico, gasta muita essência | "espero encher ou solto já?" |
| **Trevas** | Dano com o tempo, área no chão | "onde eles vão pisar?" |
| **Sangue** | Vida alta; rende no meio do grupo | "fico mais um segundo?" |
| **Exército** | Muitos, comandados | "quem eles atacam agora?" |

### O ciclo de um grupo
1. Básico ou exército derruba o primeiro. **Nasce o corpo.**
2. O corpo puxa e prende o grupo.
3. A principal de área cai em cima do monte.
4. Novos corpos explodem em cadeia. **A explosão não custa essência [L].**
5. O que sobra vira exército ou essência. Anda.

**O segredo:** o primeiro morto é difícil, o décimo é de graça. A luta acelera sozinha.

### O caminho deles com lacaios
- Lançamento: o exército era passivo, e a Blizzard fê-lo **morrer mais** para o jogador usar corpos [O6].
- Queixa seguinte: lacaio de papel. Então nenhum golpe tira mais de 30% da vida dele [O7].
- 2026: guerreiros sobem sozinhos dos corpos e **obedecem a ordem**; magos vêm por essência; sacrificar já não proíbe invocar [O12].

O Vilar já está nesse ponto final: os nossos sobem sozinhos. **Falta a outra metade, a ordem.**

### No Vilar hoje, e a curva proposta
| Nível | Hoje | Proposta (escolha nossa) |
|---|---|---|
| 1 | Cajado e Estilhaço, linha que atravessa 2 | Estilhaço a atravessar 4 ou 5 |
| 2 | Avançar: manda o exército | Manter: é a "ordem" que o Diablo só acertou em 2026 |
| 3 | Estalar: gasta **lacaio**, 20 de mana, 10 s | Estala **corpos do chão**, sem mana, recarga curta; lacaio só no Voto que já trata disso |
| 4 | Cova antiga | Puxada e prisão: junta para o golpe seguinte |
| 5 | Cortejo: ergue todos | Manter. Com 12 corpos no chão passa a valer |
| 6 | Suprema (dados: 6; livro: 8, **a acertar**) | Manter a recarga de 60 s e fazê-la decidir um grupo de 20 |
| 7 em diante | Mais números | Escolhas que mudam o ciclo: um que atira, um grande, ou sacrificar todos |

**Corpos:** de 3 para 12 a 15 no chão, com o mais velho a sumir. Se o celular não aguentar corpos inteiros, um **monte de ossos com brilho** por corpo serve de recurso e custa muito menos (escolha nossa).

---

# Sistema por sistema

## 1. Sensação do golpe
- **O que é:** tudo o que faz o dedo acreditar que bateu.
- **Como funciona:** som confirma dano, botão e força [O3]; efeito segue a arma; corpo cai na direção da força; a morte leva a marca da habilidade [O4]. A própria Blizzard admitiu que **os básicos tinham pouco impacto** [O7].
- **O que se sente e decide:** poder. Troca-se de habilidade só porque a outra "bate melhor".
- **Liga-se com:** recebe de arma, habilidade e estado; manda para leitura do perigo, cansaço e vontade de repetir.
- **No Vilar hoje:** **a meio.** Tremor, pausa, empurrão, clarão, número de dano e rastro existem. Falta direção na queda e assinatura. O clarão só aparece em quem tem um material só.
- **Recomendação:** **copiar a estrutura.** Primeiro, um impacto por golpe em vez de um por alvo; depois queda em onda e na direção; depois 3 ou 4 mortes por tipo. **Essencial.**

## 2. Câmera
- **O que é:** a distância e o ângulo de onde se vê a luta.
- **Como funciona:** vista de cima, inclinada e fixa. Começou perto demais, houve queixa desde o teste, e em 2024 entrou a opção de afastar [O7b]. Uma razão dita para a cautela foi o custo de desenhar mais [I5]. Ângulo e distância em número: **sem fonte**.
- **O que se sente e decide:** quem vê longe planeja; quem vê perto sente o golpe. Com horda, planejar ganha.
- **Liga-se com:** recebe densidade e tamanho da tela; manda para leitura dos avisos, alcance dos inimigos de longe e fluidez.
- **No Vilar hoje:** **tem.** 14 m, inclinação de 42°, segue com suavidade.
- **Recomendação:** **adaptar.** Afastar um pouco **sozinha** quando a horda acorda (14 para 16 ou 17 m) e voltar depois. Nada pode atacar de fora da tela sem aviso na borda. **Importante, com o degrau 2 da horda.**

## 3. Controles
- **O que é:** como a mão manda no herói.
- **Como funciona:** 6 habilidades na barra [L], mais esquiva e poção. No PC mira-se com o rato, no comando o jogo escolhe o alvo na direção (conhecimento geral). No celular, o Diablo Immortal mira sozinho no mais perto; segurar o botão mira à mão [I6].
- **O que se sente e decide:** controlo sem esforço. A decisão é **quando** e **onde**, não a pontaria.
- **Liga-se com:** recebe número de habilidades; manda para mira, tamanho da área e dificuldade justa.
- **No Vilar hoje:** **tem.** Um polegar anda, o outro luta; mira sozinha; 4 espaços mais a suprema; segurar repete.
- **Recomendação:** **adaptar.** Na horda, "o mais perto" é a mira errada para área: a habilidade deve cair **onde pega mais gente**, dentro da direção do polegar. Segurar para apontar fica opcional. Manter 4 + 1, sem ir a 6. **Essencial, junto com a horda.**

## 4. Classes
- **O que é:** oito jeitos de jogar. Cada classe tem um recurso e **uma mecânica só dela**.
- **Como funciona:**

| Classe | Recurso | Mecânica própria | A decisão que cria |
|---|---|---|---|
| **Bárbaro** | Fúria, enche batendo [L] | Arsenal: carrega 4 armas e cada golpe usa a sua [O2]; perícia de arma de 1 a 10; técnica no 15 [I7] | Que arma para que golpe |
| **Feiticeiro** | Mana, volta sozinha [L] | Encantamento: a mesma habilidade posta noutro espaço dá um efeito passivo; 2 espaços [I7] | Usar ou encaixar |
| **Ladino** | Energia, volta depressa [L] | Especialização: pontos de combo, Visão interior (4 s sem gasto) ou Preparação [I7] | O ritmo da sequência |
| **Druida** | Espírito, dos básicos [L] | Bênçãos de 4 animais [I7]; muda de forma, e desde 2026 escolhe a forma por habilidade [O12] | Forma e tempestade |
| **Necromante** | Essência **e corpos** | Livro dos Mortos: exército ou sacrifício [O5] | Gastar o corpo em quê |
| **Espiritual** (2024) | Vigor (conhecimento geral) | Golpes em 3 tempos; 4 guardiões, um principal no 15 e outro no 30 [O13] | Que par de espíritos |
| **Paladino** (dez/2025) | Fé | 4 Juramentos; auras que valem paradas e ativadas [O14] | Que juramento, que auras |
| **Bruxo** (2026) | Ira nas habilidades e Domínio nos demônios | Fragmentos de alma no 30: Legião, Vanguarda, Mentor, Ritualista [O15] | Dois recursos de uma vez |

- **O que se sente e decide:** "que tipo de pessoa eu sou nesta luta". A mecânica própria chega cedo (15 a 30), quando o básico já cansou.
- **Liga-se com:** recebe árvore e peças; manda para recurso, papel em grupo e vontade de recomeçar com outra.
- **No Vilar hoje:** **a meio.** Só o Necromante joga; outras classes estão aprovadas e descritas no plano.
- **Recomendação:** **copiar a regra**, não as classes: um recurso com jeito próprio de encher, uma mecânica exclusiva e uma decisão nova. Se uma classe se descreve como "o Necromante com outra cor", não está pronta. Acabar esta primeiro. **Depois.**

## 5. Habilidades e categorias
- **O que é:** os botões, cada família com uma função.
- **Como funciona:** Básica enche, Principal gasta, e outras defendem, juntam ou controlam; a Suprema decide. O número de famílias muda por classe: o Paladino tem Básica, Principal, Aura, Valor, Justiça e Suprema [O14]. Em 2026 a árvore foi refeita **sem passivas**: até 83 pontos, mais de 40 escolhas refeitas e 80 novas, dentro das habilidades [O12].
- **O que se sente e decide:** uma frase com verbos: enche, junta, gasta, foge, decide.
- **Liga-se com:** recebe nível, peça e arma; manda para recurso, área, estados e corpos.
- **No Vilar hoje:** **a meio.** Há básico, principal, suprema e ordem. **Falta quem junte**, e a principal é uma linha fina. Vala e Mortalha só existem escritas. A árvore ainda tem passivas.
- **Recomendação:** **copiar a estrutura por função:** encher, gastar em área, juntar, defender, comandar, decidir. Toda build precisa de pelo menos um "gastar em área". A escolha dentro da habilidade segue com a árvore livre, que está noutras mãos. **Essencial.**

## 6. Recurso
- **O que é:** o combustível do golpe forte.
- **Como funciona:** cada classe enche de um jeito [L]. O Necromante recupera essência devagar e completa com básicos; o corpo é o segundo recurso [O5]. Uma elite recente traz um poder que **seca** o recurso [O11].
- **O que se sente e decide:** tensão curta: "gasto agora ou espero o grupo juntar?". No fim do jogo a build resolve a falta, e isso é prêmio.
- **Liga-se com:** recebe básico, peças e corpos; manda para o ritmo da principal.
- **No Vilar hoje:** **tem, mas magro.** 100 de mana, 3 por segundo, 9 por golpe **mesmo que acerte cinco**. O Estilhaço custa 25: quatro seguidos e acabou. Depois, em conta de papel, cerca de um a cada 2 ou 3 s.
- **Recomendação:** **adaptar.** Dar um pouco por alvo extra (mais 2 cada, até 5 alvos) para a horda **alimentar** o golpe grande. O corpo a pagar a explosão tira o resto da pressão. **Essencial, com o ciclo de corpos.**

## 7. Esquiva
- **O que é:** o passo rápido que salva.
- **Como funciona:** desde 2019 é base de todas as classes [O2]. Números já apurados: 5 s de recarga, cerca de 4 m, 0,4 s, e **não** dá imunidade completa por si [L]. Os encontros foram desenhados em volta dela [I2].
- **O que se sente e decide:** cada esquiva gasta custa 5 s de exposição. A pergunta é "este golpe merece?".
- **Liga-se com:** recebe avisos no chão; manda para sobrevivência, posição e efeitos de peça.
- **No Vilar hoje:** **tem diferente.** 5 s, 3,5 m, 0,35 s, **invulnerável**, corta qualquer gesto.
- **Recomendação:** **manter a nossa.** Com polegar e tela pequena, ser generoso é o certo. Ela já **passa por entre as pessoas**, que é o que a horda exige. Conferir só se 3,5 m chegam para sair de um cerco de 12. **Importante.**

## 8. Vida e poção
- **O que é:** quanto se erra antes de cair, e como se volta.
- **Como funciona:** hoje: 4 poções, 35% na hora, 30 s para voltar [O10]. Tiveram muitas cargas e cura aos poucos; encolheram o estoque e deixaram a cura imediata. Saudável é acima de 80% da vida e ferido abaixo de 35%, e peças usam isso [L].
- **O que se sente e decide:** a poção é um segundo erro permitido, não uma torneira.
- **Liga-se com:** recebe elites e chefes que devolvem carga; manda para coragem de puxar dois grupos.
- **No Vilar hoje:** **tem.** 4 cargas, 35%, 30 s (20 no Fácil); +1 por elite; o chefe devolve a 66% e 33%.
- **Recomendação:** **já é a mesma estrutura; não mexer.** Só vigiar: com elites mais comuns, "+1 por elite" vira poção sem fim. **Depois.**

## 9. Defesa
- **O que é:** o que tira dano antes de ele chegar à vida.
- **Como funciona:** armadura e resistências reduzem; Fortificar passou de redução para **reserva de cura**; em T11 tudo se resume num número só, a Resistência geral [O10]. Mudaram isto várias vezes porque ninguém entendia as contas.
- **O que se sente e decide:** "aguento este lugar?". Precisa de uma resposta num olhar.
- **Liga-se com:** recebe peças e nível; manda para dificuldade e ousadia.
- **No Vilar hoje:** **tem.** Armadura / (armadura + 400), teto de 50%; Guarda de 15%; escudo. **Mais os 0,5 s sem levar dano após cada golpe**, que é a nossa maior defesa e ninguém a escolheu.
- **Recomendação:** **adaptar.** Baixar 0,5 para 0,25 s, medir, e depois trocar por: golpe **pequeno** nunca dá proteção, golpe **grande** dá. Quando a proteção cair, o dano do enxame tem de baixar na mesma mudança, senão ele morre em dois segundos. Um número único de "aguenta" na ficha. **Essencial, com a horda.**

## 10. Estados e controle de grupo
- **O que é:** gelo, atordoamento, lentidão, medo, puxada: roubar tempo do inimigo.
- **Como funciona:** controlar soma dano para quem tem peças disso [L]. Elites só ficavam **imparáveis** depois de o jogador ter tido o dobro do tempo de atordoar [O6]. No chefe, todo controle enche a barra de cambalear. Desde 3.3, Enfraquecido vale sempre 15% [O16].
- **O que se sente e decide:** controle é o botão de "agora respiro" e o que junta o monte.
- **Liga-se com:** recebe habilidades e peças; manda para dano, defesa e cambalear.
- **No Vilar hoje:** **a meio.** Sete estados; um por grupo; não para o mesmo antes de 6 s, **mesmo no comum**. Não há puxada nem prisão.
- **Recomendação:** **adaptar.** No enxame, tirar a espera de 6 s: controlar os fracos é o prazer da coisa. Manter nos pesados e elites. Acrescentar **uma** puxada. **Essencial (a puxada), importante (o resto).**

## 11. Dano e multiplicadores
- **O que é:** a conta entre o botão e o número na tela.
- **Como funciona:** fontes "+" somam entre si; fontes "×" multiplicam [L]. Crítico ×1,5 e Vulnerável ×1,2 [L]. O caminho: começou com muitas condições ("dano a inimigo longe e lento"), os números foram a milhões e bilhões, e tiveram de abreviar [O8].
- **O que se sente e decide:** uma peça "×" é festa. Mas "+ num balde cheio" engana, e o jogador precisa de site para saber.
- **Liga-se com:** recebe peça, árvore, estado e arma; manda para tempo de queda e números.
- **No Vilar hoje:** **tem, e mais limpo que o deles.** Poucas partes, crítico de 5% com +50%, Vulnerável +20%, tetos.
- **Recomendação:** **não copiar os baldes.** Manter curto, com número baixo e legível. Na horda, **juntar os números** do mesmo golpe ou mostrar só crítico e o maior. **Importante.**

## 12. Famílias de inimigos
- **O que é:** povos com jeito próprio de lutar.
- **Como funciona:** cada família é uma receita [O1]. A imprensa e sites de fãs listam bandidos, canibais, constructos, cultistas, demônios, afogados, caídos, moscas, fantasmas, homens-bode, cavaleiros, esqueletos, cobras, aranhas, vampiros, lobisomens e zumbis. As expansões e temporadas somaram outras.

| Família | O truque dela |
|---|---|
| Caídos | O xamã levanta os mortos: mate-o primeiro [O1] |
| Afogados | Os 5 papéis completos [O1] |
| Canibais | Ninguém de longe, todos correm [O1] |
| Aranhas, moscas | Enxame e nascimento de mais enxame (conhecimento geral) |
| Cavaleiros | Lentos, de escudo, controlam o espaço (conhecimento geral) |

  Desde T11 cada monstro tem identidade mais forte, age com menos hora marcada e ataca mais rápido na dificuldade alta [O10].
- **O que se sente e decide:** ao ver a família, já se sabe quem matar primeiro.
- **Liga-se com:** recebe região; manda para receita do grupo, posição e escolha de alvo.
- **No Vilar hoje:** **uma família só,** a gente do vale, com bons papéis. O jogo tem o seu truque: a Rezadeira solta o lacaio e o Capataz manda.
- **Recomendação:** **adaptar sem criar ninguém novo.** Fazer "famílias" por **receita de lugar**: campo (enxame e ceifeiras, ninguém de longe), vila (completa), mercado (pesados e apoio), estrada (arqueiras e corredeiras). **Importante.**

## 13. Densidade e formação de grupos
- **O que é:** quantos, onde e com que intervalo.
- **Como funciona:** ver a seção da horda. A Blizzard subiu a densidade em 1.1.1 [O7], de novo em 2.1 nas fortalezas [O9], e no Fosso em 3.0 [O12]. A Maré Infernal tem 3 degraus de Ameaça que acabam numa emboscada no máximo de gente [O7b]. O evento em masmorra subiu de 10 para 60% de chance no teste [O6]. A queixa de imprensa era o **tempo morto** [I8].
- **O que se sente e decide:** "paro neste ou puxo mais um?". É a melhor decisão do gênero.
- **Liga-se com:** recebe mundo e atividade; manda para área, corpos, prêmio e fluidez.
- **No Vilar hoje:** **não tem.** 8 vivos; se não há lugar, **o grupo inteiro não aparece**; 4 s de respiro forçado; estrada volta em 240 s.
- **Recomendação:** **copiar a estrutura**, nos degraus acima. Trocar "o grupo não aparece" por "aparece o que couber e o resto entra". Trocar o respiro obrigatório por **escolha**: grupos à vista uns dos outros. Uma emboscada que se avisa e o jogador procura. **Essencial.**

## 14. Elites e poderes de elite
- **O que é:** o inimigo que manda no grupo, com um ou mais poderes sorteados.
- **Como funciona:** T11: a elite nasce com lacaios que herdam parte dos poderes; campeões formam o seu próprio grupo; mais de 20 poderes novos; vencer dá sempre peça e ouro [O10]. A prévia de imprensa falava em 4 poderes já no Tormento 1, e em encontros menos frequentes e mais duros [I1].

| O que o poder faz | Exemplos do Diablo 4 | Serve ao Vilar? |
|---|---|---|
| **Ocupa o chão** | fogo, veneno que piora a cada passo, praga | sim, o mais fácil de ler |
| **Fecha o caminho** | muro, cúpula que barra tiros | muro sim; cúpula castiga demais quem atira |
| **Persegue** | feixe que gira, obelisco, projétil | um, com volta lenta |
| **Protege** | escudo, vida ligada, ilusão | vida ligada sim |
| **Rouba** | vampírico, recurso secado, medo | pouco |
| **Muda ao morrer** | explode | sim, com aviso |

  **O que recuaram:** muros demais [O8]; vampírico curava 50% e baixou para 25% [O7b]; tiraram três poderes do Fosso (Protegido, Imparável, Teleporte) **porque os jogadores recomeçavam a corrida** ao vê-los [O11]. Exceção: a cúpula ficou **sempre ativa** em T11 [O10], contra o caminho anterior de janelas.
- **O que se sente e decide:** o mesmo grupo vira um problema novo. E há prêmio certo.
- **Liga-se com:** recebe dificuldade; manda para prêmio, poção, posição e alvo.
- **No Vilar hoje:** **no papel.** Só o Capataz, sem poder sorteado. O plano prevê 8 poderes.
- **Recomendação:** **copiar a estrutura, começar com 4:** chão que queima, muro curto, vida ligada, estouro ao cair com aviso. **Um** poder no começo, dois mais tarde. O séquito usa uma versão fraca. Qualquer inimigo que já existe pode virar elite com marca de luz e nome: não pede criatura nova. Nunca um poder que só faça esperar. **Essencial, logo após o degrau 1 da horda.**

## 15. Chefes: como se desenha um
- **O que é:** uma luta que ensina, cobra e muda.
- **Como funciona:** cinco peças:
  1. **Poucos golpes, cada um com um aviso próprio**, legível em qualquer luz [O4].
  2. **Marcos de vida.** Nos chefes de covil, em 2/3 e 1/3 da vida aparece um escudo de 5 s, e nunca antes de 10 s de luta; **quebrou, não há invulnerabilidade** [O17]. A imprensa escreveu "removidas" [I9]; a nota diz que se contornam.
  3. **Barra de cambalear** (sistema 16).
  4. **Poção no meio da luta**, para o erro não ser o fim (conhecimento geral).
  5. **Justo para perto e para longe:** refizeram chefes que castigavam quem luta colado [O6].
- **O que se sente e decide:** primeiro medo, depois leitura, depois domínio. Morrer em 3 s para o jogador estraga isto [I3]; imunidade obrigatória também.
- **Liga-se com:** recebe dificuldade e build; manda para peça única, orgulho e história.
- **No Vilar hoje:** **a meio.** Bons avisos (0,69 a 1,2 s), investida contra quem foge, descoberto após errar (dano ×2), barra no alto. Chama gente a 66/33% ou 50%, **mas a regra não muda**. Domingos caiu em 16 s na medida antiga.
- **Recomendação:** **adaptar.** Em cada marco, **uma** regra nova: o chão encolhe, o golpe sai em dobro, ele larga a arma. Sem fase imune. Uma habilidade só dele por chefe. Alvo de 60 a 90 s. **Importante, depois da horda e das elites.**

## 16. Cambalear
- **O que é:** a barra que transforma controle em janela de dano no chefe.
- **Como funciona:** 2019: nasceu no lugar da imunidade, e a chefe Ashava **perdia as lâminas** ao cambalear [O2]. Mar/2026: enche cerca de 2× mais rápido, **não escoa**, e depois fica um tempo 5× mais difícil; +50% por membro do grupo [O11]. Contradição na mesma nota: a lista diz 20 s, o resumo diz 30 s.
- **O que se sente e decide:** "guardo a suprema para quando ele cair". Todo mundo contribui, até com gelo fraco.
- **Liga-se com:** recebe estados e golpes pesados; manda para suprema, recurso e respiro.
- **No Vilar hoje:** **tem.** 6 s de trava enchem; 3 s parado; não escoa; cada vez ×1,5, para sempre. **A barra não é desenhada em lugar nenhum:** o comentário em `interface/numeros.gd` promete-a no chefe, mas o código só desenha os ícones. O jogador não tem como saber que ela existe.
- **Recomendação:** **copiar o que eles aprenderam:** mostrar a barra embaixo da vida; trocar o ×1,5 eterno por resistência alta durante 20 s que depois passa. Em cada chefe, cair **muda algo** (solta a corda, perde o escudo). **Importante e barato.**

## 17. Morte
- **O que é:** o preço do erro.
- **Como funciona:** perde-se 10% da durabilidade das peças e volta-se perto; no modo Hardcore o personagem acaba [L]. No Fosso e na Torre o preço é **tempo**.
- **O que se sente e decide:** no modo normal, quase nada, de propósito: puxar grande tem de valer a tentativa.
- **Liga-se com:** recebe defesa, poção e densidade; manda para ousadia e ritmo.
- **No Vilar hoje:** **tem diferente.** Perde o exército e 10% da experiência do nível; volta em até 2 s num marco. Os quarteirões não terminados repovoam.
- **Recomendação:** **manter.** Perder o exército é o preço certo para este herói. Não acrescentar durabilidade: é viagem ao ferreiro sem decisão. Vigiar: o plano diz cerca de 0,1 morte por vale para o mediano, contra a meta de 0,3 a 1,2. **O jogo hoje é manso demais.** **Depois.**

## 18. Lacaios
- **O que é:** o exército que luta por nós.
- **Como funciona:** 6 guerreiros, 3 magos e 1 golem [L]. Golem focado faz os esqueletos focarem o mesmo alvo [O10]. Desde 2.1 o dano deles conta como do jogador [O9]. Em 2022 a Blizzard dizia que o exército inteiro cabia em 2 botões [O5]. Também **reduziram o brilho** deles para se ver a luta [O6].
- **O que se sente e decide:** ser general. Morre quando o exército faz tudo sozinho, ou quando não faz nada.
- **Liga-se com:** recebe corpos e peças; manda para espaço, isca, controle e corpos novos.
- **No Vilar hoje:** **a meio.** 7 no máximo, um tipo, sobem sozinhos a cada 3 s. São **31% do dano** na medida antiga, o que é bom. Contra 40 inimigos, 7 lacaios de 5 de dano somem.
- **Recomendação:** **adaptar.** Manter 7 no máximo por causa do celular e dar **peso**: seguram a frente (contam no cerco), e um deles pode ser grande. Dois jeitos novos sem modelo novo: um que atira, um que protege. Avançar vira a ordem que a horda respeita. Vida protegida por golpe, como os 30% deles [O7]. Qualquer visual novo é encomenda ao Estúdio de Personagens. **Importante.**

## 19. Mercenários
- **O que é:** um companheiro contratado, para quem joga sozinho.
- **Como funciona:** chegaram em 2024 com quatro: um de escudo, uma que cresce com matança, um que muda de forma e um arqueiro que marca alvos. Um acompanha, só no jogo solo; outro entra como **reforço** quando acontece um gatilho que o jogador escolhe. Há 10 níveis de confiança e moeda própria [O18].
- **O que se sente e decide:** tapar o buraco da build e um pouco de companhia.
- **Liga-se com:** recebe missões e uso; manda para build e loja própria.
- **No Vilar hoje:** **não tem.** Os lacaios ocupam o lugar.
- **Recomendação:** **não fazer agora.** Mais corpos na tela, mais fala, mais tela, para o herói que já tem exército. **Guardar uma ideia:** o **gatilho** ("quando eu usar a esquiva, um lacaio estoura") cabe na árvore. Voltar ao tema quando houver classe sem exército. **Depois.**

---

## O que eles tentaram e mudaram, e a lição

| Tentaram | O que aconteceu | Lição para nós |
|---|---|---|
| Chefe imune a controle | Trocado pela barra de cambalear [O2] | Todo botão serve no chefe |
| Fase em que o chefe não leva dano | Virou escudo que se quebra [O17] | Nunca parar a luta |
| Mais vida nos monstros | Subiu em 2.0 [O8]; o trabalho recente foi no comportamento | Mexer em alvos e perigo, não em vida |
| Elites irritantes no Fosso | Tiradas em 2026 [O11] | Poder que faz recomeçar é mau poder |
| Exército automático | Ganhou ordem em 2026 [O12] | Avançar vale ouro |
| Passivas na árvore | Tiradas em 2026 [O12] | Escolha dentro da habilidade |
| Câmera colada | Afastada em 2024 [O7b] | A horda pede distância |
| Densidade baixa no lançamento | Subiu em várias versões | O vazio é a primeira queixa |

---

## Ordem de trabalho proposta (escolha nossa)

1. **Um impacto por golpe**, não por alvo. Barato, e tem de vir antes.
2. **Limpar:** estouro do Cajado derruba o enxame; Estilhaço atravessa 4 ou 5; mana por alvo extra.
3. **Degrau 1 da horda** (14 vivos, grupos de 6 a 8). Medir fluidez, alvos por golpe e tempo de grupo.
4. **Corpos:** 12 a 15 no chão; Estalar usa corpo, sem mana.
5. **Puxada** e mira de área no monte.
6. **0,5 para 0,25 s**, com o dano do enxame ajustado junto.
7. **Elites** com 4 poderes e séquito.
8. **Degraus 2 e 3**, se a prova técnica deixar.
9. Mortes com assinatura, chefes com regra nova, barra de cambalear à vista.

**O que medir a cada passo:** alvos por golpe (hoje 1,29; meta 4 ou mais), tempo por grupo, tempo parado entre grupos (meta abaixo de 6 s na estrada), mortes por vale, quadros por segundo no celular.

---

## Lacunas

**Sem fonte (não inventei):**
- Tamanho oficial de um grupo e máximo de monstros na tela. Só há relatos.
- Tempo oficial de queda de comum, elite e chefe.
- Pausa de impacto, força do tremor, ângulo e distância da câmera.
- Quantos inimigos atacam ao mesmo tempo, ou se há fila como a nossa.
- Diferença exata de poderes entre campeão e elite hoje. O número 4 é de prévia de T11.
- Lista completa e números atuais dos poderes de elite: as descrições soltas vêm de guias antigos.
- Em que nível cada corpo e lacaio abre depois da árvore refeita em 3.0.

**Contradições:**
- Tempo da resistência a cambalear: 20 s ou 30 s, na mesma nota.
- Fase imune do chefe: a imprensa diz "removida", a nota diz contornável.
- Melhor build de Necromante no fim: os guias discordam.

**Do nosso lado:**
- Nada foi jogado nem medido. Os tempos do piloto são **anteriores** ao Cajado virar tiro.
- Falta saber quantos personagens o celular aguenta. Tudo acima do degrau 1 depende disso.
- Suprema: nível 6 nos dados, 8 no livro.
- O código que afasta uns dos outros compara todos com todos, a cada passo: 16 personagens são 120 pares, 48 são 1.128. É conta, não medida; a prova técnica deve olhar para isto.

**Só o usuário jogando responde:** se o golpe tem peso, se a horda dá medo ou só confusão, se a câmera mais longe ainda é gostosa, e se "manso demais" é o que ele sente.

---

## Fontes

**Oficiais (Blizzard)**
- [O1] Famílias e papéis, fev/2020: https://news.blizzard.com/en-us/article/23308274
- [O2] Visão geral, 2019: https://news.blizzard.com/en-us/diablo3/23189677
- [O3] Som, out/2021: https://news.blizzard.com/en-us/diablo4/23731236
- [O4] Efeitos, dez/2021: https://news.blizzard.com/en-us/diablo4/23746639
- [O5] Necromante, jun/2022: https://news.blizzard.com/en-us/diablo4/23816542
- [O6] Mudanças após o teste, 2023: https://news.blizzard.com/en-us/diablo4/23938289
- [O7] Notas 1.0 a 1.2: https://news.blizzard.com/en-us/diablo4/24092662
- [O7b] Notas 1.3 a 1.5: https://news.blizzard.com/en-us/article/24140806
- [O8] Notas 2.0: https://news.blizzard.com/en-us/article/24140808
- [O9] Notas 2.1: https://news.blizzard.com/en-us/article/24171214
- [O10] Temporada 11 (2.5): https://news.blizzard.com/en-us/article/24244466 · resumo: https://news.blizzard.com/en-us/article/24244465 · teste: https://news.blizzard.com/en-gb/article/24242857
- [O11] Notas 2.6, mar/2026: https://news.blizzard.com/en-gb/article/24266869
- [O12] Notas 3.0, abr/2026: https://news.blizzard.com/en-us/article/24271857 · expansão: https://news.blizzard.com/en-us/article/24267729
- [O13] Espiritual: https://news.blizzard.com/en-us/diablo4/24107497
- [O14] Paladino: https://news.blizzard.com/en-us/article/24244399
- [O15] Bruxo: https://news.blizzard.com/en-us/article/24267728
- [O16] Notas 3.3, nov/2026: https://news.blizzard.com/en-us/article/24316980
- [O17] Notas 2.4: https://news.blizzard.com/en-us/article/24222917
- [O18] Mercenários: https://news.blizzard.com/en-us/article/24128995

**Imprensa e outros** (lidos em trecho de pesquisa, não na página inteira)
- [I1] PCGamesN, inimigos da T11: https://www.pcgamesn.com/diablo-4/season-11-enemy-rework-loot-changes
- [I2] Entrevista sobre combate: https://www.purediablo.com/diablo-4-interview-on-combat
- [I3] PC Gamer, chefes: https://www.pcgamer.com/games/rpg/path-of-exile-2s-bosses-would-crush-diablo-4s-in-a-fight-and-im-speaking-from-first-hand-experience/
- [I4] Pausa e tremor em jogos em geral: https://swordarcade.xyz/guides/game-feel-hitstop-and-screen-shake/
- [I5] Câmera na temporada 4 (Dexerto): https://www.dexerto.com/diablo/diablo-4-camera-zoom-out-season-4-update-2604291/
- [I6] Diablo Immortal, controles: TechRadar e GameSpot, por trecho; **sem link guardado**
- [I7] Mecânicas de classe: PC Gamer e Segmentnext, por trecho; **sem link guardado**. São guias antigos: níveis e números podem ter mudado em 3.x
- [I8] PCGamesN, densidade: https://www.pcgamesn.com/diablo-4/monster-density
- [I9] GameSpot, imunidade dos chefes: https://www.gamespot.com/articles/diablo-4-season-10-finally-ditches-boss-immunity-phases/1100-6534787/

**Jogadores (opinião)**
- [J1] Fosso: https://us.forums.blizzard.com/en/d4/t/pit-mob-density-is-absolutely-atrocious-double-packs-sizes-at-a-minimum/247750
- [J2] Densidade: https://us.forums.blizzard.com/en/d4/t/mob-density-anyone-else-feel-like-its-lacking/46105

**Do estúdio:** `revisao/diablo4-luta.md` [L], `plano.md`, `combate.md`, `equilibrio-b1a.md`, `projeto/dados/` e o código da luta.
