# Maria Afonso, "a Fornada" — Pedido

Parte do pedido dos dez camponeses: [../camponeses/pedido.md](../camponeses/pedido.md).

- **Quem:** Padeira de 45 anos que mantém aceso o forno da vila e barra a rua com a pá de forno.
- **Papel:** gente comum de Vilar do Ermo que defende a casa do necromante, o vilão.
- **Dupla:** segunda (Maria e Domingos). Segue o estilo de Estêvão e Constança.
- **Entrega:** humano realista, esqueleto Mixamo, `.glb` e `.fbx`, versão cheia (até 18 mil triângulos) e leve (até 5 mil), oito ações (as sete pedidas e o `work-loop`, o gesto do trabalho).

## Decisões do Diretor
- As mesmas da primeira dupla (ver `../estevao-gil/pedido.md`).
- Lições dela: gola que não abre nem deixa pele passar com a cabeça virada; saia e túnica com ossos que aceitam giro, posição e escala; golpe que se lê a 52°.
- Avental de peito e barra do vestido no tornozelo (z 170): aprovados.
- **Pá em movimento:** parada, atravessada como no design. Em `walk-loop` e `run-loop` ela vai mais em pé (cabo a cerca de 55° do chão, disco no alto, à frente e à esquerda), com largura total de até 1,1 m: vários camponeses andam juntos na tela. Vale sobre o design.md.

## Log
- 2026-12-23 — Roteiro separado do grupo. Designer começa.
- 2026-12-23 — Designer entregou; Diretor aprovou. Props começa.
- 2026-12-23 — Props: peças prontas nas duas versões. Diretor aprovou. Modelador trabalhando no corpo e na roupa.
- 2026-12-23 — Modelador entregou; roupa aprovada. Diretor pediu que ela se leia como mulher: cabelo à vista, rosto mais suave, busto, cintura e quadril. Pega esquerda em s 900.
- 2026-12-23 — Modelador corrigiu cabelo, rosto e corpo; Diretor aprovou. Vai para Materiais.
- 2026-12-23 — Materiais entregou; Diretor aprovou. Falta fechar um vão pequeno na malha do cabelo, atrás da orelha.
- 2026-12-23 — Vão do cabelo fechado (`acerto.py`). Vai para o Animador.
- 2026-12-23 — Animador entregou as oito ações; Diretor aprovou. `attack` é uma varrida de combate; `work-loop` é o gesto do forno.
- 2026-12-24 — `attack`: fechar a mão esquerda no cabo, quadros 12 a 16.
- 2026-12-24 — Revisor achou erro no código comum: o antebraço esquerdo girava ao contrário e torcia o punho. Linha corrigida; todas as ações serão resolvidas de novo.
- 2026-12-24 — Ações refeitas (braços, `alert`, `death`). Diretor olhou de perto as sete principais e aprovou; segue para a rodada 2 do Revisor.
- 2026-12-24 — Revisor aprovou. O Diretor segurou o fechamento: no fim da `death` a cabeça fica no ar, visível com chão e sombra. Volta ao Animador.
- 2026-12-24 — Queda refeita, corpo apoiado no chão. Diretor olhou com chão e sombra e quadro a quadro e aprovou. Volta ao Revisor.
- 2026-12-24 — Rodada 3 do Revisor: aprovado. Ficha escrita.
- 2026-12-25: rendição (`yield` e `yield-loop`) aprovada pelo Diretor. Falta a revisão.
- 2026-12-25: Revisor aprovou a rendição.
- 2026-12-25, para o fim: no `.fbx`, a ponta da saia sai do lugar (57 mm na `death`, medido no Blender); o `.glb` está certo.
