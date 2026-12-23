# Vilar do Ermo: GDD

Todos os números estão em `projeto/dados/regras.json`, que manda se houver diferença. Aqui, tempo
é real, já dividido pelo ritmo da animação. No JSON, campo `_anim_s` é posição dentro da animação.

## 1. Em uma frase
O jogador é o Venâncio, derruba camponeses e **ergue** cada corpo como lacaio ou **colhe** o calor
dele para se curar, enquanto os vizinhos que sobram cercam o frade e desfazem o exército.

## 2. Ciclo
- **A cada 10 s:** escapar do machado, derrubar alguém, decidir o que fazer com o corpo.
- **A cada partida (2 a 3 min):** atravessar um bairro, grupo por grupo, e tomá-lo.
- **Entre partidas:** cada bairro tomado dá um kit, que aumenta o calor máximo.

## 3. Decisões
**Calor** é a vida e também a moeda do chamado. **Memória** são três contas do terço: cada lacaio de
pé ocupa uma.

| Decisão | De um lado | Do outro |
|---|---|---|
| O que fazer com o corpo | **Erguer:** custa 15 de calor, dá um lacaio | **Colher:** devolve 35 (Cepo) ou 20 (Restolha) |
| Quando | **Agora:** o espanto para os vizinhos por 1 s, mas ele fica 1,8 s sem andar | **Depois:** mais seguro, mas o corpo some em 14 s |
| Quem derrubar primeiro | **Restolha:** cai em 2 golpes e é quem desfaz lacaio | **Cepo:** é quem mais fere o frade; o corpo dele vale mais calor |
| Como abrir o Cepo | Sair do golpe e bater enquanto a lâmina está presa (dano em dobro) | Deixar um lacaio receber o machado e bater nesse tempo |

Nenhum extremo deve vencer com folga; a conta está na seção 6.

## 4. Regras

### Controles
Polegar esquerdo anda: até 0,45 de inclinação, 1,0 m/s; acima, 3,4 m/s. São **três botões** à
direita: **Atacar** (grande), **Erguer** e **Colher**. Pausa fica no canto. Botão apertado durante
outra ação é guardado por 0,15 s. No teclado: espaço, E e Q.

### Equipes
Há duas, *frade* e *vila*. Golpe só acerta a outra equipe. Lacaio não bloqueia a passagem do Venâncio.

### Atacar (`attack`)
- **Gatilho:** botão. Vira para o inimigo mais perto na mira (2,5 m) e golpeia.
- **Efeito:** aos 0,33 s, 15 de dano no inimigo mais perto do cone (1,7 m). Só um alvo.
- **Limite:** pode andar ou golpear de novo aos 0,6 s.
- **Bordas:** tropeçar antes de 0,33 s anula o golpe. Sem alvo, golpeia o ar.

### Corpo
- **Gatilho:** a `death` do camponês termina. Antes disso não dá para usar.
- **Efeito:** um anel verde-água no chão, mais largo no Cepo. O corpo usável mais perto, até 2,5 m, tem
  o anel mais forte: é nele que Erguer e Colher agem. Corpo não bloqueia ninguém.
- **Limite:** dura 14 s; nos últimos 4 s o anel pisca. Depois afunda em 0,6 s e não serve mais.
- **Bordas:** no máximo 4 no chão; se vier o 5º, o mais antigo sem uso afunda. Durante o Erguer ou o
  Colher, o relógio dele para. Se a ação for interrompida, volta a contar com pelo menos 2 s.

### Erguer (`summon` do Venâncio com `spawn` do lacaio, ritmo 1,25 nos dois)

| Tempo | O que acontece |
|---|---|
| 0 s | Vira para o corpo; `summon` e `spawn` começam juntos, o lacaio ainda sob o chão |
| 0,32 s | Campainha: um toque só |
| **1,01 s** | **Efeito:** cobra 15 de calor, ocupa uma conta, o corpo afunda e o **espanto** acontece |
| 1,79 s | Venâncio pode andar e agir (cancela com mistura de 0,15 s) |
| 2,38 s | O lacaio fica pronto: só agora luta e pode ser atingido |

- **Espanto:** camponeses a até 5 m do corpo param por 1 s, olhando para ele. Golpe já começado
  continua. Cada um só se espanta de novo depois de 8 s.
- **Recusa** (som seco, o botão treme, nada é gasto): sem corpo ao alcance, 3 lacaios de pé, ou calor
  que ficaria abaixo de 1. O botão já aparece apagado nesses casos.
- **Atacar durante o chamado:** antes de 1,01 s, desiste e golpeia; nada é gasto e o corpo fica. Entre
  1,01 e 1,79 s, vale só o botão guardado.
