# Ouro e mosteiro
**O que é.** De onde vem o ouro, o que ele compra, e as três coisas do pátio: a mercadora, o Ferreiro e o baú. Etapa B3.
**Para que serve.** Dar destino ao que eu apanho e não visto. A queda dá sorte; o ouro dá escolha.

## Decidido
1. **Duas moedas.** **Ouro** vem de lutar e de vender. **Ferro** só vem de desmanchar peça. Cada peça que sobra é uma escolha: *falta Ferro, desmancha; não falta, vende.*
2. **Desfazer acaba.** Já não se troca peça por experiência em lado nenhum. A experiência que se perde (meio nível na jornada) passa para as cidades: `xp_por_conquista` sobe de 40 para 75.
3. **Nada falha, nada muda de cara.** Melhorar e Trocar linha dão sempre certo, e a peça fica com o mesmo aspecto.
4. **Morrer não tira ouro.** Morrer já custa o exército e parte da experiência. Também não há conserto pago.

### De onde vem o ouro
| Fonte | Ouro | Quando se vê |
|---|---|---|
| Inimigo comum | 2 | entra calado |
| Elite; chefe | 20; 80 | "+20" sobre quem caiu |
| Baú de campo; baú de quarteirão; evento | 30; 40; 40 | "+30" sobre o baú |
| Cidade tomada pela primeira vez | 50 × peso dela: 50, 150, 250 | na tela de conquista |
| Tributo de cada cidade tomada | 8 por minuto, guarda até 80 | ao recolher no Santuário dela |
| Vender | a tabela dos preços | na loja |

- Cada valor, menos o tributo e a venda, multiplica por **1 + 0,15 × F** do lugar, pelo ouro da dificuldade (Difícil 1,25) e pela linha de Experiência e ouro das botas.
- **Vai direto para a bolsa.** Não há moeda no chão: no celular seria mais uma coisa a apanhar.
- Queda feita por lacaio vale igual. Cidade **retomada** não paga outra vez o prêmio.
- No Tormento, `ouro_vezes` vai de 1,4 a 2,4. Os prêmios de Masmorra e o preço de trocar páginas, em `../builds.md`, estão na escala antiga: refazer na etapa 3.

### Aldara, a mercadora
1. **Vende 6 peças,** uma por encaixe: 1 Rara e 5 Mágicas, com o Poder que as quedas têm naquele momento. **Uma é sempre do Couro da Cova e outra do Manto de Finados.** Nunca vende Comum nem Lendário: o melhor continua a cair.
2. **Renova** a cada 10 minutos de jogo e a cada cidade tomada pela primeira vez. O relógio está à vista. Peça comprada deixa o lugar vazio até lá.
3. **Compra tudo.** Comprar custa 5 vezes o que ela paga.
4. **Recompra:** as últimas 6 vendidas voltam pelo mesmo preço, até fechar a tela. É a rede para o toque errado.

### Rui, o Ferreiro
1. **Desmanchar.** Dá Ferro pela raridade, e devolve metade do Ferro gasto a melhorar a peça.
2. **Melhorar.** +2 de Poder, até 5 vezes por peça, sem passar do teto da dificuldade (30 no Normal). O ouro a cada 10 de Poder é 20, 30, 45, 65 e 90; o Ferro é 1, 1, 1, 2 e 2. Rara custa 1,5 vez o ouro; Lendária, o dobro. O último passo que toca no teto dá só o que falta e custa inteiro.
3. **Trocar linha.** Paga, e o jogo mostra **3 linhas**; ele fica com uma delas ou com a antiga. Depois da primeira vez, é sempre a mesma linha daquela peça. O preço sobe metade a cada troca, até 4 vezes. As 3 são diferentes entre si e nenhuma repete outra da peça.
4. **Na etapa 2:** Gravar, e o Livro de poderes, em [lendários e Ultimate](lendarios-e-ultimate.md). **Na etapa 3:** trocar o atributo, que só existe em peça de Poder 40.

