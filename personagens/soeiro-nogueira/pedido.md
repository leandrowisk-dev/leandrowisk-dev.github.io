# Soeiro Nogueira, "o Arreda" (Capataz) — Pedido

- **Data:** 2026-12-24.
- **Origem:** encomenda do Estúdio de Jogos para Vilar do Ermo, `jogos/vilar-do-ermo/encomendas.md` (branch do Estúdio de Jogos), seção D, nº 21. Hoje o jogo usa o Estêvão disfarçado no lugar dele.
- **Quem:** capataz de pontes, 44 anos, 1,85 m, que manda no grupo. Prioridade 1 de 8.
- **Papel:** inimigo do necromante Venâncio Cardo, o vilão. O jogador precisa achá-lo primeiro.
- **Entrega:** humano realista, esqueleto Mixamo, `.glb` e `.fbx`, versão cheia (até 18 mil triângulos) e leve.
- **Versão leve:** até 5.000 triângulos, uma malha, um material, textura 512, até 64 ossos, `_leve.glb` até 1,2 MB.
- **Ações:** `idle-loop`, `walk-loop`, `run-loop`, `attack`, `hit`, `alert`, `death`, mais `order` (ergue a vara e aponta, 1,9 s). Todas no lugar, sem sair do ponto.
- **Segundo do acerto desejado:** `attack` 0,60 s.
- **Na ficha:** segundo exato do acerto e velocidade de andar e correr em m/s.

## Regras
Só adulto, sem sangue, sem sexualização, nenhum verde-água (cor do Venâncio).

## Log
- 2026-12-24 — Roteiro escrito.
- 2026-12-24 — Diretor aprovou com ajustes; roteiro e pedido conferidos com a encomenda.
- 2026-12-24 — Roteiro aprovado pelo Diretor. Vai ao Designer.
- 2026-12-24 — Design aprovado pelo Diretor. Props começa.
- 2026-12-24 — Props aprovados pelo Diretor, com as medidas do `props.md`. Falta provar no corpo.
- 2026-12-24: modelo aprovado pelo Diretor (17 965 e 4 987 triângulos). Para o Animador: no `order`, a mão direita fica em (-340, -240, 2000); baixar a capa com `sec_capa_*` quando o braço sobe; no `attack`, fechar o furo de 10 mm atrás da vara; na `death`, assentar capa e túnica.
- 2026-12-24: materiais aprovados pelo Diretor, cheia e leve. Vai ao Animador.
- 2026-12-25: oito ações entregues. Diretor aprovou sete; o `attack` volta ao Animador porque só os braços batiam, sem peso do corpo.
- 2026-12-25: `attack` refeito com o peso do corpo (recua, arma o tronco, avança e inclina-se 24° na batida; alcance 1,63 m). Diretor aprovou as oito ações; vai ao Revisor.
- 2026-12-25: Revisor, rodada 1: tudo aprovado menos a `death`, em que a perna direita salta num quadro (45 para 46). Volta ao Animador.
- 2026-12-25: `death` refeita: a perna direita passa em 15 quadros (39 a 53), sem salto. Diretor aprovou; vai ao Revisor, rodada 2.
- 2026-12-25: Revisor, rodada 2: APROVADO. Ficha escrita.
