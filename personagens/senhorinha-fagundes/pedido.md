# Senhorinha Fagundes, "a Três-Vidas" (A Caseira) — Pedido

- **Data:** 2026-12-24.
- **Origem:** encomenda do Estúdio de Jogos para Vilar do Ermo, `jogos/vilar-do-ermo/encomendas.md` (branch do Estúdio de Jogos), seção D, nº 27. Hoje o jogo usa a Constança disfarçada no lugar dela.
- **Quem:** caseira de 60 anos, 1,70 m, larga, chefe do casal arrendado ao mosteiro. Prioridade 4 de 8.
- **Papel:** inimiga do necromante Venâncio Cardo, o vilão. Para muita gente, o primeiro chefe.
- **Entrega:** humano realista, esqueleto Mixamo, `.glb` e `.fbx`, versão cheia (até 18 mil triângulos) e leve.
- **Versão leve:** até 5.000 triângulos, uma malha, um material, textura 512, até 64 ossos, `_leve.glb` até 1,2 MB.
- **Ações:** `idle-loop`, `walk-loop`, `run-loop`, `attack`, `hit`, `alert`, `death`, mais `call_group` (assobia e aponta, 1,5 s). Todas no lugar, sem sair do ponto.
- **Segundo do acerto desejado:** `attack` 0,60 s.
- **Na ficha:** segundo exato do acerto e velocidade de andar e correr em m/s.

## Decisão do Diretor
Aguilhada no lugar do molho de chaves e do cajado da encomenda: as chaves já são a marca da Guiomar.

## Regras
Só adulto, sem sangue, sem sexualização, nenhum verde-água (cor do Venâncio).

## Log
- 2026-12-24 — Roteiro escrito.
- 2026-12-24 — Diretor aprovou com ajustes; roteiro e pedido conferidos com a encomenda.
- 2026-12-24 — Roteiro aprovado pelo Diretor. Vai ao Designer.
- 2026-12-24 — Design aprovado pelo Diretor. Props na fila.
- 2026-12-24 — Props aprovados pelo Diretor, com as medidas do `props.md`. Falta provar no corpo.
- 2026-12-25: modelo aprovado pelo Diretor (16 694 e 4 972 triângulos). Aceites os desvios do design: ombros do lenço com 663 mm, V mais cheio e as posições da vara provadas pelo Modelador (`attack`: pé da vara em (-640, 1175, 1080) no 12 e (-500, 789, 1080) no 19; `call_group`: palma direita em (-245, -330, 1390) no 24). Na `death`, assentar a saia de trás. Vai à pintura.
- 2026-12-25: materiais aprovados pelo Diretor, cheia e leve. Vai ao Animador. Para o fim: fresta fina no V da cintura da leve; ponta do corpete junto da nuca, deitada.
- 2026-12-25: última rodada aceite pelo Diretor (estocada com 1,71 m de alcance, `hit` mais forte, morte acertada). Guardada; falta só a revisão final, quando o jogo a pedir ou o Revisor estiver livre.
- 2026-12-25: revisão final, rodada 1: duas correções do Animador (`alert`: vara solta no ar ao trocar a mão; `death`: solas a furar a saia).
- 2026-12-26: revisão final, rodada 2: **aprovada**. Ficam os números do `animacao.md` sobre os do design (acerto do `attack` aos 0,67 s, `hit` de 18 quadros, câmera a 42°).