<!-- PRECOS -->
| Peça | Vende por | Compra por | Desmancha em Ferro | As cinco melhorias | Trocar linha: 1ª, 2ª, 5ª vez |
|---|---|---|---|---|---|
| Comum, Poder 10 | 8 | não há | 1 | 385 e 13 Fe | não tem linha |
| Mágico, Poder 10 | 20 | 100 | 2 | 385 e 13 Fe | 100 e 2 Fe, 150 e 3 Fe, 400 e 8 Fe |
| Mágico, Poder 20 | 40 | 200 | 2 | 635 e 20 Fe | 200 e 4 Fe, 300 e 6 Fe, 800 e 16 Fe |
| Raro, Poder 20 | 120 | 600 | 5 | 953 e 20 Fe | 300 e 4 Fe, 450 e 6 Fe, 1 200 e 16 Fe |
| Raro, Poder 30 | 180 | 900 | 5 | já no teto | 450 e 6 Fe, 675 e 9 Fe, 1 800 e 24 Fe |
| Lendário, Poder 30 | 540 | não há | 12 | já no teto | 600 e 6 Fe, 900 e 9 Fe, 2 400 e 24 Fe |
<!-- FIM PRECOS -->

### Bolsa e baú
1. **Bolsa de 24** (hoje são 12). Bolsa cheia: a peça fica no chão e o jogo diz "Bolsa cheia". Uma vez por minuto, não a cada peça.
   **Rara e Lendária nunca se perdem.** A que ele não apanhou vai para o baú quando a cidade é tomada ou quando sai do chão por qualquer motivo: ele afastou-se 45 m, viajou, caiu, fechou o jogo, acabou o tempo dela, ou o chão já tinha 6. Um recado só, no fim: "3 peças foram para o baú". Comuns e Mágicas perdem-se, como hoje. **Assim, bolsa cheia nunca obriga a sair de um cerco.**
2. **Baú de 40,** grátis, no pátio, com tudo o que lá se deixou salvo. Só se abre ali. Cheio: a Rara que chega do chão vira 5 de Ferro; a Lendária entra na mesma, e o baú passa dos 40 até ele arrumar. Não cresce e não se paga.
3. **Trancar:** peça trancada ou vestida não se vende nem se desmancha, nem à mão nem pelos botões de muitas.

### Para o Programador: a peça melhorada
- Guarda `de` (Poder e linhas de nascença), `melhorias`, `ferro` gasto, `trocas` e `linha_trocada`. Peça do save velho entra com tudo a zero e `de` igual ao que tem.
- **Recalcula sempre de `de`,** nunca do último número. Linha fixa: nascença × Poder novo ÷ Poder de nascença. Linha sorteada: nascença × (0,6 + 0,02 × Poder novo) ÷ (0,6 + 0,02 × Poder de nascença). Linha trocada sorteia-se já no Poder de nascença e entra em `de`.
- **Trocar linha:** desconta, sorteia e **salva antes de mostrar**. Fechar o jogo não dá outra sorte: ao voltar, as mesmas 3 estão à espera. A montra e o relógio dela também se salvam.
- Todos os números: `dados/comum/jogo/ouro.json`. No save, `tinta` passa a `ouro` e entra `ferro`.

## As contas
Jornada do piloto mediano no Normal, com a B3 pronta: **256 quedas em 13 minutos e 2 359 de ouro, medidos** em 16 jornadas (9,2 por queda). No Difícil, 3 061. A tabela é conta, já com o prêmio de cidade da etapa 2, e dá 13% a mais.
<!-- ENTRA -->
| Até tomar | Quem cai | Baús e eventos | Cidade tomada | Tributo | Total |
|---|---|---|---|---|---|
| Casal | 158 | 40 | 50 | 0 | **248** |
| Vilar | 426 | 195 | 195 | 34 | **850** |
| Pedralva | 733 | 368 | 400 | 78 | **1 579** |
| 20 minutos com o vale tomado | 870 | 224 | 0 | 336 | **1 430** |
<!-- FIM ENTRA -->

O que ele faz com isso, em 400 jornadas simuladas:
<!-- SAI -->
| Ao voltar de | Peças para arrumar | Ouro na mão | Ferro na mão | Compra | Melhora | Sobra de ouro | Poder médio, contra quem não gasta |
|---|---|---|---|---|---|---|---|
| Casal | 2 | 248 | 2 | 0,7 peças | 2 vezes | 58 | 8 contra 7 |
| Vilar | 10 | 908 | 17 | 1,6 peças | 5 vezes | 18 | 19 contra 15 |
| Pedralva | 16 | 1 597 | 38 | 1,0 peças | 6 vezes | 29 | 26 contra 21 |
| 20 minutos com o vale tomado | 22 | 1 527 | 54 | 0,1 peças | 5 vezes | 85 | 29 contra 26 |
<!-- FIM SAI -->

