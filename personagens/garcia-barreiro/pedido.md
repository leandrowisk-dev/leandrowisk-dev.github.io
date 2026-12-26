# Garcia Barreiro, "o Emprestado" (Miliciano) — Pedido

- **Data:** 2026-12-24.
- **Origem:** encomenda do Estúdio de Jogos para Vilar do Ermo, `jogos/vilar-do-ermo/encomendas.md` (branch do Estúdio de Jogos), seção D, nº 23. Hoje o jogo usa um camponês disfarçado no lugar dele.
- **Quem:** telheiro e ex-soldado do concelho, 38 anos, 1,78 m, de volta à guarda. Prioridade 7 de 8.
- **Papel:** inimigo do necromante Venâncio Cardo, o vilão. O duro do grupo, não recua; aparece repetido na tela.
- **Entrega:** humano realista, esqueleto Mixamo, `.glb` e `.fbx`, versão cheia (até 18 mil triângulos) e leve.
- **Versão leve (a mais usada):** até 5.000 triângulos, uma malha, um material, textura 512, até 64 ossos, `_leve.glb` até 1,2 MB.
- **Variações:** cor do gibão, touca ou capuz por baixo do gorro, desgaste do ferro e barba, sem mudar a silhueta (ver roteiro).
- **Ações:** `idle-loop`, `walk-loop`, `run-loop`, `attack`, `hit`, `alert`, `death`, sem extras. Todas no lugar, sem sair do ponto. No `hit` os pés não recuam.
- **Segundo do acerto desejado:** `attack` 0,55 s; entregue a 0,667 s, por causa da pose de aviso.
- **Na ficha:** segundo exato do acerto e velocidade de andar e correr em m/s.

## Regras
Só adulto, sem sangue, sem sexualização, nenhum verde-água (cor do Venâncio).

## Log
- 2026-12-24 — Roteiro escrito.
- 2026-12-24 — Diretor aprovou com ajustes; roteiro e pedido conferidos com a encomenda.
- 2026-12-24 — Design aprovado pelo Diretor. Props depois dos quatro inimigos principais.
- 2026-12-26: volta da pausa; vai ao Modelador. Um só visual: touca de linho por baixo do gorro, sem peças de trocar; variações só de cor.
- 2026-12-26: Diretor viu o modelo. Aprovado, menos as dobras da cintura (saem em degrau): voltou ao Modelador. Respostas às dúvidas de `modelo.md`: variação só de cor chega; o repouso da `death` pode ficar a cerca de 400 mm, desde que a folha direita da barra assente na coxa e não fique em pé como um tubo.
- Para o Animador: no `modelo.md` a ponta do chuço só anda 10 cm entre o quadro 13 e o 17, pouco para se ler uma estocada. O aviso tem de recuar mais (o design pede cerca de 44 cm de curso), com a haste por fora da anca.
- 2026-12-26: cintura corrigida, modelo aprovado pelo Diretor. Segue para a pintura.
- 2026-12-26: pintura aprovada pelo Diretor. 66 figuras por cor, pela máscara. `design.*` limpo das peças de trocar. Segue para o Animador.
- 2026-12-26: sete ações entregues e conferidas pelo Diretor na câmera do jogo, e a `death` também de lado: a estocada lê-se como luta, os braços estão inteiros e ele senta mesmo no chão. Pontos fracos aceites: o golpe visto de frente e o fundilho à vista num instante da queda. Segue para o Revisor.
- 2026-12-26: **aprovado** pelo Revisor na primeira rodada. A mancha avermelhada na queda (oito triângulos com a UV trocada) foi corrigida em `acerto_uv.py` e conferida pelo Diretor. O `_mixamo.fbx` fica com a UV antiga no fundilho: cor certa, só não acompanha a variação da calça.
