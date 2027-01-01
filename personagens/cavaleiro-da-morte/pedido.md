# Cavaleiro da Morte — Pedido

- **Data:** 2026-12-26. Origem: lista essencial combinada com o Estúdio de Jogos, a pedido do usuário.
- **Quem:** a segunda classe jogável de Vilar do Ermo, vilão. Era o "Capitão sem Paga"; o nome novo foi escolhido pelo usuário. História de base em `personagens/classes.md`.
- **Papel no jogo:** linha de frente. Bate, aguenta e comanda soldados mortos. Recurso: Fúria. Força; osso, frio e raio.
- **Agora só conceito:** uma prancha do personagem, com três propostas, para o usuário escolher. Depois, as quatro armas (Espada e escudo, Machado de guerra, Lança, Maça). **Nada de modelo sem o "sim" dele.**

## O que o desenho tem de cumprir
- Lê-se "Cavaleiro da Morte" à primeira vista, sem explicação: guerreiro pesado, armadura, morte, ameaça de protagonista. RPG de ação sombrio.
- Silhueta diferente do Venâncio (magro, manto, capuz) e de todos os da vila, vista de cima a 42° e pequena no celular.
- O esforço vai para armadura, pano, silhueta e materiais, não para o rosto.
- Verde-água é só do Venâncio: ele precisa de outra luz, e só um pouco.
- Uma armadura, um visual só; mais tarde haverá outras duas ou três, também de um visual cada.
- Sem símbolo religioso real, sem brasão de casa real, sem sangue.
- Humano realista, esqueleto Mixamo, cheia e leve, como os outros.

## Log
- 2026-12-26 — Pedido aberto. Roteirista começa.
- 2026-12-26 — Roteiro aprovado pelo Diretor: o cavalo morto, a companhia debaixo da terra e a brasa fria. Designer nas três propostas.
- 2026-12-26 — Três propostas aprovadas pelo Diretor para virar prancha (`conceitos/propostas.md`). O Modelador desenha.
- 2026-12-27 — Três propostas desenhadas e mostradas ao usuário (`conceitos/folha.jpg`). O Diretor recomenda a ideia da 1, mas pede ao desenho: costelas de verdade em vez de rolos, crânio maior e mais baixo, armadura menos lisa. Espera a escolha dele.
- 2026-12-27 — Proposta 1 refeita (`conceitos/proposta_1b.png`, `_detalhes.jpg`) e mostrada ao usuário; as peças de armadura novas (`ferragem.py`) servem às três. Se for a 1, corrigir no modelo: órbita mais funda e escura, com a brasa só no fundo; topete mais solto; ombreiras com osso próprio; focinho com folga ao peito.
- 2026-12-27 — **O usuário escolheu a 1:** "E eu gostei do cavaleiro sem cavalo". Vale o desenho `proposta_1b`. Designer fecha as medidas; armas só depois de conceito aprovado.
- 2026-12-27 — Design definitivo aprovado pelo Diretor (`design.md`): crânio, crina e brasas fixos; armadura em cinco encaixes; crista mais baixa e lã menos vermelha, a mostrar ao usuário no cinzento. Modelador começa pelas formas e para antes de pintar.
- 2026-12-27 — Formas em cinza vistas pelo Diretor (`renders/cinza_*.jpg`): seguem o desenho. Voltam para encurtar o focinho (na câmera do jogo o crânio ocupa quase metade da figura), crista mais cheia, quilha no peito e menos facetas. Cabeça: baixa 10°, vira 40°, e levanta 8° ao virar mais de 30°.
- 2026-12-27 — Formas corrigidas (focinho 15% mais curto, quilha, cintura, chapas) e mostradas ao usuário em cor lisa. Espera o sim dele para a pintura. Por melhorar no modelo final: crista mais cheia, como no desenho; pontas da crina na manta; escarcela de baixo na saia de malha e na coxa.
- 2026-12-27 — **Forma APROVADA pelo usuário** ("Sim"). Modelador acaba as malhas (cheia, leve, peças de base); depois a pintura.
- 2026-12-27 — Começa o desenho das quatro armas, para o usuário aprovar.
- 2026-12-27 — As quatro armas desenhadas (`conceitos/armas.jpg`, `armas.md`) e mostradas ao usuário; só viram modelo com o sim dele. O Diretor confirma: a queixada do escudo é a que falta ao crânio que ele usa.
- 2026-12-27 — Malhas prontas e conferidas pelo Diretor (`renders/malhas.jpg`, `renders/bases.jpg`): cheia 17 961 triângulos, leve 5 873, inspetor sem problemas. Começa a pintura.
- 2026-12-27 — Nove animações de uma mão vistas pelo Diretor: boas. Voltam o fim da `death` (ombreira de pé, manta dura, crânio escondido) e a crina que espeta para cima nos golpes.
- 2026-12-27 — Pintura vista pelo Diretor e mostrada ao usuário (`renders/pintura_*.jpg`, `preview.png`). Última volta: crina menos azulada e sem tiras dobradas, brasa dos olhos visível na câmera do jogo, menos salpicos nas pernas.
- 2026-12-27 — **Armas aprovadas pelo usuário**, com uma mudança: "Sim quero uma espada grande e bem imponente". Machado, lança (crina mais curta e rasgada), maça e escudo vão a modelo. A espada é redesenhada maior e volta a ele em imagem antes do modelo. Começa quando um dos dois agentes em trabalho terminar.
- 2026-12-27 — As nove ações de uma mão aprovadas pelo Diretor (`animacoes/morte_final.jpg`). Juntam-se ao modelo quando a pintura acabar. A espada maior começa a ser desenhada.
- 2026-12-27 — Espada grande desenhada, 1,44 m (`conceitos/espada_grande.jpg`), e mostrada ao usuário. Escudo, machado, lança e maça vão a modelo.
- 2026-12-27 — **Espada grande APROVADA pelo usuário** ("Pode"). Vai a modelo com as outras. Depois, o Animador acerta as ações: mão mais afastada no parado, pomo contra a coxa, fio no `attack_2`, espada no chão na `death`.
- 2026-12-27 — Pintura final aprovada pelo Diretor e ações juntas ao modelo (`animar.py juntar`), cheia e leve; inspetor sem problemas; no painel em 3D. Falta: armas, acerto das ações para a espada grande, revisão e ficha.
- 2026-12-27 — As cinco armas modeladas e aprovadas pelo Diretor (`renders/armas_modelo.jpg`), encaixes em `armas.json`. O Animador acerta as ações de uma mão para a espada grande e o escudo; depois faz as de duas mãos para machado e lança.
- 2026-12-27 — Ações de uma mão refeitas para a espada grande e o escudo, aprovadas pelo Diretor e juntas ao modelo. Começam as de duas mãos (machado e lança). Para o jogo: a ponta alcança 1,8 / 1,7 / 2,1 m nos golpes 1 / 2 / 3.
- 2026-12-28 — As onze ações de duas mãos (machado e lança) aprovadas pelo Diretor e juntas ao modelo: 20 ações ao todo. A lança passou a ser segurada 0,55 m acima (`armas.json`). O painel mostra as quatro escolhas de arma, cada uma com os seus golpes. Segue para o Revisor.
- 2026-12-28 — Revisão: aprovado com notas (`revisao.md`). Feitos os quatro acertos: pomo da maça leve preso, textos da lança, da cabeça e dos conjuntos. Decisão: a brasa da arma apaga com a do corpo, aos 1,60 s. Ficha escrita. Falta o aval final do usuário.
- 2027-01-01: o usuário deu o aval final ("Aprovo o cavaleiro").