- **Depois do Casal:** uma peça Mágica, ou guardar para uma melhor. O Ferro dá para duas melhorias.
- **Depois de Vilar:** uma Rara que lhe sirva, ou duas Mágicas e as primeiras melhorias. O ouro paga perto de um quinto do que ele quereria.
- **Depois de Pedralva:** paga quatro décimos. Quem gasta tem uns 4 de Poder a mais em cada peça, e isso são só **3 a 5% de dano e 4 a 6% de resistência**. O ouro não resolve a luta por ele.
- **Depois de tomar o vale:** sobra a troca de linhas, que segura o ouro por **3 horas**. No Difícil, por volta de 2 horas e 40. Daí em diante o ouro junta-se, até o Tormento e as Masmorras.
- **Só vender** deixa montes de ouro e nenhuma melhoria. **Só desmanchar** rende quase o mesmo que escolher durante a jornada, porque o Ferro é o que falta; depois do vale começa a sobrar Ferro.

`python3 livro/economia.py` refaz tudo e **falha** se a conta sair da meta. O `conferir.py` também o chama.

## As duas armaduras novas
As duas caem como as outras a partir da **primeira cidade tomada**, e estão sempre na banca da Aldara. As linhas próprias e o efeito das três peças estão em [armaduras](armaduras.md).

| | Para quem | O que se sente |
|---|---|---|
| **Couro da Cova** | Quem bate de perto: a build **Coveiro**, com a Pá | Cola no inimigo, bate mais vezes, e a pancada segura a vida |
| **Manto de Finados** | Quem conjura de longe: a build **Fogueira**, com cajado | Esquiva, e a habilidade seguinte sai por metade |

- Nenhuma linha fixa repete as das cinco de hoje, que ficam para quem manda nos lacaios.
- **Passo do Couro da Cova:** só com arma de perto, só para um alvo entre o alcance e 1 m além dele. Não atravessa parede nem gente. Não conta como esquiva.
- **Metade da mana do Manto:** desconta primeiro o Menos custo, depois corta a meio. Vale para uma habilidade; Ultimate não conta. Só volta a valer 10 s depois.
- **Roubo de vida das Luvas** soma com o das linhas e fica no mesmo teto de 1% da vida por segundo.
- **Força:** na busca da pior combinação, com o que existe até a B3, a pior passa a melhor build em **8%**. Com tudo o que está desenhado até ao Tormento 6, em **47%**; o teto é 50%. O Manto chegou a passar do teto (152%) e foi cortado a metade: é o primeiro a vigiar.

## As telas
Celular deitado. Em pausa enquanto a tela está aberta. O ouro e o Ferro ficam no canto de cima, à direita, só nestas telas e na ficha.

| Tela | O que se vê | Toques |
|---|---|---|
| **Aldara** | À esquerda, 6 peças grandes com preço e o relógio. À direita, a bolsa. Em cima, *Comprar, Vender, Recomprar* | Comprar: peça, "Comprar 200". **2** |
| **Vender** | A bolsa inteira, preço em cada peça; embaixo, "Vender Comuns" e "Vender até Mágicos" | Uma: **2**. Muitas: botão, confirmar. **2** |
| **Rui** | Em cima, *Desmanchar, Melhorar, Trocar linha*. À esquerda, vestidas e bolsa. À direita, a peça | |
| **Melhorar** | "Poder 20 → 22", cada linha com o número de agora e o novo, 5 pontos com os já feitos, ouro e Ferro | Peça, "Melhorar". **2**, e mais 1 por passo |
| **Trocar linha** | As linhas da peça; depois de pagar, a antiga e as 3 novas lado a lado | Peça, linha, "Trocar", escolher. **4** |
| **Baú** | Bolsa à esquerda, baú à direita, com ordenar | Peça, "Guardar" ou "Tirar". **2** |

- Tocar numa peça mostra a comparação com a vestida, igual à da bolsa.
- Falta ouro ou Ferro: o preço fica vermelho e o botão, cinza, com o que falta escrito. Vender Rara ou Lendária sozinha pede confirmação.
- **Bolsa cheia no mosteiro:** Rui, "até Mágicos", confirmar; Aldara, vender as Raras que não servem. Cerca de 9 toques com o "Usar" e as abas; menos de um minuto.

### Onde estão e o que dizem
No pátio, entre a nave e o Santuário, longe deste para o botão "Usar" não se confundir. **Rui** à esquerda, virado a 45°, com o malho à vista. **Aldara** ao meio, de frente para a câmera. **Telo** à direita, de costas para Rui, na B4. O **baú** à frente deles. Alcance de 2 m. Só o malho de Rui se ouve no pátio.