- **Direcional durante o chamado:** não cancela. O polegar costuma estar apertado.
- **Apanhar durante o chamado:** antes de 1,01 s, perde calor, tropeça e o chamado falha; o
  lacaio some sob o chão em 0,2 s, nada é cobrado e o corpo fica. Depois, perde calor, mas não tropeça, e o
  lacaio nasce.
- **Cair durante o chamado:** é derrota, com ou sem lacaio nascendo.
- **O calor mudou no meio:** a condição de calor é conferida de novo aos 1,01 s; se falhar, conta como recusa.

### Colher (`cast`)
- **Gatilho:** botão, com corpo ao alcance e calor abaixo do máximo. Senão, recusa.
- **Efeito:** aos 0,70 s o calor do corpo passa para ele, até o máximo, e o corpo afunda.
- **Limite:** livre aos 0,97 s. É mais rápido que erguer, de propósito: é a saída do aperto.
- **Bordas:** apanhar antes de 0,70 s interrompe e o corpo fica; depois, não tropeça até os 0,97 s.
  Atacar antes de 0,70 s desiste.

### Dano no Venâncio
Perde calor, toca `hit` (0,6 s) e fica 0,5 s sem receber outro dano. Só volta a tropeçar depois de 1,5 s;
nesse meio-tempo perde calor sem perder o controle. A partida começa com o calor no máximo; ele não cai nem volta sozinho.

### Lacaio
- **Gatilho:** luta sozinho com o inimigo mais perto (6 m), desde que o alvo esteja a até 9 m do
  Venâncio. Sem alvo, segue a 1,8 m dele. Ele não persegue.
- **Efeito:** 10 de dano aos 0,63 s, um golpe a cada 2,6 s, mais ou menos. Tem 45 de vida.
- **Limite:** 3 de pé. O que está nascendo já conta. Passa de um grupo para o outro.
- **Cai:** toca `death`, apaga o risco do crânio, libera a conta na hora e some. **Não deixa corpo.**
- **Bordas:** a mais de 12 m do Venâncio por 2 s, ressurge perto dele com `spawn`, com a mesma vida.
  Para mudar de zona, passa primeiro pelo ponto de `passagens`.

### Medo da vila (vale para Cepo e Restolha)

| Quando | O que se vê |
|---|---|
| O grupo percebe o frade | Um só toca `alert` e avisa; os outros viram para ele. Quem apanha durante o aviso vai lutar |
| Está sem vez de atacar | Fica a 3 ou 4 m. A cada 3 a 5 s vira o corpo para o vizinho mais perto por 0,5 s |
| Ganha a vez | Chega a 2,2 m, **para e hesita**, e só então avança e golpeia |
| Um vizinho cai a até 5 m | Vira as costas, corre 2,5 m, para, olha outro vizinho e volta (no máximo a cada 6 s) |
| Um vizinho é erguido | Espanto de 1 s |
| Sobrou sozinho no grupo | Hesita o dobro do tempo |

- **Vez de atacar:** no máximo 2 contra o Venâncio e 1 por lacaio. A vez passa adiante depois do golpe, ao
  tropeçar, recuar ou cair.
- **Não andar de costas:** não há animação. Recuar é virar e correr.
- **Percebem o frade** no gatilho do grupo ou quando um deles apanha.

### Avanço e tranqueiras
- **Gatilho:** cada grupo entra por `gatilho` em `regras.json`: passar de um ponto, ou restarem N vivos do
  grupo anterior.
- **Efeito:** uma pilha de lenha fecha cada ponta da ponte. Vencido o grupo indicado, ela abre em 0,6 s.
- **Limite:** 5 inimigos vivos; quem passar disso espera a vaga.
- **Bordas:** voltar é livre. Sem inimigo à vista, uma seta no chão mostra o caminho.

## 5. Elenco

| Quem | Papel | Golpe | Fraqueza | Como o jogador percebe |
|---|---|---|---|---|
| **Venâncio** | Jogador | Báculo, 15, aos 0,33 s | Parado ao chamar | Calor na barra, contas no terço |
| **Lacaio** | Aliado, isca | Roçadoura, 10, aos 0,63 s | Perde de qualquer um sozinho | Risco verde-água no crânio |
| **Cepo** (Estêvão) | Lento, pesado, vai no frade | Machado, 18, aos **0,67 s** | De 0,71 a 1,45 s a lâmina está presa: dano em dobro | Machado sobe atrás do ombro; bloco claro |
| **Restolha** (Constança) | Rápida, caça lacaio | Foice, 7 (**20 em lacaio**), aos **0,43 s** | Pouca vida; qualquer golpe a interrompe | Foice sobe; disco de palha |

