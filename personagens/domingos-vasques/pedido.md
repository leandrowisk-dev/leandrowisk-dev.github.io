# Domingos Vasques, "o Cravo" — Pedido

Parte do pedido dos dez camponeses: [../camponeses/pedido.md](../camponeses/pedido.md).

- **Quem:** Ferrador de 50 anos que afiou, sem perguntar, as roçadouras que o necromante deu aos mortos, e agora segura a porta com martelo e tenaz.
- **Papel:** gente comum de Vilar do Ermo que defende a casa do necromante, o vilão.
- **Dupla:** segunda (Maria e Domingos). Segue o estilo de Estêvão e Constança.
- **Entrega:** humano realista, esqueleto Mixamo, `.glb` e `.fbx`, versão cheia (até 18 mil triângulos) e leve (até 5 mil), sete ações.

## Decisões do Diretor
- As mesmas da primeira dupla (ver `../estevao-gil/pedido.md`).
- Lições dela: gola que não abre nem deixa pele passar com a cabeça virada; saia e túnica com ossos que aceitam giro, posição e escala; golpe que se lê a 52°.
- Oito ossos extras: aprovados. A tenaz que abre e morde é a marca do golpe dele.
- Fenda do avental, touca sem fita, bigode e correias em Y: aprovados como licença de design (sem fonte medieval).
- Chamuscado na barra do avental, não no colo; pega da tenaz escura: aprovados.

## Log
- 2026-12-23 — Roteiro separado do grupo. Designer começa.
- 2026-12-23 — Designer entregou; Diretor aprovou. Props começa.
- 2026-12-23 — Props: peças prontas nas duas versões. Diretor aprovou. Modelador trabalhando no corpo e na roupa.
- 2026-12-23 — Modelador entregou; Diretor aprovou. Tenaz abre até 8°, mão fixa. Seguem Materiais e Animador.
- 2026-12-23 — Materiais entregou; Diretor aprovou (couro lustrado na barriga, ferro preto com brilho só no gasto).
- 2026-12-23 — Animador entregou as sete ações; Diretor aprovou a atuação e devolveu o avental: o avesso atravessa a frente nas dobras.
- 2026-12-23 — Animador entregou; Diretor aprovou as sete animações. O avesso do avental furava a frente nas dobras: corrigido com `acerto_casca.json` (só o avesso recuou). Aceitos: encontros curtos de pano na queda (quadros 24 a 30), que não aparecem na câmera do jogo.
- 2026-12-23 — Revisor, rodada 1: três correções (perna no avental no `idle-loop`, camisa na correia da leve, ordem de regeração). Todas com o Animador.
- 2026-12-23 — Animador fechou as três correções; Diretor conferiu. Revisor, rodada 2.
- 2026-12-23 — Revisor aprovou na rodada 2; Diretor aprovou. Pronto.
- 2026-12-24 — `attack` de combate entregue; o antigo virou `work-loop`. Diretor aprovou; Revisor confere.
- 2026-12-24 — Diretor retirou a aprovação do `attack`: coxa sobre o couro no quadro 9 e punho no 17.
- 2026-12-24 — Revisor achou erro no código comum: o antebraço esquerdo girava ao contrário e torcia o punho. Linha corrigida; todas as ações serão resolvidas de novo.
- 2026-12-24 — Ataque, alerta e demais ações refeitos e vistos de perto pelo Diretor. Falta apoiar a cabeça no chão no fim da `death`.
- 2026-12-24 — Queda refeita: cabeça no chão e mão encostada no peito. Diretor aprovou; segue para o Revisor.
- 2026-12-24 — Rodada 4 do Revisor: aprovado. Ficha atualizada.