| Quando | Aldara | Rui |
|---|---|---|
| Primeira vez | "Aldara, a Troca. Morri na peste. A banca continua aberta." | "Rui, o Bigorna. Fiz todas as fechaduras daqui. Uma foi forçada." |
| Ao chegar | "Chegue mais. Olhar é de graça; tocar, conversamos." | "Ponha na bancada. Devagar, que ela é mais velha que nós." |
| Tomou cidade desde a última visita | "Voltou com a bolsa cheia. Assim é que eu gosto de freguesia." | "A arma voltou torta. Bom sinal: acertou em alguma coisa." |
| Caiu desde a última visita | "Perdeu muito? Respire. Um de nós dois ainda consegue." | "O ferro aguentou. O resto não é do meu ofício." |
| Não chega para nada | "Sem ouro? Eu também não tenho pulso, e cá estamos." | "Sem ferro não há milagre. Com ferro também não, mas há conserto." |
| Ao fechar | "Vá. Se não voltar, eu guardo o seu troco." | "Vá com cuidado. Com a peça, digo. Deu trabalho." |

As falas são do roteiro deles, sem mudar uma palavra. Uma por visita, em cima da tela.

## O que pode dar errado
| Risco | Como está fechado |
|---|---|
| Ouro sem fim a comprar e vender | Vender dá um quinto da compra; a recompra é pelo mesmo preço |
| Melhorar para vender | A conta prova que se perde em toda raridade e todo Poder |
| Melhorar para desmanchar | Volta só metade do Ferro, arredondada para baixo, e nenhum ouro |
| Perder e retomar cidade pelo prêmio | Só paga na primeira vez |
| Sair e entrar para a banca mudar | O relógio conta tempo de jogo e está no save |
| Fechar o jogo na troca de linha | Salva antes de mostrar |
| Vender a peça boa sem querer | Trancar, confirmar Raras, recompra |
| Ninguém compra nada | O preço a baixar primeiro é o da compra; o piloto diz |

## Está pronto quando (sim ou não)
1. Derrubar um inimigo, abrir um baú e tomar uma cidade sobem o ouro nos valores da tabela.
2. Não há "Desfazer" nem "exp" em nenhuma tela de peça.
3. A banca tem 6 peças, com uma de cada armadura nova, e não muda ao sair e entrar.
4. Comprar e vender a mesma peça deixa menos ouro do que antes.
5. Melhorar 5 vezes soma 10 de Poder ou para no teto, e a cara da peça não muda.
6. Trocar linha pela segunda vez só deixa mexer na mesma linha, e custa metade mais.
7. Peça trancada ou vestida sobrevive aos botões de muitas.
8. Fechar e abrir o jogo mantém ouro, Ferro, baú, banca e as 3 linhas à espera.
9. A bolsa com 24 peças esvazia-se em menos de um minuto.
10. O piloto ganha **8 a 10,5 de ouro por queda** no Normal, e a jornada no Difícil paga 20 a 35% mais, sem contar vendas.
11. Com a bolsa cheia, uma Rara deixada no chão está no baú depois de tomada a cidade.

## O que não faz
- Não há reparo, nem taxa de viagem, nem baú pago, nem peça que se parta.
- Aldara não vende poção, Ferro nem Lendário.
- Gemas e juntar três peças numa ficam para depois das Masmorras.

## De onde veio a ideia
O Diablo 4 separa ouro de materiais e faz da peça que sobra uma escolha entre os dois. Copiámos isso, o preço que sobe na troca e o botão de desmanchar muitas; não o conserto nem o baú pago.
- **Lido:** [desmanchar e melhorar](https://maxroll.gg/d4/resources/blacksmith-upgrade-salvage), [preço a subir por passo](https://maxroll.gg/d4/resources/masterworking-guide), [notas da Blizzard no Wowhead](https://www.wowhead.com/diablo-4/blue-tracker/news/us/diablo-iv-patch-notes-diablo-iv-blizzard-news-24244466): venda 60% mais baixa e compra 90% mais barata.
- **Só no resumo:** recompra pelo mesmo preço, relógio na loja, preços do baú, teto no preço de trocar linha.
- **Não achei:** de quanto em quanto tempo a loja renova, nem a razão certa entre compra e venda. Os nossos 10 minutos e 5 vezes são palpite.

## Com quem se liga
Com [equipamentos](equipamentos.md) pela raridade e pelo Poder; com [atributos](atributos.md) pelas linhas; com [armaduras](armaduras.md); com [combate](combate.md) pelos tetos; com [lendários e Ultimate](lendarios-e-ultimate.md) por Gravar.