- **Mira:** o Cepo para de girar aos 0,35 s, e sobra 0,32 s para sair do cone (1,1 m correndo). A
  Restolha trava aos 0,20 s: é mais fácil interrompê-la do que fugir.
- **Cepo e tropeço:** não tropeça durante o ataque; o dano em dobro aparece em clarão e som mais grave. Fora
  do ataque, tropeça no máximo a cada 2 s.
- **Cepo errou:** a lâmina **fica presa do mesmo jeito**. O `animacao.md` sugere pular esse trecho; aqui
  ele é a recompensa da esquiva. Terra levantada no ponto disfarça a lâmina parada no ar.
- **Alvo do Cepo:** o Venâncio, mas golpeia o lacaio que estiver a até 1,5 m. **Da Restolha:** o lacaio
  mais perto (7 m); sem lacaio, o Venâncio.

## 6. Contas

| | Golpes do Venâncio | Golpes de um lacaio | Derruba o Venâncio | Derruba um lacaio |
|---|---|---|---|---|
| **Cepo** (60) | 4, ou 2 com a lâmina presa | 6 | 6 golpes (7 com kit 1) | 2 golpes |
| **Restolha** (30) | 2 | 3 | 15 golpes (18 com kit 1) | 3 golpes |

Na fatia são **14 camponeses, 6 Cepos e 8 Restolhas**: 600 de vida para derrubar e 370 de calor nos corpos.

**Medido em 2026-12-23** (`tecnica.md`): a partida dura cerca de 1 min 30 s, e o dano foi reduzido para
18 e 7 porque o piloto iniciante quase não vencia. A tabela abaixo é a previsão antiga, com 25 e 10.

**Estimativa inicial.** Supõe um golpe do Venâncio a cada 1,6 s, luta 50% mais longa por
esquiva, metade dos golpes inimigos evitada e 1,8 lacaio de pé em média.

| Jeito de jogar | Luta | Calor gasto | Calor disponível | Resultado previsto |
|---|---|---|---|---|
| Só colher | 96 s | 480 em dano | 100 + 370 | No limite, e mais longa |
| Só erguer | 63 s | 220 em dano, 90 em chamados | 100 | Perde |
| Misturar (erguer 5 Restolhas, colher o resto) | 63 s | 220 em dano, 75 em chamados | 100 + 270 | Vence com 75 de sobra |

Duração prevista: 63 s de luta, uns 25 s com corpos, 25 s andando e 16 s de entradas. Dá **cerca de 2 min 10 s**,
e 3 min para quem está aprendendo. Ajuste pela medida do robô, nesta ordem: `dano` dos inimigos,
`calor_do_corpo`, `custo_calor`.

## 7. Vitória, derrota e recomeço
- **Vitória:** cai o último do grupo `portas`. Depois de 1 s, Venâncio toca a campainha (`summon`) e **todos os
  corpos no chão se erguem**, sem custo nem limite de contas. Aos 3 s vem o painel: bairro tomado, tempo, melhor tempo
  e o Kit de Couro no corpo dele. "Jogar de novo" já começa com o kit (calor máximo 120).
- **Derrota:** o calor chega a zero. Toca `death`, os lacaios caem juntos e os camponeses param. Aos
  0,8 s vem o painel com quem o derrubou ("o Cepo" ou "a Restolha") e "De novo".
- **Os dois ao mesmo tempo:** vale a derrota.
- **Recomeço:** do início do bairro, sem recarregar a página, em menos de 2 s do toque até poder andar.
- **Salvar:** bairros tomados, kit e melhor tempo. App fora da tela pausa o jogo.

## 8. Campanha

| # | Bairro | Quem defende | Kit ao vencer |
|---|---|---|---|
| 1 | Entrada da ponte | Estêvão, o Cepo; Constança, a Restolha | 1, de Couro |
| 2 | Taberna e ferraria | Guiomar, a Tranca; Domingos, o Cravo | 2, de Ferro |
| 3 | Monte dos castanheiros | Afonso, o Pedrisco; Sancha, a Garça | 3, de Aço |
| 4 | Vau e lavadouro | Catarina, a Rã | 4, Gravado |
| 5 | Forno de todos | Maria, a Fornada | 5, Encantado |
| 6 | Igreja e adro | Martim, o Vara; Pero, o Moinha | 6, do Abismo |

## 9. Fatia: entrada da ponte
Faixa de 42 m. O avanço é o eixo −Z, que na tela sobe para a direita: posição = `(x, 0, -avanco)`.

