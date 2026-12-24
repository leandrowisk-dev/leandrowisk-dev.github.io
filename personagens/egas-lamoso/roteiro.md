# Egas Lamoso, "o Fiel" — Roteiro

Papel no jogo: **O Almotacé**, fiscal da feira e chefe de Pedralva.

## Onde e quando
Pedralva da Feira, vila de mercado a poente de Vilar do Ermo, serra de Trás-os-Montes, outono de 1350, dois anos depois da peste.
Tem quatro quarteirões, um largo de feira e uma porta a nascente, a que dá para o passadiço.

## Quem é
Egas Lamoso, "o Fiel" — almotacé, 53 anos, 1,88 m, pesado e direito, barba aparada.

- **Quem é:** o oficial que confere pesos, medidas e preços no mercado. "Fiel" é a agulha da balança, a que diz se está certo. Ele
  gosta da alcunha e nunca explicou por que cora quando a ouve.
- **O que fez:** no ano da peste mandou raspar por baixo a pedra de peso do concelho. Quem vendia grão a Pedralva entregava mais do
  que recebia pago, e Vilar do Ermo vendeu muito. Com isso o celeiro encheu e ninguém de Pedralva morreu de fome. A pedra continua
  raspada: ele diz que a troca no mês que vem.
- **Por que luta:** o celeiro é a única coisa que fez na vida que salvou alguém. Não o abre ao necromante, nem aos vizinhos.
- **Medo:** que alguém ponha a pedra dele numa balança honesta.
- **Defeito:** castiga nos outros, com rigor, o roubo miúdo que ele fez em grande.
- **Fala:** "Aqui tudo se pesa antes de entrar. Vossa mercê, pelo que vejo, já vem com falta."

## Jeito
- Voz de pregão, frases de regulamento. Não corre: os outros é que chegam.
- Sopesa na mão tudo o que lhe dão, até um copo de água, e franze a testa.

## Relações
- **Garcia, "o Emprestado" (Miliciano):** multou-o e trocou a multa por noites de guarda na porta do nascente.
- **Domingos, "o Cravo":** vem de Vilar ferrar bestas na feira e luta ao lado dele. Foi quem cintou a pedra de ferro; notou o fundo
  raspado, resmungou e não disse mais nada.
- **Senhorinha, "a Três-Vidas" (Caseira):** é a única que lhe mede o grão de volta, em casa, e já sabe da pedra. Ainda não disse.
- **Marinha, "a Poeira" (Corredeira):** paga-lhe os recados sempre com uma moeda a menos.

## Âncoras visuais
1. **Balança romana que de longe lê como vara de medir: braço comprido e direito, graduado em riscas, com ponta de ferro, e a pedra
   de peso numa corrente curta.** Mede e pesa com a mesma peça. A pedra tem o fundo raspado, mais claro.
2. **Garnacha comprida de lã cor de vinho, de ombros muito largos e mangas abertas.** Roupa de oficial, num vale de lã sem tinta: de
   cima é o maior retângulo de cor do mapa.
3. **Corrente de ofício sobre o peito, de elos largos de estanho, com uma medalha de balança.** Vai de ombro a ombro e vê-se de
   cima; ele endireita a medalha antes de castigar alguém.

## Como luta
Fica no meio do largo e faz o outro vir. Primeiro mede: estocada reta com a ponta de ferro (`attack`, 0,65 s). Depois pesa: gira a
pedra na corrente em arco largo e lento (`attack_2`, 1,0 s); ela demora a parar, e enquanto oscila ele está aberto. Com `order` bate
o ferro no chão e aponta com a vara; com `call_group` ergue-a deitada, como balança, e a gente da feira acode. Vale pelo cerco que
manda: desfeito o cerco, sobra um homem pesado e lento.

## Histórico de correções
- 2026-12-24 — Conferido com a encomenda: romana graduada com ponta de ferro, garnacha vinho, corrente de ofício no lugar do chapéu,
  golpes e chamados com os nomes do jogo; Pedralva da Feira e a dupla com o Domingos.
