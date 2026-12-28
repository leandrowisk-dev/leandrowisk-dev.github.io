# Cavaleiro da Morte: revisão

## Rodada 1 — 2026-12-28

**Veredito:** APROVADO COM NOTAS. Nada impede a entrega. Os pontos 1 a 4 são curtos e convém fechá-los antes de o jogo importar.

### Inspeção do modelo
| | cheia | leve |
|---|---|---|
| Triângulos | 17 649 (teto 18 000) | 5 882 (teto 6 200); 6 642 com espada e escudo (teto 7 000) |
| Texturas | 4 de 2048 | 4 de 1024 |
| Ossos, pesos por vértice | 64, até 4 | 64, até 4 |
| Altura | 2,143 m | 2,149 m |
| Ações | 20 | 20 |
| Problemas do inspetor | nenhum | nenhum |

### Correções e notas
| # | Setor | O que está errado e onde se vê | O que deve mudar | Gravidade |
|---|---|---|---|---|
| 1 | Props | **Maça leve: o pomo está solto do cabo.** Vê-se o fundo entre os dois, de perto; na câmera do jogo são cerca de 2 px. O alto do pomo é um cone com o bico em z -0,109 e só chega à largura do cabo perto de -0,13; o cabo acaba em -0,111. A cheia está bem. | Em `armas_jogo.py`, `maca_pomo`: dar à leve um anel junto de z -0,112 com raio de 0,024 ou mais, como na cheia. | vale corrigir |
| 2 | Animador | `animacao.md` ainda diz "Encaixe da lança, **a mudar** em `armas.json`", com colunas "Agora" e "Passa a". O ficheiro já tem os valores novos. Quem ler pode somar os 0,55 m outra vez. | Trocar a tabela por uma frase: o encaixe já está em `armas.json`. | vale corrigir |
| 3 | Props | `armas.json`, `conjuntos`: com `"modo": "2h"`, `attack_1` quer dizer o clipe `attack_1_2h`, mas `spear_1` é mesmo `spear_1`. O campo `leia` não o explica, e `spear_1_2h` não existe. | Explicar a regra no `leia` (usar `<nome>_2h` se existir, senão `<nome>`), sem mudar os nomes que o painel lê. | vale corrigir |
| 4 | Designer | `design.md` (secção 4) e `design.json` (`folgas_m.cabeca_graus`) deixam baixar a cabeça 15° e virá-la 45°. O pedido e o `modelo.md` dizem 10° e 40°, a levantar 8° acima de 30°. `design.json`, `animacoes`, lista 9 das 20 ações. | Pôr 10°, 40° e +8° nos dois ficheiros e a lista completa. | vale corrigir |
| 5 | Animador | Alcance das ações de duas mãos: a tabela diz "no impacto", mas alguns valores são o máximo do golpe. Medido no impacto: `attack_1_2h` 1,56 m (diz 1,7), `attack_3_2h` com a lança 2,09 (diz 2,2). Os outros batem a 6 cm ou menos. | Corrigir os dois números, ou dizer que são o máximo. | fica anotado |
| 6 | Animador | Na morte, o texto manda apagar a brasa aos 1,60 s, mas não diz que a espada e a maça têm a sua, noutro material. Em `morte_final.jpg` a da espada continua acesa. | Dizer se a da arma também apaga. Decide o Diretor. | fica anotado |
| 7 | Props | `renders/armas_modelo.jpg` mostra a lança com a pega antiga e a legenda "a animação de duas mãos ainda não existe". | Refazer essas imagens quando se voltar às armas. Até lá, vale `animacoes/duas_maos.jpg`. | fica anotado |
| 8 | Animador | Faltam as duas ações de bloqueio e as outras cinco que o `animacao.md` lista. Hoje o escudo só fica em guarda. | Próxima volta de animação. | fica anotado |

### O que vi
- **Aspeto:** ferro, osso, pano e couro distinguem-se nas duas versões. Não lê plástico nem massinha. Lê-se cavaleiro da morte de frente e de costas, também em 64 px.
- **Proporção:** crânio e crista ficam dentro da figura na câmera do jogo; não parece cabeça de brinquedo.
- **Golpes:** leem-se como combate, com armação, peso e travagem. Não vi braço partido nem pendurado. As duas estocadas distinguem-se pela altura da ponta.
- **Mortes:** joelhos, endireita-se, tomba. Peso claro, crânio à vista, corpo assente.
- **Corrida:** pesada, com a arma e o escudo no sítio.
- **Prova minha:** personagem leve no quadro 1 do parado certo, com cada arma leve posta pelo `armas.json`, de corpo inteiro, de perto e a 42° a 14 m. As mãos fecham nos cabos. Espada, maça, machado e lança só cruzam faces das mãos; o escudo, só do antebraço e da mão que o seguram. **A lança está certa com o encaixe novo.**

### O que medi nos ficheiros
- As 20 ações têm os mesmos nomes e durações nos dois modelos vestidos e no `.glb` das ações, e batem com a tabela. Nas poses que comparei, os ossos coincidem.
- A mão esquerda fica a 0 mm da haste em todas as ações de duas mãos; na `death_2h`, 7,4 mm no pior quadro antes de a largar.
- Triângulos, KB, comprimentos, pontas e texturas das armas iguais ao `armas.md` e ao `armas.json`. As peças `_t1` com o `corpo` somam o vestido, nas duas versões.
- Alcance da espada no impacto: 1,80, 1,65 e 2,12 m, como no texto.

### Licenças e limpeza
- Tudo registado como CC0; os dados do MakeHuman estão citados.
- Nenhum caminho de máquina nem nome de pessoa real nos textos, no código ou nos `.fbx`. O código do conceito usa `personagens/lacaio-do-ermo/campo.py`, que é do próprio estúdio.

### Só li, não provei
Folgas em milímetros durante as ações, deslize dos pés, ângulos do fio e velocidades da ponta (`animacao.md`); percentagens de chapa visível (`armas.md`). Nos `.fbx` só procurei caminhos no texto; não os importei. Não abri os GIFs.