| Zona | Avanço | Largura | O que é |
|---|---|---|---|
| Estrada | 0 a 14 m | 12 m | Terra batida e castanheiros; Venâncio começa nos 3 m |
| Ponte | 14 a 24 m | 5 m | Pedra, com parapeito; rio que não se atravessa; lenha nas duas pontas |
| Largo | 24 a 42 m | 16 m | Primeiras casas; duas portas de onde sai o reforço |

| Grupo | Quem | Entra quando | Ensina |
|---|---|---|---|
| `vigia` | 1 Restolha | Avanço de 4,5 m | Bater e usar o corpo; com calor cheio, só Erguer acende |
| `cepo_da_estrada` | 1 Cepo | 7 s depois da vigia cair | Esquivar e punir; a lenha 1 abre |
| `ponte` | 2 Cepos, 1 Restolha | Avanço de 14,5 m | Lacaio como isca no aperto; a lenha 2 abre |
| `largo` | 3 Restolhas, 1 Cepo | Avanço de 25,5 m | Proteger o exército |
| `portas` | 3 Restolhas, 2 Cepos | 3 s depois de restar 1 do `largo` | Tudo junto |

**Teto de peso:** 9 combatentes vivos (Venâncio, 3 lacaios e 5 inimigos) e 4 corpos.

| No pior quadro | Desenhos | Triângulos |
|---|---|---|
| Venâncio (42 desenhos no visual base; 103 mil triângulos no kit 1) | 42 | 103 mil |
| 3 lacaios, 5 inimigos e 4 corpos | 12 | 57 mil |
| Sombras simples | 9 | 2 mil |
| Cenário, no máximo | 45 | 50 mil |
| Interface e anéis, no máximo | 20 | 1 mil |
| **Total** | **128 de 150** | **213 mil de 250 mil** |

A sombra real dobraria o Venâncio e estouraria o teto. Por isso cada personagem projeta a sombra de uma
forma simples invisível, de até 200 triângulos (`SHADOWS_ONLY`), com a sombra da própria malha desligada.

**Fora da fatia:** bairros 2 a 6, kits 2 a 6, ataque à distância, ordens aos lacaios, loja e falas.

### Avisos ao Programador (lidos em `nucleo/`)
- `Ator._trocar` muda `speed_scale` e `agir` não o devolve a 1: golpe dado correndo sairia 1,4 vez mais rápido.
  Zere em `agir`, senão todos os tempos daqui falham.
- `Lutador._ao_impacto` dá dano em qualquer ação com impacto, e `cast` tem um. Filtre por `attack`.
- `summon` não está em `impactos`: use `efeito_anim_s`, pela posição da animação.
- `alvo_a_frente` não conhece equipes, e `apanhar` sempre toca `hit`, mesmo no meio do chamado.
- `ocupado()` só libera no fim da animação; os tempos `livre_anim_s` precisam cancelar antes.

## 10. Critérios (sim ou não)
1. A partida começa, e dá para vencer e para perder usando só o toque.
2. Erguer com sucesso tira 15 de calor, ocupa uma conta e deixa um lacaio que luta sozinho.
3. Apanhar antes de 1,01 s do chamado não gasta calor, não cria lacaio e deixa o corpo no chão.
4. Apanhar depois de 1,01 s tira calor, e o lacaio nasce mesmo assim.
5. Com 3 lacaios de pé, Erguer é recusado; quando um cai, volta a funcionar.
6. Colher devolve 35 no Cepo e 20 na Restolha, nunca passa do máximo, e o corpo some.
7. Um corpo sem uso pisca e some 14 s depois de o anel aparecer.
8. O Cepo com a lâmina presa cai em 2 golpes do Venâncio; fora disso, em 4.
9. Nunca há mais de 5 camponeses vivos, nem mais de 2 golpeando o Venâncio ao mesmo tempo; quando um cai, quem está perto recua.
10. Do toque em "De novo" até poder andar passam menos de 2 s, e o pior quadro respeita 150 desenhos e 250 mil triângulos.

## 11. Encomendas

| Para | O quê | Trava a fatia? |
|---|---|---|
| Personagens | Versão leve do Venâncio com kits: até 30 mil triângulos e 8 desenhos | Não, mas ocupa quase metade do teto |
| Personagens | Animações dos outros oito camponeses, a partir do bairro 2 | Não |
| Personagens | Andar de costas, de frente para o perigo, para Estêvão e Constança | Não; hoje eles viram e correm |
| Personagens | Ataque do Estêvão que erra, com a lâmina no chão | Não; hoje a terra disfarça |
| Arte | Estrada, ponte, largo, pilha de lenha, anel do corpo, terra levantada, clarão | Sim |
| Som | Campainha, espanto, calor colhido, recusa, machado preso, lenha abrindo, vitória e derrota | Não |
| Interface | Barra de calor, três contas, três botões com estado apagado, painéis, seta | Sim |
