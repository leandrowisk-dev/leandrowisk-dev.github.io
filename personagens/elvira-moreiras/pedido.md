# Elvira Moreiras, "a Espreita" (Vizinha) — Pedido

- **Data:** 2026-12-24.
- **Origem:** encomenda do Estúdio de Jogos para Vilar do Ermo, `jogos/vilar-do-ermo/encomendas.md` (branch do Estúdio de Jogos), seção D, nº 26. Hoje o jogo usa uma camponesa disfarçada no lugar dela.
- **Quem:** tecedeira de linho, 42 anos, 1,58 m, que sai à rua com a vassoura. Prioridade 6 de 8.
- **Papel:** inimiga do necromante Venâncio Cardo, o vilão. Fraca e numerosa, foge cedo, aparece repetida na tela.
- **Entrega:** humano realista, esqueleto Mixamo, `.glb` e `.fbx`, versão cheia (até 18 mil triângulos) e leve.
- **Versão leve (a mais usada):** até 5.000 triângulos, uma malha, um material, textura 512, até 64 ossos, `_leve.glb` até 1,2 MB.
- **Variações:** cor da saia, do lenço, das riscas do avental e do cabelo, sem mudar a silhueta (ver roteiro).
- **Ações:** `idle-loop`, `walk-loop`, `run-loop`, `attack`, `hit`, `alert`, `death`, sem extras. Todas no lugar, sem sair do ponto.
- **Segundo do acerto desejado:** `attack` 0,45 s; entregue a 0,63 s, por causa da pose de aviso.
- **Na ficha:** segundo exato do acerto e velocidade de andar e correr em m/s.

## Regras
Só adulta, sem sangue, sem sexualização, nenhum verde-água (cor do Venâncio).

## Log
- 2026-12-24 — Roteiro escrito.
- 2026-12-24 — Diretor aprovou com ajustes; roteiro e pedido conferidos com a encomenda.
- 2026-12-24 — Design aprovado pelo Diretor. Props depois dos quatro inimigos principais.
- 2026-12-25: modelo aprovado pelo Diretor (16 344 e 4 874 triângulos), com os desvios do `modelo.md`. No `attack` a mão esquerda pode largar o cabo do 16 ao 22. Vai à pintura; o pano da `death` assenta na animação.
- 2026-12-25: em pausa (o jogo ainda não a precisa). Pintura final rascunhada em `materiais.py`, por correr; próximo passo em `materiais.md`.
- 2026-12-26: volta da pausa, a seguir ao Brás. Está na pintura.
- 2026-12-26: pintura aprovada pelo Diretor, cheia e leve; variações por máscara. Vai ao Animador; o golpe pode acertar até aos 0,65 s para a pose armada durar 0,30 a 0,50 s.
- 2026-12-26: sete ações entregues; o Diretor viu as folhas a 42°. Voltam ao Animador por duas coisas: a saia fura o avental na leve, e o braço esquerdo sobe para trás da cabeça depois do golpe.
- Animações, segunda entrega: avental sem furos na morte, no ataque e na corrida; braço esquerdo abre para o lado e volta ao cabo no quadro 35. Conferido pelo Diretor na câmera do jogo. Fica como ponto menor o avesso escuro na barra da saia, de costas, no `attack` 18 e 19. Segue para o Revisor.
- 2026-12-26: **aprovada** pelo Revisor na primeira rodada; o Diretor conferiu o alerta de perto. Os menores estão na `revisao.md`.
