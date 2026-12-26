# Brás Carvalhal, "o Lasca" (Ajudante) — Pedido

- **Data:** 2026-12-24.
- **Origem:** encomenda do Estúdio de Jogos para Vilar do Ermo, `jogos/vilar-do-ermo/encomendas.md` (branch do Estúdio de Jogos), seção D, nº 25. Hoje o jogo usa um camponês disfarçado no lugar dele.
- **Quem:** aprendiz adulto, 23 anos, 1,68 m, magro, que segue o Capataz com as ferramentas às costas.
- **Papel:** inimigo do necromante Venâncio Cardo, o vilão. Fraco e numeroso, aparece repetido na tela.
- **Entrega:** humano realista, esqueleto Mixamo, `.glb` e `.fbx`, versão cheia (até 18 mil triângulos) e leve.
- **Versão leve (a mais usada):** até 5.000 triângulos, uma malha, um material, textura 512, até 64 ossos, `_leve.glb` até 1,2 MB.
- **Variações:** cor da túnica, cabelo, barba e conteúdo do cesto, sem mudar a silhueta (ver roteiro).
- **Ações:** `idle-loop`, `walk-loop`, `run-loop`, `attack`, `hit`, `alert`, `death`, sem extras. Todas no lugar, sem sair do ponto.
- **Segundo do acerto desejado:** `attack` 0,57 s; ficou em 0,70 s, para caber o aviso.
- **Na ficha:** segundo exato do acerto e velocidade de andar e correr em m/s.

## Regras
Só adulto, e tem de ler como adulto mesmo de longe; sem sangue, sem sexualização, nenhum verde-água (cor do Venâncio).

## Log
- 2026-12-24 — Roteiro escrito.
- 2026-12-24 — Diretor aprovou com ajustes; roteiro e pedido conferidos com a encomenda.
- 2026-12-24 — Design aprovado pelo Diretor. Props depois dos quatro inimigos principais.
- 2026-12-25: modelo aprovado pelo Diretor, cheia e leve. Vai aos Materiais.
- 2026-12-25: decisões do Diretor: na corrida, o pau a 790 mm à frente fica; por agora só a carga de raios, num ficheiro só (as outras cargas, se o jogo pedir, saem como `.glb` à parte).
- Para o fim: antebraço esquerdo à frente da cara ao armar o golpe (Animador); escuro por dentro da túnica com ele deitado de lado; faces invertidas em `props._fita`.
- 2026-12-25: pintura aprovada pelo Diretor, cheia e leve. Variações de cor por máscara (36 combinações), por provar no Godot. Vai ao Animador.
- 2026-12-25: em pausa (o jogo ainda não o precisa). Ações escritas em `animacao.py`, nenhuma acabada; estado e próximo passo em `animacao.md`.
- 2026-12-26: volta da pausa, com a lista do essencial completa. Vai ao Animador; o golpe pode acertar até aos 0,70 s para a pose armada durar 0,30 a 0,50 s.
- 2026-12-26: sete ações entregues; o Diretor viu as folhas a 42°. Vai ao Revisor.
- 2026-12-26: Revisor, rodada 1: corrigir o avental, que sobe sozinho na pose armada do golpe; o resto aprovado.
- 2026-12-26: **APROVADO** na rodada 2; ficha e painel.
